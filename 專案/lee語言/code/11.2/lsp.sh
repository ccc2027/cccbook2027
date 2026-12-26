#!/usr/bin/env bash
# 11.2 2016年語言伺服器到AI作者的工具
# 用 Python 扮演編輯器，和 lee lsp 對話
# 執行：bash 11.2/lsp.sh
# needs: python3

set -euo pipefail
cd "$(dirname "$0")"

line=$(grep -n 'exact h hp' both-editor.lee | cut -d: -f1)
python3 lsp-client.py both-editor.lee $((line - 1)) | grep -v '^```'

# expect: 伺服器：lee 2.4.0
# expect: 錯誤：0 個
# expect: p : Prop
# expect: q : Prop
# expect: hp : p
# expect: h : p → q
# expect: ⊢ q
# expect: 
# expect: p : Prop
# expect: q : Prop
# expect: hp : p
# expect: h : p → q
# expect: ⊢ p
# expect: 
# expect: after:
# expect: no goals
# expect: 第 1 行：type mismatch
# expect: 第 2 行：unknown identifier `lenght`
