#!/usr/bin/env bash
# 13.3 分頁trap與行程隔離
# 在平台模型上跑一個小核心與兩個行程。程式在 lee 專案裡，從姊妹專案的資料夾找到它
# 執行：bash 13.3/small-kernel.sh
# needs: lee-source

set -euo pipefail
cd "$(dirname "$0")"

lee run "$LEE_PROJECTS/lee/tests/run/processes.lee"

# expect: A1AB1B2A32B3A4B4A5AB5B
# expect: stopped: true, A: 5, B: 5
