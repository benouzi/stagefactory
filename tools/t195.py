# 4.82.0 — le cercle de pont, tel que les catalogues le proposent (demande de Benjamin du 2.12.2026 : « on n'invente pas des objets non existants, il faut se référer au catalogue des marques »).
#  1. les données (truss-data.js) : séries connues, pièces qui ferment le cercle, tableau des charges Prolyte H30V, règle de découpe (pair, 5 m au plus, 3 à 4 m conseillés) ;
#  2. dans la page : poser depuis la bibliothèque, la fenêtre, la règle dite pour un cercle à la découpe, les charges du catalogue, le poids « inconnu » (fenêtre, inspecteur, matériel),
#     rien hors catalogue, annuler, la 3D (moteurs, tours, la hauteur suivie), ce qui est accroché, le plan, enregistrer et rouvrir, supprimer, dupliquer, la fenêtre des structures.
import sys, os, json, subprocess; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else '', flush=True); ok=ok and bool(c)
JS=r"""
import * as C from '%s/sceno-core.js'; import * as T from '%s/truss-data.js';
T.extendTruss(C); const R={};
R.series=T.CIRCLES.map(c=>[c.series,!!C.seriesOf(c.series),!!c.source,c.suspensions]);
R.items=T.CIRCLES.flatMap(c=>c.items.map(i=>({s:c.series,...i})));
R.h30=T.CIRCLES.find(c=>c.series==='prolyte-h30v').loads;
R.autres=T.CIRCLES.filter(c=>c.series!=='prolyte-h30v').map(c=>c.loads);
R.cuts={}; for(const d of [2000,4000,6000,8000,10000,12000,14000]) R.cuts[d]=T.circleCuts(d);
R.rule=T.CIRCLE_RULE; R.note=T.CIRCLE_LOAD_NOTE;
console.log(JSON.stringify(R));
""" % (APP,APP)
r=subprocess.run(['node','--input-type=module','-e',JS],capture_output=True,text=True)
if r.returncode: print(r.stderr[-1500:])
R=json.loads(r.stdout) if r.returncode==0 else {}
chk('les données se chargent hors de la page', bool(R))
if R:
    chk('chaque gamme de cercle est une gamme de la bibliothèque, avec sa source', all(s[1] and s[2] for s in R['series']), R['series'])
    chk('points de suspension : seulement 3, 4, 6, 8 ou 10', all(set(s[3])<=set([3,4,6,8,10]) and len(s[3])>=3 for s in R['series']), R['series'])
    pc=[i for i in R['items'] if i['mode']=='pieces']; dc=[i for i in R['items'] if i['mode']=='decoupe']
    chk('un cercle en pièces ferme : angle × nombre = 360°, avec une référence', len(pc)>=10 and all(abs(i['segDeg']*i['cuts']-360)<1e-6 and i.get('code') for i in pc), [i for i in pc if abs(i['segDeg']*i['cuts']-360)>1e-6])
    chk('aucun poids estimé : le poids est une valeur ou inconnu', all(i.get('kg') is None or i['kg']>0 for i in R['items']))
    chk('les cercles à la découpe sont ceux du tableau Prolyte (4 à 14 m)', sorted(i['dMm'] for i in dc)==[4000,6000,8000,10000,12000,14000], [i['dMm'] for i in dc])
    L=R['h30']; chk('charges H30V relevées : Ø 6 m sur 4 points = 175 kg/m et 617 kg', L['6000']['4']==[175,617] and L['4000']['3']==[188,575] and L['4000']['10']==[1019,1209], L.get('6000'))
    chk('tableau complet (6 diamètres × 5 accroches), valeurs positives', len(L)==6 and all(sorted(v.keys(),key=int)==['3','4','6','8','10'] and all(a>0 and b>0 for a,b in v.values()) for v in L.values()))
    ds=sorted(L.keys(),key=int); chk('cohérence : plus le cercle est grand, moins il porte ; plus il a de points, plus il porte', all(L[ds[i]][p][0]>L[ds[i+1]][p][0] for i in range(5) for p in ['3','4','6','8','10']) and all(L[d]['3'][0]<L[d]['4'][0]<L[d]['6'][0]<L[d]['8'][0]<L[d]['10'][0] for d in ds))
    chk('aucune charge inventée pour les autres gammes', all(x is None for x in R['autres']), R['autres'])
    cu=R['cuts']; chk('découpe : nombre pair, segments de 1 à 5 m', all(c['cuts']%2==0 and 1000<=c['segMm']<=5000 for v in cu.values() for c in v) and all(len(v)>=1 for v in cu.values()))
    chk('découpe conseillée : segments de 3 à 4 m', all(c['reco']==(3000<=c['segMm']<=4000) for v in cu.values() for c in v) and [c['cuts'] for c in cu['6000'] if c['reco']]==[6], cu['6000'])
    chk('la règle du fabricant est écrite', R['rule']['maxSegMm']==5000 and 'pair' in R['rule']['text'] and '5 m' in R['rule']['text'] and 'Eurocode' in R['note'])

HIT="(p)=>({point:{x:p[0],y:p[1],z:p[2]},object:{userData:{}}})"
SETW="([k,v])=>{const e=document.querySelector('#cercWin [data-cerc=\"'+k+'\"]');if(!e)return false;e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}));return true}"
TXT="(s)=>{const e=document.querySelector(s);return e?e.textContent:null}"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,950); ev=pg.evaluate; pg.wait_for_function('window.DOCK && window.PLAN && STAGE.CERC')
    ev("STAGE.loadShow({name:'Cercle',objs:[]})"); pg.wait_for_timeout(300)
    # A. poser depuis la bibliothèque
    chk('le cercle est dans la bibliothèque, rayon Structure', ev("STAGE.LIB.filter(t=>t.kind==='circtruss').map(t=>t.cat+'|'+t.id)")==['str|cercle-pont'])
    ev("(h)=>{STAGE.place('cercle-pont',(%s)(h))}" % HIT,[0,0,-3]); pg.wait_for_timeout(300)
    o=ev("STAGE.S.objs[0]"); cid=o['id']
    chk('posé : le cercle standard du catalogue (H30V Ø 4 m, 4 éléments H30V-R200-4), à 4 m, sans accroche héritée', o['circ']=={'series':'prolyte-h30v','dMm':4000,'mode':'pieces','code':'H30V-R200-4','segDeg':90,'cuts':4,'pts':4,'on':'moteurs'} and o['pos']==[0,4,-3] and not o.get('hang'), o)
    chk('sa fenêtre s\'ouvre', ev("getComputedStyle(document.querySelector('#cercWin')).display")=='block' and ev("STAGE.CERC.cur")==cid)
    chk('cercle en pièces : pas de règle de découpe, pas de choix de découpe', ev("!document.querySelector('#cercRegle') && !document.querySelector('#cercWin [data-cerc=cuts]')"))
    chk('poids inconnu dit dans la fenêtre, rien d\'estimé', 'inconnu' in (ev(TXT,'#cercInfo') or ''), ev(TXT,'#cercInfo'))
    chk('charges du catalogue : Ø 4 m sur 4 points = 305 kg/m et 757 kg', '305 kg/m' in ev(TXT,'#cercCharges') and '757 kg' in ev(TXT,'#cercCharges'), ev(TXT,'#cercCharges'))
    # B. à la découpe : la règle est dite
    items=ev("[...document.querySelectorAll('#cercWin [data-cerc=item] option')].map(o=>[o.value,o.textContent])")
    chk('la liste ne propose que les cercles du catalogue', len(items)==7 and items[0][1].startswith('Ø 4 m — 4 éléments de 90°') and all('à la découpe' in i[1] for i in items[1:]), items)
    ev(SETW,['item','decoupe|6000|']); pg.wait_for_timeout(150)
    chk('cercle à la découpe : la règle Prolyte s\'affiche', (lambda t: bool(t) and 'commande' in t and '5 m' in t and 'pair' in t)(ev(TXT,'#cercRegle')), ev(TXT,'#cercRegle'))
    cuts=ev("[...document.querySelectorAll('#cercWin [data-cerc=cuts] option')].map(o=>[+o.value,o.textContent,o.selected])")
    chk('découpes proposées : paires, 5 m au plus ; la conseillée est prise d\'office', all(c[0]%2==0 for c in cuts) and cuts[0][0]==4 and [c[0] for c in cuts if c[2]]==[6] and '(conseillé)' in [c[1] for c in cuts if c[0]==6][0] and '(conseillé)' not in cuts[0][1], cuts)
    chk('charges : Ø 6 m sur 4 points = 175 kg/m et 617 kg', '175 kg/m' in ev(TXT,'#cercCharges') and '617 kg' in ev(TXT,'#cercCharges'))
    ev(SETW,['pts','8']); pg.wait_for_timeout(150)
    chk('charges : Ø 6 m sur 8 points = 498 kg/m et 1041 kg', '498 kg/m' in ev(TXT,'#cercCharges') and '1041 kg' in ev(TXT,'#cercCharges') and ev("STAGE.S.objs[0].circ.pts")==8, ev(TXT,'#cercCharges'))
    chk('les conditions du tableau sont rappelées', 'régulièrement espacés' in ev(TXT,'#cercCharges') and 'Eurocode' in ev(TXT,'#cercCharges'))
    # C. annuler : une étape par réglage
    ev("STAGE.undo()"); pg.wait_for_timeout(200); chk('annuler : retour à 4 points', ev("STAGE.S.objs[0].circ.pts")==4 and ev("STAGE.S.objs[0].circ.dMm")==6000)
    ev("STAGE.undo()"); pg.wait_for_timeout(200); chk('annuler encore : retour au cercle de 4 m en pièces', ev("STAGE.S.objs[0].circ.code")=='H30V-R200-4')
    ev("STAGE.redo()"); ev("STAGE.redo()"); pg.wait_for_timeout(300); chk('rétablir : Ø 6 m à la découpe, 8 points ; la fenêtre suit', ev("JSON.stringify([STAGE.S.objs[0].circ.dMm,STAGE.S.objs[0].circ.mode,STAGE.S.objs[0].circ.pts])")=='[6000,"decoupe",8]')
    pg.wait_for_timeout(1100); chk('la fenêtre se remet à jour après annuler / rétablir', ev("document.querySelector('#cercWin [data-cerc=pts]').value")=='8')
    # D. rien hors catalogue
    r=ev("(()=>{const o=STAGE.S.objs[0];o.circ.dMm=5555;o.circ.cuts=7;o.circ.pts=5;o.circ.on='lune';const c=STAGE.CERC.cfg(o);return [c.dMm,c.cuts,c.pts,c.on,c.mode]})()")
    chk('un cercle hors catalogue (Ø 5,55 m, 7 segments, 5 points) est ramené à ce qui existe', r[0] in [4000,6000,8000,10000,12000,14000] and r[1]%2==0 and r[2] in [3,4,6,8,10] and r[3]=='moteurs', r)
    r=ev("(()=>{const o=STAGE.S.objs[0];o.circ={series:'marque-inventee',dMm:9000};const c=STAGE.CERC.cfg(o);return [c.series,c.dMm,c.code]})()"); chk('une gamme inconnue revient au cercle standard', r==['prolyte-h30v',4000,'H30V-R200-4'], r)
    # E. autre fabricant : références seulement, charges inconnues
    ev("STAGE.CERC.apply(STAGE.S.objs[0]);STAGE.CERC.draw()"); ev(SETW,['series','global-f34']); pg.wait_for_timeout(150)
    its=ev("[...document.querySelectorAll('#cercWin [data-cerc=item] option')].map(o=>o.textContent)"); pts=ev("[...document.querySelectorAll('#cercWin [data-cerc=pts] option')].map(o=>+o.value)")
    chk('Global Truss F34 : les références du catalogue, 3 à 8 points', any('F34R20-90' in i for i in its) and len(its)==9 and pts==[3,4,6,8], (its,pts))
    chk('charges inconnues dites, rien de calculé à la place', 'inconnues' in ev(TXT,'#cercCharges') and 'kg/m' not in ev(TXT,'#cercCharges'), ev(TXT,'#cercCharges'))
    ev(SETW,['series','prolyte-h30v']); ev(SETW,['item','decoupe|6000|']); ev(SETW,['pts','4']); pg.wait_for_timeout(150)
    # F. la 3D
    N="(id)=>{const r=STAGE.RT.get(id);let oid=0,n=0;r.root.updateMatrixWorld(true);let bb=null;r.head.traverse(m=>{if(!m.isMesh)return;n++;if(m.userData.oid===id)oid++;m.geometry.computeBoundingBox();const q=m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld);bb=bb?bb.union(q):q});return {...r.circ.n,oid,n,y0:Math.round(bb.min.y*100)/100,y1:Math.round(bb.max.y*100)/100,w:Math.round((bb.max.x-bb.min.x)*100)/100}}"
    g=ev(N,cid); chk('3D suspendu : 4 membrures, 6 raccords, 4 moteurs sur leur chaîne', g['rings']==4 and g['plates']==6 and g['motors']==4 and g['legs']==0 and g['rungs']>100 and g['n']==4 and g['oid']==4, g)
    chk('3D : le cercle fait bien 6 m d\'axe (6,29 m hors tout)', 6.2<g['w']<6.5 and 3.95<=g['y0']<=4, g)
    ev(SETW,['on','tours']); pg.wait_for_timeout(200); g=ev(N,cid)
    chk('3D sur tours : 4 tours de 4 montants qui descendent au sol, 4 embases', g['legs']==16 and g['motors']==0 and g['plates']==6 and g['y0']==0 and g['n']==2 and g['oid']==2, g)
    chk('la fenêtre dit la hauteur des tours et que leur poids n\'est pas compté', 'tours de 4,29 m' in ev(TXT,'#cercInfo') and 'non compté' in ev(TXT,'#cercInfo'), ev(TXT,'#cercInfo'))
    ev("STAGE.S.objs[0].pos[1]=6"); pg.wait_for_timeout(400); g2=ev(N,cid)
    chk('monter le cercle (poignée, inspecteur) : les tours suivent sans reconstruire l\'objet', g2['y0']==0 and 6.25<g2['y1']<6.4 and g2['legs']==16 and g2['n']==2 and g2['oid']==2, g2)
    ev(SETW,['h','5']); ev(SETW,['on','moteurs']); pg.wait_for_timeout(200); chk('hauteur saisie dans la fenêtre', ev("STAGE.S.objs[0].pos[1]")==5)
    # G. l'inspecteur
    ev("STAGE.select([%s])" % json.dumps(cid)); pg.wait_for_timeout(200)
    r=ev("(()=>{const b=document.querySelector('[data-a=cerccfg]');const p=b&&b.closest('.pf,.insp,#insp,section,div[id]');const root=b?b.parentElement.parentElement:null;return {btn:!!b,w:!!(root&&root.querySelector('[data-k=w]')),hang:!!(root&&root.querySelector('[data-k=hang]')),txt:root?root.textContent:''}})()")
    chk('inspecteur : poids inconnu, charge du catalogue, bouton de réglage ; pas de poids ni d\'accroche à saisir', r['btn'] and not r['w'] and not r['hang'] and 'inconnu' in r['txt'] and '175 kg/m' in r['txt'], {k:(v if k!='txt' else v[-260:]) for k,v in r.items()})
    ev("document.querySelector('#cercWin [data-c=close]').click()"); chk('la fenêtre se ferme', ev("getComputedStyle(document.querySelector('#cercWin')).display")=='none')
    pg.wait_for_timeout(1100); chk('… et reste fermée', ev("getComputedStyle(document.querySelector('#cercWin')).display")=='none')
    ev("document.querySelector('[data-a=cerccfg]').click()"); chk('le bouton de l\'inspecteur la rouvre', ev("getComputedStyle(document.querySelector('#cercWin')).display")=='block')
    # H. le matériel
    g=ev("STAGE.gearRows()"); row=[x for x in g if 'Cercle' in str(x[1])]
    chk('matériel : le cercle par sa référence, poids inconnu', len(row)==1 and 'Prolyte H30V Ø 6 m, 6 segments — à la découpe' in row[0][1] and row[0][2]==1 and 'inconnu' in row[0], row)
    # I. ce qui est accroché
    lum=ev("STAGE.LIB.find(t=>t.cat==='lum'&&t.w>0).id")
    ev("([id,h])=>{const H=%s;const a=STAGE.place(id,H([3,4.8,-3]),true),b=STAGE.place(id,H([0,4.8,0]),true),c=STAGE.place(id,H([0,4.8,-3]),true),d=STAGE.place(id,H([-3,1,-3]),true);for(const o of [a,b,c,d])o.hang='fixe';a.w=12;b.w=8;c.w=50;d.w=50;STAGE.touch()}" % HIT,[lum,0]); pg.wait_for_timeout(200)
    h=ev("(()=>{const H=STAGE.CERC.hung(STAGE.S.objs[0]);return [H.list.length,H.kg,H.max,H.unk]})()")
    chk('accroché : les deux appareils sur l\'anneau comptent (20 kg), pas celui du centre ni celui du sol', h==[2,20,12,0], h)
    W=lambda mot: (lambda: (pg.wait_for_function("(m)=>{const e=document.querySelector('#cercHung');return e&&e.textContent.includes(m)}",arg=mot,timeout=6000),True)[1])
    try: W('2 objets')()
    except Exception: pass
    t=ev(TXT,'#cercHung'); chk('la fenêtre le dit, et compare au catalogue', '2 objets' in t and '20,0 kg' in t and 'En dessous des valeurs du catalogue' in t, t)
    ev("STAGE.S.objs[1].w=700")
    try: W('Au-dessus')()
    except Exception: pass
    t=ev(TXT,'#cercHung'); chk('une charge ponctuelle au-dessus du catalogue (700 kg pour 617) est signalée', 'Au-dessus des valeurs du catalogue' in t, t)
    ev("STAGE.S.objs[1].w=12")
    # J. le plan
    ev("PLAN.toggle(true)"); pg.wait_for_timeout(700); ev("PLAN.draw&&PLAN.draw()")
    r=ev("(()=>{const o=STAGE.S.objs[0];const a=PLAN.hit(-3*Math.cos(.4),-3-3*Math.sin(.4)),b=PLAN.hit(1.2,-3.9);return [a&&a.id===o.id, !(b&&b.id===o.id)]})()")
    chk('plan : le cercle se prend par son anneau, pas par l\'intérieur', r==[True,True], r)
    px=ev("(()=>{const cv=PLAN.cv||document.querySelector('#planCv,canvas.plan');if(!cv)return -1;const c=cv.getContext('2d'),d=c.getImageData(0,0,cv.width,cv.height).data;let n=0;for(let i=0;i<d.length;i+=4)if(d[i]<90&&d[i+1]<90&&d[i+2]<90&&d[i+3]>200)n++;return n})()")
    chk('plan : quelque chose est dessiné, sans erreur', px>200 and not errs, (px,errs[:2]))
    for vue in ['coupe','face','plan']:
        ev("(v)=>{PLAN.setView(v);PLAN.draw&&PLAN.draw()}",vue); pg.wait_for_timeout(250)
    chk('coupe et face : le cercle se dessine sans erreur', not errs and ev("PLAN.P.view")=='plan', errs[:2])
    # K. enregistrer, rouvrir
    d=ev("STAGE.serialize()"); ev("STAGE.loadShow({name:'Vide',objs:[]})"); pg.wait_for_timeout(200); ev("(d)=>STAGE.loadShow(JSON.parse(d))",d); pg.wait_for_timeout(500)
    o2=ev("STAGE.S.objs.find(o=>o.circ)"); chk('projet rouvert : le cercle revient tel quel', o2 and o2['circ']=={'series':'prolyte-h30v','dMm':6000,'mode':'decoupe','segDeg':60,'cuts':6,'pts':4,'on':'moteurs'} and o2['pos'][1]==5, o2)
    cid=o2['id']; g=ev(N,cid); chk('… et se redessine', g['rings']==4 and g['motors']==4 and 4.95<=g['y0']<=5, g)
    ev("STAGE.loadShow({name:'Vieux',objs:[{id:'x1',type:'cercle-pont',pos:[0,3,-2],circ:{series:'serie-disparue',dMm:1}}]})"); pg.wait_for_timeout(400)
    chk('un fichier au cercle abîmé s\'ouvre quand même, ramené au catalogue', ev("STAGE.CERC.label(STAGE.S.objs[0])")=='Cercle Prolyte H30V Ø 4 m, 4 éléments' and ev("!!STAGE.RT.get('x1')"), ev("STAGE.S.objs[0]"))
    ev("(d)=>STAGE.loadShow(JSON.parse(d))",d); pg.wait_for_timeout(500)
    # L. dupliquer, supprimer
    ev("STAGE.select([%s])" % json.dumps(cid)); ev("document.querySelector('[data-a=dup]').click()"); pg.wait_for_timeout(300)
    r=ev("(()=>{const c=STAGE.S.objs.filter(o=>o.circ);return [c.length,c[0].circ!==c[1].circ,JSON.stringify(c[0].circ)===JSON.stringify(c[1].circ),!!STAGE.RT.get(c[1].id)]})()"); chk('dupliquer : un second cercle, avec ses réglages à lui', r==[2,True,True,True], r)
    g=ev("STAGE.gearRows()"); row=[x for x in g if 'Cercle' in str(x[1])]; chk('matériel : deux cercles identiques sur une seule ligne', len(row)==1 and row[0][2]==2, row)
    ev("(()=>{const c=STAGE.S.objs.filter(o=>o.circ)[1];c.circ.cuts=4;STAGE.CERC.apply(c)})()"); g=ev("STAGE.gearRows()"); row=[x for x in g if 'Cercle' in str(x[1])]; chk('… et deux lignes quand la découpe diffère', len(row)==2, row)
    ev("(()=>{const c=STAGE.S.objs.filter(o=>o.circ)[1];STAGE.CERC.open(c.id);STAGE.select([c.id]);STAGE.removeSel()})()")
    try: pg.wait_for_function("getComputedStyle(document.querySelector('#cercWin')).display==='none'",timeout=6000)
    except Exception: pass
    r=ev("[STAGE.S.objs.filter(o=>o.circ).length,STAGE.RT.size===STAGE.S.objs.length,getComputedStyle(document.querySelector('#cercWin')).display,STAGE.CERC.cur]"); chk('supprimer : plus de cercle fantôme, sa fenêtre se ferme', r==[1,True,'none',None], r)
    ev("STAGE.undo()"); pg.wait_for_timeout(300); chk('annuler la suppression le ramène', ev("STAGE.S.objs.filter(o=>o.circ).length")==2 and ev("STAGE.RT.size===STAGE.S.objs.length"))
    # M. la fenêtre des structures
    ev("STAGE.loadShow({name:'Structures',objs:[]})"); pg.wait_for_timeout(300); ev("PONTS.structOpen()"); pg.wait_for_timeout(200)
    bt=ev("[...document.querySelectorAll('#modal [data-pa=scerc]')].map(b=>b.dataset.id+'|'+b.querySelector('b').textContent)"); chk('structures toutes faites : cercle suspendu et cercle sur tours', bt==['moteurs|Cercle suspendu','tours|Cercle sur tours'], bt)
    ev("(()=>{const s=(k,v)=>{const e=document.querySelector('#modal [data-sp=\"'+k+'\"]');e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}));e.dispatchEvent(new Event('input',{bubbles:true}))};s('x',1.5);s('y',4);s('heightMm',5.5)})()"); pg.wait_for_timeout(200)
    ev("document.querySelector('#modal [data-pa=scerc][data-id=tours]').click()"); pg.wait_for_timeout(400)
    o=ev("STAGE.S.objs.find(o=>o.circ)"); chk('posé depuis la fenêtre des structures : sur tours, au centre et à la hauteur saisis', bool(o) and o['circ']['on']=='tours' and o['circ']['code']=='H30V-R200-4' and o['pos']==[1.5,5.5,-4] and ev("document.querySelector('#modal').style.display")=='none' and ev("STAGE.CERC.cur")==o['id'], o)
    ev("STAGE.undo()"); pg.wait_for_timeout(300); chk('une seule étape à annuler', ev("STAGE.S.objs.length")==0)
    ev("PONTS.structOpen()"); pg.wait_for_timeout(200); ev("document.querySelector('#modal [data-pa=stype][data-id=portique]').click()"); pg.wait_for_timeout(150); ev("document.querySelector('#modal [data-pa=sok]').click()"); pg.wait_for_timeout(400)
    chk('les structures d\'avant se posent toujours (portique)', ev("(STAGE.S.sups||[]).filter(s=>s.kind==='truss').length")>=1, ev("(STAGE.S.sups||[]).length"))
    chk('aucune erreur dans la page', not errs, errs[:4]); b.close()
print('TOUT BON' if ok else 'ÉCHECS : voir plus haut'); sys.exit(0 if ok else 1)
