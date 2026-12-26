#!/usr/bin/env bash
# 15.4 2012年AlexNet到張量編譯器
# 把磁帶編譯成 C 程式並執行，產生的檔案放在暫存資料夾
# 執行：bash 15.4/c-backend.sh
# needs: leeai clang

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
export LEE_PATH="$LEE_PROJECTS/leeai/src"

lee run c-backend.lee "$tmp/tape" | grep -v "^$"

# expect: static void n8(void) {
# expect:   double *restrict o = B[8];
# expect:   const double *restrict a0 = B[7];
# expect:   for (long g = 0; g < 32L; g++) {
# expect:     double x = a0[g];
# expect:     o[g] = (x * x);
# expect:   }
# expect: }
# expect: 和直譯器逐位元相同：true
