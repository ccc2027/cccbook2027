#!/usr/bin/env bash
# 6.2 公理商型別與古典邏輯
# 公理騙得過 ruec check，騙不過報告與獨立檢查器
# 執行：bash 06.2/report-axiom.sh

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

ruec check oops.rue
ruec report oops.rue | sed -n '1,3p'
ruec dump --core --all oops.rue > "$tmp/oops.core"
rue-check "$tmp/oops.core" || echo "rue-check 拒絕"
rue-check --allow-axioms oops "$tmp/oops.core" > /dev/null && echo "指名放行才通過"

# expect: ok: 2 declarations
# expect: axioms:
# expect:   oops
# expect: trusted: none
# expect: rue-check: axioms not allowed: oops (use --allow-axioms)
# expect: rue-check 拒絕
# expect: 指名放行才通過
