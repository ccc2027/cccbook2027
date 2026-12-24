#!/usr/bin/env bash
# 10.3 unsafe與C函數介面
# 不靠作業系統，直接控制 QEMU 機器上的序列埠晶片
# 執行：bash 10.3/driver.sh
# 交叉編譯器要附 newlib；名稱不同時，用環境變數 LEE_TARGET_CC 指定
# needs: riscv-newlib qemu-system-riscv64

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

leec build --target riscv64-virt -o "$tmp/driver" driver.lee
timeout 60 qemu-system-riscv64 -machine virt -bios none -m 512M -nographic -kernel "$tmp/driver" < /dev/null | tr -d '\r'

# expect: hello from a Lee driver
