#!/usr/bin/env bash
# 13.4 2026年用Lee寫的作業系統leeos
# 建置 leeos，用 QEMU 開機，在 shell 裡打幾行字
# 執行：bash 13.4/shell.sh
# 交叉編譯器要附 newlib；名稱不同時，用環境變數 LEE_TARGET_CC 指定
# needs: leeos riscv-newlib qemu-system-riscv64 xxd perl

set -euo pipefail
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

# 在副本裡建置，不動到原來的資料夾
cp -r "$LEE_PROJECTS/leeos" "$tmp/leeos"
cd "$tmp/leeos"
tools/qemu-test.sh qemu/shell.lee > "$tmp/log" || { cat "$tmp/log"; exit 1; }

grep -v "^[a-z0-9]* *[0-9]*$" build/qemu/shell.txt    # 不印檔案大小，它會隨編譯器改變

# expect: leeos: booting
# expect: leeos: disk with 6 files
# expect: leeos shell (help for commands)
# expect: $ ls
# expect: readme.txt      71
# expect: $ cat readme.txt
# expect: leeos: an operating system in Lee
# expect: this file comes from the virtio disk
# expect: $ hello
# expect: hello from user mode, in Lee
# expect: fib 20 = 6765
# expect: sum of squares below 20000 = 2666466670000
# expect: $ cat readme.txt nosuch
# expect: leeos: an operating system in Lee
# expect: this file comes from the virtio disk
# expect: cat: nosuch: no such file
# expect: $ exit42
# expect: exit42: pid 3
# expect: sh: exit42: exit 42
# expect: $ frobnicate
# expect: sh: frobnicate: not found
# expect: $ halt
# expect: leeos: halt
