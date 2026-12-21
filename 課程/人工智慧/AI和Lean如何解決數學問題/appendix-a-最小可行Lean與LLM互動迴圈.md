# 附錄 A：最小可行 Lean + LLM 互動迴圈與核查器封裝規格

本附錄給出一個**最小可行**的 AI + Lean 互動系統：LLM 提議證明、Lean 池化核查、修復迴圈收尾。它小到一個人一下午能跑通，又完整覆蓋本書的核心工程原則（[1.3.5 節](01.3-可信任核心公理審計與sorry風險.md)四步審計、[5.2.3 節](05.2-整篇證明推理自我摘要與引理遞迴拆解.md)修復迴圈、[11.1 節](11.1-Lean-Server池化增量編譯與沙盒隔離.md)池化）。

## A.1 系統規格

| 項目 | 設定 | 說明 |
| --- | --- | --- |
| Lean 環境 | Lean 4 + Mathlib，`lean-toolchain` 鎖定 | [11.2.4 節](11.2-證明語料去重資料污染審計與可重現管線.md) |
| 互動介面 | Pantograph 或 Lean REPL（JSON-RPC） | 長駐進程 |
| LLM | 任意支援工具呼叫的模型 | 介面抽象見 A.2 |
| 模式 | 整篇生成 + 3 輪修復 | [5.2.3 節](05.2-整篇證明推理自我摘要與引理遞迴拆解.md) |
| 審計 | 四步（編譯/sorry/公理/對齊） | [1.3.5 節](01.3-可信任核心公理審計與sorry風險.md) |

## A.2 模組介面

```python
class LeanSession:
    """與單個長駐 Lean 進程的一個證明會話"""
    def open(self, theorem_stmt: str) -> str: ...
        # 建立會話，返回 session_id；語法錯誤在此暴露
    def run_tactics(self, session_id: str, code: str,
                    timeout_ms: int = 5000) -> LeanResult: ...
        # 執行 tactic 塊，返回 (成功?, 新狀態, 錯誤清單)
    def close(self, session_id: str) -> None: ...

class LeanResult:
    success: bool          # 無語法/型別錯誤
    no_goals: bool         # 證明完成
    has_sorry: bool        # 含 sorry / sorryAx   ← 必查！
    errors: list[Error]    # [(行號, 嚴重度, 訊息)]
    state_preview: str     # 當前證明狀態文字

class Prover:  # LLM 封裝
    def generate(self, stmt: str, context: str) -> str: ...
    def repair(self, stmt: str, proof: str, errors: list[Error]) -> str: ...
```

## A.3 主迴圈（完整可跑骨架）

```python
import json, hashlib
from dataclasses import dataclass

WHITELIST = {"propext", "Classical.choice", "Quot.sound"}

@dataclass
class Audit:
    compiled: bool = False
    no_sorry: bool = False
    axioms_ok: bool = False
    stmt_aligned: bool = False

    @property
    def passed(self):
        return all([self.compiled, self.no_sorry, self.axioms_ok, self.stmt_aligned])

def audit_proof(session: LeanSession, stmt: str, proof: str,
                original_informal: str | None = None) -> Audit:
    """1.3.5 節四步審計的具體化"""
    a = Audit()
    # 步驟 1: 編譯 + 完成判定
    r = session.run_tactics_statement(stmt, proof)
    a.compiled = r.success and r.no_goals
    if not a.compiled:
        return a
    # 步驟 2: sorry 掃描（雙重：文本 + 依賴）
    a.no_sorry = (not r.has_sorry) and ("sorry" not in proof)
    # 步驟 3: 公理白名單（用 #print axioms 捕獲輸出）
    deps = session.print_axioms(stmt)
    a.axioms_ok = set(deps) <= WHITELIST
    # 步驟 4: 陳述對齊（人審/評審模型/測試點三選一，管線中至少做測試點）
    a.stmt_aligned = statement_alignment_check(stmt, original_informal)
    return a

def prove(stmt: str, prover: Prover, session: LeanSession,
          informal: str | None = None, max_rounds: int = 3) -> str | None:
    context = retrieve_context(stmt)            # 引理檢索 (2.2 節)
    proof = prover.generate(stmt, context)
    for _ in range(max_rounds):
        result = session.run_tactics_statement(stmt, proof)
        if result.success and result.no_goals:
            audit = audit_proof(session, stmt, proof, informal)
            if audit.passed:
                return proof                     # 全綠: 入庫
            # 審計失敗也走修復路徑（如公理超標 → 讓模型替換 sorry/捷徑）
            feedback = format_audit_feedback(audit)
        else:
            feedback = format_lean_errors(result.errors)
        proof = prover.repair(stmt, proof, feedback)   # 5.2.3 修復迴圈
    return None

def statement_alignment_check(stmt: str, informal: str | None) -> bool:
    """最簡版: 執行測試點 (3.1.5 節工序二)。正式版另需映射表+評審。"""
    for point, expected in gen_test_points(stmt):
        if lean_decide_truth(stmt, point) != expected:
            return False
    return True
```

## A.4 池化封裝（單機版）

```python
import subprocess, threading, queue

class LeanPool:
    """最小 Lean server 池: N 個長駐 REPL, 佇列分發 (11.1.2 節)"""
    def __init__(self, n=4):
        self.idle = queue.Queue()
        for _ in range(n):
            proc = subprocess.Popen(
                ["lake", "env", "lean", "--run", ".lake/packages/repl/Main.lean"],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            self.idle.put(proc)

    @contextmanager
    def lease(self):
        proc = self.idle.get()
        try:
            yield proc
        finally:
            self.idle.put(proc)

# 用法: 證明搜尋的每個 worker 從池租借會話, 用完歸還
```

## A.5 部署檢查清單

- [ ] `lean-toolchain` 與 Mathlib commit 已鎖定並記錄（[11.2.4 節](11.2-證明語料去重資料污染審計與可重現管線.md)）
- [ ] Mathlib 預編譯快取已下載（`lake exe cache get`）
- [ ] 池化 server 數量按 11.1.6 速算配置，記憶體餘量 2–3 倍
- [ ] `maxHeartbeats` 與每請求逾時已設（防無限循環）
- [ ] 沙盒至少 L2 級（容器、無網路、唯讀 FS）（[11.1.4 節](11.1-Lean-Server池化增量編譯與沙盒隔離.md)）
- [ ] `native_decide` 在評測路徑被禁止（[1.3.4 節](01.3-可信任核心公理審計與sorry風險.md)）
- [ ] 四步審計掛在每次「成功」判定之前
- [ ] 修復迴圈上限與降級階梯已配置（[8.3.5 節](08.3-算力成功率帕累托前沿與成本控管.md)）
- [ ] 每個成功證明歸檔：陳述、證明、審計記錄、成本日誌

## A.6 擴展路線

從本骨架出發的升級順序（每步都有獨立回報）：

1. 加**逐步模式**（[5.1 節](05.1-逐步策略預測與狀態編碼.md)）：`run_tactics` 逐步呼叫，捕獲中間狀態；
2. 加**束搜尋**（[7.1 節](07.1-最佳優先搜尋束搜尋與蒙地卡羅樹搜尋.md)）：證明樹管理器 + 狀態去重哈希；
3. 加**檢索服務**（[2.2 節](02.2-引理檢索名稱空間與版本演進維護.md)）：Mathlib 稠密索引 + 難負樣本微調；
4. 加**批量拒絕抽樣**（[6.1 節](06.1-專家迭代課程學習與拒絕抽樣.md)）：採樣分發器 + 通過樣本入庫；
5. 接**多代理**（[8.2 節](08.2-規劃器檢索器形式化器與修復器分工.md)）：把 `prove` 拆為形式化器/規劃器/證明器/修復器四角色，JSON 消息合約。
