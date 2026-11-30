# 4.73 : outils « regler_camera » et « capture_vue » (connecteur). Page seule (sans passerelle) : caméra, cadrage, points de vue, images 3D / plan / coupe / face.
import sys, json, base64, os
sys.path.insert(0, '/home/claude/tools'); os.environ['SF_NOLIVE'] = '1'
from h import *
ok = []; 
def chk(n, c, d=''): ok.append(bool(c)); print(('OK   ' if c else 'ÉCHEC') , n, d)
with sync_playwright() as p:
    b, pg, errs = open_app(p, 1280, 760); ev = pg.evaluate
    pg.wait_for_function("window.AI && window.VIEW3D && window.PLAN && AI.MCPX")
    names = ev("AI.MCPDEFS().map(t => t.name)")
    chk('outils publiés', 'regler_camera' in names and 'capture_vue' in names, len(names))
    chk('capture_vue absent des outils de l\'assistant', ev("!AI.TOOLS.some(t => t.name === 'capture_vue') && AI.TOOLS.some(t => t.name === 'regler_camera')"))
    r = ev("AI.run('regler_camera', {})"); chk('état de la caméra', r.get('ok') and len(r['position']) == 3 and 'points_de_vue' in r, r)
    r = ev("AI.run('regler_camera', { vue: 'face' })"); chk('point de vue tout fait', r['vue'] == 'face' and abs(r['position'][0]) < .01, r)
    r = ev("AI.run('regler_camera', { position: [6, 4, 9], cible: [0, 1.5, -2], champ: 40 })")
    chk('position libre', r['position'] == [6, 4, 9] and r['cible'] == [0, 1.5, -2] and r['champ'] == 40 and r['vue'] == 'libre', r)
    r = ev("AI.run('regler_camera', { position: [1, 2] })"); chk('position mal écrite refusée', 'erreur' in r, r.get('erreur'))
    # cadrage : tous les projecteurs, vus depuis cour à 30°
    r = ev("AI.run('regler_camera', { cadrer: { category: 'lum' }, azimut: 90, elevation: 30, champ: 50 })")
    d = [r['position'][i] - r['cible'][i] for i in range(3)]
    chk('cadrage depuis cour', d[0] > 1 and abs(d[2]) < .05 and d[1] > .5, r)
    inview = ev("""(() => { const T = APP.THREE, P = APP.persp; P.updateMatrixWorld(); let n = 0, k = 0; for (const o of STAGE.S.objs){ if (STAGE.typeOf(o).cat !== 'lum') continue; k++; const v = STAGE.posOf(o).clone().project(P); if (Math.abs(v.x) <= 1 && Math.abs(v.y) <= 1 && v.z < 1) n++; } return [n, k]; })()""")
    chk('projecteurs dans l\'image', inview[1] > 5 and inview[0] >= inview[1] - 12, inview)
    B = ev("APP.venueBounds()"); pz = r['position']
    chk('salle fermée : la caméra reste entre les murs, et le dit', abs(pz[0]) < B['hw'] and B['z0'] < pz[2] < B['z1'] and B['floor'] < pz[1] < B['h'] and 'intérieur' in r.get('note', ''), (pz, r.get('note')))
    r2 = ev("AI.run('regler_camera', { cadrer: { category: 'lum' }, azimut: 90, elevation: 30, champ: 50, dehors: true })"); chk('dehors: true : hors des murs', abs(r2['position'][0]) > B['hw'] and 'note' not in r2, r2['position'])
    r = ev("AI.run('regler_camera', { cadrer: { name: 'zzz-introuvable' } })"); chk('cadrage sans objet : message', 'erreur' in r, r.get('erreur'))
    r = ev("AI.run('regler_camera', { tout: true, azimut: 20, elevation: 25 })"); chk('cadrer tout', r.get('ok'), r['position'])
    # points de vue nommés, gardés dans le projet, annulables
    r = ev("AI.run('regler_camera', { enregistrer: 'Ensemble' })"); pos = r['position']
    chk('enregistrer', r['points_de_vue'] == ['Ensemble'] and 'Ensemble' in json.loads(ev("STAGE.serialize()"))['views'], r['points_de_vue'])
    ev("AI.run('regler_camera', { vue: 'back' })")
    r = ev("AI.run('regler_camera', { reprendre: 'Ensemble' })"); chk('reprendre', all(abs(r['position'][i] - pos[i]) < .02 for i in range(3)), r['position'])
    ev("(() => { const d = JSON.parse(STAGE.serialize()); STAGE.loadShow(d, false); })()"); chk('gardé après rechargement du projet', ev("Object.keys(STAGE.S.views)") == ['Ensemble'])
    pg.wait_for_function("[...document.querySelectorAll('#v3Cam optgroup option')].some(o => o.value === 'u:Ensemble')")
    ev("AI.run('regler_camera', { vue: 'back' })"); pg.wait_for_timeout(600); pg.select_option('#v3Cam', 'u:Ensemble'); pg.wait_for_timeout(300); q = ev("APP.persp.position.toArray()")
    chk('liste des points de vue de la barre 3D : le point de vue du projet y est et se reprend', all(abs(q[i] - pos[i]) < .02 for i in range(3)) and ev("document.querySelector('#v3Cam').value") == 'u:Ensemble', q)
    pg.select_option('#v3Cam', 'persp'); pg.wait_for_timeout(200); pg.locator('#v3Cam').screenshot(path=OUT + '/t171-liste.png'); pg.screenshot(path=OUT + '/t171-ecran.png')
    r = ev("AI.run('regler_camera', { reprendre: 'Autre' })"); chk('point de vue inconnu : message', 'erreur' in r)
    r = ev("AI.run('regler_camera', { oublier: 'Ensemble' })"); chk('oublier', r['points_de_vue'] == [], r['points_de_vue'])
    ev("STAGE.undo()"); chk('annulation', ev("Object.keys(STAGE.S.views)") == ['Ensemble'])
    # ---- images
    def shot(args, name):
        r = ev("AI.mcpRun('capture_vue', %s)" % json.dumps(args)); raw = base64.b64decode(r['images'][0]); open(OUT + '/' + name, 'wb').write(raw); return r, raw, json.loads(r['text'])
    ev("AI.run('regler_camera', { vue: 'face' })")
    ev("STAGE.select([STAGE.S.objs[0].id])"); pr0 = ev("APP.renderer.getPixelRatio()"); live0 = ev("!!APP.live"); grid0 = ev("VIEW3D.plane.visible")
    r, raw, t = shot({ 'vue': '3d' }, 't171-3d.jpg')
    chk('image 3D rendue (JPEG)', r.get('__mcp') and raw[:3] == b'\xff\xd8\xff' and t['largeur'] >= 1590 and len(raw) > 20000, (t['largeur'], t['hauteur'], len(raw)))
    chk('état remis : définition, sélection, mode, grille', ev("APP.renderer.getPixelRatio()") == pr0 and ev("STAGE.UI.sel.length") == 1 and ev("!!APP.live") == live0 and ev("VIEW3D.plane.visible") == grid0)
    r, raw2, t = shot({ 'vue': '3d', 'spectacle': True, 'largeur': 1200 }, 't171-3d-spectacle.jpg')
    chk('image éclairée, puis retour à la vue de travail', t['mode_spectacle'] is True and ev("!!APP.live") == live0 and t['largeur'] in (1199, 1200, 1201) and raw2 != raw, t)
    for v in ('plan', 'coupe', 'face'):
        r, rw, t = shot({ 'vue': v, 'largeur': 1400 }, 't171-%s.jpg' % v); chk('image ' + v, t['largeur'] == 1400 and t['hauteur'] == 980 and len(rw) > 15000 and 'echelle' in t, t)
    chk('la vue du plan affiché n\'a pas changé', ev("PLAN.P.view") == 'plan' and not ev("!!PLAN.P.face"))
    r, rw, t = shot({ 'vue': '3d', 'enregistrer': 'essai' }, 't171-x.jpg'); chk('enregistrer sans dossier de données : dit clairement', 'version installée' in t.get('fichier_erreur', '') and 'fichier' not in t, t.get('fichier_erreur')); errs[:] = [x for x in errs if '404' not in x]
    ev("DOCK.view('plan')"); pg.wait_for_function("document.body.classList.contains('planfull')"); e = ev("AI.mcpRun('capture_vue', {}).then(() => '', e => e.message)"); ev("DOCK.view('split')"); chk('vue 3D masquée : message', 'Plan' in e, e)
    chk('aucune erreur de page', not errs, errs[:3])
    b.close()
print('%d / %d' % (sum(ok), len(ok))); sys.exit(0 if all(ok) else 1)
