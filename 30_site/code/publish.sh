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
