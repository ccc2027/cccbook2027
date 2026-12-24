#!/usr/bin/env bash
# 9.1 2018年量化型別論與抹除
# 型別與證明抹除之後，剩下的程式
# 執行：bash 09.1/show-ir.sh

set -euo pipefail
cd "$(dirname "$0")"

ruec dump --ir vec-sum.rue | grep -F '(def "Vec.sum"' | sed -E 's/x[0-9]+/x/g'

# expect: (def "Vec.sum" (fun (x x) (case x (() (nat 0)) ((x x x) (app (global "Nat.add") x (app (global "Vec.sum") x x))))))
