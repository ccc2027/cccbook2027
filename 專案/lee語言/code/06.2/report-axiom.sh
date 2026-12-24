#!/usr/bin/env bash
# 6.2 公理商型別與古典邏輯
# 公理騙得過 leec check，騙不過報告與獨立檢查器
# 執行：bash 06.2/report-axiom.sh

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

leec check oops.lee
leec report oops.lee | sed -n '1,3p'
leec dump --core --all oops.lee > "$tmp/oops.core"
lee-check "$tmp/oops.core" || echo "lee-check 拒絕"
lee-check --allow-axioms oops "$tmp/oops.core" > /dev/null && echo "指名放行才通過"

# expect: ok: 2 declarations
# expect: axioms:
# expect:   oops
# expect: trusted: none
# expect: lee-check: axioms not allowed: oops (use --allow-axioms)
# expect: lee-check 拒絕
# expect: 指名放行才通過
