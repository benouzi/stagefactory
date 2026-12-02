# 4.84.0 — rideaux, pendrillons, frises (points 9 à 11 validés par Benjamin le 2.12.2026) :
#  1. le calcul : lés à la laize du tissu, ampleur, métrage, poids — tissus du catalogue Gerriets, rien d'estimé sans tissu ;
#  2. un rideau accroché PEND sous sa perche ou son pont (avant : il était dessiné au-dessus) ; posé au sol, rien ne change ; il suit le pont ; son poids entre dans les charges ;
#  3. l'inspecteur : tissu, ampleur, patience, ouverture ;  4. habiller un pont, habiller un cercle (rideau en arc, qui suit le cercle) ;
#  5. patience : ouverture, plan, mémoires de la conduite ;  6. matériel ;  7. enregistrer, rouvrir, annuler ; un projet d'avant.
import sys, os, json, subprocess; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else '', flush=True); ok=ok and bool(c)
JS=r"""
import fs from 'fs'; const src=fs.readFileSync('%s/rideau.js','utf8').split('export function createRideau')[0]; const M=await import('data:text/javascript,'+encodeURIComponent(src)); const T=M.TISSUS, a=T.find(t=>t.id==='gerriets-ascona-570'), R={};
R.t=T.map(t=>[t.id,t.maker,t.laizeMm,t.gsm,!!t.mat]); R.src=M.TISSU_SOURCE; R.amp=M.AMPLEURS.map(x=>x[0]);
R.a=M.rideauCalc(8,6,50,a); R.b=M.rideauCalc(3,6,0,a); R.c=M.rideauCalc(8,6,100,a); R.d=M.rideauCalc(8,6,50,null); R.e=M.rideauCalc(4.5,5,0,{laizeMm:1500,gsm:0}); R.f=M.rideauCalc(3.01,2,0,a);
console.log(JSON.stringify(R));
""" % APP
r=subprocess.run(['node','--input-type=module','-e',JS],capture_output=True,text=True)
if r.returncode: print(r.stderr[-1500:])
R=json.loads(r.stdout) if r.returncode==0 else {}
chk('le calcul se charge hors de la page', bool(R))
if R:
    chk('sept velours du catalogue Gerriets, chacun avec sa laize et son grammage, source dite', len(R['t'])==7 and all(t[1]=='Gerriets' and 1400<=t[2]<=1600 and 200<=t[3]<=650 and t[4] for t in R['t']) and 'gerriets.com' in R['src'], R['t'])
    chk('ASCONA 570 : laize 1,50 m, 570 g/m² ; ALICANTE : 1,40 m, 520 g/m²', ['gerriets-ascona-570','Gerriets',1500,570,True] in R['t'] and ['gerriets-alicante','Gerriets',1400,520,True] in R['t'])
    chk('8 × 6 m à 50 % d\'ampleur en ASCONA 570 : 12 m développés, 8 lés, 48 m de tissu, 41,0 kg', R['a']=={'dev':12,'les':8,'metrage':48,'kg':41}, R['a'])
    chk('pendrillon de 3 × 6 m à plat : 2 lés, 12 m ; à 100 % : le double de lés', R['b']['les']==2 and R['b']['metrage']==12 and R['c']['les']==11 and R['c']['dev']==16, (R['b'],R['c']))
    chk('3,01 m ne tient pas dans 2 lés : 3 lés', R['f']['les']==3, R['f'])
    chk('sans tissu : ni lés, ni métrage, ni poids ; sans grammage : pas de poids', R['d']['les'] is None and R['d']['kg'] is None and R['d']['dev']==12 and R['e']['les']==3 and R['e']['kg'] is None, (R['d'],R['e']))

BB="(id)=>{const r=STAGE.RT.get(id);r.root.updateMatrixWorld(true);let bb=null,cl=null;r.root.traverse(m=>{if(!m.isMesh)return;m.geometry.computeBoundingBox();const q=m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld);bb=bb?bb.union(q):q;if(m.material.side===2)cl=cl?cl.union(q):q.clone()});const R=v=>Math.round(v*100)/100;return {y0:R(bb.min.y),y1:R(bb.max.y),x0:R(cl.min.x),x1:R(cl.max.x),z0:R(cl.min.z),z1:R(cl.max.z),cy0:R(cl.min.y),cy1:R(cl.max.y)}}"
SETI="([k,v])=>{const e=document.querySelector('[data-rdx=\"'+k+'\"]');if(!e)return false;e.value=v;e.dispatchEvent(new Event(k==='op'?'input':'change',{bubbles:true}));return true}"
H="(p)=>({point:{x:p[0],y:p[1],z:p[2]},object:{userData:p[3]||{}}})"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,950); ev=pg.evaluate; pg.wait_for_function('window.DOCK && window.PLAN && window.PONTS && STAGE.RID && window.ENG')
    ev("STAGE.loadShow({name:'Rideaux',objs:[]})"); pg.wait_for_timeout(300)
    # ---- posé au sol : comme avant
    a=ev("(()=>{const o=STAGE.place('rideau-n',(%s)([2,0,-4]),true);STAGE.touch();return o})()"%H); pg.wait_for_timeout(200); g=ev(BB,a['id'])
    chk('rideau posé au sol : du sol à 6 m, comme avant', not a.get('hang') and g['cy0']==0 and g['cy1']==6 and g['x1']-g['x0']==3, g)
    # ---- accroché sur une perche : il pend
    pc=ev("(()=>{const o=STAGE.place('rideau-n',(%s)([0,5.97,-3,{gid:'perches',pi:5}]),true);STAGE.touch();return o})()"%H); pg.wait_for_timeout(200); g=ev(BB,pc['id'])
    chk('accroché sur une perche : il pend dessous (avant : dessiné au-dessus, de 5,97 à 12 m)', pc['hang']=='perche' and abs(g['cy1']-5.97)<.02 and abs(g['cy0']-(-.03))<.03 and g['y1']<6.1, (pc['pos'],g))
    # ---- accroché sur un pont : il pend, il suit, son poids compte
    ev("PONTS.aiStruct({type:'suspendu',longueur_m:8,hauteur_m:5,nombre:2,lointain_m:7,gamme:'prolyte-h30v',nom:'Pont du fond'})"); pg.wait_for_timeout(300); sid=ev("STAGE.S.sups.find(q=>q.kind==='truss').id")
    po=ev("(sid)=>{const o=STAGE.place('rideau-n',(%s)([1,5,-7,{gid:'ponts',sid}]),true);STAGE.touch();return o}"%H,sid); pg.wait_for_timeout(200); g=ev(BB,po['id'])
    chk('accroché sur un pont : il pend sous le pont', po['hang']=='pont' and po['sid']==sid and abs(g['cy1']-4.97)<.02 and abs(g['cy0']-(4.97-6))<.02, (po['pos'],g))
    ev("(sid)=>{const sp=PONTS.specNow(PONTS.byId(sid).spid);sp.heightMm=7000;PONTS.structApply(sp,{spid:PONTS.byId(sid).spid})}",sid); pg.wait_for_timeout(400); g=ev(BB,po['id'])
    chk('le pont monte à 7 m : le rideau suit', abs(g['cy1']-6.97)<.02 and abs(g['cy0']-.97)<.02, g)
    # ---- l'inspecteur
    ev("(id)=>STAGE.select([id])",po['id']); pg.wait_for_timeout(250)
    chk('inspecteur : tissu, ampleur, patience', ev("['tissu','pl','pat'].every(k=>document.querySelector('[data-rdx='+k+']')) && !document.querySelector('[data-rdx=op]')") and 'Tissu non précisé' in ev("document.querySelector('#ridInfo').textContent"))
    w0=ev("(id)=>STAGE.byId(id).w ?? STAGE.typeOf(STAGE.byId(id)).w",po['id'])
    ev(SETI,['tissu','gerriets-ascona-570']); pg.wait_for_timeout(250); ev(SETI,['pl','50']); pg.wait_for_timeout(250); t=ev("document.querySelector('#ridInfo').textContent")
    chk('ASCONA 570 à 50 % sur 3 × 6 m : 4,50 m développés, 3 lés, 18 m de tissu, 15,4 kg, source dite', '4,50 m de tissu en largeur' in t and '3 lés' in t and '18,0 m' in t and '15,4 kg' in t and 'gerriets.com' in t, t)
    o=ev("(id)=>STAGE.byId(id)",po['id']); chk('le poids de l\'objet devient celui du tissu (12 kg d\'office avant)', w0==12 and o['w']==15.4, (w0,o.get('w')))
    kg=ev("(sid)=>PONTS.results().get(sid).fixturesKg",sid); chk('… et c\'est lui que le pont porte dans « Rigging et charges »', abs(kg-15.4)<.05, kg)
    g=ev(BB,po['id']); chk('les plis se voient : la nappe a de l\'épaisseur', g['z1']-g['z0']>.08, g)
    row=[x for x in ev("STAGE.gearRows()") if 'ASCONA' in str(x[1])]; chk('matériel : le rideau avec son tissu, ses lés et son métrage', len(row)==1 and 'Rideau Gerriets ASCONA 570 — 3,00 × 6,00 m, ampleur 50 %, 3 lés, 18,0 m de tissu' in row[0][1] and '15,4' in str(row[0][3]), row)
    ev(SETI,['tissu','autre']); pg.wait_for_timeout(250); chk('autre tissu : laize et grammage à saisir, rien d\'estimé en attendant', ev("!!document.querySelector('[data-rdx=laize]') && !!document.querySelector('[data-rdx=gsm]')") and 'non précisé' in ev("document.querySelector('#ridInfo').textContent"))
    ev(SETI,['laize','300']); pg.wait_for_timeout(200); t=ev("document.querySelector('#ridInfo').textContent"); chk('laize de 3 m saisie : 2 lés, poids inconnu tant que le grammage manque', '2 lés' in t and 'poids inconnu' in t, t)
    ev(SETI,['gsm','300']); pg.wait_for_timeout(200); t=ev("document.querySelector('#ridInfo').textContent"); chk('… grammage 300 g/m² : 10,8 kg', '10,8 kg' in t, t)
    ev(SETI,['tissu','gerriets-ascona-570']); pg.wait_for_timeout(200)
    # ---- patience
    ev(SETI,['pat','jardin']); pg.wait_for_timeout(250); chk('patience : le réglage d\'ouverture apparaît', ev("!!document.querySelector('[data-rdx=op]') && !!document.querySelector('[data-rdx=stack]')"))
    g0=ev(BB,po['id']); ev(SETI,['op','100']); pg.wait_for_timeout(250); g1=ev(BB,po['id'])
    chk('ouvert à 100 % vers jardin : le rideau tient dans son paquet (15 % de 3 m), côté jardin', abs((g0['x1']-g0['x0'])-3)<.12 and abs((g1['x1']-g1['x0'])-.45)<.15 and abs(g1['x0']-g0['x0'])<.08, (g0,g1))
    ev(SETI,['pat','centre']); pg.wait_for_timeout(250); ev(SETI,['op','100']); pg.wait_for_timeout(200); g2=ev(BB,po['id']); chk('ouverture centrale : un paquet de chaque côté', abs((g2['x1']-g2['x0'])-3)<.12, g2)
    ev("PLAN.toggle(true)"); pg.wait_for_timeout(500); ev("PLAN.draw&&PLAN.draw()"); chk('plan : dessiné sans erreur, rideau ouvert', not errs, errs[:2])
    # ---- la conduite
    lum=ev("STAGE.LIB.find(t=>t.cat==='lum').id"); ev("(id)=>{STAGE.place(id,(%s)([0,0,-2]),true);STAGE.touch()}"%H,lum); pg.wait_for_timeout(200)
    ev("(id)=>STAGE.RID.setOp(STAGE.byId(id),0)",po['id']); r1=ev("ENG.store(0,undefined,{look:true})"); n0=ev("STAGE.S.cues.length")-1
    ev("(id)=>STAGE.RID.setOp(STAGE.byId(id),1)",po['id']); r2=ev("ENG.store(0,undefined,{look:true})"); cu=ev("STAGE.S.cues.slice(-2).map(c=>c.rid)")
    chk('« Enregistrer l\'état » garde l\'ouverture du rideau (fermé, puis ouvert)', cu==[{po['id']:0},{po['id']:1}], (r1,r2,cu))
    ev("i=>ENG.go(0,i,{instant:true})",n0); pg.wait_for_timeout(200); chk('lancer la première mémoire : le rideau se ferme', ev("(id)=>STAGE.RID.cfg(STAGE.byId(id)).op",po['id'])==0)
    ev("i=>{STAGE.S.cues[i].fade=2;ENG.go(0,i)}",n0+1); ev("STAGE.RID.update(1)"); mid=ev("(id)=>STAGE.RID.cfg(STAGE.byId(id)).op",po['id'])
    for _ in range(4): ev("STAGE.RID.update(.5)")
    end=ev("(id)=>STAGE.RID.cfg(STAGE.byId(id)).op",po['id']); chk('lancer la seconde : il s\'ouvre dans le temps de fondu (à mi-course au milieu, ouvert à la fin)', .3<mid<.75 and end==1, (mid,end))
    r=ev("(id)=>AI.run('update_objects',{select:{ids:[id]},set:{ouverture:0.25}})",po['id']); pg.wait_for_timeout(200); chk('l\'assistant règle l\'ouverture', ev("(id)=>STAGE.RID.cfg(STAGE.byId(id)).op",po['id'])==.25, r)
    # ---- habiller un pont
    h=ev("(sid)=>{PONTS.select(sid);return PONTS.propHtml()}",sid); chk('inspecteur du pont : « Habiller d\'un rideau… »', 'data-rdb="pont"' in h)
    ev("(sid)=>STAGE.RID.dressOpen('pont',sid)",sid); pg.wait_for_timeout(250); t=ev("document.querySelector('#ridCalc').textContent")
    chk('fenêtre « Habiller le pont » : 8 m, hauteur jusqu\'au sol, lés et métrage annoncés', ev("document.querySelector('#modal h1').textContent")=='Habiller le pont' and ev("document.querySelector('#modal [data-rdx=h]').value")=='6.97' and '8 lés' in t and '55,8 m' in t, t)
    ev("(()=>{const e=document.querySelector('#modal [data-rdx=h]');e.value='6';e.dispatchEvent(new Event('change',{bubbles:true}))})()"); pg.wait_for_timeout(150); n=ev("STAGE.S.objs.length"); ev("document.querySelector('#modal [data-rdb=ok]').click()"); pg.wait_for_timeout(400)
    d=ev("STAGE.S.objs[STAGE.S.objs.length-1]"); g=ev(BB,d['id'])
    chk('posé : un rideau de 8 × 6 m sous le pont, centré, accroché à lui', ev("STAGE.S.objs.length")==n+1 and d['hang']=='pont' and d['sid']==sid and d['size']==[8,6] and d['dr']['tissu']=='gerriets-ascona-570' and d['dr']['pl']==50 and abs(g['x0']+4)<.1 and abs(g['x1']-4)<.1 and abs(g['cy1']-6.97)<.02 and abs((g['z0']+g['z1'])/2+7)<.1, (d,g))
    kg=ev("(sid)=>PONTS.results().get(sid).fixturesKg",sid); chk('le pont porte les deux rideaux (15,4 + 41,0 kg)', abs(kg-56.4)<.1, kg)
    ev("STAGE.undo()"); pg.wait_for_timeout(300); chk('annuler : une étape retire le rideau', ev("STAGE.S.objs.length")==n); ev("STAGE.redo()"); pg.wait_for_timeout(300)
    r=ev("PONTS.aiStruct({type:'suspendu',longueur_m:6,hauteur_m:5,nombre:2,lointain_m:3,x_m:-5,rotation_deg:90,gamme:'prolyte-h30v',nom:'Pont latéral'})"); pg.wait_for_timeout(300); s2=r['ponts'][0]['id']
    d2=ev("(sid)=>STAGE.RID.dress('pont',sid,{h:4,tissu:'gerriets-toledo',pl:0})",s2); ev("STAGE.touch()"); pg.wait_for_timeout(300); g=ev(BB,d2['id'])
    chk('pont tourné de 90° : le rideau suit sa direction', g['x1']-g['x0']<.3 and abs((g['z1']-g['z0'])-6)<.15 and abs(g['x0']+5)<.2, g)
    # ---- habiller un cercle
    c=ev("PONTS.aiStruct({type:'cercle_suspendu',diametre_m:6,points:4,hauteur_m:6,x_m:6,lointain_m:3})"); pg.wait_for_timeout(300); cid=c['id']
    chk('fenêtre du cercle : « Habiller le cercle d\'un rideau… »', ev("(id)=>{STAGE.CERC.open(id);return !!document.querySelector('#cercWin [data-rdb=cercle]')}",cid))
    ev("document.querySelector('#cercWin [data-rdb=cercle]').click()"); pg.wait_for_timeout(250); t=ev("document.querySelector('#ridCalc').textContent")
    chk('fenêtre « Habiller le cercle » : 18,85 m de tour, pas de patience', ev("document.querySelector('#modal h1').textContent")=='Habiller le cercle' and '18,85 m' in ev("document.querySelector('#modal .sub').textContent") and not ev("!!document.querySelector('#modal [data-rdx=pat]')") and 'lés' in t, t)
    ev("document.querySelector('#modal [data-rdb=ok]').click()"); pg.wait_for_timeout(400); rc=ev("STAGE.S.objs[STAGE.S.objs.length-1]"); g=ev(BB,rc['id'])
    chk('posé : un rideau en rond sous le cercle, de 6 m de diamètre', rc['hang']=='cercle' and rc['cid']==cid and rc['arcR']==3 and abs((g['x1']-g['x0'])-6)<.2 and abs((g['z1']-g['z0'])-6)<.2 and abs(g['cy1']-5.97)<.02, (rc,g))
    hg=ev("(id)=>{const H=STAGE.CERC.hung(STAGE.byId(id));return [H.list.length,H.kg]}",cid); I=ev("(id)=>STAGE.RID.info(STAGE.byId(id))",rc['id'])
    chk('son poids compte dans ce qui est accroché au cercle', hg[0]==1 and abs(hg[1]-I['kg'])<.05 and I['les']==19, (hg,I['kg'],I['les']))
    ev("(id)=>{const c=STAGE.byId(id);c.pos[0]=7;c.pos[1]=4.5}",cid); pg.wait_for_timeout(400); g=ev(BB,rc['id']); chk('le cercle bouge et descend : le rideau le suit', abs((g['x0']+g['x1'])/2-7)<.1 and abs(g['cy1']-4.47)<.02, g)
    ev("(id)=>STAGE.select([id])",rc['id']); pg.wait_for_timeout(250); ev(SETI,['a1','180']); pg.wait_for_timeout(300); g=ev(BB,rc['id']); I=ev("(id)=>STAGE.RID.info(STAGE.byId(id))",rc['id'])
    chk('un demi-cercle seulement (de 0 à 180°) : la moitié du tissu', abs(I['w']-9.42)<.02 and abs((g['z1']-g['z0'])-3)<.2 and abs((g['x1']-g['x0'])-6)<.2, (I['w'],g))
    chk('accroche « Sur cercle » dans l\'inspecteur', ev("(()=>{const e=document.querySelector('[data-k=hang]');return e&&e.value})()")=='cercle')
    ev("(id)=>{STAGE.select([id]);STAGE.removeSel()}",cid); pg.wait_for_timeout(400); rc2=ev("(id)=>STAGE.byId(id)",rc['id']); chk('le cercle supprimé : le rideau reste, en accroche fixe, sans erreur', rc2['hang']=='fixe' and 'cid' not in rc2 and not errs, (rc2,errs[:2]))
    # ---- enregistrer, rouvrir ; projet d'avant
    d=ev("STAGE.serialize()"); ev("(d)=>STAGE.loadShow(JSON.parse(d))",d); pg.wait_for_timeout(500); o2=ev("(id)=>STAGE.byId(id)",po['id']); g=ev(BB,po['id'])
    chk('projet rouvert : tissu, ampleur, patience et ouverture reviennent', o2['dr']['tissu']=='gerriets-ascona-570' and o2['dr']['pl']==50 and o2['dr']['pat']=='centre' and o2['dr']['op']==.25 and abs(g['cy1']-6.97)<.02, o2)
    ev("STAGE.loadShow({name:'Avant',objs:[{id:'v1',type:'rideau-n',pos:[0,0,-3],size:[4,5]},{id:'v2',type:'frise',pos:[0,5,-2],size:[10,1]},{id:'v3',type:'cyclo',pos:[0,0,-8]},{id:'v4',type:'jupe',pos:[0,0,0]}]})"); pg.wait_for_timeout(500)
    gs=[ev(BB,i) for i in ['v1','v2','v3']]; chk('projet d\'avant (rideau, frise, cyclo posés sans accroche) : dessinés aux mêmes cotes', [(g['cy0'],g['cy1']) for g in gs]==[(0,5),(5,6),(0,6)] and ev("!!STAGE.RT.get('v4')") and ev("STAGE.S.objs.every(o=>o.w===undefined||o.w===STAGE.typeOf(o).w)"), gs)
    chk('aucune erreur dans la page', not errs, errs[:4]); b.close()
print('TOUT BON' if ok else 'ÉCHECS : voir plus haut'); sys.exit(0 if ok else 1)
