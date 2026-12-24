#!/usr/bin/env bash
# 12.2 一份設計兩種解讀
# 產生的 Verilog 交給 Icarus Verilog 模擬，要和 Lee 的模擬逐行相同
# 執行：bash 12.2/iverilog.sh
# needs: iverilog

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

leec run ring-check.lee > "$tmp/all.txt"
sed '/^\/\/ ---$/,$d' "$tmp/all.txt" > "$tmp/ring.v"      # 前半：Verilog 與測試平台
sed '1,/^\/\/ ---$/d' "$tmp/all.txt" > "$tmp/lee.txt"     # 後半：Lee 的模擬
iverilog -g2012 -o "$tmp/ring" "$tmp/ring.v"
vvp -n "$tmp/ring" | grep -v finish > "$tmp/verilog.txt"
paste -d ' ' "$tmp/lee.txt" "$tmp/verilog.txt"
cmp "$tmp/lee.txt" "$tmp/verilog.txt" && echo "兩種模擬相同"

# expect: 001 001
# expect: 010 010
# expect: 100 100
# expect: 100 100
# expect: 001 001
# expect: 010 010
# expect: 010 010
# expect: 010 010
# expect: 兩種模擬相同
