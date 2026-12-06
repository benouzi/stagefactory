#!/usr/bin/env python3
# Suite d'essais de StageFactory (4.79.1). Lance les essais tools/tNNN.py un par un et dit lesquels tombent.
#
#   python3 tools/suite.py                    toute la suite, dans la disposition panneaux (celle de l'utilisateur)
#   python3 tools/suite.py --part 2/4         le 2e quart (pour répartir sur plusieurs machines)
#   python3 tools/suite.py --only t184,t186   seulement ces essais
#   python3 tools/suite.py --app DOSSIER      sert l'application depuis ce dossier (une copie figée, par exemple)
#   python3 tools/suite.py --part-liste       affiche la liste et sort
#
# Un essai tombe s'il sort avec un code d'erreur, s'il dépasse son délai, ou si sa sortie contient une ligne d'échec (plusieurs anciens essais
# écrivent « ÉCHECS : […] » et sortent quand même à 0). Journaux : un fichier par essai dans le dossier --log (défaut : /tmp/sf-suite).
import sys, os, re, glob, time, subprocess, argparse
ICI = os.path.dirname(os.path.abspath(__file__))
# Essais tenus à part : ils demandent un fichier qui n'est pas dans le dépôt (plans d'une vraie salle, fiches Titan, modèles 3D déposés à la main).
A_PART = {
    't45': 'fiches Titan (.d4) déposées à la main', 't46': 'bibliothèque Titan installée', 't47': 'bibliothèque Titan installée',
    't52': 'plans réels (DXF, DWG, PDF) déposés à la main', 't53': 'plan DXF réel', 't54': 'plans réels et fausse IA',
    't60': 'fiche technique réelle de la salle communale', 't75': 'catalogue complet déposé à la main', 't110': 'modèles 3D déposés à la main', 't112': 'fausse bibliothèque NDI à compiler',
    't142': 'ombres : il attend 144 ombres, or leur nombre est fixe depuis le 30.11 (vitesse du mode spectacle, confirmée par Benjamin le 1.12) — à réécrire',
}
ECRAN = {'t158', 't168', 't187'}                                    # fenêtre installée (Electron) : demandent un écran, donc xvfb-run
# 4.79.1 : une ligne « !!  … » (la marque d'échec des anciens essais), « ECHECS [ … ] » sans deux-points et « 3 échec(s) » comptent aussi — le 1.12, t148 et t157 annonçaient un échec
# de cette façon et sortaient à 0 : la suite les comptait bons.
ECHEC = re.compile(r'^(ÉCHEC|ECHEC) |(ÉCHECS|ECHECS)\s*:\s*(?!aucun)\S|^(ÉCHECS|ECHECS)\s+\[\s*\S|^!!\s|\b[1-9]\d* échec\(s\)', re.M)
# 4.105 : un essai qui sort à 0 en disant « fichier … d'essai absent » n'a PAS tourné. Le 6.12, t146 et t156 étaient comptés bons ainsi (le dossier /home/claude/gd avait disparu de l'atelier) : désormais « SAUTÉ », et la suite sort en erreur.
SAUTE = re.compile(r"d'essai absent", re.M)
def cle(f): return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', os.path.basename(f))]
def liste(): return sorted(glob.glob(os.path.join(ICI, 't[0-9]*.py')), key=cle)
def nom(f): return re.match(r'(t\d+)', os.path.basename(f)).group(1)
def main():
    a = argparse.ArgumentParser(); a.add_argument('--part', default=''); a.add_argument('--only', default=''); a.add_argument('--app', default=''); a.add_argument('--log', default='/tmp/sf-suite')
    a.add_argument('--delai', type=int, default=420); a.add_argument('--avec-a-part', action='store_true'); a.add_argument('--part-liste', action='store_true'); o = a.parse_args()
    T = [f for f in liste() if o.avec_a_part or nom(f) not in A_PART]
    if o.only: veut = set(o.only.split(',')); T = [f for f in liste() if nom(f) in veut]
    if o.part: i, n = map(int, o.part.split('/')); T = [f for k, f in enumerate(T) if k % n == i - 1]
    if o.part_liste: print(' '.join(nom(f) for f in T)); return 0
    os.makedirs(o.log, exist_ok=True); env = dict(os.environ)
    if o.app: env['SF_APP'] = o.app
    tombes, sautes, pas, t0 = [], [], [], time.time()
    for f in T:
        n = nom(f); cmd = (['xvfb-run', '-a'] if n in ECRAN else []) + [sys.executable, f]; s = time.time(); sortie = ''
        if n in ECRAN and not os.path.exists(os.environ.get('SF_ELECTRON', '/home/claude/pack/el-src/node_modules/electron/dist/electron')): print(f"sauté {n:5}         (fenêtre installée : Electron pour Linux absent de cette machine)", flush=True); sautes.append(n); continue
        try: r = subprocess.run(cmd, env=env, cwd=os.path.dirname(ICI), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=o.delai); sortie = r.stdout.decode('utf-8', 'replace'); code = r.returncode
        except subprocess.TimeoutExpired as e: sortie = (e.stdout or b'').decode('utf-8', 'replace') + '\n(délai dépassé)'; code = 124
        open(os.path.join(o.log, n + '.log'), 'w', encoding='utf-8').write(sortie)
        bon = code == 0 and not ECHEC.search(sortie); der = (sortie.strip().splitlines() or [''])[-1][:110]; saute = bon and SAUTE.search(sortie)
        print(f"{'SAUTÉ' if saute else 'ok   ' if bon else 'TOMBE'} {n:5} {int(time.time() - s):4d} s  {der}", flush=True)
        if saute: pas.append(n)
        elif not bon: tombes.append(n)
    T = [f for f in T if nom(f) not in sautes]
    print(f"\n{len(T) - len(tombes) - len(pas)} essais sur {len(T)} passent, en {int((time.time() - t0) / 60)} min." + (f" Tombent : {' '.join(tombes)}" if tombes else '') + (f" N'ONT PAS TOURNÉ (fichier d'essai absent, en tout ou en partie) : {' '.join(pas)}" if pas else ''))
    if not o.only and not o.avec_a_part: print(f"Tenus à part ({len(A_PART)}) : " + ' ; '.join(f'{k} ({v})' for k, v in A_PART.items()))
    return 1 if tombes or pas else 0
if __name__ == '__main__': sys.exit(main())
