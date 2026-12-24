#!/usr/bin/env bash
# 14.2 把四條定理接成一條
# 還沒證明的環節先寫成公理，報告會列出來
# 執行：bash 14.2/report-axiom.sh

set -euo pipefail
cd "$(dirname "$0")"

leec report axiom.lee

# expect: axioms:
# expect:   backend_ok
# expect: trusted: none
# expect: unsafe: none
# expect: primitives: none
# expect: C functions: none
