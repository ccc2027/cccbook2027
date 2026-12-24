#!/usr/bin/env bash
# 8.3 1994年Pentium除法錯誤與位元向量證明
# z3 說「對」的事，會以具名公理留在報告裡
# 執行：bash 08.3/smt-axiom.sh
# needs: z3

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

leec report smt.lee | sed -n '1,2p'
leec dump --core --all smt.lee > "$tmp/smt.core"
lee-check "$tmp/smt.core" || echo "lee-check 拒絕"

# expect: axioms:
# expect:   sq.smt_0
# expect: lee-check: axioms not allowed: sq.smt_0 (use --allow-axioms)
# expect: lee-check 拒絕
