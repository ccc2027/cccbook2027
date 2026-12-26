#!/usr/bin/env bash
# 3.1 1976年make到lee-new的專案工具
# 用 lee new 造一個專案，再檢查、測試、執行 weather 專案
# 執行：bash 03.1/project.sh

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

(cd "$tmp" && lee new hello && cd hello && lee run && lee test | grep passed | cut -d';' -f1)
cp -r weather "$tmp/weather"; cd "$tmp/weather"
lee check
lee test | grep '^test tests' | sort
lee run
lee fmt --check && echo "格式正確"

# expect: created project `hello`: cd hello && lee run
# expect: Hello from hello!
# expect: test result: ok. 1 passed
# expect: ok: 3 declarations
# expect: test tests/temp.lee ... ok
# expect: test tests/wrong.lee ... ok
# expect: 0°C = 32°F
# expect: 25°C = 77°F
# expect: 100°C = 212°F
# expect: 格式正確
