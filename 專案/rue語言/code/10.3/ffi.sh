#!/usr/bin/env bash
# 10.3 unsafe與C函數介面
# 呼叫 C 函數：在虛擬機上、編譯成執行檔，以及 C 函數寫錯的時候
# 執行：bash 10.3/ffi.sh
# needs: cc

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

ruec run --ffi popcount.c popcount.rue
ruec build --ffi popcount.c -o "$tmp/popcount" popcount.rue
"$tmp/popcount"
ruec run --ffi bad-popcount.c popcount.rue    # Rue 檢查不到 C 的錯誤
ruec report popcount.rue | tail -n 2          # 但是會列在報告裡

# expect: 8
# expect: 8
# expect: 99
# expect: C functions:
# expect:   popcount (popcount64)
