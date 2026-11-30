#!/bin/sh
# Renders tools/sprites.html in headless Chrome and writes src/sprites.h.
# Needs Google Chrome (or set CHROME to a Chromium binary) and python3.
set -e
cd "$(dirname "$0")/.."
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
TMP="$(mktemp)"
"$CHROME" --headless=new --mute-audio --disable-gpu --virtual-time-budget=10000 \
  --dump-dom "file://$PWD/tools/sprites.html" > "$TMP" 2>/dev/null
python3 - "$TMP" src/sprites.h <<'EOF'
import html, re, sys
dom = open(sys.argv[1], encoding="utf-8").read()
m = re.search(r'<pre id="out">(.*?)</pre>', dom, re.S)
if not m or "SPR_LOGO" not in m.group(1):
    sys.exit("sprite render failed - is Chrome installed?")
open(sys.argv[2], "w", encoding="utf-8").write(html.unescape(m.group(1)))
print("wrote", sys.argv[2])
EOF
rm -f "$TMP"
