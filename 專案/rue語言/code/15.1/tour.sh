#!/usr/bin/env bash
# 15.1 安裝與指令速查
# 速查表裡的指令，從檢查、執行、編譯到獨立檢查
# 執行：bash 15.1/tour.sh
# needs: cc

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

ruec check hello.rue
ruec run hello.rue
ruec build -o "$tmp/hello" hello.rue && "$tmp/hello"
ruec dump --core --all hello.rue > "$tmp/hello.core"
rue-check --show double_two "$tmp/hello.core" | grep -A 1 '^theorem double_two '
ruec report hello.rue | sed -n '1,1p'

# expect: ok: 3 declarations
# expect: 42
# expect: hello, rue
# expect: hello, rue
# expect: theorem double_two : Eq.{1} Nat (double 2) 4
# expect: -- axioms: none
# expect: axioms: none
