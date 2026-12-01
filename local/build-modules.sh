#!/bin/bash
# Modules fournis à part de StageFactory (4.79). Chacun devient un dossier prêt à déposer dans le dossier des modules, et une archive .zip.
# Le lecteur DWG embarque LibreDWG (GPL-3.0) : il est distribué séparément du logiciel, sous cette licence, avec son texte (COPYING).
set -e
ICI="$(cd "$(dirname "$0")" && pwd)"; SRC="$(dirname "$ICI")/modules"; NM="${SF_NM:-/home/claude/npmx/node_modules}"; OUT="${SF_MODULES_OUT:-$ICI/dist-modules}"
rm -rf "$OUT"; mkdir -p "$OUT"
M=dwg-libredwg; V=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['version'])" "$SRC/$M/plugin.json")
mkdir -p "$OUT/$M/dist" "$OUT/$M/wasm"; cp "$SRC/$M"/{plugin.json,index.js,LISEZMOI.md,COPYING} "$OUT/$M/"
cp "$NM/@mlightcad/libredwg-web/dist/libredwg-web.js" "$OUT/$M/dist/"; cp "$NM/@mlightcad/libredwg-web/wasm/libredwg-web.js" "$NM/@mlightcad/libredwg-web/wasm/libredwg-web.wasm" "$OUT/$M/wasm/"
(cd "$OUT" && zip -qr "module-$M-$V.zip" "$M")
echo "module $M $V : $(du -sh "$OUT/$M" | cut -f1), archive $(du -h "$OUT/module-$M-$V.zip" | cut -f1) → $OUT/module-$M-$V.zip"
