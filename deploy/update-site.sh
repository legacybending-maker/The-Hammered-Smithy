#!/bin/sh
# Runs on the web server every few minutes (see deploy/README.md).
# Pulls the latest approved version from GitHub and rebuilds public/.
# If the build fails, the site that is already live stays up unchanged.
set -eu
cd "$(dirname "$0")/.."
git fetch --quiet origin main
git reset --quiet --hard origin/main
python3 build.py > /dev/null
