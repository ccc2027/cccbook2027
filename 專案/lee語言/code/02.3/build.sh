#!/usr/bin/env bash
# 2.3 2026年Lee的誕生與設計原則
# 檢查、在虛擬機上執行、編譯成執行檔：三個指令
# 執行：bash 02.3/build.sh
# needs: cc

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

leec check hello.lee                    # 只檢查
leec run hello.lee                      # 在虛擬機上執行
leec build -o "$tmp/hello" hello.lee    # 編譯成執行檔
"$tmp/hello"

# expect: ok: 1 declarations
# expect: hello, world
# expect: 1 + 2 = 3
# expect: hello, world
# expect: 1 + 2 = 3
