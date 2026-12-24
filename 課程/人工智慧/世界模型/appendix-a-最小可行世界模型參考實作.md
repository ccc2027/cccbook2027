# 附錄 A：最小可行世界模型參考實作

本附錄給出一個 Dreamer 風格（Hafner 等人，*Dream to Control*，ICLR 2020；*Mastering Atari with Discrete World Models*，ICLR 2021；DreamerV3，2023）的最小可行世界模型實作：足夠小到可以在單卡上跑通，又完整到涵蓋第 3 章（RSSM 與變分目標）與第 6 章（想像中訓練策略）的核心公式。**閱讀順序建議：先看規格表 → 模組介面 → 對照公式 → 通讀程式碼 → 用超參數表跑第一次實驗 → 按消融表做裁剪實驗。**

## A.1 規格表

| 項目 | 設定 | 說明 |
|---|---|---|
| 觀測 | $`64\times64`$ RGB 影像 | 8 bit，取自 gym Atari / DMC wrapper |
| 動作 | 離散（Atari：18 鍵）或連續（DMC） | actor 輸出 OneHot／tanh-Gaussian |
| 潛變數 | 離散，32 個分類變數 × 32 類 | straight-through 梯度（5.1 節同款技巧） |
| 決定性狀態 | $`h_t \in \mathbb{R}^{200}`$ （GRU） | RSSM 的確定分量 |
| 想像視界 | $`H = 15`$ ，漸增（1 → 15） | 13.2.3 節課程 |
| 損失 | 重建 + KL + 獎勵 + 終止 | free bits + KL balancing |
| 資料 | 5 幀堆疊→單幀即可（RSSM 有記憶） | 序列長 50 |

## A.2 模組介面

六個模組的 `forward` 簽名（PyTorch 風格）：

| 模組 | 簽名 | 說明 |
|---|---|---|
| `Encoder` | `forward(obs: [B,T,3,64,64]) -> [B,T,1024]` | 影像 → 特徵 $`x_t`$ （不含潛變數） |
| `RSSM.observe` | `(h, z_prev, a_prev, x) -> (h, z, q(z|h,x), p(z|h))` | 後驗 + 先驗，訓練用 |
| `RSSM.imagine` | `(h, z, a) -> (h, z)` | 先驗推進 $`z_t \sim p_\theta(z_t \mid h_t)`$ ，rollout 用 |
| `Decoder` | `(h_t, z_t) -> Bernoulli/Categorical` | 重建分布，取 log-prob 計 NLL |
| `RewardHead` | `(h_t, z_t) -> 標量分布` | 獎勵預測 |
| `ContinueHead` | `(h_t, z_t) -> Bernoulli` | 終止概率 $`c_t`$ |
| `Actor` | `(h_t, z_t) -> 動作分布` | OneHot（離散）或 tanh-Gaussian（連續） |
| `Critic` | `(h_t, z_t) -> 價值分布` | 兩熱編碼價值分布（DreamerV2 式） |

注意：decoder / reward / critic 都吃**狀態** $`(h_t, z_t)`$ 而非原始觀測——這是潛在動力學路線的定義性特徵（第 3 章）。

## A.3 公式對照（與第 3、6 章）

**RSSM 轉移**（對照第 3.3 節）：

$$
h_t = f_\theta(h_{t-1}, z_{t-1}, a_{t-1}), \qquad
z_t \sim q_\phi(z_t \mid h_t, x_t) \;\text{（訓練）}, \qquad
z_t \sim p_\theta(z_t \mid h_t) \;\text{（想像）}
$$

**世界模型損失**（對照第 3.4 節 ELBO）：

$$
\mathcal{L}_{\text{WM}} = \sum_{t} \Big[
-\ln p_\theta(x_t \mid h_t, z_t) - \ln p_\theta(r_t \mid h_t, z_t) - \ln p_\theta(c_t \mid h_t, z_t)
+ \beta\, \mathrm{KL}\big(q_\phi(z_t \mid h_t, x_t)\,\big\|\,p_\theta(z_t \mid h_t)\big)
\Big]
$$

**Actor–Critic**（對照第 6.2 節想像訓練）：

$$
\mathcal{L}_{\text{critic}} = -\sum_t \mathbb{E}\big[\mathrm{sg}(V_\lambda(\hat{r}_t)) \,\text{的 NLL}\big], \qquad
\mathcal{L}_{\text{actor}} = -\sum_t \mathrm{sg}\big(V_\lambda(\hat{r}_t)\big) \cdot \ln \pi_\psi(a_t \mid \hat{s}_t)
$$

其中 $`V_\lambda`$ 是 $`\lambda`$ -return（TD(λ) 的前向形式）。

## A.4 完整參考實作（PyTorch 風格，可讀虛擬碼）

```python
import torch
import torch.nn as nn
import torch.nn.functional as F

class Config:
    S, K, H = 32, 32, 200    # 每個離散潛變數類別數 / 潛變數個數 / GRU 隱狀態維度
    Z = S * K                # 攤平後的隨機狀態維度 = 1024
    T, HORIZON = 50, 15      # 訓練序列長 / 想像視界
    KL_BAL, KL_SCALE = 0.8, 0.1   # KL balancing（後驗側權重）與不對稱權重
    FREE_BITS = 0.0          # 每維 free nats（消融開關，設 1.0 做對照）
    LR_WM, LR_AC = 3e-4, 8e-5
    GAMMA, LAMBDA, ENT_SCALE = 0.997, 0.95, 3e-3

def gumbel_sample(logits, tau=1.0):
    return F.gumbel_softmax(logits, tau=tau, hard=True)  # straight-through（5.1 節 STE）

class Encoder(nn.Module):
    """64x64 RGB → 1024 維特徵。4 層 CNN，stride 2 逐步下採樣。"""
    def __init__(self):
        super().__init__()
        block = lambda i, o: nn.Sequential(nn.Conv2d(i, o, 4, 2, 1), nn.ELU())
        self.net = nn.Sequential(block(3, 32), block(32, 64), block(64, 128), block(128, 256))
        self.fc = nn.Linear(256 * 4 * 4, 1024)
    def forward(self, obs):                    # [B,T,3,64,64]
        B, T = obs.shape[:2]
        return self.fc(self.net(obs.flatten(0, 1)).flatten(1)).unflatten(0, (B, T))

class RSSM(nn.Module):
    """確定 GRU + 離散隨機狀態。observe 走後驗，imagine 走先驗。"""
    def __init__(self, cfg, act_dim):
        super().__init__()
        self.cfg = cfg
        self.gru = nn.GRUCell(cfg.H + cfg.Z + act_dim, cfg.H)
        self.prior = nn.Linear(cfg.H, cfg.K * cfg.S)          # p(z | h)
        self.post = nn.Linear(cfg.H + 1024, cfg.K * cfg.S)    # q(z | h, x)

    def _dist(self, raw):
        # 攤平輸出重排成 [B, K, S] 的類別 logits
        return torch.distributions.OneHotCategorical(
            logits=raw.unflatten(-1, (self.cfg.K, self.cfg.S)))

    def prior_dist(self, h):
        return self._dist(self.prior(h))

    def posterior_dist(self, h, x):
        return self._dist(self.post(torch.cat([h, x], -1)))

    def observe_step(self, h, z_prev, a_prev, x):
        # 訓練主路徑：先確定推進，再用觀測算後驗
        h = self.gru(torch.cat([z_prev, a_prev], -1), h)
        post = self.posterior_dist(h, x)
        return h, gumbel_sample(post.logits), post

    def imagine_step(self, h, z, a):
        # 想像路徑：先驗取樣推進（不接觸觀測）
        h = self.gru(torch.cat([z, a], -1), h)
        prior = self.prior_dist(h)
        return h, gumbel_sample(prior.logits)

def kl_free_bits(post, prior, free_bits):
    # 對每個 (K,S) 單元的 KL 施加下限，防止後驗被壓死
    kl = torch.distributions.kl_divergence(post, prior)   # [B, K]
    return torch.clamp(kl, min=free_bits).sum(-1) if free_bits > 0 else kl.sum(-1)

def kl_balancing(post, prior, cfg):
    # 不對稱權重：後驗慢走（*0.8）、先驗快走（*1.0），穩住兩分布的錯位
    post_fix = torch.distributions.OneHotCategorical(logits=post.logits.detach())
    prior_fix = torch.distributions.OneHotCategorical(logits=prior.logits.detach())
    lhs = torch.distributions.kl_divergence(post_fix, prior).mean()
    rhs = torch.distributions.kl_divergence(post, prior_fix).mean()
    return cfg.KL_SCALE * (cfg.KL_BAL * lhs + (1 - cfg.KL_BAL) * rhs)

class Heads(nn.Module):
    """解碼器 / 獎勵 / 終止三個頭，全部吃狀態。"""
    def __init__(self, cfg):
        super().__init__()
        deconv = lambda i, o, k: nn.Sequential(nn.ConvTranspose2d(i, o, k, 2, k // 2 - 1, 1), nn.ELU())
        self.decoder = nn.Sequential(
            nn.Linear(cfg.H + cfg.Z, 1024), nn.ELU(), nn.Unflatten(-1, (1024, 1, 1)),
            deconv(1024, 128, 5), deconv(128, 64, 5), deconv(64, 32, 6),
            nn.ConvTranspose2d(32, 3, 6, 2, 2, 1))
        self.reward = nn.Sequential(nn.Linear(cfg.H + cfg.Z, 400), nn.ELU(), nn.Linear(400, 1))
        self.cont = nn.Sequential(nn.Linear(cfg.H + cfg.Z, 400), nn.ELU(), nn.Linear(400, 1))

def make_actor_critic(cfg, act_dim):
    def mlp(out):
        return nn.Sequential(nn.Linear(cfg.H + cfg.Z, 400), nn.ELU(), nn.Linear(400, 400),
                             nn.ELU(), nn.Linear(400, out))
    return mlp(act_dim), mlp(255)  # critic 輸出兩熱編碼價值分布的 logits

def lambda_return(reward, value, cont, gamma, lam):
    """λ-return 前向遞推（對照第 6.2 節）。"""
    ret = torch.zeros_like(reward); next_ret = value[:, -1]
    for t in reversed(range(reward.shape[1])):
        ret[:, t] = reward[:, t] + gamma * cont[:, t] * ((1 - lam) * value[:, t] + lam * next_ret)
        next_ret = ret[:, t]
    return ret


def train_world_model(rssm, encoder, heads, batch, cfg, opt_wm):
    obs, act, rew, done = batch                    # 各 [B, T, ...]
    x = encoder(obs); B, T = x.shape[:2]
    h = torch.zeros(B, cfg.H, device=x.device)
    z = torch.zeros(B, cfg.Z, device=x.device)
    losses, kls = [], []
    for t in range(T):
        h, z, post = rssm.observe_step(h, z, act[:, t], x[:, t])
        prior = rssm.prior_dist(h)
        s = torch.cat([h, z], -1)
        # 三個頭的 NLL：重建 / 獎勵 / 終止
        rec = F.mse_loss(heads.decoder(s), obs[:, t])
        r_nll = F.mse_loss(heads.reward(s).squeeze(-1), rew[:, t])
        c_nll = F.binary_cross_entropy_with_logits(heads.cont(s).squeeze(-1), 1 - done[:, t])
        kl_fb = kl_free_bits(post, prior, cfg.FREE_BITS).mean()   # free bits
        losses.append(rec + r_nll + c_nll + kl_balancing(post, prior, cfg) + kl_fb)
        kls.append(kl_fb.detach())
    loss = torch.stack(losses).mean()
    opt_wm.zero_grad(); loss.backward()             # BPTT 穿整個序列
    nn.utils.clip_grad_norm_(
        list(rssm.parameters()) + list(encoder.parameters()) + list(heads.parameters()), 100.0)
    opt_wm.step()
    return dict(wm_loss=loss.item(), kl=torch.stack(kls).mean().item())

def train_actor_critic(rssm, heads, actor, critic, batch_state, cfg, opt_ac, discrete):
    """在想像軌跡上訓練策略（第 6 章核心）。從資料集真實狀態出發。"""
    h, z = batch_state
    states, acts = [], []
    for _ in range(cfg.HORIZON):
        s = torch.cat([h, z], -1)
        logits = actor(s)
        if discrete: a = gumbel_sample(logits)
        else:
            mean, std = logits.chunk(2, -1)
            a = torch.tanh(mean + std * torch.randn_like(mean))
        states.append(s); acts.append(a)
        h, z = rssm.imagine_step(h, z, a)
    states, acts = torch.stack(states, 1), torch.stack(acts, 1)
    s_all = torch.cat([states, torch.cat([h, z], -1).unsqueeze(1)], 1)
    reward = heads.reward(s_all[:, :-1]).squeeze(-1)
    cont = torch.sigmoid(heads.cont(s_all[:, :-1])).squeeze(-1)   # 終止機率
    value = critic(s_all).squeeze(-1)
    ret = lambda_return(reward, value[:, :-1], cont, cfg.GAMMA, cfg.LAMBDA)
    critic_loss = 0.5 * F.mse_loss(value[:, :-1], ret.detach())   # critic 回歸 λ-return
    if discrete:                                     # actor 最大化 λ-return（對 ret 取 sg）
        logp = F.log_softmax(actor(states), -1).gather(-1, acts.argmax(-1, keepdim=True)).squeeze(-1)
    else:
        mean, std = actor(states).chunk(2, -1)
        logp = -0.5 * ((acts - torch.tanh(mean)) / (std.exp() + 1e-4))**2 - std
    actor_loss = -(ret.detach() * logp.mean(-1)).mean() - cfg.ENT_SCALE * logp.mean()
    (critic_loss + actor_loss).backward()
    nn.utils.clip_grad_norm_(list(actor.parameters()) + list(critic.parameters()), 100.0)
    opt_ac.step(); opt_ac.zero_grad()
    return dict(critic_loss=critic_loss.item(), actor_loss=actor_loss.item())
```

> **注意**：以上為**教學用可讀虛擬碼**——省略了價值兩熱編碼（two-hot distribution）、tanh-Gaussian 的 log-prob 修正、free bits 的逐維細節與 rollout 的 stop-gradient 邊界。要在真實環境跑通，建議以 DreamerV3 官方開源實作（github.com/danijar/dreamerv3）為骨架，本附錄用於**讀懂每一項與公式的對應**。

## A.5 訓練超參數建議表

| 超參數 | 建議值 | 依據／說明 |
|---|---|---|
| 世界模型學習率 | $`3\times10^{-4}`$ | Adam， DreamerV3 同款 |
| Actor / Critic 學習率 | $`8\times10^{-5}`$ / $`3\times10^{-4}`$ | actor 較小以穩定策略更新 |
| 想像視界 $`H`$ | 15（漸增 1→15） | 13.2.3 課程；Atari 可到 15，DMC 常用 5 |
| 序列長 $`T`$ | 50 | BPTT 深度，與 batch 相乘定顯存 |
| KL balancing $`\beta_{\text{bal}}`$ | 0.8 | DreamerV2；關閉見 A.6 |
| Free bits | 0.0（Atari）/ 0.01–1.0（DMC 可選） | 消融開關 |
| 梯度裁剪 | 100.0 | 世界模型全域範數（比一般任務寬鬆） |
| $`\gamma`$ / $`\lambda`$ | 0.997 / 0.95 | 標準設定 |
| Entropy scale | $`3\times10^{-3}`$ | 離散動作防止過早確定化 |
| 每步資料 | 序列 50 × batch 16–64 | 配合 13.1 管線預取 |

## A.6 消融建議

| 消融 | 預期症狀 | 對應章節 |
|---|---|---|
| 關閉 KL balancing | 後驗瞬間吸收資訊、先驗追不上；rollout 幾步後想像即崩、KL 震盪 | 13.2.3（一） |
| 關閉 free bits（設 0 並加大 $`\beta`$ ） | 後驗塌向先驗、潛變數資訊量歸零、重建模糊 | 12.1.1、13.2.3 |
| 固定 $`H=15`$ 不漸增 | 早期梯度爆炸、裁剪頻繁觸發、收斂慢 | 13.2.2、13.2.3 |
| 移除 reward/continue 頭 | 價值學習失去錨點，actor 收斂到無意義行為 | 6.2 |
| 去掉 GRU（純隨機狀態） | 部分遮擋任務崩潰——無記憶即無部分可觀測能力 | 3.3 |
| 用 NLL 無 stop-gradient 訓 actor | 優化壓力改寫世界模型，想像為自己服務（model exploitation） | 12.1.2 |

## A.7 給讀者的下一步

跑通本實作後，建議按書的敘事順序做三個延伸：把離散潛變數換成連續（體會 3 章兩種參數化的差異）；把 rollout 中的真實狀態重錨間隔從每步改為每 5 步（體會 12.1.2 的誤差累積）；把 12.2 節的不確定性頭接上想像截斷（體會分層防禦如何在最小實作中成形）。附錄 C 的檢查清單在你第一次遇到「KL 飆升然後 NaN」時就會用上。
