#!/bin/bash
PV="$1"; ID="$2"; B="${3:-6000}"
HS=${CHROMIUM_PATH:-$HOME/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell}
"$HS" --no-sandbox --disable-gpu-sandbox --use-angle=swiftshader --hide-scrollbars \
  --user-data-dir="$PV/prof/$ID" --window-size=1920,1080 --virtual-time-budget=$B \
  --screenshot="$PV/shots/$ID.png" "file://$PV/s-$ID.html" >/dev/null 2>&1
