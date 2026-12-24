# 附錄 A 1D/2D 守恆律求解器與 FNO/GNN 代理對照實作規格

本附錄給出一套「可執行等級」的對照實驗規格：同一組守恆律測題（線性對流、Burgers、Euler），分別用傳統有限體積求解器與神經代理（FNO、GNN）求解，並以相同的評估協定比較誤差、速度與記憶體。理論背景見 [01.1](01.1-守恆律的微分與積分形式.md)。

## A.1 問題設定：初始條件與邊界條件

三條基準方程（皆寫成守恆形式 $`\partial_t u + \nabla \cdot f(u) = 0`$ ）：

| 測題 | 方程 | 通量 | 域 | IC | BC |
|---|---|---|---|---|---|
| P1 線性對流 | $`\partial_t u + a\, \partial_x u = 0`$ | $`f(u) = a u`$ | $`[0,1]`$ | 平滑正弦平移或方波 | 週期 |
| P2 Burgers | $`\partial_t u + \partial_x (u^2/2) = 0`$ | $`f(u) = u^2/2`$ | $`[0,2]`$ | $`u_0 = \sin(2\pi x) + 0.5`$ | 週期 |
| P3 Euler（1D/2D） | $`\partial_t \mathbf{U} + \nabla \cdot \mathbf{F}(\mathbf{U}) = 0`$ | 守恆變數 $`[\rho, \rho u, E]`$ | $`[-1,1]^d`$ | 光滑涡/Gresho 涡、Sod 管等 | 週期或反射 |

初始條件採樣協定：

- P1/P2：係數（波速、振幅、相位）從固定隨機分布抽樣，訓練/驗證/測試集以 seed 分段（見 A.6）。
- P3：以隨機傅立葉合成生成散度近零的速度場，密度擾動幅度 $`\in [0.1, 0.5]`$ ，避免初始就出現真空（見 [16.2](16.2-分布外泛化頻譜坍塌與長視界漂移診斷.md) 的分布外討論）。

邊界條件實作提醒：週期邊界在有限體積中以 ghost cell 環繞；在 FNO 中靠環狀 padding 天然滿足；在 GNN 中以週期連邊實現。邊界不匹配是代理誤差最常見來源之一（參見 [10.1](10.1-殘差損失自動微分與邊界初始條件硬約束.md)）。

## A.2 傳統求解器規格

### A.2.1 核心設計

- 空間離散：有限體積（FVM），守恆變數存於 cell center。半離散形式 $`\frac{d \mathbf{U}_i}{dt} = -\frac{1}{\Delta x}(\hat{F}_{i+1/2} - \hat{F}_{i-1/2})`$ 。
- 通量：實作兩階層——
  - Rusanov/Lax–Friedrichs： $`\hat{F}_{i+1/2} = \frac{1}{2}(F(U^L) + F(U^R)) - \frac{1}{2} s_{\max} (U^R - U^L)`$ ，其中 $`s_{\max}`$ 為局部最大波速。穩健、擴散大，作為 baseline。
  - WENO5：以 5 點候選模板做非線性權重重構，光滑區五階、極值附近退化為一階，作為 high-fidelity 參考。
- 時間推進：SSP-RK3（Shu–Osher 三階），TVD 保持。
- CFL： $`\Delta t = \mathrm{CFL} \cdot \Delta x / s_{\max}`$ ，P1/P2 取 CFL=0.4，Euler 取 CFL=0.3（CFL 理論見 [02.2](02.2-CFL條件剛性問題與自適應步長.md)）。
- 正性保持：Euler 求解器在通量後加 positivity-preserving limiter（Zhang–Shu 類），避免負密度/負壓力（症狀排查見附錄 C）。

### A.2.2 求解器 PyTorch 風格骨架

```python
def rusanov_flux(UL, UR, axis):
    F_L = physical_flux(UL, axis)
    F_R = physical_flux(UR, axis)
    s = torch.maximum(max_wave_speed(UL, axis), max_wave_speed(UR, axis))
    return 0.5 * (F_L + F_R) - 0.5 * s * (UR - UL)

def weno5_reconstruct(u):
    # u: [B, C, N+2*ghost]，先做週期 ghost 填充
    # 三個候選模板的線性權重 d_k 與光滑指標 beta_k（Jiang–Shu）
    beta = smoothness_indicators(u)          # [B, C, 3, N]
    alpha = D_WENO / (EPS + beta**2)         # EPS = 1e-6 防止除零
    w = alpha / alpha.sum(dim=2, keepdim=True)
    return (w * candidate_stencils(u)).sum(dim=2)

def ssp_rk3_step(U, dt, rhs_fn):
    L1 = rhs_fn(U)
    U1 = U + dt * L1
    L2 = rhs_fn(U1)
    U2 = 0.75 * U + 0.25 * U1 + 0.25 * dt * L2
    L3 = rhs_fn(U2)
    return (1.0/3.0) * U + (2.0/3.0) * U2 + (2.0/3.0) * dt * L3

def rhs_fvm(U, dx, axis):
    UL, UR = weno5_reconstruct(U, axis)      # 左右重構
    F = rusanov_flux(UL[..., 1:], UR[..., :-1], axis)
    return -(F[..., 1:] - F[..., :-1]) / dx  # 每 cell 的通量差
```

2D 情形對每個方向分別呼叫 `rhs_fvm` 後相加；維度布局建議統一為 $`[B, C, H, W]`$ 。

## A.3 FNO 代理訓練規格

### A.3.1 資料生成

- 以 A.2 的 WENO5 + SSP-RK3 求解器產生高保真軌跡。
- 訓練目標：時段推演（time-stepping operator learning） $`G_\theta : u(t) \mapsto u(t + \Delta t_{\text{data}})`$ ，或直接學解算子 $`(a, x) \mapsto u(x)`$ （穩態題）；本附錄採前者以便 rollout 評估（多步滾動問題見 [13.1](13.1-自回歸時空模型多步滾動與推演噪聲訓練.md)）。
- 資料量建議：P1/P2 各 2000 條軌跡（1600/200/200 切分），P3 1000 條；每條存 $`T_{\text{data}} = 40`$ 步、每 4 個 solver 步取一個快照。
- 網格：訓練在 $`64^1`$ / $`64^2`$ 生成，測試時以零填充升採樣到 $`256`$ 驗證零樣本超解析。

### A.3.2 架構與超參數

```python
class SpectralConv2d(nn.Module):
    def __init__(self, in_ch, out_ch, modes1, modes2):
        self.weights = nn.Parameter(
            torch.randn(in_ch, out_ch, modes1, modes2, dtype=torch.cfloat)
            / (in_ch * out_ch) ** 0.5)

    def forward(self, x):                     # x: [B, C, H, W]
        x_ft = torch.fft.rfft2(x)
        out_ft = torch.zeros_like(x_ft)
        out_ft[:, :, :self.modes1, :self.modes2] = torch.einsum(
            "bixy,ioxy->boxy", x_ft[..., :self.modes1, :self.modes2], self.weights)
        return torch.fft.irfft2(out_ft, s=x.shape[-2:])

class FNO2d(nn.Module):
    def __init__(self, modes=12, width=32, in_ch=3, out_ch=3):
        self.lift = nn.Linear(in_ch, width)
        self.spec = nn.ModuleList([SpectralConv2d(width, width, modes, modes)
                                   for _ in range(4)])
        self.point = nn.ModuleList([nn.Conv2d(width, width, 1)
                                    for _ in range(4)])   # 補局部路徑
        self.proj = nn.Sequential(nn.Linear(width, 128), nn.GELU(),
                                  nn.Linear(128, out_ch))

    def forward(self, x):
        x = self.lift(x.permute(0, 2, 3, 1)).permute(0, 3, 1, 2)
        for s, p in zip(self.spec, self.point):
            x = x + F.gelu(s(x) + p(x))       # spectral + local 雙路徑殘差
        return self.proj(x.permute(0, 2, 3, 1)).permute(0, 3, 1, 2)
```

| 超參數 | P1/P2 | P3（Euler 2D） | 備註 |
|---|---|---|---|
| Fourier modes $`k_{\max}`$ | 12–16 | 16–24 | 需覆蓋解的主要波數；過多易擬合雜訊，過少造成頻譜截斷偏差 |
| 通道寬度 | 32 | 32–64 | |
| 輸入通道 | $`u`$ + 網格座標 | $`[\rho, \rho u, E]`$ + 座標 | 座標編碼幫助打破平移等變性不足 |
| optimizer / lr | AdamW, 1e-3 | AdamW, 5e-4 | cosine decay 至 1e-5 |
| epoch | 500 | 500 | batch 32 |
| loss | 相對 $`L^2`$ | 相對 $`L^2`$ + 通量守恆項 | 見下 |

損失函數建議：

$$
\mathcal{L} = \underbrace{\frac{\lVert G_\theta(u_n) - u_{n+1} \rVert_2}{\lVert u_{n+1} \rVert_2}}_{\text{one-step 相對 } L^2} \;+\; \lambda_{\text{acc}} \underbrace{\sum_{k=1}^{K} \frac{\lVert \mathrm{Rollo}_k(G_\theta)(u_n) - u_{n+k} \rVert_2}{\lVert u_{n+k} \rVert_2}}_{\text{多步 rollout}}
$$

Euler 測題再加通量守恆罰項 $`\lambda_{\text{flux}} \lVert \sum_i u_i^{n+1} - \sum_i u_i^n \rVert`$ ，對抗長時間質量漂移。

### A.3.3 評估協定

- one-step 相對誤差、 $`K = 20`$ 步 rollout 誤差（隨步數增長曲線必須畫出）。
- 頻譜診斷：對預測場做徑向能量譜，檢查高頻是否衰減過快（頻譜坍塌見 [16.2](16.2-分布外泛化頻譜坍塌與長視界漂移診斷.md)）。
- 速度以「每秒模擬物理時間」與「每步 wall-clock」兩種口徑報告。

## A.4 GNN 代理規格

### A.4.1 Mesh 圖建構

- 節點：cell center（或非結構網格頂點），特徵 $`[\mathbf{U}_i, \nabla \mathbf{U}_i \text{(最近鄰差分)}, \mathbf{x}_i \text{ 相對編碼}]`$ 。
- 邊：k-nearest 或 Delaunay 鄰接；邊特徵 $`[\mathbf{x}_j - \mathbf{x}_i, \ \lVert \mathbf{x}_j - \mathbf{x}_i \rVert]`$ 。週期域需加入跨邊界的環繞連邊。
- 典型規模：2D 域 $`128 \times 128`$ 網格約 1.6 萬節點、平均每節點 4–6 條出邊。

### A.4.2 訊息傳遞與訓練

```python
class GNSBlock(nn.Module):
    def __init__(self, dim=128, mlp_layers=2):
        self.node_mlp = MLP(2 * dim, dim, mlp_layers)
        self.edge_mlp = MLP(3 * dim, dim, mlp_layers)

    def forward(self, h, e, graph):
        e = e + self.edge_mlp(
            torch.cat([h[graph.src], h[graph.dst], e], dim=-1))
        agg = scatter_mean(e, graph.dst, dim_size=h.size(0))
        h = h + self.node_mlp(torch.cat([h, agg], dim=-1))
        return h, e

class GNS(nn.Module):
    def __init__(self, n_mp=10, dim=128):
        self.encoder = MLP(in_dim, dim, 2)
        self.blocks = nn.ModuleList([GNSBlock(dim) for _ in range(n_mp)])
        self.decoder = MLP(dim, out_dim, 2, final_norm=False)

    def forward(self, graph):
        h, e = self.encoder(graph.x, graph.edge_attr)
        for blk in self.blocks:
            h, e = blk(h, e, graph)
        return self.decoder(h)          # 預測「差分」而非狀態本身
```

- 訊息傳遞次數 $`n_{\mathrm{MP}} = 10`$ ：對應約 10 步的資訊傳播半徑；Euler 激波附近可增至 15。
- one-step 差分預測：網路輸出 $`\hat{d}_\theta = \hat{u}_{n+1} - u_n`$ ，整合時 $`\hat{u}_{n+1} = u_n + \hat{d}_\theta`$ 。差分形式對量級差異更穩健，且可加「差分守恆修正」：對質量分量強制全域和守恆（後處理投影）。
- 訓練採推演噪聲：輸入狀態加入 $`\sigma \sim \mathcal{U}(0, 10^{-4})`$ 高斯噪聲（pushforward 思想，詳見 [13.1](13.1-自回歸時空模型多步滾動與推演噪聲訓練.md)）。
- loss：相對 $`L^2`$ 於差分上；optimizer AdamW、lr $`10^{-4}`$ 、batch 依記憶體 4–8。

### A.4.3 滾動推論骨架

```python
@torch.no_grad()
def rollout(model, graph0, K):
    graph = graph0.clone()
    states = [graph.x_mass.clone()]           # 供誤差曲線使用
    for _ in range(K):
        d = model(graph)
        graph.x_mass += d                     # one-step 差分整合
        renormalize_mass(graph)               # 後處理投影（可選）
        states.append(graph.x_mass.clone())
    return torch.stack(states)

def pushforward_loss(model, graph0, targets, k=2, sigma=1e-4):
    graph = graph0.clone()
    graph.x_mass += sigma * torch.randn_like(graph.x_mass)
    loss = 0.0
    for n in range(k):
        d = model(graph)
        with torch.no_grad():                 # 中間步截斷梯度
            graph = graph.updated(d.detach())
        pred = model(graph)
        loss = loss + rel_l2(pred, targets[n + 1])
    return loss / k
```

滾動時每步輸出皆應存檔，供 A.5.1 的守恆量與頻譜診斷腳本離線分析；切勿只存最終步。

## A.5 誤差 / 速度 / 記憶體對照表

基準硬體假設：單張 24 GB GPU；數字為「本規格下應達到的參考量級」，實作時以相同協定重測。

| 方法 | P2 one-step rel.err | P2 20 步 rollout | Euler 2D one-step | 相對速度（vs WENO+SSP-RK3） | 推論記憶體 |
|---|---|---|---|---|---|
| Rusanov + SSP-RK3（64 網格） | $`\mathcal{O}(10^{-2})`$ vs 精解 | — | $`\mathcal{O}(10^{-2})`$ | 1.0× | 低 |
| WENO5 + SSP-RK3（256 網格） | $`\mathcal{O}(10^{-4})`$ | — | $`\mathcal{O}(10^{-4})`$ | 0.1×（較慢） | 中 |
| FNO（64 訓練、64 推論） | $`10^{-3} \sim 10^{-2}`$ | 增長至 $`10^{-2} \sim 10^{-1}`$ | $`10^{-2}`$ | 10–100× | 低（ $`64^2`$ 約 1 GB） |
| FNO 零樣本升採樣 256 | $`\mathcal{O}(10^{-2})`$ | 略劣於同網格 | — | 10–50× | 中 |
| GNS（10 MP，1.6 萬節點） | $`10^{-3} \sim 10^{-2}`$ | 顯著優於 FNO 無噪訓練 | $`10^{-2}`$ | 5–20× | 中（鄰接表主導） |

觀察重點：

- FNO 推論最快（一次矩陣乘 + FFT），但受規則網格限制；GNN 勝在非結構網格與較穩的長期滾動。
- 神經代理的優勢主要在「大量參數掃描/即時互動」情境，不在單次高精度求解。
- 速度口徑務必固定：報告「每步 wall-clock（含資料搬移）」與「每秒模擬物理時間」兩種，避免只用浮點運算量美化數字。
- 記憶體口徑：推論峰值顯存（含中間張量），GNN 需另計鄰接表；訓練記憶體另表記錄。

### A.5.1 誤差度量的標準定義

統一使用相對 $`L^2`$ 誤差，避免各文獻自訂口徑造成不可比：

$$
\epsilon_{\text{rel}}(u, \hat{u}) = \frac{\sqrt{\sum_i \lVert u_i - \hat{u}_i \rVert_2^2}}{\sqrt{\sum_i \lVert u_i \rVert_2^2}}
$$

輔助指標：

- 守恆量漂移率： $`\delta M(K) = \lvert M_K - M_0 \rvert / M_0`$ ， $`M`$ 為全域質量/動量/能量。
- 頻譜保真度：預測場與真值場的徑向功率譜在高波數段的能量比。
- 激波位置誤差：對 P2/P3 在 $`t = t_{\text{eval}}`$ 偵測激波位置並報絕對誤差。

## A.6 可重現實驗清單

- [ ] 全域 seed 固定（Python/NumPy/PyTorch/CUDA），資料集、模型初始化、抽樣順序三者分開記錄。
- [ ] 解析度掃描：訓練/推論在 $`\{32, 64, 128, 256\}`$ 各跑一組，畫誤差—解析度曲線，檢驗收斂行為。
- [ ] 資料量掃描： $`\{200, 500, 1000, 2000\}`$ 條軌跡，驗證 scaling law 趨勢。
- [ ] rollout 長度掃描： $`K \in \{1, 5, 20, 50\}`$ ，並記錄誤差曲線與頻譜演化。
- [ ] 訓練協定對照：純 one-step loss vs + pushforward noise vs + 多步 rollout loss，三組各 3 個 seed 報均值與標準差。
- [ ] 版本記錄：求解器/庫版本、資料集雜湊、config 全量 YAML 存檔。
- [ ] 對照表輸出：以 CSV 儲存 A.5 表格式，附生成腳本。

## A.7 建議目錄結構

```
conservation-surrogate-bench/
├── configs/
│   ├── p1_advection.yaml
│   ├── p2_burgers.yaml
│   └── p3_euler2d.yaml
├── data/
│   ├── generate_trajectories.py    # A.3.1 資料生成
│   └── datasets/                   # .zarr / .h5，附雜湊
├── solvers/
│   ├── fluxes.py                   # rusanov, weno5
│   ├── time_integrators.py         # ssp_rk3
│   └── euler.py                    # 特徵分解、波速、positivity limiter
├── models/
│   ├── fno.py
│   ├── gns.py
│   └── train.py                    # loss、pushforward、rollout 評估
├── eval/
│   ├── rollout_bench.py
│   ├── spectrum.py
│   └── make_tables.py              # 產出 A.5 對照表
└── README.md                       # 重現指令、seed、硬體記錄
```

### 延伸連結

- [01.1 守恆律的微分與積分形式](01.1-守恆律的微分與積分形式.md)
- [02.2 CFL 條件、剛性問題與自適應步長](02.2-CFL條件剛性問題與自適應步長.md)
- [10.1 殘差損失、自動微分與邊界初始條件硬約束](10.1-殘差損失自動微分與邊界初始條件硬約束.md)
- [11.1 傅立葉神經算子 FNO（U-NO）與譜域卷積](11.1-傅立葉神經算子FNO-U-NO與譜域卷積.md)
- [13.1 自回歸時空模型：多步滾動與推演噪聲訓練](13.1-自回歸時空模型多步滾動與推演噪聲訓練.md)
- [16.2 分布外泛化：頻譜坍塌與長視界漂移診斷](16.2-分布外泛化頻譜坍塌與長視界漂移診斷.md)
