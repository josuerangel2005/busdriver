#!/usr/bin/env bash
# Builds the manuals (DOCX and PDF) from Markdown. Requires pandoc, LibreOffice and its Python UNO bridge.
set -euo pipefail
cd "$(dirname "$0")"
out="${1:-salida}"
mkdir -p "$out"
docs=()
for name in manual_tecnico manual_usuario; do
  [ -f "$name.md" ] || continue
  pandoc "$name.md" --from markdown --to docx --reference-doc reference.docx \
    --toc --toc-depth 2 -M toc-title=Contenido --resource-path . -o "$out/$name.docx"
  docs+=("$out/$name.docx")
done
python3 convert.py "${docs[@]}"
