#!/usr/bin/env bash
# 7.2 不猜測的前端與AI作者
# 錯誤訊息的 JSON 格式，給編輯器與 AI 讀
# 執行：bash 07.2/json.sh

set -euo pipefail
cd "$(dirname "$0")"

ruec check --json reject-json.rue || true

# expect: {"file":"reject-json.rue","line":5,"col":26,"severity":"error","message":"type mismatch\n  true\nhas type\n  Bool\nbut is expected to have type\n  Nat"}
