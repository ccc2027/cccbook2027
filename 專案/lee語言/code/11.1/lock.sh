#!/usr/bin/env bash
# 11.1 2016年left-pad事件與版本鎖定
# 發布一個套件、依賴它，再證明鎖定檔讓使用者拿到同一版
# 執行：bash 11.1/lock.sh
# needs: git

set -euo pipefail
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
git_() { git -c user.name=demo -c user.email=demo@example.com -c init.defaultBranch=main "$@"; }

# 作者：建立套件 shapes，標上 v0.1.0
lee new --lib shapes > /dev/null
echo 'def area (w h : Nat) : Nat := w * h' > shapes/src/Lib.lee
(cd shapes && git_ init -q && git_ add -A && git_ commit -qm "first" && git_ tag v0.1.0)

# 使用者：依賴它
lee new app > /dev/null
cd app
lee add shapes --git "file://$tmp/shapes" --tag v0.1.0 2> /dev/null | cut -d: -f1
printf 'import shapes\n\ndef main : IO Unit := IO.println s!"{area 3 4}"\n' > src/Main.lee
lee run
locked=$(sed -n 's/^commit = "\(.*\)"/\1/p' lee.lock)
[ "$locked" = "$(git -C ../shapes rev-parse v0.1.0)" ] && echo "鎖定檔記著 v0.1.0 的提交"

# 作者改了程式，還把標籤偷偷移走
echo 'def area (w h : Nat) : Nat := 0' > ../shapes/src/Lib.lee
(cd ../shapes && git_ commit -qam "oops" && git_ tag -f v0.1.0 > /dev/null)

# 使用者重新建置：不受影響
lee clean > /dev/null
lee run

# expect: added `shapes`
# expect: 12
# expect: 鎖定檔記著 v0.1.0 的提交
# expect: 12
