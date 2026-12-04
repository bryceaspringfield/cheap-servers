#!/bin/bash
set -eo pipefail
R=/home/baspring/projects/independent/cheap_servers
W=$(mktemp -d)
cp -r $R/docs/. $W/
touch $W/.nojekyll
cd $W
git init -q -b gh-pages
git add -A
git commit -qm "Listings $(date '+%F %H:%M')"
git push -qf "$(git -C $R remote get-url origin)" gh-pages
rm -rf $W
P=$(python3 -c "import json;print(json.load(open('$R/docs/data.json'))['pulled'])")
for i in $(seq 120); do
  L=$(curl -s "https://bryceaspringfield.github.io/cheap-servers/data.json?t=$RANDOM" | python3 -c "import json,sys;print(json.load(sys.stdin)['pulled'])" 2>/dev/null)
  [ "$L" = "$P" ] && { echo "live site serves data pulled $P"; exit 0; }
  sleep 5
done
echo "live site still serves $L, expected $P" >&2
exit 1
