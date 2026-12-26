# 範例程式

這個資料夾是《[Lee 語言：從型別論到可以證明的作業系統與電路](../README.md)》的範例程式。每一篇文章有一個同號的資料夾，例如 [3.3](../03.3-依賴型別把長度寫進型別.md) 的程式都在 [03.3](03.3) 裡。每個檔案都可以單獨執行，文章裡「接續上例」的片段已經合併好。

> 本書固定使用 lee 2.4.0（2026 年 12 月 26 日，提交 `2e7b0d0`）。全部範例都用這一版測試。

## 準備

安裝 Rust 的 `cargo` 與一個 C 編譯器，然後：

```bash
cargo install lee@2.4.0 lee-check@2.4.0
lee version                   # lee 2.4.0
```

大部分範例這樣就能執行。第 12.4、13.4、14.4 與第 15 章還會用到姊妹專案，放在同一個資料夾裡，切到本書使用的提交：

```bash
mkdir -p ~/lee-projects && cd ~/lee-projects
get() { git clone "https://github.com/ccc-lee/$1" && git -C "$1" checkout -q "$2"; }
get leeos 1b5e66b             # 13.4
get leeda b4d2eb1             # 14.4
get leeai 3221c42             # 第 15 章
get leegui 88d6d74            # 12.4
get lee 2e7b0d0               # 只有 13.3 的 small-kernel.sh 需要
```

單獨執行用到姊妹專案的檔案時，要用 `LEE_PATH` 指出位置，指令寫在檔案開頭：

```bash
LEE_PATH=~/lee-projects/leeai/src lee run 15.4/softmax.lee
```

## 執行一個範例

在這個 `code/` 資料夾裡：

```bash
lee run 03.2/tree-sort.lee                   # 執行，印出結果
lee check 04.1/tactics.lee                   # 只檢查證明
lee build -o hello 02.3/hello.lee && ./hello # 有 main 的程式可以編譯成執行檔
bash 14.2/iverilog.sh                        # 需要好幾個步驟的，寫成腳本
```

每個檔案開頭的註解都寫著它的指令。少數程式不能直接執行（要在 QEMU 上開機，或要和 C 程式一起編譯），由同名的腳本負責。檔案分成這幾種：

| 種類 | 數量 | 怎樣算成功 |
|---|---|---|
| 執行 | 92 | 印出的每一行，都和檔案裡的 `-- expect:` 相同 |
| 證明 | 72 | 通過檢查，表示定理成立；除了 `ok` 沒有其他輸出 |
| 拒絕 | 49 | 檔名以 `reject-` 開頭，編譯器**必須拒絕**，錯誤訊息裡要有 `-- error:` 的文字 |
| 腳本 | 27 | 印出的每一行，都和檔案裡的 `# expect:` 相同 |
| 由腳本執行 | 5 | 單獨只檢查型別，真正的執行與比對由腳本負責 |
| 只檢查 | 1 | 只檢查型別，**沒有執行過** |

另外有 5 個腳本用到的資料檔，與 1 個完整的專案資料夾（3.1）。

## 測試全部範例

```bash
python3 test.py                     # 全部
python3 test.py 03.2 09             # 只測 3.2 與第 9 章
python3 test.py --projects ~/lee-projects   # 姊妹專案放在別的地方時
```

有任何一項失敗，結束代碼就是 1。有 `main` 的程式還會編譯成執行檔再跑一次，確認結果和虛擬機相同。測試也會核對文章裡的程式與這裡的檔案一字不差。

少數範例需要額外的工具或姊妹專案，沒有的時候會列為「未測試」，不算通過：

| 需要 | 用在 | 本版測試狀況 |
|---|---|---|
| C 編譯器 | 編譯執行檔、12.3 | 通過 |
| git、python3、curl | 11.1、11.2、10.3 的腳本 | 通過 |
| z3 | 8.3 的 `smt` | 通過 |
| Icarus Verilog | 14.2 | 通過 |
| `riscv64-unknown-elf-gcc`（附 newlib）與 QEMU | 9.2 的 `riscv.sh`、12.3 的 `driver.sh`、13.3 的 `kernel.sh` | 通過 |
| leeos，加上前一列的工具、xxd 與 perl | 13.4 | 通過 |
| leeda，加上 yosys、nextpnr-ice40 與 icestorm | 14.4 | 通過，用的是 yosys 0.33；沒有實際燒進開發板 |
| leeai 與 clang | 第 15 章 | 通過；C 後端有執行，MLIR 與 Metal 沒有 |
| leegui | 12.4 的 `counter-window.lee` | **只檢查型別**，沒有開過視窗，因為 leegui 目前需要 macOS |
| Lean 4 | 6.3 的三個檔案 | **沒有測試**，測試的機器上沒有安裝 Lean |

[17.3](../17.3-還沒完成的工作.md)、[18.4](../18.4-大事年表.md) 等幾篇沒有程式。

## 檔案列表

### 第 1 章 證明怎麼變成程式

**[1.1 1901年羅素悖論與型別論的誕生](../01.1-1901年羅素悖論與型別論的誕生.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [reject-sealed.lee](01.1/reject-sealed.lee) | 不保證終止的定義是封起來的，證明打不開 | 拒絕 |
| [reject-selfapp.lee](01.1/reject-selfapp.lee) | 自己套用自己 `x x`：型別系統擋下羅素悖論的那一類式子 | 拒絕 |
| [terminating.lee](01.1/terminating.lee) | `def` 保證會停，`partial def` 不保證 | 執行 |

**[1.2 1934年到1984年命題即型別的發現](../01.2-1934年到1984年命題即型別的發現.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [compose.lee](01.2/compose.lee) | 函數合成，和三段論是同一件事 | 執行 |
| [detour.lee](01.2/detour.lee) | 化簡證明，就是執行程式 | 證明 |
| [propositions.lee](01.2/propositions.lee) | 命題即型別：且、或、若則、否定 | 證明 |
| [reject-and-swap.lee](01.2/reject-and-swap.lee) | 證明寫錯了，就是型別錯誤 | 拒絕 |

**[1.3 1972年到2021年從LCF到Lean4的證明助理](../01.3-1972年到2021年從LCF到Lean4的證明助理.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [four-styles.lee](01.3/four-styles.lee) | 同一條定理的四種寫法：證明項、tactic、決策程序、通用自動化 | 證明 |

### 第 2 章 程式怎麼需要更強的型別

**[2.1 1960年垃圾收集與參考計數的分歧](../02.1-1960年垃圾收集與參考計數的分歧.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [copy-on-write.lee](02.1/copy-on-write.lee) | 陣列沒有共用就原地改，有共用就先複製 | 執行 |
| [count-uses.lee](02.1/count-uses.lee) | 同一個串列用兩次，參考計數要加一 | 執行 |

**[2.2 1987年線性邏輯到2015年Rust的所有權](../02.2-1987年線性邏輯到2015年Rust的所有權.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [fields-not-linear.lee](02.2/fields-not-linear.lee) | 限制：線性的值拆開之後，欄位可以重複使用 | 執行 |
| [multiplicity.lee](02.2/multiplicity.lee) | 次數 0、1 與不限次數 | 執行 |
| [reject-dup.lee](02.2/reject-dup.lee) | 次數 1 的參數不能用兩次 | 拒絕 |
| [reject-forget.lee](02.2/reject-forget.lee) | 次數 1 的參數不能不用 | 拒絕 |
| [reject-leak.lee](02.2/reject-leak.lee) | 次數 0 的參數不能在執行時使用 | 拒絕 |
| [reject-wrap.lee](02.2/reject-wrap.lee) | 次數 1 的值不能交給不限次數的參數 | 拒絕 |

**[2.3 2026年Lee的誕生與設計原則](../02.3-2026年Lee的誕生與設計原則.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [build.sh](02.3/build.sh) | 檢查、在虛擬機上執行、編譯成執行檔：三個指令 | 腳本 |
| [hello.lee](02.3/hello.lee) | 第一個程式 | 執行 |

### 第 3 章 用Lee寫程式

**[3.1 1976年make到lee-new的專案工具](../03.1-1976年make到lee-new的專案工具.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [project.sh](03.1/project.sh) | 用 lee new 造一個專案，再檢查、測試、執行 weather 專案 | 腳本 |
| [weather/](03.1/weather/) | 一個完整的小專案：模組、主程式與測試 | 專案 |

**[3.2 函數歸納型別與模式比對](../03.2-函數歸納型別與模式比對.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [functions.lee](03.2/functions.lee) | 函數、字串插值與型別參數 | 執行 |
| [point.lee](03.2/point.lee) | 結構、預設值與部分更新 | 執行 |
| [reject-missing-case.lee](03.2/reject-missing-case.lee) | 漏掉一種情況 | 拒絕 |
| [reject-redundant.lee](03.2/reject-redundant.lee) | 永遠不會走到的分支 | 拒絕 |
| [reject-typo.lee](03.2/reject-typo.lee) | 名字打錯，錯誤訊息會提出建議 | 拒絕 |
| [shape.lee](03.2/shape.lee) | 歸納型別與模式比對 | 執行 |
| [tree-sort.lee](03.2/tree-sort.lee) | 二元搜尋樹與排序 | 執行 |

**[3.3 依賴型別把長度寫進型別](../03.3-依賴型別把長度寫進型別.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [append.lee](03.3/append.lee) | 接起兩個向量，長度相加 | 執行 |
| [fin.lee](03.3/fin.lee) | 折衷：把值和證明包在一起 | 執行 |
| [reject-append-order.lee](03.3/reject-append-order.lee) | 長度的加法順序不對，兩邊的型別就對不上 | 拒絕 |
| [reject-empty-head.lee](03.3/reject-empty-head.lee) | 取空向量的第一個元素 | 拒絕 |
| [reject-fin.lee](03.3/reject-fin.lee) | 第 12 個月（從 0 數起）不存在，證明不出來 | 拒絕 |
| [reject-vec-missing.lee](03.3/reject-vec-missing.lee) | 漏掉 `cons`，型別檢查會發現 | 拒絕 |
| [vec.lee](03.3/vec.lee) | 長度寫在型別裡的向量 | 執行 |

**[3.4 類別與do記法](../03.4-類別與do記法.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [countdown.lee](03.4/countdown.lee) | 輸入輸出也是一種 `do` | 執行 |
| [has-area.lee](03.4/has-area.lee) | 自己定義一個類別 | 執行 |
| [lawful-add.lee](03.4/lawful-add.lee) | 類別裡也可以放定律 | 證明 |
| [parse-age.lee](03.4/parse-age.lee) | 用 `do` 串接可能失敗的步驟 | 執行 |
| [primes.lee](03.4/primes.lee) | `for`、`break`、`continue` 與可變變數 | 執行 |
| [read-file.lee](03.4/read-file.lee) | 讀檔失敗是一個值，不是例外 | 執行 |
| [word-count.lee](03.4/word-count.lee) | 雜湊表計數 | 執行 |

### 第 4 章 用Lee寫證明

**[4.1 從證明項到tactic](../04.1-從證明項到tactic.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [proof-terms.lee](04.1/proof-terms.lee) | 直接寫證明項 | 證明 |
| [reject-hole.lee](04.1/reject-hole.lee) | 用 `?a` 留一個洞，看目標是什麼 | 拒絕 |
| [reject-unfinished.lee](04.1/reject-unfinished.lee) | 證明沒寫完，錯誤訊息會列出剩下的目標 | 拒絕 |
| [tactic-both.lee](04.1/tactic-both.lee) | 用 tactic 一步一步寫 | 證明 |
| [tactics.lee](04.1/tactics.lee) | 常用 tactic：拆解、改寫、`calc`、分情況 | 證明 |

**[4.2 歸納法就是遞迴](../04.2-歸納法就是遞迴.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [partial.lee](04.2/partial.lee) | `partial def` 可以執行，但不能證明 | 執行 |
| [reject-circular.lee](04.2/reject-circular.lee) | 循環論證就是不停止的遞迴 | 拒絕 |
| [reject-partial.lee](04.2/reject-partial.lee) | `partial def` 的執行結果不能當成定理 | 拒絕 |
| [reject-unfold-partial.lee](04.2/reject-unfold-partial.lee) | 封住的定義不能展開 | 拒絕 |
| [sum-append.lee](04.2/sum-append.lee) | 串列總和與接續 | 執行 |
| [termination.lee](04.2/termination.lee) | `termination_by` 指定會變小的量 | 執行 |
| [zero-add-induction.lee](04.2/zero-add-induction.lee) | 用 `induction` 證明 0 + n = n | 證明 |
| [zero-add-recursion.lee](04.2/zero-add-recursion.lee) | 同一條定理，直接寫成遞迴函數 | 證明 |

**[4.3 定義預設不展開](../04.3-定義預設不展開.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [clamp.lee](04.3/clamp.lee) | 只靠介面定理使用 `clamp`，不看它的內容 | 執行 |
| [def-abbrev.lee](04.3/def-abbrev.lee) | `def`、`abbrev` 與 `unfold` 的差別 | 證明 |
| [reject-opaque.lee](04.3/reject-opaque.lee) | 定義預設不展開，所以證明失敗 | 拒絕 |
| [simp-lemma.lee](04.3/simp-lemma.lee) | 把定義的等式交給 `simp` | 證明 |
| [unfolding.lee](04.3/unfolding.lee) | 寫明 `unfolding` 就通過 | 證明 |

### 第 5 章 小而可信的核心

**[5.1 宇宙與Prop避開1972年的吉拉德悖論](../05.1-宇宙與Prop避開1972年的吉拉德悖論.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [impredicative-prop.lee](05.1/impredicative-prop.lee) | `Prop` 是例外：可以包含「對所有 Prop」 | 證明 |
| [predicative.lee](05.1/predicative.lee) | 往上一層就可以 | 證明 |
| [proof-irrelevance.lee](05.1/proof-irrelevance.lee) | 同一個命題的兩個證明相等 | 證明 |
| [reject-large-elim.lee](05.1/reject-large-elim.lee) | 不能從「或」的證明算出資料 | 拒絕 |
| [reject-predicative.lee](05.1/reject-predicative.lee) | `Type` 不能包含「對所有 Type」的東西 | 拒絕 |
| [reject-type-in-type.lee](05.1/reject-type-in-type.lee) | `Type : Type` 會導致矛盾，所以被拒絕 | 拒絕 |
| [type-one.lee](05.1/type-one.lee) | `Type` 住在 `Type 1` | 證明 |
| [universe-poly.lee](05.1/universe-poly.lee) | 一個定義適用於每一層宇宙 | 執行 |

**[5.2 歸納型別與遞迴子](../05.2-歸納型別與遞迴子.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [my-logic.lee](05.2/my-logic.lee) | 且、或、相等都不是內建的，可以自己定義一份 | 證明 |
| [recursor.lee](05.2/recursor.lee) | 不用遞迴，直接呼叫機器產生的遞迴子 | 執行 |
| [reject-paradox.lee](05.2/reject-paradox.lee) | 如果第一個宣告可以通過，後面兩行就證明了 False | 拒絕 |
| [reject-positivity.lee](05.2/reject-positivity.lee) | 不符合嚴格正性的宣告 | 拒絕 |
| [rose-flat.lee](05.2/rose-flat.lee) | 改寫成非巢狀的型別，就能遞迴也能證明 | 執行 |
| [rose.lee](05.2/rose.lee) | 巢狀歸納型別 | 執行 |
| [tree-size.lee](05.2/tree-size.lee) | 一個宣告得到型別、建構子與遞迴子 | 執行 |

**[5.3 定義相等的判定](../05.3-定義相等的判定.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [big-numbers.lee](05.3/big-numbers.lee) | 大數由核心直接計算 | 證明 |
| [computed-length.lee](05.3/computed-length.lee) | 型別裡的 2 + 2 就是 4 | 執行 |
| [conversions.lee](05.3/conversions.lee) | β、ι、ζ、η 與證明無關 | 證明 |

### 第 6 章 信任基礎

**[6.1 獨立檢查器與德布魯因準則](../06.1-獨立檢查器與德布魯因準則.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [check-core.sh](06.1/check-core.sh) | 把證明匯出成文字檔，交給只含核心的 lee-check 重新檢查 | 腳本 |
| [double.lee](06.1/double.lee) | 給獨立檢查器用的小定理 | 證明 |
| [reject-nested.core](06.1/reject-nested.core) | 資料檔 | 資料檔 |
| [reject-nested.sh](06.1/reject-nested.sh) | 手寫的 .core 檔把布林值塞進自然數的位置，核心必須拒絕 | 腳本 |
| [sort-correct.lee](06.1/sort-correct.lee) | 名字叫 `sort_correct`，敘述卻只說長度不變 | 證明 |

**[6.2 公理商型別與古典邏輯](../06.2-公理商型別與古典邏輯.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [classical.lee](06.2/classical.lee) | 古典邏輯：匯入選擇公理 | 證明 |
| [funext.lee](06.2/funext.lee) | 函數外延性是定理 | 證明 |
| [oops.lee](06.2/oops.lee) | 公理讓什麼都能證明，但逃不過報告 | 證明 |
| [parity.lee](06.2/parity.lee) | 商型別：只看奇偶 | 執行 |
| [report-axiom.sh](06.2/report-axiom.sh) | 公理騙得過 lee check，騙不過報告與獨立檢查器 | 腳本 |

**[6.3 借用Lean的定理而不信任Lean](../06.3-借用Lean的定理而不信任Lean.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [add-le.lee](06.3/add-le.lee) | 直接使用 Lean 的定理；兩邊的 ≤ 定義不同，要先架橋 | 證明 |
| [import.sh](06.3/import.sh) | 從 Lean 的 .olean 檔匯入一條定理，交給 Lee 的核心檢查 | 腳本 |
| [reject-sorry.lee](06.3/reject-sorry.lee) | 用 sorry 跳過證明的東西不能匯入 | 拒絕 |

### 第 7 章 前端與可擴充性

**[7.1 雙向型別檢查與合一](../07.1-雙向型別檢查與合一.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [check-mode.lee](07.1/check-mode.lee) | 檢查方向：型別由外往內傳 | 執行 |
| [explicit-witness.lee](07.1/explicit-witness.lee) | 寫出答案就通過 | 證明 |
| [reject-ambiguous.lee](07.1/reject-ambiguous.lee) | 答案不只一個時不猜 | 拒絕 |
| [reject-infer-mode.lee](07.1/reject-infer-mode.lee) | 沒有型別資訊，就不猜 | 拒絕 |
| [total.lee](07.1/total.lee) | 編譯器補上省略的部分 | 執行 |
| [unification.lee](07.1/unification.lee) | 合一找出型別參數 | 執行 |

**[7.2 不猜測的前端與AI作者](../07.2-不猜測的前端與AI作者.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [json.sh](07.2/json.sh) | 錯誤訊息的 JSON 格式，給編輯器與 AI 讀 | 腳本 |
| [reject-hole.lee](07.2/reject-hole.lee) | `_` 填不出來時，印出缺少的證明 | 拒絕 |
| [reject-json.lee](07.2/reject-json.lee) | 給程式讀的錯誤訊息，搭配 07.2/json.sh | 拒絕 |
| [reject-omega.lee](07.2/reject-omega.lee) | `omega` 失敗時列出它看到的假設 | 拒絕 |

**[7.3 巨集與用Lee寫的tactic](../07.3-巨集與用Lee寫的tactic.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [access-rules.lee](07.3/access-rules.lee) | 嵌入一個小語言，並且證明用它寫的規則 | 執行 |
| [fin-cases.lee](07.3/fin-cases.lee) | 標準庫的 `fin_cases` 也是用 Lee 寫的 | 證明 |
| [find-hyp.lee](07.3/find-hyp.lee) | 用 Lee 寫一個 tactic | 證明 |
| [macros.lee](07.3/macros.lee) | 產生式子與 tactic 的巨集 | 執行 |
| [notation.lee](07.3/notation.lee) | 自訂運算子與記法 | 執行 |
| [reject-find-hyp.lee](07.3/reject-find-hyp.lee) | 自己寫的 tactic 找不到假設時的錯誤訊息 | 拒絕 |
| [ring-in-lee.lee](07.3/ring-in-lee.lee) | 前端用 Lee 重寫的 `ring` | 證明 |

### 第 8 章 自動證明與決策程序

**[8.1 1929年Presburger算術到omega](../08.1-1929年Presburger算術到omega.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [omega-integers.lee](08.1/omega-integers.lee) | 整數才有的矛盾 | 證明 |
| [omega.lee](08.1/omega.lee) | 線性算術：不等式、減法、餘數與除法 | 證明 |
| [reject-nonlinear.lee](08.1/reject-nonlinear.lee) | 變數相乘超出 `omega` 的範圍 | 拒絕 |
| [ring.lee](08.1/ring.lee) | 多項式恆等式 | 證明 |

**[8.2 1960年DPLL的源頭到可檢查的SAT證書](../08.2-1960年DPLL的源頭到可檢查的SAT證書.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [certificate.lee](08.2/certificate.lee) | 手寫的 SAT 證書 | 證明 |
| [de-morgan.lee](08.2/de-morgan.lee) | 布林恆等式 | 證明 |
| [pigeonhole.lee](08.2/pigeonhole.lee) | 三隻鴿子放不進兩個洞 | 證明 |
| [reject-satisfiable.lee](08.2/reject-satisfiable.lee) | 公式有解時，回報找到的解 | 拒絕 |

**[8.3 1994年Pentium除法錯誤與位元向量證明](../08.3-1994年Pentium除法錯誤與位元向量證明.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [adder.lee](08.3/adder.lee) | 兩種 8 位元加法器完全相同 | 證明 |
| [reject-adder.lee](08.3/reject-adder.lee) | 進位寫錯的加法器，附反例 | 拒絕 |
| [smt-axiom.sh](08.3/smt-axiom.sh) | z3 說「對」的事，會以具名公理留在報告裡 | 腳本 |
| [smt.lee](08.3/smt.lee) | 交給 z3 判斷，結果記成一條公理 | 證明 |

**[8.4 1827年傅立葉消去法到linarith與grind](../08.4-1827年傅立葉消去法到linarith與grind.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [by-hand.lee](08.4/by-hand.lee) | 同樣的推理，自己把不等式加起來 | 證明 |
| [fractions.lee](08.4/fractions.lee) | 通分與正負號 | 證明 |
| [grind.lee](08.4/grind.lee) | 絕對值的三個基本性質，一個字解決 | 證明 |
| [linarith.lee](08.4/linarith.lee) | 有理數的線性推理 | 證明 |
| [nlinarith.lee](08.4/nlinarith.lee) | 給它對的平方，剩下的由它組合 | 證明 |
| [reject-nlinarith.lee](08.4/reject-nlinarith.lee) | 沒有給提示，它找不到需要的平方 | 拒絕 |

### 第 9 章 從證明到執行檔

**[9.1 2018年量化型別論與抹除](../09.1-2018年量化型別論與抹除.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [erasure.lee](09.1/erasure.lee) | 證明參數在執行時消失 | 執行 |
| [reject-branch.lee](09.1/reject-branch.lee) | 線性變數在每個分支都要用到 | 拒絕 |
| [reject-zero-index.lee](09.1/reject-zero-index.lee) | 次數 0 的索引在執行時被用到 | 拒絕 |
| [show-ir.sh](09.1/show-ir.sh) | 型別與證明抹除之後，剩下的程式 | 腳本 |
| [vec-head.lee](09.1/vec-head.lee) | 不標次數就通過 | 執行 |
| [vec-sum.lee](09.1/vec-sum.lee) | 索引在 `.ir` 裡還看得到 | 執行 |
| [zero-cost.lee](09.1/zero-cost.lee) | 帶著證明的結構，執行時只剩那個數 | 執行 |
| [zero-index.lee](09.1/zero-index.lee) | 次數 0 的長度 | 執行 |

**[9.2 用Lee寫的後端](../09.2-用Lee寫的後端.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [io-loop.lee](09.2/io-loop.lee) | 一百萬輪的 IO 迴圈，堆疊不會長大 | 執行 |
| [map-closure.lee](09.2/map-closure.lee) | 把函數傳進 `map` | 執行 |
| [native.sh](09.2/native.sh) | 同一個程式：虛擬機與執行檔的結果相同 | 腳本 |
| [riscv.sh](09.2/riscv.sh) | 交叉編譯到 RISC-V，不需要作業系統，直接在 QEMU 上開機執行 | 腳本 |
| [twice.lee](09.2/twice.lee) | 用來觀察後端每一步輸出的程式 | 執行 |

**[9.3 2021年Perceus與不用垃圾收集的執行](../09.3-2021年Perceus與不用垃圾收集的執行.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [refcount.lee](09.3/refcount.lee) | 同一個串列用兩次的參考計數 | 執行 |

### 第 10 章 標準函式庫

**[10.1 1953年雜湊表到1962年AVL樹的集合型別](../10.1-1953年雜湊表到1962年AVL樹的集合型別.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [avl-order.lee](10.1/avl-order.lee) | 證明 AVL 樹的旋轉與平衡不改變資料的順序 | 證明 |
| [deque.lee](10.1/deque.lee) | 雙端佇列，以及它代表的串列 | 執行 |
| [inventory.lee](10.1/inventory.lee) | 雜湊表：查詢、更新、走訪 | 執行 |
| [tree-map.lee](10.1/tree-map.lee) | 有順序的表；依序加入一千筆，高度只有 10 | 執行 |

**[10.2 1968年正規表示式到可以證明的編碼往返](../10.2-1968年正規表示式到可以證明的編碼往返.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [csv.lee](10.2/csv.lee) | CSV 的引號規則與往返定理 | 執行 |
| [regex.lee](10.2/regex.lee) | 線性時間的正規表示式 | 執行 |
| [utf8.lee](10.2/utf8.lee) | 編碼與解碼：正確的解得回來，過長編碼被拒絕 | 執行 |
| [verified-matcher.lee](10.2/verified-matcher.lee) | 一個證明過的正規表示式比對器 | 執行 |

**[10.3 1973年Unix管線到網路服務](../10.3-1973年Unix管線到網路服務.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [files.lee](10.3/files.lee) | 檔案：寫入、附加、列出、刪除 | 執行 |
| [process.lee](10.3/process.lee) | 呼叫別的程式，把輸入交給它 | 執行 |
| [safe-server.lee](10.3/safe-server.lee) | 證明網址路徑不會跑到資料夾外面 | 執行 |
| [server.lee](10.3/server.lee) | 一個 HTTP 服務，回答兩個請求後結束 | 腳本執行 |
| [server.sh](10.3/server.sh) | 把 HTTP 服務編譯成執行檔，再用 curl 連進去 | 腳本 |
| [threads.lee](10.3/threads.lee) | 合作式執行緒用通道交換訊息，順序是固定的 | 執行 |

### 第 11 章 套件工具與語言的演進

**[11.1 2016年left-pad事件與版本鎖定](../11.1-2016年left-pad事件與版本鎖定.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [lock.sh](11.1/lock.sh) | 發布一個套件、依賴它，再證明鎖定檔讓使用者拿到同一版 | 腳本 |

**[11.2 2016年語言伺服器到AI作者的工具](../11.2-2016年語言伺服器到AI作者的工具.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [both-editor.lee](11.2/both-editor.lee) | 用來和語言伺服器對話的檔案 | 證明 |
| [lsp-client.py](11.2/lsp-client.py) | 扮演編輯器，和 lee lsp 對話：查目標、收錯誤 | 資料檔 |
| [lsp.sh](11.2/lsp.sh) | 用 Python 扮演編輯器，和 lee lsp 對話 | 腳本 |

**[11.3 2026年從1.0的凍結到2.0的破壞](../11.3-2026年從1.0的凍結到2.0的破壞.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [reject-rw.lee](11.3/reject-rw.lee) | 2.0 起，改寫之後不再順手計算 | 拒絕 |
| [reject-variable.lee](11.3/reject-variable.lee) | 只有證明用到、敘述沒提到的假設，不會自動加入 | 拒絕 |
| [rw-then-rfl.lee](11.3/rw-then-rfl.lee) | 把「剩下的用算的」寫出來 | 證明 |

### 第 12 章 指標與系統程式

**[12.1 1969年霍爾邏輯與合約](../12.1-1969年霍爾邏輯與合約.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [clamp.lee](12.1/clamp.lee) | `requires` 與 `ensures` | 執行 |
| [contract-chain.lee](12.1/contract-chain.lee) | 靠合約證明呼叫者 | 證明 |
| [discharge.lee](12.1/discharge.lee) | 三種滿足前置條件的方式 | 執行 |
| [reject-ensures.lee](12.1/reject-ensures.lee) | 合約本身不成立 | 拒絕 |
| [reject-precondition.lee](12.1/reject-precondition.lee) | 前置條件沒有保證 | 拒絕 |

**[12.2 2002年分離邏輯與原地串列反轉](../12.2-2002年分離邏輯與原地串列反轉.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [alloc-free.lee](12.2/alloc-free.lee) | 配置、寫入、讀取、釋放 | 證明 |
| [reverse-run.lee](12.2/reverse-run.lee) | 在真正的記憶體上執行同一個反轉程式 | 執行 |
| [reverse-spec.lee](12.2/reverse-spec.lee) | 原地反轉串列的規格 | 證明 |
| [swap.lee](12.2/swap.lee) | 交換兩格記憶體的規格 | 證明 |

**[12.3 unsafe與C函數介面](../12.3-unsafe與C函數介面.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [bad-popcount.c](12.3/bad-popcount.c) | include <stdint.h> | 資料檔 |
| [callback.c](12.3/callback.c) | include <stdint.h> | 資料檔 |
| [callback.lee](12.3/callback.lee) | C 回頭呼叫 Lee 的函數 | 腳本執行 |
| [callback.sh](12.3/callback.sh) | C 與 Lee 互相呼叫，要編譯成執行檔才能跑 | 腳本 |
| [driver.lee](12.3/driver.lee) | 直接控制序列埠晶片的驅動程式 | 腳本執行 |
| [driver.sh](12.3/driver.sh) | 不靠作業系統，直接控制 QEMU 機器上的序列埠晶片 | 腳本 |
| [ffi.sh](12.3/ffi.sh) | 呼叫 C 函數：在虛擬機上、編譯成執行檔，以及 C 函數寫錯的時候 | 腳本 |
| [popcount.c](12.3/popcount.c) | include <stdint.h> | 資料檔 |
| [popcount.lee](12.3/popcount.lee) | 呼叫 C 函數 | 執行 |
| [reject-unsafe.lee](12.3/reject-unsafe.lee) | 不安全的操作必須標明 | 拒絕 |
| [report-trust.sh](12.3/report-trust.sh) | 列出這個檔案要求讀者相信的東西 | 腳本 |
| [round-trip.lee](12.3/round-trip.lee) | `@[unsafe]` 與 `@[trusted]` | 執行 |

**[12.4 1973年Alto到Tauri的視窗程式](../12.4-1973年Alto到Tauri的視窗程式.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [counter-window.lee](12.4/counter-window.lee) | 視窗裡的計數器：按鈕由網頁畫，數字由 Lee 算 | 只檢查 |
| [escape.lee](12.4/escape.lee) | 跳脫後的文字絕對沒有小於符號 | 執行 |
| [undo.lee](12.4/undo.lee) | 有復原功能的狀態機，與「復原真的會復原」的證明 | 執行 |

### 第 13 章 作業系統的證明

**[13.1 2010年RISC-V與可執行的指令集規格](../13.1-2010年RISC-V與可執行的指令集規格.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [instruction-specs.lee](13.1/instruction-specs.lee) | 指令的定理 | 證明 |
| [memory.lee](13.1/memory.lee) | 記憶體的讀寫定理 | 證明 |
| [sum-loop.lee](13.1/sum-loop.lee) | 組譯並執行一段 RISC-V 程式 | 執行 |

**[13.2 2009年seL4與精化](../13.2-2009年seL4與精化.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [decimal-counter.lee](13.2/decimal-counter.lee) | 兩位數計數器精化自然數計數器 | 執行 |
| [isolation.lee](13.2/isolation.lee) | 行程的完整性與機密性 | 證明 |

**[13.3 分頁trap與行程隔離](../13.3-分頁trap與行程隔離.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [kernel.lee](13.3/kernel.lee) | 由 Lee 決定排程與系統呼叫的小核心 | 腳本執行 |
| [kernel.sh](13.3/kernel.sh) | 開機、切到使用者模式、讓三個工作輪流執行 | 腳本 |
| [page-table.lee](13.3/page-table.lee) | 兩個行程、兩份頁表 | 執行 |
| [scheduler.lee](13.3/scheduler.lee) | 輪流排程，選出的工作一定活著 | 執行 |
| [small-kernel.sh](13.3/small-kernel.sh) | 在平台模型上跑一個小核心與兩個行程。程式在 lee 專案裡，從姊妹專案的資料夾找到它 | 腳本 |
| [syscall.lee](13.3/syscall.lee) | 系統呼叫的策略，以及傳給 C 的編碼 | 執行 |
| [write-isolated.lee](13.3/write-isolated.lee) | 寫入別人的頁，不影響自己看到的內容 | 證明 |

**[13.4 2026年用Lee寫的作業系統leeos](../13.4-2026年用Lee寫的作業系統leeos.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [frames.lee](13.4/frames.lee) | 頁框配置器的帳永遠是平的 | 證明 |
| [paging.lee](13.4/paging.lee) | 核心建的分頁表，由硬體的模型來查 | 執行 |
| [shell.sh](13.4/shell.sh) | 建置 leeos，用 QEMU 開機，在 shell 裡打幾行字 | 腳本 |

### 第 14 章 用函數設計電路

**[14.1 1984年muFP到Clash電路就是函數](../14.1-1984年muFP到Clash電路就是函數.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [counter-spec.lee](14.1/counter-spec.lee) | 計數器在每個週期都正確 | 證明 |
| [mealy.lee](14.1/mealy.lee) | 邊緣偵測與累加器 | 執行 |
| [registers.lee](14.1/registers.lee) | 訊號與暫存器 | 執行 |
| [reject-clock-domain.lee](14.1/reject-clock-domain.lee) | 不同時脈的訊號不能直接相加 | 拒絕 |

**[14.2 一份設計兩種解讀](../14.2-一份設計兩種解讀.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [adder.lee](14.2/adder.lee) | 任意寬度的加法器 | 執行 |
| [iverilog.sh](14.2/iverilog.sh) | 產生的 Verilog 交給 Icarus Verilog 模擬，要和 Lee 的模擬逐行相同 | 腳本 |
| [ring-check.lee](14.2/ring-check.lee) | 印出 Verilog、測試平台與 Lee 自己的模擬結果，由 14.2/iverilog.sh 比對 | 執行 |
| [ring.lee](14.2/ring.lee) | 一份設計，模擬與 Verilog 兩種解讀 | 執行 |
| [rtl-text.lee](14.2/rtl-text.lee) | 網表的文字格式：印出、讀回、模擬 | 執行 |

**[14.3 時間歸納與FIFO-UART-CPU](../14.3-時間歸納與FIFO-UART-CPU.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [alu-spec.lee](14.3/alu-spec.lee) | 處理器的加、減、比較電路符合指令集規格 | 證明 |
| [cpu.lee](14.3/cpu.lee) | 同一支程式跑在閘層級的處理器與指令集規格上，結果相同 | 執行 |
| [fifo.lee](14.3/fifo.lee) | 佇列控制器與規格永遠相同 | 執行 |
| [uart.lee](14.3/uart.lee) | 傳送端接到接收端 | 執行 |

**[14.4 1985年FPGA到用Lee寫的合成工具leeda](../14.4-1985年FPGA到用Lee寫的合成工具leeda.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [cpu.sh](14.4/cpu.sh) | leeda 的 RV32I 處理器，和 Lee 的指令集規格 Models.RiscV 逐個程式比對 | 腳本 |
| [flow.sh](14.4/flow.sh) | 紅綠燈從模擬、合成、等價檢查一路走到 FPGA | 腳本 |
| [light.lee](14.4/light.lee) | 紅綠燈：設計、性質與測試在同一個檔案 | 證明 |
| [reject-width.lee](14.4/reject-width.lee) | 4 個位元和 8 個位元不能相加 | 拒絕 |
| [synth-adder.lee](14.4/synth-adder.lee) | 合成器裡的加法電路，被證明是加法 | 執行 |

### 第 15 章 可以證明的AI程式

**[15.1 形狀寫在型別裡的張量](../15.1-形狀寫在型別裡的張量.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [float-tensor.lee](15.1/float-tensor.lee) | 浮點張量：形狀一樣在型別裡 | 執行 |
| [matrix.lee](15.1/matrix.lee) | 形狀寫在型別裡的矩陣乘法 | 執行 |
| [reject-broadcast.lee](15.1/reject-broadcast.lee) | 不會偷偷擴充形狀 | 拒絕 |
| [reject-shape.lee](15.1/reject-shape.lee) | 形狀對不上的矩陣乘法 | 拒絕 |
| [tensor-laws.lee](15.1/tensor-laws.lee) | 逐元素運算的定律 | 證明 |

**[15.2 自動微分與它的證明](../15.2-自動微分與它的證明.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [ad-correct.lee](15.2/ad-correct.lee) | 兩種模式都等於導數 | 證明 |
| [gradient.lee](15.2/gradient.lee) | 符號微分、前向模式與反向模式 | 執行 |
| [linear-regression.lee](15.2/linear-regression.lee) | 用梯度看損失 | 執行 |
| [matrix-gradient.lee](15.2/matrix-gradient.lee) | 矩陣的反向傳播，學出一條直線 | 執行 |

**[15.3 1969年XOR問題與定點神經網路](../15.3-1969年XOR問題與定點神經網路.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [no-line.lee](15.3/no-line.lee) | 沒有一條直線能分開 XOR | 證明 |
| [xor.lee](15.3/xor.lee) | 定點數的兩層網路學會 XOR | 執行 |

**[15.4 2012年AlexNet到張量編譯器](../15.4-2012年AlexNet到張量編譯器.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [c-backend.lee](15.4/c-backend.lee) | 把磁帶編譯成 C，結果和直譯器完全相同 | 腳本執行 |
| [c-backend.sh](15.4/c-backend.sh) | 把磁帶編譯成 C 程式並執行，產生的檔案放在暫存資料夾 | 腳本 |
| [softmax.lee](15.4/softmax.lee) | softmax 是機率分佈，而且整體平移不影響它 | 證明 |
| [tape.lee](15.4/tape.lee) | 計算先變成一張清單，梯度也是清單的一部分 | 執行 |

### 第 16 章 用Lee做數學

**[16.1 1899年希爾伯特的幾何學基礎](../16.1-1899年希爾伯特的幾何學基礎.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [group.lee](16.1/group.lee) | 只要求左邊的公理，推得出右邊 | 證明 |
| [incidence.lee](16.1/incidence.lee) | 公理是一個結構，定理對所有滿足它的東西成立 | 證明 |
| [independence.lee](16.1/independence.lee) | 兩個模型：一個沒有平行線，一個有 | 證明 |

**[16.2 1821年柯西的極限](../16.2-1821年柯西的極限.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [limits.lee](16.2/limits.lee) | 極限的定義與三條定理 | 證明 |
| [sqrt2.lee](16.2/sqrt2.lee) | 沒有分數的平方等於 2：無窮遞降 | 證明 |

**[16.3 從歐幾里得到leemath](../16.3-從歐幾里得到leemath.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [primes.lee](16.3/primes.lee) | 歐幾里得：質數有無窮多個 | 證明 |

### 第 17 章 端到端驗證

**[17.1 2006年CompCert到2019年CakeML的驗證編譯器](../17.1-2006年CompCert到2019年CakeML的驗證編譯器.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [ir-semantics.lee](17.1/ir-semantics.lee) | 中間語言的可執行語意 | 證明 |
| [riscv-backend.lee](17.1/riscv-backend.lee) | 編譯成 RISC-V 機器碼執行，和中間語言的語意比對：是測試，不是證明 | 執行 |
| [stack-compiler.lee](17.1/stack-compiler.lee) | 從式子到堆疊機的驗證編譯器 | 執行 |

**[17.2 把四條定理接成一條](../17.2-把四條定理接成一條.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [axiom.lee](17.2/axiom.lee) | 先當成公理的部分會出現在報告裡 | 證明 |
| [chain.lee](17.2/chain.lee) | 把精化定理接起來 | 證明 |
| [report-axiom.sh](17.2/report-axiom.sh) | 還沒證明的環節先寫成公理，報告會列出來 | 腳本 |

### 第 18 章 附錄

**[18.1 安裝與指令速查](../18.1-安裝與指令速查.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [hello.lee](18.1/hello.lee) | 附錄的第一個程式 | 執行 |
| [tour.sh](18.1/tour.sh) | 速查表裡的指令，從檢查、執行、編譯到獨立檢查 | 腳本 |

**[18.2 Lee與Lean語法對照](../18.2-Lee與Lean語法對照.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [contract.lee](18.2/contract.lee) | 和 Lean 不同：合約 | 執行 |
| [reject-dup.lee](18.2/reject-dup.lee) | 和 Lean 不同：次數 | 拒絕 |
| [reject-opaque.lee](18.2/reject-opaque.lee) | 和 Lean 不同：定義預設不展開 | 拒絕 |
| [tree.lee](18.2/tree.lee) | 結構相同的 Lean 程式也看得懂 | 執行 |
| [unfolding.lee](18.2/unfolding.lee) | 寫明要展開哪個定義 | 證明 |

**[18.3 tactic與標準函式庫速查](../18.3-tactic與標準函式庫速查.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [automation.lee](18.3/automation.lee) | 每種目標一個例子 | 證明 |

