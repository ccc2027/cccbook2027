#!/usr/bin/env bash
# 11.3 分頁trap與行程隔離
# 開機、切到使用者模式、讓三個工作輪流執行
# 執行：bash 11.3/kernel.sh
# 交叉編譯器要附 newlib；名稱不同時，用環境變數 LEE_TARGET_CC 指定
# needs: riscv-newlib qemu-system-riscv64

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

leec build --target riscv64-virt -o "$tmp/kernel" kernel.lee
timeout 60 qemu-system-riscv64 -machine virt -bios none -m 512M -nographic -kernel "$tmp/kernel" < /dev/null | tr -d '\r'

# expect: ABDABDABD
# expect: 2 號工作被殺掉：true
