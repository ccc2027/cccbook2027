#!/usr/bin/env bash
# 6.3 借用Lean的定理而不信任Lean
# 從 Lean 的 .olean 檔匯入一條定理，交給 Rue 的核心檢查
# 執行：bash 06.3/import.sh
# needs: lean

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

rue-lean import Init.Prelude Nat.le_trans -o "$tmp/le_trans.core"
rue-check "$tmp/le_trans.core" > /dev/null && echo "通過"

# expect: 通過
