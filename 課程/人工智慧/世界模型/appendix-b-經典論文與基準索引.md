# 附錄 B：經典論文與基準索引

本附錄按範式分組整理本書引用與延伸閱讀的論文與基準。每行給出年份、名稱與一句話定位；年份以首次公開版本為準（arXiv 或會議）。格式：**年份｜名稱（作者 / 機構）｜一句話定位**。基準名稱以官方慣用名稱書寫，方便檢索。

## B.1 早期工作與綜述

| 年份 | 論文／基準 | 一句話定位 |
|---|---|---|
| 1978–1981 | Tolman 的認知地圖重審（O'Keefe & Nadel 傳統） | 「內部模型」概念的認知科學源頭（第 1 章） |
| 1989 | Sutton, *Dyna*（ICML） | 用學到的模型做想像規劃的開山之作 |
| 1990s | Schmidhuber 系列世界模型工作 | 「world model」一詞與 anticipation 思想的早期實踐 |
| 2015 | Schmidhuber, *On Learning to Think*（arXiv） | 把世界模型置於「思考即模擬」框架的綜述 |
| 2018 | Ha & Schmidhuber, *World Models*（NeurIPS） | VAE + RNN + 策略的端到端「在夢中訓練」，本書敘事起點 |
| 2019 | Watter 等之後的 embedding-to-control 譜系回顧 | 潛在空間控制的前史（E2C, Levine 等人 2018 前後） |
| 2020 | Sutton & Barto, *Reinforcement Learning*（2nd ed.） | 模型基礎 RL 的標準教材背景 |

## B.2 潛在動力學／RSSM 系

| 年份 | 論文 | 一句話定位 |
|---|---|---|
| 2015 | Kingma & Welling, *Auto-Encoding Variational Bayes*（ICLR） | VAE，一切變分潛在模型的基礎 |
| 2015 | Gregor 等人, *DRAW*（ICML） | 序列變分 + attention 的早期潛在動力學嘗試 |
| 2016 | Chung 等人, *VRNN*（NeurIPS） | 遞迴變分自編碼器，RSSM 的直接前身 |
| 2016 | Karl 等人, *Deep Variational Bayes Filters*（arXiv/NeurIPS） | 非線性狀態空間模型的變分學習 |
| 2018 | Watter 等人, *E2C*（*Embed to Control*，AISTATS） | 局部線性化潛在動力學做控制 |
| 2019 | Hafner 等人, *PlaNet*（ICLR） | RSSM 首次亮相：直接從像素做模型基礎規劃 |
| 2020 | Hafner 等人, *Dream to Control*（Dreamer，ICLR） | 在想像中訓練 actor–critic，潛在路線的里程碑 |
| 2021 | Hafner 等人, *Mastering Atari with Discrete World Models*（DreamerV2，ICLR） | 離散潛變數 + KL balancing，首次純世界模型超越無模型基線 |
| 2023 | Hafner 等人, *Mastering Diverse Domains through World Models*（DreamerV3，arXiv） | 統一超參數跨 150+ 任務，鑽石採集為標誌性成果 |
| 2019 | Denton & Fergus, *Stochastic Video Generation*（SVG，NeurIPS） | 變分影片預測的另一條早期路線 |

## B.3 JEPA／非生成式預測

| 年份 | 論文 | 一句話定位 |
|---|---|---|
| 2022 | Baillargeon 等人觀點對照的發展心理學綜述 | 「不自編碼也能預測」的認知依據（第 1 章） |
| 2022 | Bardes 等人, *VICReg*（ICLR） | 方差—不變性—協方差正則抗崩塌 |
| 2024 | Assran 等人, *I-JEPA*（CVPR） | 影像層級非生成預測，跳過像素重建 |
| 2024 | Bardes 等人, *V-JEPA*（arXiv） | 影片 JEPA：特徵空間預測運動與交互 |
| 2024 | META / LeCun 團隊, *V-JEPA 2*（arXiv） | 大規模預訓練 + 機器人零樣本規劃的非生成世界模型 |
| 2024 | Zhou 等人, *DINO-WM*（arXiv / ICML 2025） | 凍結 DINOv2 特徵 + 動作條件預測器的零樣本規劃 |
| 2025 | PLDM 團隊, *Learning from Reward-Free Offline Data*（arXiv） | 無 reward 離線軌跡上的 JEPA 潛在動力學規劃 |
| 2025 | Balestriero & LeCun, *LeJEPA*（arXiv） | 各向同性高斯與 SIGReg 的防崩塌理論 |
| 2025 | Meta FAIR, *JEPA-WM*（arXiv） | 系統化比較 JEPA 世界模型的規劃設計選項 |
| 2022 | Grill 等人, *BYOL*（NeurIPS 2020 收錄） | EMA 目標網路防崩塌的經典機制 |

## B.4 生成式 Token 自回歷

| 年份 | 論文 | 一句話定位 |
|---|---|---|
| 2017 | van den Oord 等人, *VQ-VAE*（NeurIPS） | 離散化連續世界的碼本技術 |
| 2018 | van den Oord 等人, *PixelCNN / Gated PixelCNN* 譜系 | 自回歷像素建模的基礎 |
| 2021 | Esser 等人, *VQ-GAN*（CVPR） | 高壓縮率離散 token，自回歷世界模擬器的基石 |
| 2021 | Yan 等人, *VideoGPT*（arXiv） | VQ-VAE + Transformer 影片生成的首個完整系統 |
| 2023 | Hu 等人, *GAIA-1*（Wayve，arXiv） | 9B 參數自回歷駕駛世界模型 |
| 2024 | Bruce 等人, *Genie*（ICML） | 從無標影片學潛在動作、可交互的世界模型 |
| 2024 | DeepMind, *Genie 2*（arXiv 部落格） | 大規模基礎世界模型，長時程可交互環境 |
| 2024 | Valevski 等人, *GameNGen*（Google，arXiv） | 擴散式即時遊戲引擎（DOOM） |
| 2024 | Decart & Etched, *Oasis*（開源） | 即時可玩 Minecraft 的 token 世界模型 |
| 2024 | OpenAI, *Sora*（技術報告） | 影片擴散 transformer 展示的「世界模擬器」主張與爭議 |
| 2025 | Google DeepMind, *Genie 3*（技術部落格） | 720p/24fps 即時互動世界模型，數分鐘一致性 |
| 2025 | Hafner 等人, *Dreamer 4*（arXiv） | 純離線資料的想像訓練，於 Minecraft 取得鑽石 |
| 2025 | NVIDIA, *Cosmos*（arXiv / 開源） | 面向物理 AI 的世界基礎模型：Predict / Transfer / Reason |
| 2025 | World Labs, *RTFM / Marble* | 即時新視角渲染與可保存、可編輯的 3D 世界 |
| 2025 | OpenAI / Google DeepMind, *Sora 2 / Veo 3* | 生成式影片模型作為隱式世界模型的能力與侷限 |

## B.5 擴散／流匹配

| 年份 | 論文 | 一句話定位 |
|---|---|---|
| 2020 | Ho 等人, *DDPM*（NeurIPS） | 擴散生成模型的可擴展基礎 |
| 2021 | Song 等人, *Score-Based SDE*（ICLR） | 統一分數模型與擴散的連續視角 |
| 2023 | Lipman 等人, *Flow Matching*（ICLR） | 直線傳輸路徑的高效連續歸一化流訓練 |
| 2022 | Salimans & Ho, *Progressive Distillation*（ICLR） | 步數減半迭代蒸餾，部署關鍵（13.3） |
| 2023 | Song 等人, *Consistency Models*（ICML） | 一步生成的一致性約束 |
| 2024 | Chi 等人, *Diffusion Policy*（RSS） | 擴散模型直接輸出動作序列，機器人策略新範式 |
| 2024 | 騰訊等, *GameGen-X*（arXiv） | 擴散式可交互遊戲生成的代表 |

## B.6 規劃與搜尋

| 年份 | 論文 | 一句話定位 |
|---|---|---|
| 2006 | Kocsis & Szepesvári, *UCT*（ECML） | MCTS 的 UCB 公式基礎 |
| 2016 | Silver 等人, *AlphaGo*（Nature） | 模型 + 搜尋戰勝人類頂尖棋手的證明 |
| 2017 | Silver 等人, *AlphaZero*（arXiv/Nature 2018） | 自我對弈的通用棋類搜尋 |
| 2017 | Schrittwieser 等人, *MuZero*（Nature 2019） | 不重建觀測、只在價值/獎勵抽象上規劃——搜尋式世界模型 |
| 2019 | Danihelka 等人, *Policy Reuse / Simple planning*（DeepMind） | 無梯度規劃的世界模型玩法 |
| 2020 | Schrittwieser 等人, *MuZero Unplugged*（NeurIPS） | 離線資料上的搜尋式世界模型 |
| 2010s | Williams 等人, *CEM / MPPI* 譜系 | 取樣式 MPC，想像規劃的工程標配 |
| 2020 | Pinneri 等人, *Systematic CEM*（CoRL） | 取樣式規劃的系統化消融 |

## B.7 具身智能與 VLA

| 年份 | 論文／基準 | 一句話定位 |
|---|---|---|
| 2023 | OpenVLA / RT-2 譜系（Brohan 等人，Google DeepMind） | 視覺—語言—動作大模型把網路知識帶入機器人 |
| 2023 | Brohan 等人, *RT-1*（arXiv） | 大規模真機資料訓練的機器人 transformer |
| 2023 | Google DeepMind, *RT-2*（arXiv） | VLM 直接輸出動作 token |
| 2024 | Kim 等人, *OpenVLA*（CoRL） | 開源 7B VLA，微調生態的基準點 |
| 2024 | Black 等人, *π0*（Physical Intelligence，arXiv） | 流匹配 VLA，通用機器人基礎模型 |
| 2025 | Physical Intelligence, *π0.5*（arXiv） | 開放世界泛化的 VLA 演進 |
| 2025 | WorldVLA / 各類 VLA + 世界模型混合工作 | 把「預測世界」與「輸出動作」統一進一個模型的趨勢 |
| 2019 | OpenAI, *Solving Rubik's Cube with a Robot Hand*（arXiv） | 領域隨機化 + 大規模模擬的具身經典 |

## B.8 自動駕駛

| 年份 | 論文 | 一句話定位 |
|---|---|---|
| 2023 | Hu 等人, *GAIA-1*（Wayve，arXiv） | 生成式駕駛世界模型的開端 |
| 2023 | Hu 等人, *UniAD*（CVPR，Momenta/上海AI Lab） | 端到端感知—預測—規劃統一框架，CVPR 最佳論文 |
| 2024 | Wayve, *GAIA-2*（arXiv） | 多相機多國法規的駕駛生成模型 |
| 2024 | OpenDriveLab, *Vista*（arXiv/NeurIPS） | 高解析度駕駛世界模型與動作條件預測 |
| 2024 | NVIDIA, *Hydra-MDP*（arXiv） | 蒸餾式多目標規劃，實車部署路線 |
| 2025 | OpenDriveLab, *DriveX / GPT 系列* | 駕駛世界模型的 scaling 探索 |

## B.9 科學模擬

| 年份 | 論文 | 一句話定位 |
|---|---|---|
| 2020 | Sanchez-Gonzalez 等人, *GNS*（ICML） | 圖網路學習粒子流體動力學 |
| 2021 | Pfaff 等人, *MeshGraphNets*（ICLR） | 網格上的學習式物理模擬 |
| 2022 | Pathak 等人, *FourCastNet*（arXiv） | Fourier 神經算子做全球天氣預報 |
| 2023 | Lam 等人, *GraphCast*（Science） | 圖神經網路超越數值天氣預報 |
| 2024 | Google DeepMind, *GenCast*（Nature） | 擴散式集合天氣預報，不確定性量化的科學範例 |
| 2023 | Bodnar 等人, *Aurora*（Microsoft，Nature 2025） | 大氣基礎模型橫跨多預報變數 |
| 2021 | Bi 等人, *Pangu-Weather*（Nature 2023） | 3D transformer 極速中期預報 |

## B.10 評測基準

| 年份 | 基準 | 一句話定位 |
|---|---|---|
| 2013 | Bellemare 等人, *Arcade Learning Environment (ALE)* | Atari 環境與評測協議的起源 |
| 2018 | Kaiser 等人, *Atari 100k*（ICLR 2019） | 100k 幀低資料量協議，樣本效率的標尺 |
| 2016 | Tassa 等人, *DeepMind Control Suite* | 連續控制的標準任務庫（Vision/Proprio 兩協議） |
| 2017 | Dosovitskiy 等人, *CARLA*（CoRL） | 開源自駕模擬器，世界模型規劃評測主戰場 |
| 2019 | Puigdomènech 等人, *Habitat / AI2-THOR / iGibson* 譜系 | 具身導航與操作的室內模擬環境 |
| 2023 | Khare 等人, *Maze / Memory 基準（BSuite 延伸）* | 世界模型記憶能力的對照組 |
| 2023 | Grauman 等人, *Ego4D*（CVPR 2022） | 3,670 小時第一人稱影片，自我中心感知的資料基礎 |
| 2020 | Kay 等人, *Kinetics-400/600/700*（DeepMind，CVPR 2017 起） | 大規模動作識別影片語料，預訓練標配 |
| 2024 | Motamed 等人, *Physics-IQ*（arXiv） | 影片生成模型物理理解能力的 diagnostic 基準 |
| 2025 | Meta, *V-JEPA 2-AC benchmark / IntPhys 2* | 物理常識與具身泛化的新一代評測 |
| 2023 | Open X-Embodiment Collaboration（OpenXEmbodiment，ICRA 2024） | 22 種機器人、百萬級真機軌跡的聯合資料集 |
| 2024 | DROID（arXiv/CoRL） | 大規模多機構機器人操作資料集 |
| 2023 | Yarats 等人, *DMC Proprio/Vision 協議*（DMC-GB，NeurIPS） | 統一 DMC 連續控制的分數匯報協議 |

## B.11 安全

| 年份 | 論文 | 一句話定位 |
|---|---|---|
| 2017 | Lakshminarayanan 等人, *Deep Ensembles*（NeurIPS） | 簡單可擴展的不確定性基線（12.2） |
| 2016 | Gal & Ghahramani, *MC Dropout*（ICML） | dropout 的貝葉斯解讀 |
| 2020 | Amini 等人, *Deep Evidential Regression*（NeurIPS） | 一次前向的證據式不確定性 |
| 2017 | Ames 等人, *CBF-QP*（CDC） | 控制屏障函數的二次規劃形式 |
| 2019 | Ames 等人, *CBF 綜述*（European Control Conference） | CBF 的系統性教程 |
| 2017 | Bansal 等人, *HJ Reachability*（arXiv） | Hamilton-Jacobi 可達集分析 |
| 2018 | Javdani 等人, *Shared Autonomy via Hindsight Optimization*（RSS） | 人機共享自主權的貝葉斯框架 |
| 2011 | Ross 等人, *DAgger*（AISTATS） | 互動式模仿學習，人類介入資料的理論根據 |
| 2023 | Dawson & Fan, *Neural CBF 綜述*（Annual Reviews in Control） | 學習式屏障函數的現況 |
| 2022 | Langosco 等人, *Goal Misgeneralization*（ICML） | 訓練目標與部署行為分歧的實證分析 |

## B.12 使用建議

三種讀法：**按譜系讀**（B.2 → B.3/B.4/B.5，理解範式競爭）；**按基準讀**（B.10 → 對應範式論文，複現榜單）；**按問題讀**（安全與幻覺相關：12 章配 B.11，系統工程：13 章配 B.6 的 actor–learner 文獻與 B.9 的 scaling 例證）。讀每篇論文時建議同時記錄兩件事：它在哪個基準上用了什麼協議（避免跨榜比較），以及它對「模型何時會錯」給了什麼保證——後者往往比前者更能預測工程價值。
