#!/usr/bin/env bash
# 11.3 分頁trap與行程隔離
# 在平台模型上跑一個小核心與兩個行程。程式在 rue 專案裡，用 RUE_PATH 找到它
# 執行：bash 11.3/small-kernel.sh
# needs: rue-source

set -euo pipefail
cd "$(dirname "$0")"

ruec run "$RUE_PATH/../tests/run/processes.rue"

# expect: A1AB1B2A32B3A4B4A5AB5B
# expect: stopped: true, A: 5, B: 5
