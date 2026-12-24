#!/usr/bin/env bash
# 10.3 unsafe與C函數介面
# C 與 Lee 互相呼叫，要編譯成執行檔才能跑
# 執行：bash 10.3/callback.sh
# needs: cc

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

leec build --ffi callback.c -o "$tmp/callback" callback.lee
"$tmp/callback"

# expect: 第 1 步
# expect: 第 2 步
# expect: 第 3 步
# expect: 平方和 14
