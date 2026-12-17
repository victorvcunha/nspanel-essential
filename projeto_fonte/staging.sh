#!/bin/bash
# Copia a fonte para uma pasta com as fontes (.zi) repostas, para simular
set -euo pipefail
SRC="$1"; ST="$2"; HMI=/home/claude/nsp/NSPanel-Easy/hmi
rm -rf "$ST"; mkdir -p "$ST"; cp -R "$SRC/." "$ST/"
declare -A FB
while read -r h p; do FB[$h]=$p; done < <(sha256sum $HMI/dev/fonts/*.zi)
while read -r h p; do mkdir -p "$(dirname "$ST/$p")"; cp "${FB[$h]}" "$ST/$p"; done < "$ST/fonts.sha256"
rm "$ST/fonts.sha256"
