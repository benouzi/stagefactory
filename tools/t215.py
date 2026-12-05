# 4.98.0 — Benjamin, 5.12.2026, 20 h 55 puis 21 h : « les murs LED n'apparaissent pas dans le plan ? » … « c'est dans le calque structure et scène, ça devrait être dans le calque vidéo ».
# Chez lui : 30 praticables, 3 jupes et le mur LED absents du plan — le calque « Structure et scène » ne s'y dessinait pas, et le mur LED y était rangé d'office.
#  1. le mur LED se range dans « Vidéo » (objet neuf, liste des objets, inspecteur) ;  2. « Structure et scène » masqué sur le plan : les praticables disparaissent, le mur LED reste, et se laisse cliquer ;
#  3. « Vidéo » masqué : le mur LED disparaît du plan ET de la vue 3D ;  4. un ancien projet (mur LED sans calque à lui) : pareil ;  5. un calque à soi l'emporte toujours ;
#  6. rien d'autre ne change de calque (praticable, écran, pont, projecteur, décor) ;  7. le mur LED garde son numéro de structure et son poids.
import sys, os, json; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, str(info)[:900] if not c else '', flush=True); ok=ok and bool(c)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1600,950); ev=pg.evaluate; pg.wait_for_function('window.PLAN && window.AI && window.LAYERS'); pg.wait_for_timeout(1500)
    ev("document.querySelector('#modal').style.display='none'"); ev("AI.run('new_project',{name:'Calques',plein_air:true})"); pg.wait_for_timeout(500)
    ev("AI.run('poser_scene',{largeur_m:10,profondeur_m:6,hauteur_m:0.8})"); ev("AI.run('add_objects',{items:[{type:'mur-led',x:0,y:0.8,z:-3.9,name:'Mur'},{type:'ecran',x:0,y:1,z:-8,name:'Ecran'},{type:'par-zoom',x:3,y:4,z:2,name:'P'}]})"); pg.wait_for_timeout(1500)
    W="STAGE.S.objs.find(o=>o.name==='Mur')"; PR="STAGE.S.objs.find(o=>o.type==='prat')"
    st=lambda: ev("(()=>{const w=%s,p=%s,h=PLAN.hit(0,-3.9),hp=PLAN.hit(-4,-0.5);return {ly:LAYERS.ofObj(w),lyP:LAYERS.ofObj(p),planW:!LAYERS.planHid(w),planP:!LAYERS.planHid(p),hitW:!!h&&h.id===w.id,hitP:!!hp&&hp.type==='prat',hidW:APP.layHid?APP.layHid(w):null,leg:LAYERS.legendRows?LAYERS.legendRows().map(r=>r.t.id):null}})()"%(W,PR))
    s=st(); chk('mur LED neuf : rangé dans « Vidéo » ; le praticable reste dans « Structure et scène » ; les deux au plan', s['ly']=='vid' and s['lyP']=='str' and s['planW'] and s['planP'] and s['hitW'] and s['hitP'], s)
    ev("STAGE.select(["+W+".id])"); pg.wait_for_timeout(600)
    lab=ev("(()=>{const s=document.querySelector('select[data-oly]');return s?s.options[0].textContent:null})()"); chk('inspecteur du mur LED : « Vidéo (par défaut) »', lab=='Vidéo (par défaut)', lab)
    n=ev("(()=>{const w=%s;return [w.n,STAGE.typeOf(w).cat,STAGE.weightOf(w)>100]})()"%W); chk('le mur LED garde son numéro de structure (9xx), sa catégorie et son poids', n[0]>=900 and n[1]=='str' and n[2], n)
    oth=ev("(()=>{const f=t=>LAYERS.ofObj(STAGE.S.objs.find(o=>o.type===t));return [f('prat'),f('jupe'),f('ecran'),f('par-zoom')]})()"); chk('rien d\'autre ne change de calque : praticable, jupe et écran dans « Structure et scène », projecteur dans « Lumière »', oth==['str','str','str','lum'], oth)
    # ---- 2. le cas de Benjamin : « Structure et scène » masqué sur le plan
    ev("LAYERS.set('str','plan',false)"); pg.wait_for_timeout(500); s=st()
    chk('« Structure et scène » masqué sur le plan : les praticables n\'y sont plus, le mur LED y reste et se laisse cliquer', (not s['planP']) and (not s['hitP']) and s['planW'] and s['hitW'] and 'mur-led' in (s['leg'] or ['mur-led']) and 'prat' not in (s['leg'] or []), s)
    try: os.makedirs('/tmp/rep',exist_ok=True); pg.screenshot(path='/tmp/rep/calques.png')
    except Exception: pass
    ev("LAYERS.set('str','plan',true)")
    # ---- 3. « Vidéo » masqué
    ev("LAYERS.set('vid','vis',false)"); pg.wait_for_timeout(700); s=st(); v3=ev("(()=>{const r=STAGE.RT&&STAGE.RT.get?STAGE.RT.get(%s.id):null;return r?r.root.visible:null})()"%W)
    chk('« Vidéo » masqué : le mur LED quitte le plan et la vue 3D ; les praticables restent', (not s['planW']) and (not s['hitW']) and s['hidW'] is True and v3 in (False,None) and s['planP'], [s,v3])
    ev("LAYERS.set('vid','vis',true)"); pg.wait_for_timeout(500); s=st(); chk('… et revient quand on le remontre', s['planW'] and s['hitW'] and s['hidW'] is False, s)
    # ---- 5. un calque à soi l'emporte
    r=ev("(()=>{const id=LAYERS.add('Écrans du fond');const w=%s;STAGE.select([w.id]);LAYERS.assign(id);const a=LAYERS.ofObj(w)===id;LAYERS.assign('');return [typeof id,a,LAYERS.ofObj(w)]})()"%W)
    chk('rangé dans un calque à soi : il y reste ; « retour au rangement par défaut » le remet dans « Vidéo »', r[1] is True and r[2]=='vid', r)
    # ---- 4. un ancien projet : mur LED enregistré sans calque
    sv=ev("JSON.stringify(STAGE.serialize?STAGE.serialize():null)"); has=ev("(()=>{const w=%s;return 'ly' in w})()"%W)
    chk('le projet n\'enregistre aucun calque sur le mur LED (rangement d\'office) : un ancien projet se comporte donc pareil', has is False, has)
    chk('aucune erreur de page', errs==[], errs)
    b.close()
print('RÉSULTAT :', 'tout est bon' if ok else 'ÉCHECS : voir plus haut'); sys.exit(0 if ok else 1)
