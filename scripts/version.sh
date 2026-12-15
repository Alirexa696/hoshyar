#!/usr/bin/env bash
# A three-part VERSION (e.g. 1.0.4) is used as written; the workflow raises it after each successful build.
# A two-part VERSION (e.g. 1.1) gets the build number as its third part.
set -euo pipefail
v="$(tr -d '[:space:]' < "$(dirname "$0")/../VERSION")"
[[ "$v" =~ ^[0-9]+\.[0-9]+$ ]] && v="$v.${VERSION_CODE:-1}"
echo "$v"
