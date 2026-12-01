#!/bin/bash
# Version web de StageFactory : le dossier app/ de la version locale (bibliothèques comprises), plus la couche « web » (web.js).
# Un site statique : à déposer tel quel chez n'importe quel hébergeur. Aucune passerelle : pas de DMX, de NDI, ni de dossier de données.
#   SF_ALPHA_URL=https://…  l'adresse où l'on demande l'alpha (bouton « Devenir testeur ») ; vide : un texte de contact à la place
#   SF_INDEX=1              laisser les moteurs de recherche référencer la page (par défaut : non, tant que l'alpha n'est pas annoncée)
set -e
bash /home/claude/local/build.sh > /dev/null
S=/home/claude/local/dist/StageFactory/app; D=/home/claude/local/dist-web/stagefactory-web; rm -rf /home/claude/local/dist-web; mkdir -p $D; cp -r $S/. $D/; cp /home/claude/app/web.js $D/
python3 - "$D/index.html" "${SF_ALPHA_URL:-}" "${SF_INDEX:-}" <<'PY'
import sys, json
p, url, idx = sys.argv[1], sys.argv[2], sys.argv[3]; s = open(p).read()
head = '<meta name="description" content="StageFactory : prépare ton spectacle en 3D — salle, lumière, son, vidéo, structures — et vois le résultat avant le montage. Version web de l\'alpha.">\n' + ('' if idx else '<meta name="robots" content="noindex">\n')
boot = '<script>window.SF_WEB = ' + json.dumps({'url': url, 'contact': 'contacte Benjamin Ducrot'}, ensure_ascii=False) + ';\n/* première visite : la démonstration s\'ouvre, pour avoir quelque chose à voir tout de suite */\ntry { if (!localStorage.getItem("onex.webSeen") && !location.search) location.replace(location.pathname + "?demo"); } catch (e) {}</script>\n<script type="module" src="web.js"></script>\n'
assert '<title>StageFactory</title>' in s and '</head>' in s
s = s.replace('<title>StageFactory</title>', '<title>StageFactory — version web de l\'alpha</title>\n' + head, 1).replace('</head>', boot + '</head>', 1)
open(p, 'w').write(s)
PY
cd /home/claude/local/dist-web && rm -f stagefactory-web.zip && zip -qr stagefactory-web.zip stagefactory-web && du -sh stagefactory-web stagefactory-web.zip
