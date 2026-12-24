#!/usr/bin/env bash
# 2.3 2026年Rue的誕生與設計原則
# 檢查、在虛擬機上執行、編譯成執行檔：三個指令
# 執行：bash 02.3/build.sh
# needs: cc

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

ruec check hello.rue                    # 只檢查
ruec run hello.rue                      # 在虛擬機上執行
ruec build -o "$tmp/hello" hello.rue    # 編譯成執行檔
"$tmp/hello"

# expect: ok: 1 declarations
# expect: hello, world
# expect: 1 + 2 = 3
# expect: hello, world
# expect: 1 + 2 = 3
