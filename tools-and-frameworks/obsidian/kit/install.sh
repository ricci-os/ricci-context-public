#!/bin/bash
# Obsidian kit installer: Matt's Obsidian tooling for agents, on any Mac. Read ../README.md first
# (tools-and-frameworks/obsidian/ in github.com/ricci-os/ricci-context-public). Safe to re-run: identical files
# are skipped and a file you've changed is never overwritten.
#
#   bash install.sh                    tools → ~/ricci-os/bin, launchd com.ricci.obs-bridge (127.0.0.1:8788)
#   bash install.sh --vault <path>     also give that vault Matt's settings (only files it doesn't have yet)
#
# Source of the kit: this repo. The live copies run from ~/ricci-os/bin.
set -euo pipefail
KIT="$(cd "$(dirname "$0")" && pwd)"
BIN="$HOME/ricci-os/bin"        # same path on every machine, so the agent briefs port unchanged
mkdir -p "$BIN" "$HOME/ricci-os/logs" "$HOME/Library/LaunchAgents"

for f in obs-open obs-bridge.py vault_links.py; do
  if [ -f "$BIN/$f" ] && cmp -s "$KIT/$f" "$BIN/$f"; then echo "same:      $BIN/$f"; continue; fi
  if [ -f "$BIN/$f" ]; then echo "DIFFERS, kept yours: $BIN/$f   (compare: diff '$KIT/$f' '$BIN/$f')"; continue; fi
  cp "$KIT/$f" "$BIN/$f"; chmod +x "$BIN/$f"; echo "installed: $BIN/$f"
done

PL="$HOME/Library/LaunchAgents/com.ricci.obs-bridge.plist"
sed "s#__HOME__#$HOME#g" "$KIT/com.ricci.obs-bridge.plist.template" > "$PL.new"
if [ -f "$PL" ] && cmp -s "$PL" "$PL.new"; then
  rm "$PL.new"; echo "same:      $PL"
else
  mv "$PL.new" "$PL"
  launchctl bootout "gui/$(id -u)/com.ricci.obs-bridge" 2>/dev/null || true
  launchctl bootstrap "gui/$(id -u)" "$PL"; echo "loaded:    launchd com.ricci.obs-bridge"
fi

while [ $# -gt 0 ]; do
  case "$1" in
    --vault)
      V="$2"; shift 2; mkdir -p "$V/.obsidian"
      for s in "$KIT"/settings/*.json; do
        t="$V/.obsidian/$(basename "$s")"
        if [ -f "$t" ]; then echo "kept:      $t (exists; compare with $s)"; else cp "$s" "$t"; echo "settings:  $t"; fi
      done ;;
    *) echo "unknown argument: $1"; exit 2 ;;
  esac
done

if curl -s --retry 5 --retry-connrefused --retry-delay 1 http://127.0.0.1:8788/health | grep -q ok; then
  echo "obs-bridge: ok"
else
  echo "obs-bridge NOT answering: see ~/ricci-os/logs/obs-bridge.log"; exit 1
fi
command -v obsidian >/dev/null || echo "Obsidian CLI not on PATH yet: Settings → General → Advanced → Command line interface"
