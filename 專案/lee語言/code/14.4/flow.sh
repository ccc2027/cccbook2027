#!/usr/bin/env bash
# 14.4 1985年FPGA到用Lee寫的合成工具leeda
# 紅綠燈從模擬、合成、等價檢查一路走到 FPGA
# 執行：bash 14.4/flow.sh
# needs: leeda yosys nextpnr-ice40 icepack

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

# 在副本裡建置，不動到原來的資料夾
cp -r "$LEE_PROJECTS/leeda" "$tmp/leeda"
cp light.lee "$tmp/"
cd "$tmp"
leeda=leeda/bin/leeda

$leeda sim light.lee
$leeda synth -o net.json light.lee | head -1
$leeda gatesim light.lee
$leeda equiv light.lee
$leeda fpga --asc light.asc --bin light.bin light.lee > fpga.txt
head -1 fpga.txt
[ -s light.bin ] && echo "產生了可以灌進 FPGA 的檔案"
$leeda gatesim ice40 light.lee
$leeda equiv --arch ice40 light.lee

# expect: test lightTest: ok (34 cycles)
# expect: module light: 50 cells
# expect: test lightTest: ok on the netlist (50 cells)
# expect: module light: netlist (50 cells) is equivalent to the RTL (yosys equiv_induct)
# expect: module light: 18 SB_LUT4, 2 SB_CARRY, 2 SB_DFFESR, 4 SB_DFFSR, LUT depth 3
# expect: 產生了可以灌進 FPGA 的檔案
# expect: test lightTest: ok on the iCE40 LUT netlist (18 LUTs)
# expect: module light: iCE40 mapping (18 LUTs) is equivalent to the RTL (yosys equiv_induct)
