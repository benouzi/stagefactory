# 4.83.0 — création procédurale des structures (points 4 à 7 validés par Benjamin le 2.12.2026) :
#  1. le calcul (sceno-core.js) : gril à plusieurs travées, pont en U, en carré, en croix, ponts en série ; porte-à-faux d'un portique ; hauteur par pont ;
#  2. la fenêtre : les réglages de chaque structure, poser ;  3. une structure posée se rouvre et se modifie sur place (identité des ponts, charges saisies, appareils accrochés) ;
#  4. elle a pu être déplacée ou copiée entre-temps : elle ne revient pas à sa place d'origine ;  5. répéter en ligne, en cercle, miroir ;  6. un projet d'avant s'ouvre comme avant.
import sys, os, json, subprocess; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else '', flush=True); ok=ok and bool(c)
JS=r"""
import * as C from '%s/sceno-core.js'; const R={}, D=C.DEFAULT_SPEC;
const br=p=>({n:p.supports.length,t:p.towers.length,loose:!!p.loose,s:p.supports.map(s=>({nm:s.name,L:Math.round(Math.hypot(s.b.x-s.a.x,s.b.y-s.a.y)),z:s.zMm,a:s.a,b:s.b,legs:s.points.filter(q=>q.leg).map(q=>q.alongMm),mot:s.points.filter(q=>!q.leg&&q.kind==='hoist').map(q=>q.alongMm)}))});
R.types=C.STRUCTURES.map(s=>s.key); R.opts=C.STRUCT_OPTS;
R.trT=br(C.planStructure({...D,type:'travees',bays:3,mode:'tours'})); R.trM=br(C.planStructure({...D,type:'travees',bays:4,mode:'moteurs'})); R.trClamp=[C.planStructure({...D,type:'travees',bays:99}).supports.length,C.planStructure({...D,type:'travees',bays:0}).supports.length];
R.uT=br(C.planStructure({...D,type:'u',mode:'tours'})); R.uM=br(C.planStructure({...D,type:'u',mode:'moteurs'})); R.cadre=br(C.planStructure({...D,type:'cadre'}));
R.crT=br(C.planStructure({...D,type:'croix',mode:'tours'})); R.crM=br(C.planStructure({...D,type:'croix',mode:'moteurs'}));
R.se=br(C.planStructure({...D,type:'serie',count:3,heights:[4000,5000,6000],y:5000,depthMm:6000})); R.seT=br(C.planStructure({...D,type:'serie',count:2,mode:'tours'}));
R.po=br(C.planStructure({...D,type:'portique',overMm:1000})); R.po0=br(C.planStructure({...D,type:'portique'})); R.poMax=br(C.planStructure({...D,type:'portique',overMm:99000}));
R.rot=br(C.planStructure({...D,type:'portique',overMm:1000,rotDeg:180})); R.avant=[br(C.planStructure({...D,type:'gril'})),br(C.planStructure({...D,type:'suspendu'})),C.planStructure({...D,type:'totems'}).totems.length];
console.log(JSON.stringify(R));
""" % APP
r=subprocess.run(['node','--input-type=module','-e',JS],capture_output=True,text=True)
if r.returncode: print(r.stderr[-1500:])
R=json.loads(r.stdout) if r.returncode==0 else {}
chk('le calcul se charge hors de la page', bool(R))
if R:
    chk('neuf structures toutes faites, chacune avec ses réglages', R['types']==['portique','gril','suspendu','totems','travees','u','cadre','croix','serie'] and set(R['opts'])==set(R['types']), R['types'])
    t=R['trT']; chk('gril à 3 travées sur tours : cadre de 4 ponts + 2 intermédiaires, 4 tours ; les intermédiaires n\'ont pas d\'appui inventé', t['n']==6 and t['t']==4 and [s['L'] for s in t['s']]==[8000,8000,6000,6000,6000,6000] and all(s['legs']==[] and s['mot']==[] for s in t['s'][4:]) and all(len(s['legs'])==2 for s in t['s'][:4]), t)
    chk('… intermédiaires régulièrement espacés', [s['a']['x'] for s in t['s'][4:]]==[-1333,1333], [s['a'] for s in t['s'][4:]])
    t=R['trM']; chk('gril à 4 travées suspendu : 7 ponts, aucun pied, deux moteurs chacun', t['n']==7 and t['t']==0 and all(len(s['mot'])==2 and not s['legs'] for s in t['s']), t)
    chk('travées bornées de 2 à 8', R['trClamp']==[11,5], R['trClamp'])
    chk('pont en U : fond et deux retours, 4 tours ; suspendu : 6 moteurs', R['uT']['n']==3 and R['uT']['t']==4 and [s['nm'].split(' · ')[1] for s in R['uT']['s']]==['lointain','jardin','cour'] and R['uM']['t']==0 and sum(len(s['mot']) for s in R['uM']['s'])==6, R['uT'])
    chk('pont en carré : 4 ponts suspendus, 8 moteurs', R['cadre']['n']==4 and R['cadre']['t']==0 and sum(len(s['mot']) for s in R['cadre']['s'])==8, R['cadre'])
    c=R['crT']; chk('croix : 4 bras qui se rejoignent au centre ; sur 5 tours, ou 2 moteurs par bras', c['n']==4 and c['t']==5 and [s['L'] for s in c['s']]==[4000,4000,3000,3000] and all(any(abs(p['x'])<1 and abs(p['y']-3000)<1 for p in (s['a'],s['b'])) for s in c['s']) and R['crM']['t']==0 and all(len(s['mot'])==2 for s in R['crM']['s']), c)
    s=R['se']; chk('série : 3 ponts indépendants, de la face au lointain, chacun à sa hauteur', s['n']==3 and s['loose'] and [x['z'] for x in s['s']]==[4000,5000,6000] and [x['a']['y'] for x in s['s']]==[2000,5000,8000] and all(len(x['mot'])>=2 for x in s['s']), s)
    chk('série en portiques : 2 tours par pont', R['seT']['t']==4 and all(len(x['legs'])==2 for x in R['seT']['s']), R['seT'])
    chk('portique avec 1 m de porte-à-faux : les tours à 1 m de chaque bout', R['po']['s'][0]['legs']==[1000,7000] and R['po0']['s'][0]['legs']==[0,8000], R['po'])
    chk('porte-à-faux borné (il reste au moins 1 m entre les tours)', R['poMax']['s'][0]['legs']==[3500,4500], R['poMax'])
    chk('pont retourné : les points suivent', R['rot']['s'][0]['legs']==[1000,7000], R['rot'])
    chk('les structures d\'avant ne changent pas', R['avant'][0]['n']==4 and R['avant'][0]['t']==4 and R['avant'][1]['s'][0]['mot']==[1000,3000,5000,7000] and R['avant'][2]==4, R['avant'])

TR="(STAGE.S.sups||[]).filter(s=>s.kind==='truss')"
INFO="()=>%s.map(s=>({id:s.id,nm:s.name,L:Math.round(PONTS.len(s)),z:s.zMm,spid:s.spid,spi:s.spi,st:s.st||'',mx:Math.round((s.a.x+s.b.x)/2),my:Math.round((s.a.y+s.b.y)/2),al:s.allowableKg,pts:(s.points||[]).map(p=>[p.leg?'L':p.kind==='hoist'?'M':'F',p.alongMm,p.capacityKg])}))" % TR
SETM="([k,v])=>{const e=document.querySelector('#modal [data-sp=\"'+k+'\"]');if(!e)return false;e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}));return true}"
PA="(a)=>{const b=document.querySelector('#modal [data-pa=\"'+a+'\"]')||document.querySelector('[data-pa=\"'+a+'\"]');if(b){b.click();return 1}const t=document.createElement('button');t.dataset.pa=a;document.body.appendChild(t);t.click();t.remove();return 2}"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,950); ev=pg.evaluate; pg.wait_for_function('window.DOCK && window.PLAN && window.PONTS && STAGE.CERC')
    new=lambda: (ev("STAGE.loadShow({name:'Structures',objs:[]})"), pg.wait_for_timeout(250))
    new()
    # ---- la fenêtre
    ev("PONTS.structOpen()"); pg.wait_for_timeout(200)
    bt=ev("[...document.querySelectorAll('#modal [data-pa=stype]')].map(b=>b.dataset.id)"); chk('fenêtre : les neuf structures et les deux cercles', bt==['portique','gril','suspendu','totems','travees','u','cadre','croix','serie'] and ev("document.querySelectorAll('#modal [data-pa=scerc]').length")==2, bt)
    ev("document.querySelector('#modal [data-pa=stype][data-id=travees]').click()"); pg.wait_for_timeout(150)
    chk('gril à travées : travées et accroche se règlent', ev("!!document.querySelector('#modal [data-sp=bays]') && !!document.querySelector('#modal [data-sp=mode]') && !document.querySelector('#modal [data-sp=overMm]')"))
    for k,v in [('lengthMm',8),('depthMm',6),('heightMm',5),('x',0),('y',4),('rotDeg',0),('series','prolyte-h30v'),('bays',3)]: ev(SETM,[k,v])
    pg.wait_for_timeout(150); t=ev("document.querySelector('#stSum').textContent"); chk('aperçu : 6 ponts, 4 tours', '6 pont(s)' in t and '4 tours' in t, t)
    ev(SETM,['mode','moteurs']); pg.wait_for_timeout(150); t=ev("document.querySelector('#stSum').textContent"); chk('aperçu suspendu : 12 moteurs, plus de tours', '12 moteurs' in t and 'tours' not in t, t)
    ev(SETM,['mode','tours']); pg.wait_for_timeout(100); ev(PA,'sok'); pg.wait_for_timeout(500)
    I=ev(INFO); st=ev("PONTS.structs().map(s=>[s.name,s.m.length])")
    chk('posé : 6 ponts boulonnés en UNE structure « Gril », avec leurs cotes gardées', len(I)==6 and st==[['Gril',6]] and len(set(x['spid'] for x in I))==1 and I[0]['spid'] and sorted(x['spi'] for x in I)==[0,1,2,3,4,5] and ev("%s.every(s=>s.spec&&s.spec.type==='travees'&&s.spec.bays===3)"%TR), (I,st))
    nd=ev("PONTS.nodes().map(n=>n.ways+(n.tower?'T':'')+(n.tee?'t':''))"); chk('4 angles sur tour et 4 tés pour les ponts intermédiaires', sorted(nd)==['3T']*4+['3t']*4, nd)
    chk('la fenêtre se ferme, la structure est choisie', ev("document.querySelector('#modal').style.display")=='none' and ev("!!PONTS.st"))
    # ---- modifier sur place
    h=ev("PONTS.propHtml()"); chk('inspecteur de la structure : Modifier, Répéter, Miroir', all(k in h for k in ['data-pa="stEdit"','data-pa="stRep"','data-pa="stMir"','Modifier la structure']), h[-600:])
    face=[x for x in I if x['nm']=='Gril · face'][0]; lum=ev("STAGE.LIB.find(t=>t.cat==='lum').id")
    ev("([id,sid])=>{const s=PONTS.byId(sid);s.allowableKg=500;s.houseNo='F1';const o=STAGE.place(id,{point:{x:0,y:0,z:0},object:{userData:{}}},true);PONTS.hangAt(o,sid,-2,-1);STAGE.touch();return o.id}",[lum,face['id']]); pg.wait_for_timeout(200)
    o0=ev("STAGE.S.objs[0]"); chk('un projecteur accroché au pont de face, au quart', o0['hang']=='pont' and o0['sid']==face['id'] and abs(o0['pos'][0]+2)<.01, o0)
    ev("(sid)=>{PONTS.selStruct(PONTS.byId(sid))}",face['id']); ev(PA,'stEdit'); pg.wait_for_timeout(250)
    chk('« Modifier la structure » : la fenêtre rouvre avec ses cotes, sans changer de type', ev("document.querySelector('#modal h1').textContent")=='Modifier la structure' and ev("document.querySelectorAll('#modal [data-pa=stype]').length")==0 and ev("document.querySelector('#modal [data-sp=lengthMm]').value")=='8' and ev("document.querySelector('#modal [data-sp=bays]').value")=='3' and ev("document.querySelector('#modal [data-pa=sok]').textContent")=='Appliquer')
    ev(SETM,['lengthMm',12]); ev(SETM,['bays',2]); ev(SETM,['heightMm',6]); pg.wait_for_timeout(100); ev(PA,'sok'); pg.wait_for_timeout(500)
    J=ev(INFO); f2=[x for x in J if x['nm']=='Gril · face']
    chk('appliqué : 5 ponts (un intermédiaire en moins), 12 m, mêmes ponts qu\'avant', len(J)==5 and len(f2)==1 and f2[0]['id']==face['id'] and f2[0]['L']==12000 and set(x['id'] for x in J)<=set(x['id'] for x in I) and ev("PONTS.structs().length")==1, J)
    chk('la charge admissible saisie est gardée', f2[0]['al']==500 and ev("(id)=>PONTS.byId(id).houseNo",face['id'])=='F1', f2)
    o1=ev("STAGE.S.objs[0]"); chk('le projecteur est resté accroché, à la même proportion du pont, et a suivi la hauteur', o1['hang']=='pont' and o1['sid']==face['id'] and abs(o1['pos'][0]+3)<.02 and abs(o1['pos'][1]-(f2[0]['z']/1000-.03))<.01 and o1['pos'][1]>5.5, o1)
    ev("STAGE.undo()"); pg.wait_for_timeout(400); K=ev(INFO); chk('annuler : une seule étape ramène les 6 ponts de 8 m', len(K)==6 and [x for x in K if x['nm']=='Gril · face'][0]['L']==8000, K)
    ev("STAGE.redo()"); pg.wait_for_timeout(400)
    # ---- déplacée entre-temps : elle ne revient pas à sa place d'origine
    ev("(()=>{for(const s of %s){s.a={x:s.a.x+2000,y:s.a.y+1500};s.b={x:s.b.x+2000,y:s.b.y+1500}}PONTS.sync();})()"%TR); pg.wait_for_timeout(200)
    sp=ev("(id)=>PONTS.specNow(PONTS.byId(id).spid)",face['id']); chk('structure glissée de 2 m et 1,5 m : ses cotes suivent', sp['x']==2000 and sp['y']==5500 and sp['rotDeg']==0 and sp['lengthMm']==12000, sp)
    b4=ev(INFO); ev("(id)=>{PONTS.structApply(PONTS.specNow(PONTS.byId(id).spid),{spid:PONTS.byId(id).spid})}",face['id']); pg.wait_for_timeout(300); a4=ev(INFO)
    chk('… et « Appliquer » sans rien changer ne la bouge pas', sorted((x['id'],x['mx'],x['my']) for x in b4)==sorted((x['id'],x['mx'],x['my']) for x in a4), (b4[0],a4[0]))
    # ---- portique à porte-à-faux, moteurs réglés gardés
    new(); r=ev("PONTS.aiStruct({type:'portique',longueur_m:8,hauteur_m:5,porte_a_faux_m:1,gamme:'prolyte-h30v',lointain_m:3})"); pg.wait_for_timeout(300); I=ev(INFO)
    chk('portique : tours à 1 m de chaque bout', len(I)==1 and [p[:2] for p in I[0]['pts']]==[['L',1000],['L',7000]], I)
    chk('pont seul : « Modifier la structure » dans son inspecteur', 'data-pa="stEdit"' in ev("PONTS.propHtml()"))
    new(); ev("PONTS.aiStruct({type:'suspendu',longueur_m:8,hauteur_m:5,nombre:3,gamme:'prolyte-h30v',lointain_m:3})"); pg.wait_for_timeout(200)
    ev("(()=>{const s=%s[0];s.points[1].capacityKg=500;s.points[1].tag='M2'})()"%TR); sid=ev("%s[0].id"%TR)
    ev("(id)=>{const sp=PONTS.specNow(PONTS.byId(id).spid);sp.lengthMm=10000;PONTS.structApply(sp,{spid:PONTS.byId(id).spid})}",sid); pg.wait_for_timeout(300); I=ev(INFO)
    chk('pont suspendu allongé : les moteurs se replacent, la capacité saisie reste', I[0]['L']==10000 and [p[1] for p in I[0]['pts']]==[1667,5000,8333] and I[0]['pts'][1][2]==500 and ev("%s[0].points[1].tag"%TR)=='M2', I)
    ev("(id)=>{const sp=PONTS.specNow(PONTS.byId(id).spid);sp.count=5;PONTS.structApply(sp,{spid:PONTS.byId(id).spid})}",sid); pg.wait_for_timeout(300); I=ev(INFO); chk('… 5 moteurs au lieu de 3 : répartis de nouveau', len(I[0]['pts'])==5 and I[0]['id']==sid, I)
    # ---- série, hauteur par pont
    new(); ev("PONTS.structOpen()"); pg.wait_for_timeout(150); ev("document.querySelector('#modal [data-pa=stype][data-id=serie]').click()"); pg.wait_for_timeout(150)
    for k,v in [('lengthMm',8),('depthMm',6),('heightMm',5),('count',3),('y',5),('x',0),('rotDeg',0),('series','prolyte-h30v'),('mode','moteurs')]: ev(SETM,[k,v])
    pg.wait_for_timeout(100); chk('série : une hauteur par pont', ev("document.querySelectorAll('#modal [data-sph]').length")==3)
    ev("(()=>{for(const [i,v] of [[0,4],[2,6.5]]){const e=document.querySelector('#modal [data-sph=\"'+i+'\"]');e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}))}})()"); pg.wait_for_timeout(150); ev(PA,'sok'); pg.wait_for_timeout(400); I=ev(INFO)
    chk('posés : Pont 1, 2, 3 à 4 m, 5 m et 6,5 m, trois structures à part, un seul jeu de cotes', [x['nm'] for x in I]==['Pont 1','Pont 2','Pont 3'] and [x['z'] for x in I]==[4000,5000,6500] and [x['my'] for x in I]==[2000,5000,8000] and ev("PONTS.structs().length")==3 and len(set(x['spid'] for x in I))==1 and all(not x['st'] for x in I), I)
    # ---- répéter, miroir
    new(); ev("PONTS.aiStruct({type:'u',longueur_m:6,profondeur_m:4,hauteur_m:5,x_m:5,lointain_m:4,accroche:'moteurs',gamme:'prolyte-h30v'})"); pg.wait_for_timeout(250); I=ev(INFO)
    ev("(id)=>PONTS.selStruct(PONTS.byId(id))",I[0]['id']); ev(PA,'stMir'); pg.wait_for_timeout(200); chk('fenêtre « Copie miroir »', ev("document.querySelector('#modal h1').textContent")=='Copie miroir' and 'Pont en U' in ev("document.querySelector('#modal .sub').textContent"))
    ev(PA,'mirOk'); pg.wait_for_timeout(400); J=ev(INFO); sts=ev("PONTS.structs().map(s=>[s.name,s.m.length])")
    chk('miroir cour / jardin sur l\'axe : un second U en face, structure à part', len(J)==6 and sorted(sts)==[['Pont en U',3],['Pont en U 2',3]] and sorted(x['mx'] for x in J)==sorted([x['mx'] for x in I]+[-x['mx'] for x in I]) and len(set(x['spid'] for x in J))==2, (sts,[(x['nm'],x['mx']) for x in J]))
    cp=[x for x in J if x['nm'].startswith('Pont en U 2')][0]; sp=ev("(id)=>PONTS.specNow(PONTS.byId(id).spid)",cp['id']); chk('la copie se modifie à sa place à elle (x = −5 m)', sp['x']==-5000 and sp['y']==4000, sp)
    ev("(id)=>{const sp=PONTS.specNow(PONTS.byId(id).spid);sp.depthMm=6000;PONTS.structApply(sp,{spid:PONTS.byId(id).spid})}",cp['id']); pg.wait_for_timeout(300); K=ev(INFO)
    chk('… sans toucher l\'original', sorted(x['L'] for x in K if x['nm'].startswith('Pont en U ·'))==[4000,4000,6000] and sorted(x['L'] for x in K if x['nm'].startswith('Pont en U 2'))==[6000,6000,6000], [(x['nm'],x['L']) for x in K])
    ev("STAGE.undo()"); ev("STAGE.undo()"); pg.wait_for_timeout(400); chk('annuler deux fois : retour au seul U', len(ev(INFO))==3)
    new(); ev("PONTS.aiStruct({type:'portique',longueur_m:6,hauteur_m:4,gamme:'prolyte-h30v',lointain_m:2})"); pg.wait_for_timeout(250); I=ev(INFO); ev("(id)=>PONTS.select(id)",I[0]['id'])
    ev(PA,'stRep'); pg.wait_for_timeout(200); chk('fenêtre « Répéter » : en ligne ou en cercle', ev("document.querySelector('#modal h1').textContent")=='Répéter' and ev("document.querySelectorAll('#modal [data-pa=repMode]').length")==2)
    ev("(()=>{for(const [k,v] of [['n',3],['dx',0],['dy',2.5]]){const e=document.querySelector('#modal [data-rp=\"'+k+'\"]');e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}))}})()"); pg.wait_for_timeout(150)
    chk('… le résumé dit le nombre et le pas', '3 copies, tous les 2,50 m' in ev("document.querySelector('#repInfo').textContent"), ev("document.querySelector('#repInfo').textContent"))
    ev(PA,'repOk'); pg.wait_for_timeout(400); J=ev(INFO)
    chk('répéter en ligne : 4 portiques tous les 2,5 m, chacun modifiable à part, noms distincts', len(J)==4 and sorted(x['my'] for x in J)==[2000,4500,7000,9500] and len(set(x['spid'] for x in J))==4 and len(set(x['nm'] for x in J))==4 and all(len(x['pts'])==2 for x in J), [(x['nm'],x['my'],x['spid']) for x in J])
    ev("STAGE.undo()"); pg.wait_for_timeout(300); chk('une seule étape à annuler pour les 3 copies', len(ev(INFO))==1)
    new(); ev("PONTS.aiStruct({type:'suspendu',longueur_m:4,hauteur_m:5,nombre:2,x_m:5,lointain_m:5,gamme:'prolyte-h30v'})"); pg.wait_for_timeout(250); I=ev(INFO); ev("(id)=>PONTS.select(id)",I[0]['id'])
    n=ev("PONTS.repeat({mode:'cercle',n:3,cx:0,cy:5000,ang:0}).length"); pg.wait_for_timeout(300); J=ev(INFO)
    chk('répéter en cercle : 4 ponts à 90° autour du centre, à 5 m', n==3 and len(J)==4 and sorted((x['mx'],x['my']) for x in J)==[(-5000,5000),(0,0),(0,10000),(5000,5000)], [(x['mx'],x['my']) for x in J])
    # ---- un pont sorti seul d'une structure n'emporte pas ses cotes ; dupliquer une structure
    new(); ev("PONTS.aiStruct({type:'gril',longueur_m:8,profondeur_m:6,hauteur_m:5,gamme:'prolyte-h30v',lointain_m:4})"); pg.wait_for_timeout(250); I=ev(INFO)
    ev("(id)=>{PONTS.select(id);PONTS.duplicate()}",I[0]['id']); pg.wait_for_timeout(300); J=ev(INFO); c=[x for x in J if x['id'] not in [y['id'] for y in I]]
    chk('un pont copié seul hors d\'un gril n\'emporte pas les cotes du gril', len(c)==1 and not c[0]['spid'] and ev("(id)=>!PONTS.byId(id).spec",c[0]['id']), c)
    ev("(id)=>{PONTS.selStruct(PONTS.byId(id));PONTS.duplicate()}",I[0]['id']); pg.wait_for_timeout(300); K=ev(INFO); c=[x for x in K if x['id'] not in [y['id'] for y in J]]
    chk('une structure dupliquée est une structure à part, modifiable', len(c)==4 and len(set(x['spid'] for x in c))==1 and c[0]['spid'] and c[0]['spid']!=I[0]['spid'], c)
    # ---- un projet d'avant (ponts sans cotes gardées)
    d=json.loads(ev("STAGE.serialize()"));
    for s in d.get('sups',[]):
        for k in ('spid','spi','spec'): s.pop(k,None)
    ev("(d)=>STAGE.loadShow(d)",d); pg.wait_for_timeout(500); I=ev(INFO)
    ev("(id)=>PONTS.selStruct(PONTS.byId(id))",I[0]['id']); h=ev("PONTS.propHtml()")
    chk('projet d\'avant : la structure s\'ouvre, se répète et se copie en miroir ; pas de « Modifier » sans cotes gardées', len(I)==9 and 'data-pa="stEdit"' not in h and 'data-pa="stRep"' in h, len(I))
    n=ev("PONTS.mirror({axis:'y',pos:0}).length"); pg.wait_for_timeout(300); chk('… miroir lointain / face sans erreur', n==1 and len(ev(INFO))==13, len(ev(INFO)))
    d2=ev("STAGE.serialize()"); ev("(d)=>STAGE.loadShow(JSON.parse(d))",d2); pg.wait_for_timeout(400); chk('enregistrer, rouvrir : tout revient', len(ev(INFO))==13)
    chk('aucune erreur dans la page', not errs, errs[:4]); b.close()
print('TOUT BON' if ok else 'ÉCHECS : voir plus haut'); sys.exit(0 if ok else 1)
