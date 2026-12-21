# 附錄 B：代表性系統、基準與開源工具演進索引

本附錄按範式分類整理本書涉及的系統、基準與工具。年份為發布/里程碑年份；定位為一句話摘要。讀者可用此表規劃深入的文獻閱讀路線。

## B.1 形式化基礎與系統（前神經時代）

| 年份 | 名稱 | 定位 |
| --- | --- | --- |
| 1967 | Automath | de Bruijn 開創「證明即程式」，型別論形式化的起點 |
| 1973 | Mizar | 首個大規模數學知識庫嘗試；依賴選擇的風格影響深遠 |
| 1986 | Isabelle | 泛邏輯框架；Sledgehammer 成為自動化整合範本 |
| 1989 | Coq | 依賴型別證明助理；四色定理（2005）與其結緣 |
| 1990s | HOL Light | 精簡核心；Flyspeck 的主戰場 |
| 1993 | Metamath | 極簡公理系統；神經證明器早期基準（metamath 環境） |
| 2013 | Lean | de Moura 起草；2023 年 Lean 4 穩定，成為 AI 證明主戰場 |
| 2014 | Flyspeck 完成 | 凱勒猜想形式化收官——大型形式化的首個地標 |
| 2020–2022 | Liquid Tensor Experiment | 凝聚態數學在 Lean 驗證；抽象層次難度的標誌案例 |
| 2024 | PFR 形式化 | Marton 猜想；藍圖方法論 + LLM 輔助的里程碑 |
| 2024– | FLT 項目 | Buzzard 領導的費馬大定理完整形式化（進行中） |

## B.2 基準與環境

| 年份 | 名稱 | 定位 |
| --- | --- | --- |
| 2019 | HOList / Metamath 環境 | 神經證明器第一批 RL 化環境 |
| 2021 | miniF2F | 244 題奧林匹亞題；2021–2024 的事實標準 |
| 2023 | ProofNet | 大學教材習題形式化（含自動形式化評測） |
| 2023 | LeanDojo 環境 | Lean 4 交互環境 + 訓練資料抽取（replay） |
| 2025 | PutnamBench | Putnam 題形式化；時間截斷防污染 |
| 2025 | IMO 級評測（AlphaProof、IMO-ProofBench 等） | 競賽證明題的證明級（非答案級）評測 |
| 2025 | 博士級/研究級提議 | 需理論語境包的新形態基準（9.1.6 節） |

## B.3 神經證明器（按範式）

**逐步 + 樹搜尋路線**

| 年份 | 系統 | 定位 |
| --- | --- | --- |
| 2020 | OpenAI Prover/Verifier、GPT-f | LLM + 最佳優先搜尋的開山 |
| 2022 | HyperTree Proof Search (HTPS) | MCTS + 價值網路 + 專家迭代在 Metamath 的自舉 |
| 2024 | AlphaProof | RL + MCTS + 測試時變體課程；IMO 銀牌級 |
| 2024 | LLEMMA / 內部系統 | 數學語料續訓對證明能力的轉移 |

**整篇生成路線**

| 年份 | 系統 | 定位 |
| --- | --- | --- |
| 2023 | Baldur | 整篇證明生成（Isabelle）+ 修復 |
| 2024 | DeepSeek-Prover-V1 | 合成題 + 大規模拒絕抽樣自舉 |
| 2024 | Goedel-Prover | 開源整篇生成 + 束搜尋代表作 |
| 2025 | DeepSeek-Prover-V2 | 子目標分解：長 CoT 規劃 + 快速執行雙模型 |
| 2025 | Kimina-Prover 等 | 長思維鏈證明模式（non-CoT/CoT 雙模式）的代表作 |
| 2025 | Seed-Prover / Harmonic Aristotle 等 | 深耕型系統；競賽與研究級並進 |

**自動形式化與雙語**

| 年份 | 系統 | 定位 |
| --- | --- | --- |
| 2022 | Draft-Sketch-Prove | 非正式草圖 → 形式草圖 → 填充的三段式 |
| 2023 | LeanDojo/ReProver | 狀態抽取 + 檢索增強證明的開源基座 |
| 2024 | Lean Workbook | 大規模合成陳述庫 |
| 2025 | Gauss（Math Inc.）等 | 代理驅動的整定理形式化（如強質數定理） |

## B.4 開源工具箱

| 工具 | 層次 | 定位 |
| --- | --- | --- |
| elan / lake | 構建 | 工具鏈管理 / 構建系統 |
| Mathlib | 知識庫 | Lean 4 統一數學庫（[2.1 節](02.1-代數分析拓樸與範疇論的抽象層次對齊.md)） |
| Mathlib cache | 基礎設施 | `lake exe cache get` 預編譯快取 |
| Lean REPL / Pantograph | 交互 | 長駐核查介面（[11.1 節](11.1-Lean-Server池化增量編譯與沙盒隔離.md)） |
| LeanDojo | 訓練 | 語料抽取 + 環境 + ReProver |
| Lean Copilot | 交互 | 編輯器內 LLM 證明輔助 |
| Aesop / omega / norm_num | 自動化 | 證書式自動化策略（[1.3.4 節](01.3-可信任核心公理審計與sorry風險.md)反射原理） |
| polyrith / duper | 自動化 | CAS 證書整合 / 內建超推理（[10.1 節](10.1-電腦代數系統SMT求解器與Lean的安全整合.md)） |
| mcp-lean 類橋接 | 系統 | LLM 工具協定與 Lean 的對接 |

## B.5 建議閱讀路線

1. **入門**：Lean 4 官方 tutorial（自然數遊戲類互動）→ LeanDojo 論文（理解資料層）；
2. **逐步路線**：GPT-f → HTPS → AlphaProof 報告（樹搜尋演化線）；
3. **整篇路線**：Baldur → DeepSeek-Prover V1 → V2（自舉與分解演化線）；
4. **雙語**：Draft-Sketch-Prove → ProofNet → Lean Workbook；
5. **工程**：Pantograph 文件 + 附錄 A 骨架 → 自建最小管線。

> 使用提示：本表為導航圖而非評分表。任何系統的能力數字請回到 [8.3.6 節](08.3-算力成功率帕累托前沿與成本控管.md)的報告規範下解讀。
