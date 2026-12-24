#!/usr/bin/env bash
# 9.2 用Rue寫的後端
# 交叉編譯到 RISC-V，不需要作業系統，直接在 QEMU 上開機執行
# 執行：bash 09.2/riscv.sh
# 交叉編譯器要附 newlib；名稱不同時，用環境變數 RUE_TARGET_CC 指定
# needs: riscv-newlib qemu-system-riscv64

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

ruec build --target riscv64-virt -o "$tmp/twice" twice.rue
timeout 60 qemu-system-riscv64 -machine virt -bios none -m 512M -nographic -kernel "$tmp/twice" < /dev/null | tr -d '\r'

# expect: 6
