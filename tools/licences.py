# Fabrique app/licences.txt : les licences des composants embarqués dans StageFactory (page « À propos → Textes des licences »).
# À relancer quand une dépendance change : python3 tools/licences.py
import os, io
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NM = os.environ.get('SF_NM', '/home/claude/npmx/node_modules'); PACK = os.environ.get('SF_PACK', os.path.join(ROOT, 'pack'))
def lire(p):
    try: return open(p, encoding='utf-8', errors='replace').read().strip()
    except Exception: return None
MIT = '''Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.'''
C = [  # nom, rôle, licence, fichier de licence (ou None), mention de repli
 ('three.js', 'moteur 3D (et les bibliothèques de son dossier examples/jsm/libs : draco, basis, meshopt, rhino3dm, fflate…)', 'MIT', NM + '/three/LICENSE', None),
 ('three-mesh-bvh', 'lancers de rayons rapides', 'MIT', NM + '/three-mesh-bvh/LICENSE', None),
 ('fflate', 'archives zip (projets .sfproj, GDTF, MVR)', 'MIT', NM + '/fflate/LICENSE', None),
 ('PDF.js (pdfjs-dist)', 'lecture des plans PDF', 'Apache-2.0', NM + '/pdfjs-dist/LICENSE', None),
 ('dxf-parser', 'lecture des plans DXF', 'MIT', NM + '/dxf-parser/LICENSE', None),
 ('Dockview', 'panneaux ancrables', 'MIT', ROOT + '/app/vendor/dockview-LICENCE.txt', None),
 ('pdf-lib', 'écriture des PDF (plans, rapports)', 'MIT', None, 'Copyright (c) 2019 Andrew Dillon — https://github.com/Hopding/pdf-lib\n\n' + MIT),
 ('polygon-clipping', 'opérations sur les formes dessinées', 'MIT', None, 'Copyright (c) 2018 Mike Fogel — https://github.com/mfogel/polygon-clipping\n\n' + MIT),
 ('Electron', 'fenêtre de la version installée (Chromium et Node.js : voir aussi le fichier LICENSES.chromium.html fourni avec l\'application)', 'MIT', PACK + '/el-src/node_modules/electron/LICENSE', 'Copyright (c) Electron contributors, Copyright (c) 2013-2020 GitHub Inc.\n\n' + MIT),
 ('Koffi', 'appel de la bibliothèque NDI installée sur l\'ordinateur (version installée)', 'MIT', PACK + '/koffi-src/node_modules/koffi/LICENSE.txt', 'Copyright (c) Niels Martignène — https://koffi.dev\n\n' + MIT),
]
o = io.StringIO()
o.write('STAGEFACTORY — LICENCES DES COMPOSANTS EMBARQUÉS\n=================================================\n\n')
o.write('StageFactory © 2026 Benjamin Ducrot. Version d\'essai fournie telle quelle, sans garantie.\n')
o.write('Le logiciel embarque les composants libres ci-dessous. Chacun reste sous sa propre licence, reproduite plus bas.\n')
o.write('Personnages 3D : modèles MakeHuman, placés sous CC0. Polices Inter et JetBrains Mono : SIL Open Font License 1.1.\n')
o.write('Le lecteur de plans DWG est un module livré à part, dans son propre dossier (plugins/dwg-libredwg) : lui et la bibliothèque LibreDWG\nqu\'il contient sont sous licence GNU GPL version 3 (fichier COPYING de ce dossier). Le retirer : supprimer ce dossier.\n\n')
o.write('Marques : NDI® est une marque déposée de Vizrt NDI AB. Art-Net™ Designed by and Copyright Artistic Licence.\n')
o.write('GDTF et MVR sont des formats ouverts. Les autres noms de logiciels et de matériel appartiennent à leurs propriétaires ;\nStageFactory n\'est affilié à aucun d\'eux.\n\n')
for n, r, l, f, d in C: o.write(f'- {n} ({l}) : {r}\n')
for n, r, l, f, d in C:
    t = (f and lire(f)) or d
    if not t: print('licence introuvable :', n); t = '(texte de licence à compléter)'
    o.write('\n\n' + '-' * 78 + f'\n{n} — licence {l}\n' + '-' * 78 + '\n\n' + t + '\n')
open(os.path.join(ROOT, 'app', 'licences.txt'), 'w', encoding='utf-8').write(o.getvalue()); print('app/licences.txt :', len(o.getvalue()), 'caractères')
