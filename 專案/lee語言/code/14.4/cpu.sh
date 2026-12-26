#!/usr/bin/env bash
# 14.4 1985年FPGA到用Lee寫的合成工具leeda
# leeda 的 RV32I 處理器，和 Lee 的指令集規格 Models.RiscV 逐個程式比對
# 執行：bash 14.4/cpu.sh
# needs: leeda

set -euo pipefail
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp -r "$LEE_PROJECTS/leeda" "$tmp/leeda"
cd "$tmp/leeda"
bin/leeda sim examples/rv32i.lee

# expect: test sumTest: ok (237 cycles)
# expect: test memTest: ok (245 cycles)
# expect: test aluTest: ok (253 cycles)
# expect: test callTest: ok (656 cycles)
# expect: test trapTest: ok (84 cycles)
