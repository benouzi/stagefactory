# 4.86.0 — la vraie lumière des barres LED (Benjamin, 3.12.2026 : « les barres LED pour générer de la vraie lumière ? réflexion et ombre ? … fais au mieux sans que ça soit trop gourmand »).
#  1. en mode spectacle, les barres sont regroupées en quelques zones qui éclairent la salle à leur couleur ; hors spectacle, rien ;
#  2. le nombre de zones et d'ombres suit le réglage du poste (coupée, légère, normale, belle) ; les ombres prennent leur part du budget des projecteurs ;
#  3. la couleur et le niveau suivent les barres (rouge → lumière rouge, noir → rien, luminosité, force) ; le sol s'éclaire vraiment (pixels lus) ;
#  4. reflets au sol : un par barre au-dessus du sol, posé sur le sol entre la caméra et la barre, réglable, coupé à 0 ;
#  5. supprimer les barres retire tout ; enregistrer, rouvrir garde les réglages.
import sys, os, json; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else '', flush=True); ok=ok and bool(c)
UNI="(c)=>GCLED.setLook({a:{fx:'blanc',colm:'fixe',pal:[c]}},0)"
Z="()=>APP.scene.children.filter(o=>o.name==='gcZone').map(l=>({v:l.visible,i:Math.round(l.intensity*100)/100,c:[l.color.r,l.color.g,l.color.b].map(x=>Math.round(x*100)/100),sh:!!l.castShadow,p:l.position.toArray().map(x=>Math.round(x*100)/100),t:l.target.position.clone().sub(l.position).toArray().map(x=>Math.round(x*100)/100)}))"
RF="()=>{const g=APP.scene.children.find(o=>o.name==='gcRefl');return {on:g.visible,n:g.children.length,vis:g.children.filter(m=>m.visible).length,op:Math.max(0,...g.children.filter(m=>m.visible).map(m=>m.material.opacity)),ys:[...new Set(g.children.filter(m=>m.visible).flatMap(m=>[1,4,7,10].map(i=>Math.round(m.geometry.attributes.position.array[i]*1000)/1000)))]}}"
TICK="async(n)=>{for(let i=0;i<n;i++){for(const f of APP.hooks.update)try{f(.05)}catch(e){};await new Promise(r=>setTimeout(r,10))}}"
# l'image RÉELLE du logiciel (son propre rendu, halo compris), lue juste après qu'il l'a dessinée. Ne pas appeler renderer.render() soi-même en mode spectacle : hors du circuit du logiciel, les matières ne se fabriquent pas.
GRAB="(mode)=>new Promise(res=>requestAnimationFrame(()=>{const c=document.createElement('canvas');c.width=APP.canvas.width;c.height=APP.canvas.height;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(APP.canvas,0,0);const d=x.getImageData(0,0,c.width,c.height).data;if(mode==='base'){window.__b=d;return res(-1)}const b=window.__b;let n=0,dark=0;for(let i=0;i<d.length;i+=4){if(d[i]+d[i+1]+d[i+2]>b[i]+b[i+1]+b[i+2]+36)n++;if(d[i]+d[i+1]+d[i+2]<6)dark++}res({plus:Math.round(n/(d.length/4)*10000)/100,noir:Math.round(dark/(d.length/4)*100)})}))"
with sync_playwright() as p:
    b,pg,errs=open_app(p,520,330); ev=pg.evaluate
    pg.wait_for_function('window.DOCK && window.GCLED && window.PLAN && window.PLUGINS && PLUGINS.ready && window.ENG && STAGE.LEDX'); ev("try{PLAN.P.on&&PLAN.toggle(false)}catch(e){}"); pg.wait_for_timeout(300)
    ev("APP.store.set('gcLum',0)"); ev("DOCK.setDomain('led')"); ev("GCLED.example('tunnel')"); pg.wait_for_timeout(400); ev("GCLED.U.open=true;GCLED.U.tab='img';GCLED.panel()"); ev(UNI,'#ffffff'); ev(TICK,4)
    nb=ev("GCLED.eff().length"); chk('réglage « coupée » : aucune zone', nb>8 and len(ev(Z))==0)
    ev("AI.run('set_show',{live:true})"); pg.wait_for_timeout(2500); ev(GRAB,'base'); ev("AI.run('set_show',{live:false})"); pg.wait_for_timeout(800)          # l'image de référence : spectacle, barres blanches, SANS la lumière des barres
    ev("APP.store.set('gcLum',2)"); ev(TICK,3); ev("GCLED.panel()"); z=ev(Z)
    chk('hors spectacle : les zones existent (6 pour %d barres) mais n\'éclairent pas'%nb, len(z)==6 and all(not l['v'] and l['i']==0 for l in z), z)
    chk('hors spectacle : pas de reflets', not ev(RF)['on'])
    chk('réglages dans le panneau : lumière dans la salle, force, reflets', ev("['q','k','refl'].every(k=>document.querySelector('#gcPanel [data-glm='+k+']'))") and ev("document.querySelector('#gcPanel [data-glm=q]').value")=='2')
    # ---- mode spectacle
    ev("AI.run('set_show',{live:true})"); pg.wait_for_timeout(1200); ev(TICK,4); chk('mode spectacle enclenché', ev("!!APP.live"))
    z=ev(Z); chk('en spectacle : 6 zones allumées, blanches, dont 1 porte une ombre', len(z)==6 and all(l['v'] and l['i']>3 for l in z) and all(min(l['c'])>.9 for l in z) and sum(l['sh'] for l in z)==1 and ev("APP.extraShadows")==1, z)
    chk('chaque zone est tournée comme ses barres (direction unitaire)', all(abs((l['t'][0]**2+l['t'][1]**2+l['t'][2]**2)-1)<.05 for l in z), [l['t'] for l in z])
    pg.wait_for_timeout(2500); g1=ev(GRAB,''); chk('la salle est réellement éclairée par les barres : une part de l\'image est plus claire qu\'avec la lumière coupée (pixels du vrai rendu)', g1['plus']>1.5 and g1['noir']<97, g1)
    ev("GCLED.gc().bright=0"); ev("for(const f of APP.hooks.update)f(.05)"); ev(TICK,3); z0=ev(Z); chk('luminosité des barres à 0 : plus de lumière', all(l['i']==0 for l in z0), [l['i'] for l in z0])
    ev("GCLED.gc().bright=.8"); ev(UNI,'#ff0000'); ev(TICK,4); z=ev(Z); chk('barres rouges : lumière rouge', all(l['c'][0]>.95 and l['c'][1]<.05 and l['c'][2]<.05 and l['i']>1 for l in z), [l['c'] for l in z])
    i1=z[0]['i']; ev("(()=>{const e=document.querySelector('#gcPanel [data-glm=k]');e.value=2;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))})()"); ev(TICK,4); i2=ev(Z)[0]['i']
    chk('« Force » à 200 % : deux fois plus de lumière', abs(i2/i1-2)<.08 and ev("GCLED.gc().lum.k")==2, (i1,i2))
    ev(UNI,'#000000'); ev(TICK,4); chk('barres au noir : zones à zéro', all(l['i']==0 for l in ev(Z)))
    ev("STAGE.S.black=true"); ev(UNI,'#ffffff'); ev(TICK,4); chk('noir général : zones à zéro', all(l['i']==0 for l in ev(Z))); ev("STAGE.S.black=false"); ev(TICK,4)
    # ---- réglage du poste
    for q,(nz,ns) in {1:(4,0),3:(8,2),0:(0,0),2:(6,1)}.items():
        ev("(q)=>{const e=document.querySelector('#gcPanel [data-glm=q]');e.value=q;e.dispatchEvent(new Event('change',{bubbles:true}))}",str(q)); pg.wait_for_timeout(2600); ev(TICK,2); z=ev(Z)
        chk('réglage %d : %d zones, %d ombre(s), budget des projecteurs tenu au courant'%(q,nz,ns), len(z)==nz and sum(l['sh'] for l in z)==ns and ev("APP.extraShadows")==ns and ev("APP.store.get('gcLum')")==q, (len(z),sum(l['sh'] for l in z),ev("APP.extraShadows")))
    chk('les ombres vont aux zones les plus longues (la première de la liste)', ev(Z)[0]['sh'])
    pr=ev("APP.renderer.info.programs.length"); chk('les anciens programmes des matières sont oubliés à chaque changement (sinon, au troisième, la scène restait noire)', pr<140, pr)
    ev(UNI,'#ffffff'); ev("GCLED.gc().lum.k=1"); ev(TICK,3); pg.wait_for_timeout(2000); g2=ev(GRAB,''); chk('après ces changements de réglage, la salle est toujours éclairée (les matières se sont bien refabriquées)', g2['plus']>1.5 and g2['noir']<97, g2); ev("GCLED.gc().lum.k=2")
    # ---- reflets
    r=ev(RF); chk('reflets : un rectangle par barre, visibles pour les barres au-dessus du sol, posés sur le sol', r['on'] and r['n']==nb and 0<r['vis']<=nb and r['op']>.004 and all(abs(y-r['ys'][0])<.6 for y in r['ys']), r)
    geo=ev("(()=>{const g=APP.scene.children.find(o=>o.name==='gcRefl'),m=g.children.find(m=>m.visible),P=m.geometry.attributes.position.array,C=APP.persp.getWorldPosition(new APP.persp.position.constructor()),i=g.children.indexOf(m),r=[...GCLED.RTB?GCLED.RTB.values():[]][i];const cx=(P[0]+P[3]+P[6]+P[9])/4,cz=(P[2]+P[5]+P[8]+P[11])/4;return {cx,cz,C:[C.x,C.y,C.z],fin:P.every(Number.isFinite)}})()")
    chk('reflets : des coordonnées finies', geo['fin'], geo)
    o1=r['op']; ev("(()=>{const e=document.querySelector('#gcPanel [data-glm=refl]');e.value=.6;e.dispatchEvent(new Event('change',{bubbles:true}))})()"); ev(TICK,3); o2=ev(RF)['op']; chk('« Reflets au sol » plus haut : reflets plus forts', o2>o1*1.5, (o1,o2))
    ev("(()=>{const e=document.querySelector('#gcPanel [data-glm=refl]');e.value=0;e.dispatchEvent(new Event('change',{bubbles:true}))})()"); ev(TICK,3); chk('« Reflets au sol » à 0 : sol mat, aucun reflet', not ev(RF)['on'])
    ev("GCLED.gc().lum.refl=.3"); ev(TICK,3)
    c0=ev("APP.persp.position.toArray()"); ev("APP.persp.position.y+=3;APP.persp.updateMatrixWorld()"); ev(TICK,2); a=ev("(()=>{const g=APP.scene.children.find(o=>o.name==='gcRefl'),m=g.children.find(m=>m.visible);return m?[...m.geometry.attributes.position.array].map(v=>Math.round(v*100)/100):null})()"); ev("(c)=>{APP.persp.position.fromArray(c);APP.persp.updateMatrixWorld()}",c0); ev(TICK,2); a2=ev("(()=>{const g=APP.scene.children.find(o=>o.name==='gcRefl'),m=g.children.find(m=>m.visible);return m?[...m.geometry.attributes.position.array].map(v=>Math.round(v*100)/100):null})()")
    chk('les reflets suivent la caméra (ils se déplacent quand elle bouge)', a and a2 and a!=a2, (a,a2))
    # pas de reflet dans le vide : vu de la salle, bas et loin, le reflet d'une barre de scène tomberait devant le nez de scène — il n'est pas dessiné
    VIDE="()=>{const g=APP.scene.children.find(o=>o.name==='gcRefl');let bad=0,vis=0;for(const m of g.children){if(!m.visible)continue;vis++;const p=m.geometry.attributes.position.array;const x=(p[0]+p[3]+p[6]+p[9])/4,y=p[1],z=(p[2]+p[5]+p[8]+p[11])/4,f=APP.floorAt(x,y+.02,z,.03);if(!(Number.isFinite(f)&&Math.abs(f-y)<.07))bad++}return {vis,bad}}"
    for nom,pos in (('au-dessus de la scène',None),('du fond de la salle','far')):
        if pos: ev("(()=>{const c=APP.persp,t=c.position.clone();c.getWorldDirection(t);c.position.addScaledVector(t,-9);c.position.y=Math.max(.6,c.position.y-2.5);c.updateMatrixWorld()})()")
        pg.wait_for_timeout(450); ev(TICK,3); pg.wait_for_timeout(450); ev(TICK,3); v=ev(VIDE); chk('aucun reflet dessiné dans le vide, caméra '+nom, v['bad']==0, v)
    ev("(c)=>{APP.persp.position.fromArray(c);APP.persp.updateMatrixWorld()}",c0); pg.wait_for_timeout(450); ev(TICK,3)
    # ---- annuler, enregistrer, rouvrir, supprimer
    d=ev("STAGE.serialize()"); chk('les réglages du projet sont enregistrés (force, reflets)', json.loads(d)['ext']['gc']['lum']=={'k':2,'refl':.3}, json.loads(d)['ext']['gc'].get('lum'))
    ev("AI.run('set_show',{live:false})"); pg.wait_for_timeout(400); ev(TICK,4); z=ev(Z); chk('sortie du mode spectacle : zones et reflets coupés', all(not l['v'] for l in z) and not ev(RF)['on'], z)
    ev("STAGE.loadShow({name:'Vide',objs:[]})"); pg.wait_for_timeout(400); ev(TICK,4); chk('projet sans barres : plus aucune zone, plus aucun reflet, budget rendu', len(ev(Z))==0 and ev(RF)['n']==0 and ev("APP.extraShadows")==0, (ev(Z),ev(RF)))
    ev("(d)=>STAGE.loadShow(JSON.parse(d))",d); pg.wait_for_timeout(1200); ev(TICK,4); chk('projet rouvert : les zones reviennent, avec leurs réglages', len(ev(Z))==6 and ev("GCLED.gc().lum.k")==2)
    chk('aucune erreur dans la page', not errs, errs[:4]); b.close()
print('TOUT BON' if ok else 'ÉCHECS : voir plus haut'); sys.exit(0 if ok else 1)
