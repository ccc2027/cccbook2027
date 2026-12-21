# 附錄 B：信任邊界對照表——形式化保證、測試對齊與禁用情境

> 附錄 B：把全書散落的保證與缺口收攏為三張對照表——Rattle 驗證給什麼（B.1）、什麼靠測試與假設（B.2）、什麼情境禁用（B.3）。素材全部出自官方 README 與 THREAT_MODEL.md。

## B.1 形式化保證範圍（機器核查的證明）

前提：**可信賴計算基（TCB）正確**（9.1.1 的七項）。在此前提下，驗證版執行檔的每一次執行：

| 保證 | 精確陳述 | 章節 |
|---|---|---|
| 無未定義行為 | 對**任意輸入、任意執行緒排程**，無 UB（僅限無外部程式碼的程式） | 2.2 |
| 合約成立 | 滿足 `main` 的合約；合約要求 never panicking 則永不 panic | 2.1 |
| 終止（條件式） | `main` 為 total、無執行緒飢餓、Linux 回應執行期呼叫 | 2.1.3 |
| 語義精煉 | MIR 語義 → x86 模型語義，由已驗證後端承擔 | 6.1–6.2 |

**保證的明確排除項**（同樣重要）：

| 排除項 | 官方陳述 | 章節 |
|---|---|---|
| 資源耗盡 | 驗證程式仍可能因 stack/heap/執行緒耗盡而 abort；後端定理允許任何呼叫點 stack overflow | 2.3.3 |
| 時間與空間用量 | 「We make no claims about time, memory usage or side channels」 | 9.3.3 |
| IO 的磁碟效果 | IO 合約描述**系統呼叫**，不是磁碟上發生了什麼 | 2.1.5 |
| 進展性 | 立即 stack overflow 的程式形式上滿足任何合約——「you still need to run it to know that it makes progress」 | 2.1.3 |
| 未驗證建置 | `--unproved` 建置無任何保證，連 safe code 都可能破壞記憶體 | 7.2.1 |

## B.2 測試對齊範圍（不是證明，是證據）

| 項目 | 對齊方式 | 證據強度與限制 | 章節 |
|---|---|---|---|
| x86 處理器模型 ↔ 真實 CPU | 測試（常在模擬器上）；指令語義含實驗合成（Stratified Synthesis 路線） | 已知漏掉某些罕見執行；覆蓋面以「跑過什麼」為界 | 6.3 |
| Linux 行程模型 ↔ 真實核心 | 測試；假設核心行為如 Linux 6.18 所預期 | 核心版本升級未重測前，適用性存疑 | 6.3, 9.2 |
| 模型的 Lean 版 ↔ AnTT 版 | 測試等價（「we assume that the AnTT version is equivalent」） | 官方明言為假設 | 6.3 |
| 已證核心定理 ↔ AnTT 規則整體 | 定理只覆蓋 proved kernel 自己的規則 | AnTT 整體一致性**不**由它得出 | 3.3.3 |
| AnTT 快速核心的判定 | 攻擊史（591 筆錯誤接受的發現與修復）+ 規律測試 + 外部重查 | 攻擊資歷以天/週計；「you should expect more」 | 5.3 |
| 稽核結果 | AI agents 攻擊稽核：已驗證後端零誤編譯；前端/FFI/合約數十 bug | 部分仍開放且未列出 | 9.1.6 |

## B.3 禁用情境（官方明言不得使用）

| 情境 | 官方依據 |
|---|---|
| 部署或驗證**不可信/惡意**的程式碼 | 倉庫頂部警告：「should not be used for deployment or verification of untrusted or malicious code」 |
| 任何生產用途 | 「Please do not use either for production use cases」 |
| 驗證**含外部（FFI）程式碼**的程式並期待完整保證 | 「one false axiom voids every guarantee, including memory safety」；且此類程式僅驗證到 MIR | 
| 依賴「建置通過的函式庫」的合約（未整合進整個已驗證程式） | 「a library that builds can still have a false contract. Only rely on its contracts from a verified program」 |
| 與不可信任的對象共享 AnTT/Bazel 快取 | 「Do not share AnTT's or Bazel's cache with people or jobs that you do not trust」 |
| 把 `tools/`、`tests/` 的腳本用於不可信輸入 | 「for trusted input only」 |
| 密碼學常數時間/旁通道需求的滿足 | 「can't show... security properties around timing or side channels」 |
| 活性保證（如「伺服器永不卡死」） | 「can't show liveness」 |
| `--unproved` 建置的任何安全宣稱 | 「even safe code can corrupt memory」 |
| macOS / 非 x86-64 Linux 的記錄性結論 | macOS 未測試且無快取與已證核心；verdict 僅為 x86-64 Linux + overflow-checks 背書 |

## B.4 信任速判流程

```mermaid
flowchart TB
    Q0[拿到一個 verdict/二進位] --> Q1{無外部程式碼?}
    Q1 -->|否| A1[降級: 僅 MIR 層級 + 公理清單逐條審]
    Q1 -->|是| Q2{verdict 來自空快取 + 記錄性建置?}
    Q2 -->|否| A2[重做: 空快取重建, 必要時 antt-core 重查]
    Q2 -->|是| Q3{TCB 七項可接受?}
    Q3 -->|否| A3[拒用]
    Q3 -->|是| Q4{部署環境符合機器假設七條?}
    Q4 -->|否| A4[環境補償控制或拒用]
    Q4 -->|是| OK[信任成立: 無 UB + 合約 + 條件式終止]
    A1 --> Q3
```

## B.5 使用方法

1. **評估導入**：先讀 B.3（禁用情境）——任何命中即排除。
2. **審核 verdict**：按 B.4 流程；B.1 的排除項提醒你還需要哪些傳統控制（效能測試、冒煙測試、資源監控）。
3. **審計設計**：B.2 的測試對齊表指出**證據的邊界**——審計資源應投向邊界外的地帶（罕見執行、核心版本差異、快取一致性）。

## B.6 延伸連結

* [9.1-自舉鏈缺口未經驗證的Rust工具鏈與overflow-checks陷阱](09.1-自舉鏈缺口未經驗證的Rust工具鏈與overflow-checks陷阱.md)
* [9.2-環境假設與已知漏洞proc偵錯器與建置快取投毒](09.2-環境假設與已知漏洞proc偵錯器與建置快取投毒.md)
* [9.3-尚待解決的性質活性常數時間旁通道與FFI公理化](09.3-尚待解決的性質活性常數時間旁通道與FFI公理化.md)
* [附錄A-Rattle與AnTT建置及本機驗證環境檢核表](附錄A-Rattle與AnTT建置及本機驗證環境檢核表.md)
* [附錄C-常見證明與核查失敗模式排查手冊](附錄C-常見證明與核查失敗模式排查手冊.md)
