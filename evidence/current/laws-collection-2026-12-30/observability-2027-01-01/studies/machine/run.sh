#!/bin/sh
set -eu
cd "$(dirname "$0")"
b=$(mktemp -d)
trap 'rm -rf "$b"' EXIT
compiler=${CXX:-c++}
"$compiler" -O3 -std=c++17 -Wall -Wextra -pedantic test.cpp -o "$b/test"
"$compiler" -O3 -std=c++17 -Wall -Wextra -pedantic replay.cpp -o "$b/replay"
"$b/replay" > trace.csv
if "$b/replay" 5754 9203 2>/dev/null; then exit 1; fi
python3 route.py > route.json
"$b/test" > results.json
cat results.json route.json
