#!/usr/bin/env bash
# 6.1 獨立檢查器與德布魯因準則
# 手寫的 .core 檔把布林值塞進自然數的位置，核心必須拒絕
# 執行：bash 06.1/reject-nested.sh

set -euo pipefail
cd "$(dirname "$0")"

code=0; rue-check reject-nested.core || code=$?
[ "$code" = 1 ] && echo "核心拒絕了"

# expect: reject-nested.core: `T` refused: argument type mismatch in application of Ph:
# expect:   argument Bool.true has type
# expect:     Bool
# expect:   but is expected to have type
# expect:     Nat
# expect: 核心拒絕了
