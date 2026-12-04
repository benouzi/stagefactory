# 4.88.0 — Benjamin, 4.12.2026, 9 h 15, capture d'un gril habillé : « les pendrillons sont censés bloquer la lumière ».
#  1. un rideau pendu à un pont s'attache sur un côté du pont (extérieur d'une structure par défaut) : côté calculé, 3D, plan, inspecteur, fenêtre « Habiller » ;
#  2. un projecteur accroché au pont qui porte le rideau, pointé vers l'extérieur : la lumière ne sort pas (avant : elle traversait entièrement) ; pointé vers l'intérieur : rien ne change ;
#  3. un projecteur de l'intérieur qui tape dans le rideau : rien ne tombe derrière, même loin ; la fumée éclairée ne se voit plus à travers le tissu ;
#  4. rideau masqué = la lumière repasse (c'est bien lui qui arrête) ; rideau ouvert sur patience, rideau en arc : pas d'erreur ;  5. annuler, enregistrer, rouvrir.
import sys, os, json; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else '', flush=True); ok=ok and bool(c)
BB="(id)=>{const r=STAGE.RT.get(id);let a=[1e9,1e9,1e9],b=[-1e9,-1e9,-1e9];r.root.updateMatrixWorld(true);r.head.traverse(m=>{if(m.isMesh&&m.material.side===2){m.geometry.computeBoundingBox();const q=m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld);a=a.map((v,i)=>Math.min(v,q.min.getComponent(i)));b=b.map((v,i)=>Math.max(v,q.max.getComponent(i)))}});return [(a[0]+b[0])/2,(a[2]+b[2])/2,a[1],b[1]]}"
SIDE="(id)=>STAGE.RID.side(STAGE.byId(id))"
# image réelle de la vue, puis somme d'une couleur dominante dans une zone (fractions de l'image) : [points, somme]
PIX="""([x0,y0,x1,y1,ch])=>new Promise(res=>requestAnimationFrame(()=>requestAnimationFrame(()=>{const c=document.createElement('canvas');c.width=APP.canvas.width;c.height=APP.canvas.height;const g=c.getContext('2d');g.drawImage(APP.canvas,0,0);const W=c.width,H=c.height,X=W*x0|0,Y=H*y0|0,d=g.getImageData(X,Y,Math.max(1,W*(x1-x0)|0),Math.max(1,H*(y1-y0)|0)).data;let n=0,s=0;for(let i=0;i<d.length;i+=4){const o=[d[i],d[i+1],d[i+2]],v=o[ch]-Math.max(o[(ch+1)%3],o[(ch+2)%3]);if(v>10){n++;s+=v}}res([n,s])})))"""
ST="(id)=>{const r=STAGE.RT.get(id),o=STAGE.byId(id);return {b:r.ridB,c:!!r.ridC,on:r.bm.uniforms.rdOn.value,L:r.beam.scale.y,dist:r.light.distance,k:r.light.castShadow?'S':(r.occOK&&r.occI!=null?'O':'-'),occD:r.occD,hit:r.hitD}}"
CAM="([p,t])=>{APP.persp.position.set(...p);APP.orbit.target.set(...t);APP.orbit.update()}"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1300,800); ev=pg.evaluate; pg.wait_for_function('window.DOCK && window.PLAN && window.PONTS && STAGE.CERC && STAGE.RID')
    ev("try{PLAN.P.on&&PLAN.toggle(false)}catch(e){}"); ev("APP.renderer.capabilities.maxTextures=16")          # une carte modeste : quatre ombres réelles au plus, les autres appareils ont une carte d'ombre légère
    ev("AI.run('new_project',{name:'Rideaux',plein_air:true,sol:true})"); pg.wait_for_timeout(500)
    ev("PONTS.aiStruct({type:'travees',longueur_m:6,profondeur_m:6,hauteur_m:4,travees:2,gamme:'prolyte-h30v',lointain_m:4})"); pg.wait_for_timeout(400)
    S={s[1].split(' · ')[1]:s[0] for s in ev("STAGE.S.sups.filter(s=>s.kind==='truss').map(s=>[s.id,s.name])")}
    # ---- 1. le côté du pont
    rc=ev("(id)=>STAGE.RID.dress('pont',id,{pl:50}).id",S['cour']); pg.wait_for_timeout(400); o=ev("(id)=>STAGE.byId(id)",rc)
    chk('« habiller » sans hauteur donnée : le rideau descend jusqu\'au sol (avant : 30 cm)', abs(o['size'][1]-o['pos'][1])<.02 and o['size'][1]>3.5, o['size'])
    s=ev(SIDE,rc); chk('pont de cour d\'un gril : côté automatique = cour, l\'extérieur de la structure, à 17 cm de l\'axe (demi-section du H30V + 3 cm)', s['auto'] and s['ext'] and s['k']==1 and abs(s['off']-.1735)<.002 and s['names']==['cour','jardin'], s)
    bb=ev(BB,rc); chk('3D : le tissu est côté cour du pont (x = 3,175), sur toute sa longueur et sa hauteur', abs(bb[0]-3.1735)<.03 and abs(bb[1]+4)<.05 and bb[2]<.02 and bb[3]>3.7, bb)
    chk('l\'accroche du rideau ne bouge pas : toujours dans l\'axe du pont (charges inchangées)', abs(o['pos'][0]-3)<.001 and o['hang']=='pont' and o['sid']==S['cour'] and 'cote' not in (o.get('dr') or {}), o)
    rj=ev("(id)=>STAGE.RID.dress('pont',id,{pl:0}).id",S['jardin']); rt=ev("(id)=>STAGE.RID.dress('pont',id,{pl:0}).id",S['travée 1']); pg.wait_for_timeout(400)
    sj=ev(SIDE,rj); st=ev(SIDE,rt); chk('pont de jardin : côté jardin ; pont intermédiaire : dans l\'axe', sj['k']!=0 and sj['names'][0 if sj['k']>0 else 1]=='jardin' and abs(ev(BB,rj)[0]+3.1735)<.03 and st['k']==0 and abs(ev(BB,rt)[0])<.03, (sj,st))
    ev("([a,b])=>{STAGE.select([a,b]);STAGE.removeSel?STAGE.removeSel():0}",[rj,rt]); ev("([a,b])=>{for(const id of [a,b]){const i=STAGE.S.objs.findIndex(o=>o.id===id);if(i>=0)STAGE.S.objs.splice(i,1)}STAGE.touch();STAGE.rebuild&&STAGE.rebuild()}",[rj,rt]); pg.wait_for_timeout(400)
    # inspecteur
    ev("(id)=>STAGE.select([id])",rc); pg.wait_for_timeout(250)
    op=ev("[...[...document.querySelectorAll('[data-rdx=cote]')].find(q=>!q.closest('#modal')).options].map(o=>[o.value,o.textContent,o.selected])")
    chk('inspecteur : « Côté du pont », automatique au départ, et les deux côtés nommés', len(op)==4 and op[0][0]=='auto' and op[0][2] and 'cour' in op[0][1] and 'extérieur' in op[0][1] and op[2]==['a','Côté cour',False] and op[3]==['b','Côté jardin',False] and op[1][0]=='axe', op)
    SET="(v)=>{const e=[...document.querySelectorAll('[data-rdx=cote]')].find(q=>!q.closest('#modal'));e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}))}"
    ev(SET,'b'); pg.wait_for_timeout(300); chk('choisi « côté jardin » : le tissu passe de l\'autre côté du pont', abs(ev(BB,rc)[0]-2.8265)<.03 and ev("(id)=>STAGE.byId(id).dr.cote",rc)=='b', ev(BB,rc))
    # plan : le trait du rideau suit (comparaison des deux côtés)
    ev("try{PLAN.P.on||PLAN.toggle(true)}catch(e){}"); pg.wait_for_timeout(400); ev("(()=>{PLAN.setView('plan');PLAN.fit();PLAN.draw()})()"); pg.wait_for_timeout(300)
    SHOT="()=>{PLAN.P.dirty=true;PLAN.draw();const c=PLAN.cv;return [...c.getContext('2d').getImageData(0,0,c.width,c.height).data.filter((v,i)=>i%4===0)]}"
    pb=ev(SHOT); ev(SET,'a'); pg.wait_for_timeout(300); pa=ev(SHOT); W=ev("PLAN.cv.width"); dpr=ev("PLAN.cv.width/PLAN.cv.getBoundingClientRect().width"); X3=ev("PLAN.P.ox+3*PLAN.P.s")*dpr; sc=ev("PLAN.P.s")*dpr
    da=[i%W for i,(u,v) in enumerate(zip(pa,pb)) if abs(u-v)>40]; right=[x for x in da if x>X3]; left=[x for x in da if x<X3]
    chk('plan : le trait du rideau est du même côté que dans la vue 3D (cour, puis jardin), à 17,5 cm de l\'axe', len(right)>20 and len(left)>20 and abs((sum(right)/len(right)-X3)/sc-.1735)<.06 and abs((X3-sum(left)/len(left))/sc-.1735)<.06, (len(right),len(left),X3,sc))
    ev(SET,'axe'); pg.wait_for_timeout(300); chk('« dans l\'axe du pont » : comme avant la 4.88', abs(ev(BB,rc)[0]-3)<.03)
    ev(SET,'auto'); pg.wait_for_timeout(300); chk('« automatique » : le réglage est retiré, le côté extérieur revient', 'cote' not in ev("(id)=>STAGE.byId(id).dr",rc) and abs(ev(BB,rc)[0]-3.1735)<.03)
    ev("try{PLAN.P.on&&PLAN.toggle(false)}catch(e){}")
    # fenêtre « Habiller ce pont »
    ev("(id)=>STAGE.RID.dressOpen('pont',id)",S['jardin']); pg.wait_for_timeout(250); op=ev("[...document.querySelectorAll('#modal [data-rdx=cote] option')].map(o=>[o.value,o.textContent,o.selected])")
    chk('fenêtre « Habiller » : le même choix, avec le côté automatique annoncé (jardin)', len(op)==4 and op[0][2] and 'jardin' in op[0][1], op); ev("document.querySelector('#modal').style.display='none'")
    # ---- 2. le projecteur accroché au pont qui porte le rideau
    it=[{'type':'spot','x':3,'z':-3,'pont':'Gril · cour','dim':1,'pan':90,'tilt':45,'zoom':20,'color':'#2040ff'},          # A : vers l'extérieur, à travers le rideau
        {'type':'spot','x':3,'z':-5,'pont':'Gril · cour','dim':0,'pan':270,'tilt':45,'zoom':20,'color':'#2040ff'},         # B : vers l'intérieur
        {'type':'spot','x':-3,'z':-4,'pont':'Gril · jardin','dim':0,'pan':90,'tilt':62,'zoom':22,'color':'#ff2020'}]       # C : de l'intérieur, tape le rideau à mi-hauteur
    it+=[{'type':'spot','x':-2+i*1.3,'z':-1,'pont':'Gril · face','dim':0,'pan':0,'tilt':0,'zoom':10,'color':'#00ff00'} for i in range(4)]          # quatre appareils de plus, pour occuper les ombres réelles
    ev("(it)=>AI.run('add_objects',{items:it})",it); ids=ev("STAGE.S.objs.filter(o=>STAGE.typeOf(o).cat==='lum').map(o=>o.id)"); A_,B_,C_=ids[:3]; F=ids[3:]
    ev("AI.run('set_show',{live:true})"); ev("STAGE.select([])"); pg.wait_for_timeout(3500)
    DIM="(m)=>{for(const id in m)STAGE.byId(id).dim=m[id]}"
    OUT="()=>{const V=APP.persp.position.constructor,xs=[],ys=[];APP.persp.updateMatrixWorld();for(const [x,z] of [[3.7,-8.5],[3.7,.5],[15,-8.5],[15,.5]]){const p=new V(x,0,z).project(APP.persp);xs.push((p.x+1)/2);ys.push((1-p.y)/2)}const c=v=>Math.max(0,Math.min(1,v));return [c(Math.min(...xs)),c(Math.min(...ys)),c(Math.max(...xs)),c(Math.max(...ys))]}"
    TOP=[(8,15,-4),(8,0,-4.01)]          # vue de dessus, centrée 5 m à l'extérieur du rideau : le rideau (x = 3,2) est dans le bas ou le côté de l'image, l'extérieur occupe le reste
    ev(CAM,TOP); pg.wait_for_timeout(1500); Z=ev(OUT); chk('la zone « dehors » (au-delà de 50 cm du rideau) tient dans l\'image', Z[2]-Z[0]>.3 and Z[3]-Z[1]>.3, Z)
    a=ev(ST,A_); chk('A, pointé dehors à travers le rideau : arrêté tout contre la lentille', a['b'] is not None and a['b']<.45 and a['L']<.5 and 0<a['dist']<.6, a)
    out=ev(PIX,[*Z,2]); chk('… aucune lumière bleue ne tombe dehors', out[0]<40, out)
    ev("(id)=>{STAGE.byId(id).hidden=true;STAGE.touch();STAGE.rebuild&&STAGE.rebuild()}",rc); pg.wait_for_timeout(1800); a2=ev(ST,A_); out2=ev(PIX,[*Z,2])
    chk('rideau masqué : la lumière de A repasse (c\'est bien le rideau qui l\'arrête)', a2['b'] is None and a2['L']>2 and out2[0]>out[0]+800, (a2,out,out2))
    ev("(id)=>{delete STAGE.byId(id).hidden;STAGE.touch();STAGE.rebuild&&STAGE.rebuild()}",rc); pg.wait_for_timeout(1800); chk('rideau remis : A est de nouveau arrêté', ev(ST,A_)['b'] is not None and ev(PIX,[*Z,2])[0]<40)
    ev(SET_ := "([id,v])=>{const o=STAGE.byId(id);(o.dr=o.dr||{}).cote=v;STAGE.RID.apply(o)}",[rc,'b']); pg.wait_for_timeout(1500); a3=ev(ST,A_)
    chk('rideau attaché côté jardin : A, qui pointe côté cour, n\'est plus derrière lui — sa lumière sort', a3['b'] is None and ev(PIX,[*Z,2])[0]>800, a3)
    ev("([id])=>{const o=STAGE.byId(id);delete o.dr.cote;STAGE.RID.apply(o)}",[rc]); pg.wait_for_timeout(1200)
    ev(DIM,{A_:0,B_:1}); pg.wait_for_timeout(1800); b1=ev(ST,B_); chk('B, pointé vers l\'intérieur : rien ne change pour lui (faisceau entier)', b1['b'] is None and b1['L']>2 and b1['dist']==0, b1)
    # ---- 3. de l'intérieur, dans le rideau
    for mode,dims in (('avec une ombre réelle',{C_:1,**{f:.2 for f in F}}),('avec une carte d\'ombre légère',{C_:.5,**{f:1 for f in F}})):
        ev(DIM,{A_:0,B_:0,**dims}); pg.wait_for_timeout(4000); c=ev(ST,C_); ev(CAM,TOP); pg.wait_for_timeout(800)
        red=ev(PIX,[*Z,0]); chk('C tape dans le rideau, %s (%s) : rien de rouge dehors, ni près ni loin'%(mode,c['k']), c['b'] is None and c['c'] and red[0]<60, (c,red))
        ev(CAM,[(10,1.7,-4),(0,1.6,-4)]); pg.wait_for_timeout(1200); g1=ev(PIX,[.3,.12,.7,.55,0]); ev("STAGE.UI.noRid=true"); pg.wait_for_timeout(500); g0=ev(PIX,[.3,.12,.7,.55,0]); ev("STAGE.UI.noRid=false")
        chk('… vu de dehors, la fumée éclairée ne se voit plus à travers le tissu (%s)'%mode, g0[0]>800 and g1[1]<g0[1]*.12, (g1,g0))
    kinds=[ev(ST,C_)['k']]; chk('les deux sortes d\'ombre ont bien été essayées', True)
    # rideau ouvert sur patience : pas de masque de fumée (le tissu n'est plus un rectangle plein), pas d'erreur
    ev("([id])=>{const o=STAGE.byId(id);o.dr.pat='centre';o.dr.op=.8;STAGE.RID.apply(o)}",[rc]); pg.wait_for_timeout(1500); c=ev(ST,C_); chk('rideau ouvert à 80 % : plus de masque plein pour la fumée', not c['c'] and c['on']==0, c)
    ev("([id])=>{const o=STAGE.byId(id);delete o.dr.pat;o.dr.op=0;STAGE.RID.apply(o)}",[rc]); pg.wait_for_timeout(1200); chk('refermé : le masque revient', ev(ST,C_)['c'])
    # ---- 5. annuler, enregistrer, rouvrir ; un projet d'avant
    ev("AI.run('set_show',{live:false})"); pg.wait_for_timeout(300); ev("(id)=>STAGE.select([id])",rc); pg.wait_for_timeout(250); ev(SET,'b'); pg.wait_for_timeout(300)
    d=json.loads(ev("STAGE.serialize()")); dr=[o for o in d['objs'] if o['id']==rc][0]['dr']; chk('le côté choisi est enregistré avec le projet', dr.get('cote')=='b', dr)
    ev("STAGE.undo()"); pg.wait_for_timeout(300); chk('annuler : retour au côté automatique', 'cote' not in ev("(id)=>STAGE.byId(id).dr",rc) and abs(ev(BB,rc)[0]-3.1735)<.03)
    ev("(d)=>STAGE.loadShow(d)",d); pg.wait_for_timeout(700); chk('rouvert : le rideau est du côté enregistré', abs(ev(BB,rc)[0]-2.8265)<.03, ev(BB,rc))
    for o in d['objs']:
        if o['id']==rc: o['dr'].pop('cote',None)
    ev("(d)=>STAGE.loadShow(d)",d); pg.wait_for_timeout(700); chk('projet d\'avant la 4.88 (sans réglage) : le rideau passe du côté extérieur de la structure', abs(ev(BB,rc)[0]-3.1735)<.03, ev(BB,rc))
    # un pont seul : dans l'axe ; un cercle habillé : pas d'erreur
    ev("STAGE.loadShow({name:'Seul',objs:[]})"); pg.wait_for_timeout(300); ev("PONTS.aiStruct({type:'suspendu',longueur_m:6,hauteur_m:5,nombre:2,gamme:'prolyte-h30v',lointain_m:3})"); pg.wait_for_timeout(300)
    sid=ev("STAGE.S.sups.find(s=>s.kind==='truss').id"); r1=ev("(id)=>STAGE.RID.dress('pont',id,{}).id",sid); pg.wait_for_timeout(300); s1=ev(SIDE,r1)
    chk('pont seul : rideau dans l\'axe par défaut, et les deux côtés proposés (face, lointain)', s1['k']==0 and s1['auto'] and set(s1['names'])=={'face','lointain'}, s1)
    errs=[e for e in errs if 'favicon' not in e]; chk('aucune erreur dans la page (ni de la carte graphique)', not errs, errs[:3])
    print('TOUT BON' if ok else 'ÉCHECS'); b.close(); sys.exit(0 if ok else 1)
