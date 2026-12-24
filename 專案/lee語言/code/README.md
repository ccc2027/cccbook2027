# 範例程式

這個資料夾是《[Lee 語言：從型別論到可以證明的作業系統與電路](../README.md)》的範例程式。每一篇文章有一個同號的資料夾，例如 [3.2](../03.2-依賴型別把長度寫進型別.md) 的程式都在 [03.2](03.2) 裡。每個檔案都可以單獨執行，文章裡「接續上例」的片段已經合併好。

> 本書固定使用 lee v0.126，提交 `c306a2e`（2026 年 12 月 24 日）。全部範例都用這一版測試。

## 準備

安裝 Rust 的 `cargo` 與一個 C 編譯器，然後建置 lee：

```bash
git clone https://github.com/ccc2027/lee
cd lee
git checkout c306a2e          # v0.126，本書使用的版本
cargo build --release
export PATH="$PWD/target/release:$PATH"
export LEE_PATH="$PWD/lib"
```

`leec version` 應該印出 `leec 0.126.0`。lee 還在快速改動，換成其他版本時，有些範例可能需要修改。

## 執行一個範例

在這個 `code/` 資料夾裡：

```bash
leec run 03.1/tree-sort.lee                   # 執行，印出結果
leec check 04.1/tactics.lee                   # 只檢查證明
leec build -o hello 02.3/hello.lee && ./hello # 有 main 的程式可以編譯成執行檔
bash 12.2/iverilog.sh                         # 需要好幾個步驟的，寫成腳本
```

每個檔案開頭的註解都寫著它的指令。少數程式不能直接執行（要在 QEMU 上開機，或要和 C 程式一起編譯），由同名的腳本負責。檔案分成四種：

| 種類 | 數量 | 怎樣算成功 |
|---|---|---|
| 執行 | 71 | 印出的每一行，都和檔案裡的 `-- expect:` 相同 |
| 證明 | 52 | 通過檢查，表示定理成立；除了 `ok` 沒有其他輸出 |
| 拒絕 | 41 | 檔名以 `reject-` 開頭，編譯器**必須拒絕**，錯誤訊息裡要有 `-- error:` 的文字 |
| 腳本 | 19 | 印出的每一行，都和檔案裡的 `# expect:` 相同 |

## 測試全部範例

```bash
python3 test.py                     # 全部，四核心的機器約兩分鐘
python3 test.py 03.1 09             # 只測 3.1 與第 9 章
python3 test.py --lee ~/lee         # 不設環境變數，直接指定 lee 的位置
```

有任何一項失敗，結束代碼就是 1。有 `main` 的程式還會編譯成執行檔再跑一次，確認結果和虛擬機相同。測試也會核對文章裡的程式與這裡的檔案一字不差。

少數範例需要額外的工具，沒有安裝時會列為「未測試」，不算通過：

| 工具 | 用在 | 本版測試狀況 |
|---|---|---|
| C 編譯器 | 編譯執行檔、10.3 | 通過 |
| z3 | 8.3 的 `smt` | 通過 |
| Icarus Verilog | 12.2 | 通過 |
| `riscv64-unknown-elf-gcc`（附 newlib）與 QEMU | 9.2 的 `riscv.sh`、10.3 的 `driver.sh`、11.3 的 `kernel.sh` | 通過 |
| Lean 4 | 6.3 的三個檔案 | **沒有測試**，測試的機器上沒有安裝 Lean |

[14.3](../14.3-還沒完成的工作.md) 與 [15.3](../15.3-大事年表.md) 沒有程式。14.3 提到的破綻，可以在 `04.2/partial-default.lee` 與 `09.1/show-ir.sh` 看到。

## 檔案列表

### 第 1 章 證明怎麼變成程式

**[1.1 1901年羅素悖論與型別論的誕生](../01.1-1901年羅素悖論與型別論的誕生.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [terminating.lee](01.1/terminating.lee) | `def` 保證會停，`partial def` 不保證 | 執行 |
| [reject-selfapp.lee](01.1/reject-selfapp.lee) | 自己套用自己 `x x`：型別系統擋下羅素悖論的那一類式子 | 拒絕 |

**[1.2 1934年到1984年命題即型別的發現](../01.2-1934年到1984年命題即型別的發現.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [compose.lee](01.2/compose.lee) | 函數合成，和三段論是同一件事 | 執行 |
| [propositions.lee](01.2/propositions.lee) | 命題即型別：且、或、若則、否定 | 證明 |
| [reject-and-swap.lee](01.2/reject-and-swap.lee) | 證明寫錯了，就是型別錯誤 | 拒絕 |

**[1.3 1972年到2021年從LCF到Lean4的證明助理](../01.3-1972年到2021年從LCF到Lean4的證明助理.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [three-styles.lee](01.3/three-styles.lee) | 同一條定理的三種寫法：證明項、tactic、決策程序 | 證明 |


### 第 2 章 程式怎麼需要更強的型別

**[2.1 1960年垃圾收集與參考計數的分歧](../02.1-1960年垃圾收集與參考計數的分歧.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [copy-on-write.lee](02.1/copy-on-write.lee) | 陣列沒有共用就原地改，有共用就先複製 | 執行 |
| [count-uses.lee](02.1/count-uses.lee) | 同一個串列用兩次，參考計數要加一 | 執行 |

**[2.2 1987年線性邏輯到2015年Rust的所有權](../02.2-1987年線性邏輯到2015年Rust的所有權.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [multiplicity.lee](02.2/multiplicity.lee) | 次數 0、1 與不限次數 | 執行 |
| [reject-dup.lee](02.2/reject-dup.lee) | 次數 1 的參數不能用兩次 | 拒絕 |
| [reject-forget.lee](02.2/reject-forget.lee) | 次數 1 的參數不能不用 | 拒絕 |
| [reject-leak.lee](02.2/reject-leak.lee) | 次數 0 的參數不能在執行時使用 | 拒絕 |
| [reject-wrap.lee](02.2/reject-wrap.lee) | 次數 1 的值不能交給不限次數的參數 | 拒絕 |

**[2.3 2026年Lee的誕生與設計原則](../02.3-2026年Lee的誕生與設計原則.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [hello.lee](02.3/hello.lee) | 第一個程式 | 執行 |
| [build.sh](02.3/build.sh) | 檢查、在虛擬機上執行、編譯成執行檔：三個指令 | 腳本，需要 C 編譯器 |


### 第 3 章 用Lee寫程式

**[3.1 函數歸納型別與模式比對](../03.1-函數歸納型別與模式比對.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [functions.lee](03.1/functions.lee) | 函數、字串插值與型別參數 | 執行 |
| [point.lee](03.1/point.lee) | 結構、預設值與部分更新 | 執行 |
| [shape.lee](03.1/shape.lee) | 歸納型別與模式比對 | 執行 |
| [tree-sort.lee](03.1/tree-sort.lee) | 二元搜尋樹與排序 | 執行 |
| [reject-missing-case.lee](03.1/reject-missing-case.lee) | 漏掉一種情況 | 拒絕 |
| [reject-redundant.lee](03.1/reject-redundant.lee) | 永遠不會走到的分支 | 拒絕 |

**[3.2 依賴型別把長度寫進型別](../03.2-依賴型別把長度寫進型別.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [append.lee](03.2/append.lee) | 接起兩個向量，長度相加 | 執行 |
| [vec.lee](03.2/vec.lee) | 長度寫在型別裡的向量 | 執行 |
| [reject-append-order.lee](03.2/reject-append-order.lee) | 長度的加法順序不對，兩邊的型別就對不上 | 拒絕 |
| [reject-empty-head.lee](03.2/reject-empty-head.lee) | 取空向量的第一個元素 | 拒絕 |
| [reject-vec-missing.lee](03.2/reject-vec-missing.lee) | 漏掉 `cons`，型別檢查會發現 | 拒絕 |

**[3.3 類別與do記法](../03.3-類別與do記法.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [countdown.lee](03.3/countdown.lee) | 輸入輸出也是一種 `do` | 執行 |
| [has-area.lee](03.3/has-area.lee) | 自己定義一個類別 | 執行 |
| [lawful-add.lee](03.3/lawful-add.lee) | 類別裡也可以放定律 | 證明 |
| [parse-age.lee](03.3/parse-age.lee) | 用 `do` 串接可能失敗的步驟 | 執行 |
| [primes.lee](03.3/primes.lee) | `for`、`break`、`continue` 與可變變數 | 執行 |
| [word-count.lee](03.3/word-count.lee) | 雜湊表計數 | 執行 |


### 第 4 章 用Lee寫證明

**[4.1 從證明項到tactic](../04.1-從證明項到tactic.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [proof-terms.lee](04.1/proof-terms.lee) | 直接寫證明項 | 證明 |
| [tactic-both.lee](04.1/tactic-both.lee) | 用 tactic 一步一步寫 | 證明 |
| [tactics.lee](04.1/tactics.lee) | 常用 tactic：拆解、改寫、`calc`、分情況 | 證明 |
| [reject-hole.lee](04.1/reject-hole.lee) | 用 `?a` 留一個洞，看目標是什麼 | 拒絕 |
| [reject-unfinished.lee](04.1/reject-unfinished.lee) | 證明沒寫完，錯誤訊息會列出剩下的目標 | 拒絕 |

**[4.2 歸納法就是遞迴](../04.2-歸納法就是遞迴.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [partial-default.lee](04.2/partial-default.lee) | 對 `partial def` 的證明，談的是預設值，不是執行結果 | 執行 |
| [sum-append.lee](04.2/sum-append.lee) | 串列總和與接續 | 執行 |
| [termination.lee](04.2/termination.lee) | `termination_by` 指定會變小的量 | 執行 |
| [zero-add-induction.lee](04.2/zero-add-induction.lee) | 用 `induction` 證明 0 + n = n | 證明 |
| [zero-add-recursion.lee](04.2/zero-add-recursion.lee) | 同一條定理，直接寫成遞迴函數 | 證明 |
| [reject-circular.lee](04.2/reject-circular.lee) | 循環論證就是不停止的遞迴 | 拒絕 |
| [reject-partial.lee](04.2/reject-partial.lee) | `partial def` 的執行結果不能當成定理 | 拒絕 |

**[4.3 定義預設不展開](../04.3-定義預設不展開.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [clamp.lee](04.3/clamp.lee) | 只靠介面定理使用 `clamp`，不看它的內容 | 執行 |
| [def-abbrev.lee](04.3/def-abbrev.lee) | `def`、`abbrev` 與 `unfold` 的差別 | 證明 |
| [simp-lemma.lee](04.3/simp-lemma.lee) | 把定義的等式交給 `simp` | 證明 |
| [unfolding.lee](04.3/unfolding.lee) | 寫明 `unfolding` 就通過 | 證明 |
| [reject-opaque.lee](04.3/reject-opaque.lee) | 定義預設不展開，所以證明失敗 | 拒絕 |


### 第 5 章 小而可信的核心

**[5.1 宇宙與Prop避開1972年的吉拉德悖論](../05.1-宇宙與Prop避開1972年的吉拉德悖論.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [impredicative-prop.lee](05.1/impredicative-prop.lee) | `Prop` 是例外：可以包含「對所有 Prop」 | 證明 |
| [predicative.lee](05.1/predicative.lee) | 往上一層就可以 | 證明 |
| [proof-irrelevance.lee](05.1/proof-irrelevance.lee) | 同一個命題的兩個證明相等 | 證明 |
| [type-one.lee](05.1/type-one.lee) | `Type` 住在 `Type 1` | 證明 |
| [universe-poly.lee](05.1/universe-poly.lee) | 一個定義適用於每一層宇宙 | 執行 |
| [reject-large-elim.lee](05.1/reject-large-elim.lee) | 不能從「或」的證明算出資料 | 拒絕 |
| [reject-predicative.lee](05.1/reject-predicative.lee) | `Type` 不能包含「對所有 Type」的東西 | 拒絕 |
| [reject-type-in-type.lee](05.1/reject-type-in-type.lee) | `Type : Type` 會導致矛盾，所以被拒絕 | 拒絕 |

**[5.2 歸納型別與遞迴子](../05.2-歸納型別與遞迴子.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [my-logic.lee](05.2/my-logic.lee) | 且、或、相等都不是內建的，可以自己定義一份 | 證明 |
| [recursor.lee](05.2/recursor.lee) | 不用遞迴，直接呼叫機器產生的遞迴子 | 執行 |
| [rose.lee](05.2/rose.lee) | 巢狀歸納型別 | 執行 |
| [tree-size.lee](05.2/tree-size.lee) | 一個宣告得到型別、建構子與遞迴子 | 執行 |
| [reject-paradox.lee](05.2/reject-paradox.lee) | 如果第一個宣告可以通過，後面兩行就證明了 False | 拒絕 |
| [reject-positivity.lee](05.2/reject-positivity.lee) | 不符合嚴格正性的宣告 | 拒絕 |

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
| [double.lee](06.1/double.lee) | 給獨立檢查器用的小定理 | 證明 |
| [sort-correct.lee](06.1/sort-correct.lee) | 名字叫 `sort_correct`，敘述卻只說長度不變 | 證明 |
| [reject-nested.core](06.1/reject-nested.core) | 手寫的核心格式，騙不過核心的攻擊 | 資料，由 reject-nested.sh 使用 |
| [check-core.sh](06.1/check-core.sh) | 把證明匯出成文字檔，交給只含核心的 lee-check 重新檢查 | 腳本 |
| [reject-nested.sh](06.1/reject-nested.sh) | 手寫的 .core 檔把布林值塞進自然數的位置，核心必須拒絕 | 腳本 |

**[6.2 公理商型別與古典邏輯](../06.2-公理商型別與古典邏輯.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [classical.lee](06.2/classical.lee) | 古典邏輯：匯入選擇公理 | 證明 |
| [funext.lee](06.2/funext.lee) | 函數外延性是定理 | 證明 |
| [oops.lee](06.2/oops.lee) | 公理讓什麼都能證明，但逃不過報告 | 證明 |
| [parity.lee](06.2/parity.lee) | 商型別：只看奇偶 | 執行 |
| [report-axiom.sh](06.2/report-axiom.sh) | 公理騙得過 leec check，騙不過報告與獨立檢查器 | 腳本 |

**[6.3 借用Lean的定理而不信任Lean](../06.3-借用Lean的定理而不信任Lean.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [add-le.lee](06.3/add-le.lee) | 直接使用 Lean 的定理；兩邊的 ≤ 定義不同，要先架橋 | 證明，需要 Lean |
| [reject-sorry.lee](06.3/reject-sorry.lee) | 用 sorry 跳過證明的東西不能匯入 | 拒絕，需要 Lean |
| [import.sh](06.3/import.sh) | 從 Lean 的 .olean 檔匯入一條定理，交給 Lee 的核心檢查 | 腳本，需要 Lean |


### 第 7 章 前端與可擴充性

**[7.1 雙向型別檢查與合一](../07.1-雙向型別檢查與合一.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [check-mode.lee](07.1/check-mode.lee) | 檢查方向：型別由外往內傳 | 執行 |
| [explicit-witness.lee](07.1/explicit-witness.lee) | 寫出答案就通過 | 證明 |
| [total.lee](07.1/total.lee) | 編譯器補上省略的部分 | 執行 |
| [unification.lee](07.1/unification.lee) | 合一找出型別參數 | 執行 |
| [reject-ambiguous.lee](07.1/reject-ambiguous.lee) | 答案不只一個時不猜 | 拒絕 |
| [reject-infer-mode.lee](07.1/reject-infer-mode.lee) | 沒有型別資訊，就不猜 | 拒絕 |

**[7.2 不猜測的前端與AI作者](../07.2-不猜測的前端與AI作者.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [reject-hole.lee](07.2/reject-hole.lee) | `_` 填不出來時，印出缺少的證明 | 拒絕 |
| [reject-json.lee](07.2/reject-json.lee) | 給程式讀的錯誤訊息，搭配 07.2/json.sh | 拒絕 |
| [reject-omega.lee](07.2/reject-omega.lee) | `omega` 失敗時列出它看到的假設 | 拒絕 |
| [json.sh](07.2/json.sh) | 錯誤訊息的 JSON 格式，給編輯器與 AI 讀 | 腳本 |

**[7.3 巨集與用Lee寫的tactic](../07.3-巨集與用Lee寫的tactic.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [fin-cases.lee](07.3/fin-cases.lee) | 標準庫的 `fin_cases` 也是用 Lee 寫的 | 證明 |
| [find-hyp.lee](07.3/find-hyp.lee) | 用 Lee 寫一個 tactic | 證明 |
| [macros.lee](07.3/macros.lee) | 產生式子與 tactic 的巨集 | 執行 |
| [notation.lee](07.3/notation.lee) | 自訂運算子與記法 | 執行 |
| [reject-find-hyp.lee](07.3/reject-find-hyp.lee) | 自己寫的 tactic 找不到假設時的錯誤訊息 | 拒絕 |


### 第 8 章 自動證明與決策程序

**[8.1 1929年Presburger算術到omega](../08.1-1929年Presburger算術到omega.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [omega-integers.lee](08.1/omega-integers.lee) | 整數才有的矛盾 | 證明 |
| [omega.lee](08.1/omega.lee) | 線性算術：不等式、減法、餘數與除法 | 證明 |
| [ring.lee](08.1/ring.lee) | 多項式恆等式 | 證明 |
| [reject-nonlinear.lee](08.1/reject-nonlinear.lee) | 變數相乘超出 `omega` 的範圍 | 拒絕 |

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
| [smt.lee](08.3/smt.lee) | 交給 z3 判斷，結果記成一條公理 | 證明，需要 z3 |
| [reject-adder.lee](08.3/reject-adder.lee) | 進位寫錯的加法器，附反例 | 拒絕 |
| [smt-axiom.sh](08.3/smt-axiom.sh) | z3 說「對」的事，會以具名公理留在報告裡 | 腳本，需要 z3 |


### 第 9 章 從證明到執行檔

**[9.1 2018年量化型別論與抹除](../09.1-2018年量化型別論與抹除.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [erasure.lee](09.1/erasure.lee) | 證明參數在執行時消失 | 執行 |
| [vec-head.lee](09.1/vec-head.lee) | 不標次數就通過 | 執行 |
| [vec-sum.lee](09.1/vec-sum.lee) | 索引在 `.ir` 裡還看得到 | 執行 |
| [zero-index.lee](09.1/zero-index.lee) | 次數 0 的長度 | 執行 |
| [reject-branch.lee](09.1/reject-branch.lee) | 線性變數在每個分支都要用到 | 拒絕 |
| [reject-zero-index.lee](09.1/reject-zero-index.lee) | 次數 0 的索引在執行時被用到 | 拒絕 |
| [show-ir.sh](09.1/show-ir.sh) | 型別與證明抹除之後，剩下的程式 | 腳本 |

**[9.2 用Lee寫的後端](../09.2-用Lee寫的後端.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [map-closure.lee](09.2/map-closure.lee) | 把函數傳進 `map` | 執行 |
| [twice.lee](09.2/twice.lee) | 用來觀察後端每一步輸出的程式 | 執行 |
| [native.sh](09.2/native.sh) | 同一個程式：虛擬機與執行檔的結果相同 | 腳本，需要 C 編譯器 |
| [riscv.sh](09.2/riscv.sh) | 交叉編譯到 RISC-V，不需要作業系統，直接在 QEMU 上開機執行 | 腳本，需要 RISC-V 交叉編譯器、QEMU |

**[9.3 2021年Perceus與不用垃圾收集的執行](../09.3-2021年Perceus與不用垃圾收集的執行.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [refcount.lee](09.3/refcount.lee) | 同一個串列用兩次的參考計數 | 執行 |


### 第 10 章 指標與系統程式

**[10.1 1969年霍爾邏輯與合約](../10.1-1969年霍爾邏輯與合約.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [clamp.lee](10.1/clamp.lee) | `requires` 與 `ensures` | 執行 |
| [contract-chain.lee](10.1/contract-chain.lee) | 靠合約證明呼叫者 | 證明 |
| [discharge.lee](10.1/discharge.lee) | 三種滿足前置條件的方式 | 執行 |
| [reject-ensures.lee](10.1/reject-ensures.lee) | 合約本身不成立 | 拒絕 |
| [reject-precondition.lee](10.1/reject-precondition.lee) | 前置條件沒有保證 | 拒絕 |

**[10.2 2002年分離邏輯與原地串列反轉](../10.2-2002年分離邏輯與原地串列反轉.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [alloc-free.lee](10.2/alloc-free.lee) | 配置、寫入、讀取、釋放 | 證明 |
| [reverse-run.lee](10.2/reverse-run.lee) | 在真正的記憶體上執行同一個反轉程式 | 執行 |
| [reverse-spec.lee](10.2/reverse-spec.lee) | 原地反轉串列的規格 | 證明 |
| [swap.lee](10.2/swap.lee) | 交換兩格記憶體的規格 | 證明 |

**[10.3 unsafe與C函數介面](../10.3-unsafe與C函數介面.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [callback.lee](10.3/callback.lee) | C 回頭呼叫 Lee 的函數 | 執行 |
| [driver.lee](10.3/driver.lee) | 直接控制序列埠晶片的驅動程式 | 執行 |
| [popcount.lee](10.3/popcount.lee) | 呼叫 C 函數 | 執行 |
| [round-trip.lee](10.3/round-trip.lee) | `@[unsafe]` 與 `@[trusted]` | 執行 |
| [reject-unsafe.lee](10.3/reject-unsafe.lee) | 不安全的操作必須標明 | 拒絕 |
| [bad-popcount.c](10.3/bad-popcount.c) | 故意寫錯的 C 函數，Lee 檢查不到 | C 函數 |
| [callback.c](10.3/callback.c) | 由 callback.lee 呼叫，又回頭呼叫 Lee 的函數 | C 函數 |
| [popcount.c](10.3/popcount.c) | 給 popcount.lee 呼叫的 C 函數 | C 函數 |
| [callback.sh](10.3/callback.sh) | C 與 Lee 互相呼叫，要編譯成執行檔才能跑 | 腳本，需要 C 編譯器 |
| [driver.sh](10.3/driver.sh) | 不靠作業系統，直接控制 QEMU 機器上的序列埠晶片 | 腳本，需要 RISC-V 交叉編譯器、QEMU |
| [ffi.sh](10.3/ffi.sh) | 呼叫 C 函數：在虛擬機上、編譯成執行檔，以及 C 函數寫錯的時候 | 腳本，需要 C 編譯器 |
| [report-trust.sh](10.3/report-trust.sh) | 列出這個檔案要求讀者相信的東西 | 腳本 |


### 第 11 章 作業系統的證明

**[11.1 2010年RISC-V與可執行的指令集規格](../11.1-2010年RISC-V與可執行的指令集規格.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [instruction-specs.lee](11.1/instruction-specs.lee) | 指令的定理 | 證明 |
| [memory.lee](11.1/memory.lee) | 記憶體的讀寫定理 | 證明 |
| [sum-loop.lee](11.1/sum-loop.lee) | 組譯並執行一段 RISC-V 程式 | 執行 |

**[11.2 2009年seL4與精化](../11.2-2009年seL4與精化.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [decimal-counter.lee](11.2/decimal-counter.lee) | 兩位數計數器精化自然數計數器 | 執行 |
| [isolation.lee](11.2/isolation.lee) | 行程的完整性與機密性 | 證明 |

**[11.3 分頁trap與行程隔離](../11.3-分頁trap與行程隔離.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [kernel.lee](11.3/kernel.lee) | 由 Lee 決定排程與系統呼叫的小核心 | 執行 |
| [page-table.lee](11.3/page-table.lee) | 兩個行程、兩份頁表 | 執行 |
| [scheduler.lee](11.3/scheduler.lee) | 輪流排程，選出的工作一定活著 | 執行 |
| [syscall.lee](11.3/syscall.lee) | 系統呼叫的策略，以及傳給 C 的編碼 | 執行 |
| [write-isolated.lee](11.3/write-isolated.lee) | 寫入別人的頁，不影響自己看到的內容 | 證明 |
| [kernel.sh](11.3/kernel.sh) | 開機、切到使用者模式、讓三個工作輪流執行 | 腳本，需要 RISC-V 交叉編譯器、QEMU |
| [small-kernel.sh](11.3/small-kernel.sh) | 在平台模型上跑一個小核心與兩個行程。程式在 lee 專案裡，用 LEE_PATH 找到它 | 腳本，需要 lee 原始碼 |


### 第 12 章 用函數設計電路

**[12.1 1984年muFP到Clash電路就是函數](../12.1-1984年muFP到Clash電路就是函數.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [counter-spec.lee](12.1/counter-spec.lee) | 計數器在每個週期都正確 | 證明 |
| [mealy.lee](12.1/mealy.lee) | 邊緣偵測與累加器 | 執行 |
| [registers.lee](12.1/registers.lee) | 訊號與暫存器 | 執行 |
| [reject-clock-domain.lee](12.1/reject-clock-domain.lee) | 不同時脈的訊號不能直接相加 | 拒絕 |

**[12.2 一份設計兩種解讀](../12.2-一份設計兩種解讀.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [adder.lee](12.2/adder.lee) | 任意寬度的加法器 | 執行 |
| [ring-check.lee](12.2/ring-check.lee) | 印出 Verilog、測試平台與 Lee 自己的模擬結果，由 12.2/iverilog.sh 比對 | 執行 |
| [ring.lee](12.2/ring.lee) | 一份設計，模擬與 Verilog 兩種解讀 | 執行 |
| [rtl-text.lee](12.2/rtl-text.lee) | 網表的文字格式：印出、讀回、模擬 | 執行 |
| [iverilog.sh](12.2/iverilog.sh) | 產生的 Verilog 交給 Icarus Verilog 模擬，要和 Lee 的模擬逐行相同 | 腳本，需要 Icarus Verilog |

**[12.3 時間歸納與FIFO-UART-CPU](../12.3-時間歸納與FIFO-UART-CPU.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [alu-spec.lee](12.3/alu-spec.lee) | 處理器的加、減、比較電路符合指令集規格 | 證明 |
| [cpu.lee](12.3/cpu.lee) | 同一支程式跑在閘層級的處理器與指令集規格上，結果相同 | 執行 |
| [fifo.lee](12.3/fifo.lee) | 佇列控制器與規格永遠相同 | 執行 |
| [uart.lee](12.3/uart.lee) | 傳送端接到接收端 | 執行 |


### 第 13 章 可以證明的AI程式

**[13.1 形狀寫在型別裡的張量](../13.1-形狀寫在型別裡的張量.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [matrix.lee](13.1/matrix.lee) | 形狀寫在型別裡的矩陣乘法 | 執行 |
| [tensor-laws.lee](13.1/tensor-laws.lee) | 逐元素運算的定律 | 證明 |
| [reject-broadcast.lee](13.1/reject-broadcast.lee) | 不會偷偷擴充形狀 | 拒絕 |
| [reject-shape.lee](13.1/reject-shape.lee) | 形狀對不上的矩陣乘法 | 拒絕 |

**[13.2 自動微分與它的證明](../13.2-自動微分與它的證明.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [ad-correct.lee](13.2/ad-correct.lee) | 兩種模式都等於導數 | 證明 |
| [gradient.lee](13.2/gradient.lee) | 符號微分、前向模式與反向模式 | 執行 |
| [linear-regression.lee](13.2/linear-regression.lee) | 用梯度看損失 | 執行 |
| [matrix-gradient.lee](13.2/matrix-gradient.lee) | 矩陣的反向傳播，學出一條直線 | 執行 |

**[13.3 1969年XOR問題與定點神經網路](../13.3-1969年XOR問題與定點神經網路.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [no-line.lee](13.3/no-line.lee) | 沒有一條直線能分開 XOR | 證明 |
| [xor.lee](13.3/xor.lee) | 定點數的兩層網路學會 XOR | 執行 |


### 第 14 章 端到端驗證

**[14.1 2006年CompCert到2019年CakeML的驗證編譯器](../14.1-2006年CompCert到2019年CakeML的驗證編譯器.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [ir-semantics.lee](14.1/ir-semantics.lee) | 中間語言的可執行語意 | 證明 |
| [riscv-backend.lee](14.1/riscv-backend.lee) | 編譯成 RISC-V 機器碼執行，和中間語言的語意比對：是測試，不是證明 | 執行 |
| [stack-compiler.lee](14.1/stack-compiler.lee) | 從式子到堆疊機的驗證編譯器 | 執行 |

**[14.2 把四條定理接成一條](../14.2-把四條定理接成一條.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [axiom.lee](14.2/axiom.lee) | 先當成公理的部分會出現在報告裡 | 證明 |
| [chain.lee](14.2/chain.lee) | 把精化定理接起來 | 證明 |
| [report-axiom.sh](14.2/report-axiom.sh) | 還沒證明的環節先寫成公理，報告會列出來 | 腳本 |


### 第 15 章 附錄

**[15.1 安裝與指令速查](../15.1-安裝與指令速查.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [hello.lee](15.1/hello.lee) | 附錄的第一個程式 | 執行 |
| [tour.sh](15.1/tour.sh) | 速查表裡的指令，從檢查、執行、編譯到獨立檢查 | 腳本，需要 C 編譯器 |

**[15.2 Lee與Lean語法對照](../15.2-Lee與Lean語法對照.md)**

| 檔案 | 內容 | 種類 |
|---|---|---|
| [contract.lee](15.2/contract.lee) | 和 Lean 不同：合約 | 執行 |
| [tree.lee](15.2/tree.lee) | 結構相同的 Lean 程式也看得懂 | 執行 |
| [unfolding.lee](15.2/unfolding.lee) | 寫明要展開哪個定義 | 證明 |
| [reject-dup.lee](15.2/reject-dup.lee) | 和 Lean 不同：次數 | 拒絕 |
| [reject-opaque.lee](15.2/reject-opaque.lee) | 和 Lean 不同：定義預設不展開 | 拒絕 |
