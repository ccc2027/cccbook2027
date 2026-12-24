#!/usr/bin/env bash
# 6.1 獨立檢查器與德布魯因準則
# 把證明匯出成文字檔，交給只含核心的 rue-check 重新檢查
# 執行：bash 06.1/check-core.sh

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

ruec dump --core --all double.rue > "$tmp/double.core"
rue-check --show double_two "$tmp/double.core" | grep -A 3 '^def double '

# expect: def double : Nat → Nat :=
# expect:   fun (n : Nat) => Add.add.{0} Nat instAddNat n n
# expect: theorem double_two : Eq.{1} Nat (double 2) 4
# expect: -- axioms: none
