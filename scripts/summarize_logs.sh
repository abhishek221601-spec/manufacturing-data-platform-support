#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
awk 'NF==4 {n[$2 "/" $3 "/" $4]++} END {for (k in n) print n[k], k}' ../data/exceptions.log | sort -nr
