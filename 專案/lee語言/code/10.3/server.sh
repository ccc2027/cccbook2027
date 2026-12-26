#!/usr/bin/env bash
# 10.3 1973年Unix管線到網路服務
# 把 HTTP 服務編譯成執行檔，再用 curl 連進去
# 執行：bash 10.3/server.sh
# needs: cc curl

set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

lee build -o "$tmp/server" server.lee 2> /dev/null
"$tmp/server" > "$tmp/log" & 
sleep 1
curl -s --noproxy '*' http://127.0.0.1:18473/hello
curl -s --noproxy '*' http://127.0.0.1:18473/a/b
wait
cat "$tmp/log"

# expect: 你要的是 /hello
# expect: 你要的是 /a/b
# expect: 收到 GET /hello
# expect: 收到 GET /a/b
