#!/usr/bin/env bash
# 10.3 unsafe與C函數介面
# 列出這個檔案要求讀者相信的東西
# 執行：bash 10.3/report-trust.sh

set -euo pipefail
cd "$(dirname "$0")"

ruec report round-trip.rue | sed -n '1,7p'

# expect: axioms: none
# expect: trusted:
# expect:   roundTrip
# expect: unsafe:
# expect:   Raw.alloc
# expect:   Raw.free
# expect:   Raw.load64
