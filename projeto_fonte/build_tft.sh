#!/bin/bash
# Compila um projeto nxwright (pasta de fonte) em .tft, repondo as fontes pelo hash.
set -euo pipefail
SRC="$1"; OUT="$2"   # pasta de fonte, arquivo .tft de saída
HMI=/home/claude/nsp/NSPanel-Easy/hmi
NX=/home/claude/nsp/nxvenv/bin/nxwright
FW=$HMI/dev/firmware/nextion-1.68.2-NX4832F035.tft
echo "61d724b6be9c9ac7aaba647ec4c8a928190762599ed53a1a12bb861211b017e7  $FW" | sha256sum -c --quiet
ST=$(mktemp -d); trap 'rm -rf "$ST"' EXIT
cp -R "$SRC/." "$ST/"
declare -A FB
while read -r h p; do FB[$h]=$p; done < <(sha256sum $HMI/dev/fonts/*.zi)
while read -r h p; do mkdir -p "$(dirname "$ST/$p")"; cp "${FB[$h]}" "$ST/$p"; done < "$ST/fonts.sha256"
rm "$ST/fonts.sha256"
"$NX" compile --firmware "$FW" --project-file "${OUT%.tft}.hmi" --no-lock --no-backup --overwrite "$ST" "$OUT" </dev/null
