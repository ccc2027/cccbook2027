#!/usr/bin/env bash
# 9.2 用Lee寫的後端
# 同一個程式：虛擬機與執行檔的結果相同
# 執行：bash 09.2/native.sh
# needs: cc

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

leec dump --ir twice.lee | grep -F '(def "len"' | sed -E 's/x[0-9]+/x/g'
leec run twice.lee
leec build -o "$tmp/twice" twice.lee
"$tmp/twice"

# expect: (def "len" (fun (x) (case x (() (nat 0)) ((x x) (app (global "Nat.add") (app (global "len") x) (nat 1))))))
# expect: 6
# expect: 6
