#!/bin/bash
# Prépare une machine neuve (GitHub Actions, ou un autre poste Linux) pour fabriquer et essayer StageFactory.
# Les scripts et les essais attendent le dépôt sous /home/claude (app, local, tools, pack) et les bibliothèques dans /home/claude/npmx :
# on pose des liens, on n'a pas à réécrire 140 essais.   bash local/ci.sh layout | deps | deps-pack
set -e
R="$(cd "$(dirname "$0")/.." && pwd)"
case "$1" in
  layout)
    sudo mkdir -p /home/claude && sudo chown "$(id -u):$(id -g)" /home/claude
    for d in app local tools pack docs modules; do [ -e "/home/claude/$d" ] || ln -s "$R/$d" "/home/claude/$d"; done
    [ -e /home/claude/stagefactory ] || ln -s "$R" /home/claude/stagefactory
    mkdir -p /home/claude/shots /home/claude/npmx ;;
  deps)
    cp "$R/tools/npmx-package.json" /home/claude/npmx/package.json; cp "$R/tools/npmx-package-lock.json" /home/claude/npmx/package-lock.json
    (cd /home/claude/npmx && npm ci --no-audit --no-fund)
    python3 -m pip install --quiet playwright pillow numpy
    python3 -m playwright install --with-deps chromium
    sudo apt-get install -y --no-install-recommends zip unzip xvfb >/dev/null ;;
  deps-pack)
    sudo apt-get install -y --no-install-recommends nsis zip unzip >/dev/null ;;
  *) echo "usage : bash local/ci.sh layout | deps | deps-pack"; exit 2 ;;
esac
