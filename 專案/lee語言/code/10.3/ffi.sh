#!/usr/bin/env bash
# 10.3 unsafe與C函數介面
# 呼叫 C 函數：在虛擬機上、編譯成執行檔，以及 C 函數寫錯的時候
# 執行：bash 10.3/ffi.sh
# needs: cc

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

leec run --ffi popcount.c popcount.lee
leec build --ffi popcount.c -o "$tmp/popcount" popcount.lee
"$tmp/popcount"
leec run --ffi bad-popcount.c popcount.lee    # Lee 檢查不到 C 的錯誤
leec report popcount.lee | tail -n 2          # 但是會列在報告裡

# expect: 8
# expect: 8
# expect: 99
# expect: C functions:
# expect:   popcount (popcount64)
