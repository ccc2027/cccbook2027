# 附錄 A：Rattle / AnTT 建置與本機驗證環境檢核表

> 附錄 A：依據官方 README（rattle/ 與 antt/）整理的建置與驗證環境檢核表，含記憶體與工具鏈注意事項。所有需求均出自官方文件（2026 年 12 月版本）。

## A.1 系統需求總覽

| 項目 | AnTT（僅證明助手） | Rattle 完整工具鏈 |
|---|---|---|
| 架構 | x86-64 Linux（macOS 可編譯但未測試、無快取與已證核心；32-bit 僅 WebAssembly 試跑） | x86-64 Linux only |
| 指令集 | — | 需 AVX2 |
| 記憶體 | 建置 9 GiB | 建置 32 GiB（部分步驟）；執行 16 GiB |
| 磁碟 | — | 約 10 GB（建置）；測試需 100 GB |
| 時間 | 建置 15–18 分鐘（PGO 版可再快約一成） | 自舉 4–6 小時（12 核）；增量重編約 45 分鐘 |
| 工具 | rustup（取得 rust-toolchain.toml 釘選的 Rust 1.99 nightly）+ C 編譯器（編 mimalloc） | 前述 + gcc、Bazelisk（裝成 `bazel`）、Bash ≥ 4.4、GNU coreutils ≥ 8.31、網路 |

## A.2 建置檢核表（依序執行）

### A.2.1 AnTT 建置

- [ ] 安裝 rustup；確認 `rust-toolchain.toml` 釘選版本被取得
- [ ] C 編譯器可用（mimalloc 需要）
- [ ] `cargo build --release -p antt -p antt-core`（產出 `antt` 與 `antt-core` 到 `target/`）
- [ ] **確認 `overflow-checks = true`**：release profile 必須開啟——官方 verdict 只為帶 overflow 檢查的建置背書（9.1.4）
- [ ] `third_party/` 下以 symlink 存放的移植檔案：複製函式庫時用 `cp -rL`（展開連結）

### A.2.2 Rattle 自舉

- [ ] `cd ../antt && rustup target add x86_64-unknown-linux-musl`
- [ ] x86-model 已在 `../x86-model`（自舉需要）
- [ ] `./bootstrap.sh`（4–6 小時；健全執行可能**靜默一小時**，並會印出「某些函式未編譯」的無害提示）
- [ ] 確認結束於兩次 O3 建置位元組一致（6.2.2）
- [ ] 產物在 `build/rattle`

### A.2.3 冒煙測試

```sh
echo hello | bazel run //tests/programs/cat   # 驗證一個程式並執行之
bazel test //tests/runner/stack:stack_test    # 執行 crate 的 #[test]
```

- [ ] 首次建置核查邏輯與標準庫：12 核約 5 分鐘
- [ ] 外部使用自己的 Bazel module：參考 `tests/outside`

## A.3 驗證執行檢核表

### A.3.1 開發性驗證（快速迭代）

- [ ] `rattle build --unproved` 用於跳過證明的快速迭代——**官方警告：此類建置無任何保證，連 safe code 都可能破壞記憶體**（7.2.1 的品質模型區分）
- [ ] 增量模式目標：編輯到二進位 < 100ms

### A.3.2 記錄性驗證（verdict of record）

- [ ] **空快取**：`export ANTT_CACHE_DIR=$(mktemp -d)`（絕對路徑；**絕不放在含原始碼的資料夾**——核查會在那裡刪檔）
- [ ] 建置期間**零寫入**工作樹（編輯中建置是已知洞）
- [ ] 介面檔一致性：需要跨步驟建置時開 `--recheck-links`（8.3.2；注意其盲區）
- [ ] 二次重查（重要定理）：

```sh
antt check src
antt-core --show NAME $ANTT_CACHE_DIR
```

- [ ] `antt-core` 需要 `--allow-native-ext` 與 `--allow-axioms` 傳入專案啟用的原生擴充與公理；**不要**傳 `--interfaces`（介面檔是另一種快取）
- [ ] 之後以 `antt print --standalone` 讀回定理的 elaborated 陳述，人工確認語義（5.3.4）
- [ ] **以程式解析** `antt print`/`antt report` 的 stdout（控制字元可偽造行）

### A.3.3 Rattle 側

- [ ] 驗證輸出公理清單 `NAME.verdict.axioms` 逐條審核（9.3.4）
- [ ] 後端證明的 AnTT 重查通道：`bootstrap/recheck`（6.2.3）
- [ ] 沙箱中執行未驗證的測試程式（官方建議：tests 目錄的程式跑在 sandbox）
- [ ] 完整測試：`bazel test --define checked=off //...`（12 核約 90 分鐘）；編譯器自身證明：`bazel test //compiler:proved //compiler:verdicts`（約 45 分鐘；記憶體 32 GiB、磁碟 100 GB）

## A.4 快取與並行紀律

- [ ] **記錄性建置獨佔**快取資料夾與工作樹（5.3.3 的競爭案例）
- [ ] 庫移動/重命名後：刪除舊檔與**全部**已核查檔案（含每步驟 `.cache`）重建
- [ ] 不與不可信任的人/CI 共享 AnTT 或 Bazel 快取（9.2.3）
- [ ] 平行度：`-j` 控制執行緒池；任何 `-j` 下結果應一致（例外見 `docs/parallelism.md`）
- [ ] 資源上限：用 `--process-memory` 限制執行（核心外有 32 位元計數未被逐項檢查）
- [ ] 深路徑風險：避免約 40 層以上的 symlink 深度、關閉的資料夾、無法解析的模組之下的檔案（5.3.4）

## A.5 macOS 與非標準目標的警示

- [ ] macOS：可編譯，但**未測試**、無快取、無記憶體監控、**無已證核心**——不可用於記錄性結論
- [ ] 32-bit / WebAssembly：僅試跑過（stand-in libc）
- [ ] 結論：**記錄性驗證僅在 x86-64 Linux + overflow-checks + 空快取的組合上成立**

## A.6 版本與時間戳紀律

- [ ] 記錄 verdict 時同時記錄：AnTT/Rattle 的 commit、rustc 版本、建置配置、快取狀態
- [ ] 對 TCB 的信任錨定在**版本與時間**（3.3.4）：主核心與 elaborator 的攻擊資歷以天計
- [ ] 追蹤官方 `docs/soundness-record.md` 的更新（開放洞清單）

## A.7 延伸連結

* [9.1-自舉鏈缺口未經驗證的Rust工具鏈與overflow-checks陷阱](09.1-自舉鏈缺口未經驗證的Rust工具鏈與overflow-checks陷阱.md)
* [9.2-環境假設與已知漏洞proc偵錯器與建置快取投毒](09.2-環境假設與已知漏洞proc偵錯器與建置快取投毒.md)
* [8.3-Bazel介面檔平行核查與單倉庫版本控制壓力](08.3-Bazel介面檔平行核查與單倉庫版本控制壓力.md)
* [附錄B-信任邊界對照表形式化保證測試對齊與禁用情境](附錄B-信任邊界對照表形式化保證測試對齊與禁用情境.md)
* [附錄C-常見證明與核查失敗模式排查手冊](附錄C-常見證明與核查失敗模式排查手冊.md)
