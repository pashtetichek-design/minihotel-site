#!/bin/bash
# Rebuild the whole site into ./site (Ukrainian at /, Russian at /ru/) and run the safety checks.
set -euo pipefail
cd "$(dirname "$0")"
python3 -I src/build2.py inputs/html inputs/img site news/news.json src/fonts src/php src/site.js src/razd.webp src/lapki.webp
python3 -I src/ru.py site src/ua_strings.json news/news.json
python3 -I tools/check.py site
