#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
python3 -I 10_benchmarks/code/passmark.py
python3 -I 20_listings/code/ebay_browse.py
python3 -I 30_site/code/build.py
python3 -I 40_value/code/qwen_value.py || true
python3 -I 30_site/code/build.py
