# 4.90.0 — quatre demandes de Benjamin du 4.12.2026 (15 h 57 à 16 h 03) :
#  A. « les vitres de tous les appareils sont noires… je préférerais que ce soit transparent pour plus de réalisme » : éteint, un appareil montre le fond de sa vitre (Fresnel, réflecteur, lentille, LED) sous un reflet de verre.
#  B. capture d'une barre LED : « ce genre d'ombre c'est un peu dommage » : la lyre et le socle d'une barre (source étalée) ne lui font plus une grande ombre dure.
#  C. « s'il n'y a pas la place pour mettre les angles on ne peut pas ajouter plus de travées » : le nombre de travées est borné par la place des pièces de jonction.
#  D. « le design de la fenêtre du pupitre ne va plus avec le reste » : le pupitre aux couleurs du logiciel.
import sys, os, json; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_DV']='1'; os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, str(info)[:500] if not c else '', flush=True); ok=ok and bool(c)
# la vitre d'un appareil : matières posées dessus, état du disque lumineux, luminance moyenne de l'image autour de son centre
VIT="(id)=>{const r=STAGE.RT.get(id),out=[];r.root.traverse(m=>{if(m.isMesh&&m.visible&&m.material&&/^vitre-/.test(m.material.name||''))out.push(m.material.name)});return {mats:[...new Set(out)].sort(),op:r.lensMat.opacity,tr:r.lensMat.transparent,dw:r.lensMat.depthWrite,type:r.lensMat.type,near:r.light.shadow?r.light.shadow.camera.near:null,self:r.selfNear||0}}"
LUM="""([x,y,z,rad])=>new Promise(res=>requestAnimationFrame(()=>requestAnimationFrame(()=>{const V=APP.persp.position.constructor,p=new V(x,y,z).project(APP.camera),c=document.createElement('canvas');c.width=APP.canvas.width;c.height=APP.canvas.height;const g=c.getContext('2d');g.drawImage(APP.canvas,0,0);const cx=(p.x+1)/2*c.width|0,cy=(1-p.y)/2*c.height|0,d=g.getImageData(Math.max(0,cx-rad),Math.max(0,cy-rad),rad*2,rad*2).data;let s=0,mx=0;for(let i=0;i<d.length;i+=4){const v=(d[i]+d[i+1]+d[i+2])/3;s+=v;if(v>mx)mx=v}res([Math.round(s/(d.length/4)*10)/10,mx])})))"""
CNT="""(th)=>new Promise(res=>requestAnimationFrame(()=>requestAnimationFrame(()=>{const c=document.createElement('canvas');c.width=APP.canvas.width;c.height=APP.canvas.height;const g=c.getContext('2d');g.drawImage(APP.canvas,0,0);const d=g.getImageData(0,0,c.width,c.height).data;let n=0;for(let i=0;i<d.length;i+=4)if((d[i]+d[i+1]+d[i+2])/3>th)n++;res(n)})))"""          # nombre de points de l'image plus clairs qu'un seuil
LENS="(id)=>{const r=STAGE.RT.get(id),V=APP.persp.position.constructor;let p=null;r.root.updateMatrixWorld(true);r.root.traverse(m=>{if(m.isMesh&&m.material===r.lensMat&&!p){m.geometry.computeBoundingBox();p=m.geometry.boundingBox.getCenter(new V()).applyMatrix4(m.matrixWorld)}});return p?[p.x,p.y,p.z]:null}"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900); ev=pg.evaluate; pg.wait_for_function("window.PANELS && PANELS.ready && window.DESK && window.PONTS",timeout=90000); pg.wait_for_timeout(1200)
    # ================================================= A. les vitres
    ev("AI.run('add_objects',{items:[{type:'pc1k',x:0,z:2,pan:0,tilt:70},{type:'decoupe',x:-1.5,z:2,pan:0,tilt:70},{type:'blinder',x:1.5,z:2,pan:0,tilt:70},{type:'wash',x:3,z:2,pan:0,tilt:70},{type:'barre',x:-3.5,z:2,pan:0,tilt:70},{type:'spot',x:4.5,z:2,pan:0,tilt:70}]})"); pg.wait_for_timeout(500)
    ids={o[0]:o[1] for o in ev("STAGE.S.objs.map(o=>[o.type,o.id])")}; ev("STAGE.select([])"); ev("STAGE.S.objs.forEach(o=>{o.dim=0})"); DIMS="([id,v])=>{STAGE.byId(id).dim=v}"
    want={'pc1k':['vitre-fresnel','vitre-glass'],'decoupe':['vitre-deep','vitre-glass'],'blinder':['vitre-glass','vitre-refl'],'wash':['vitre-led'],'barre':['vitre-ledbar'],'spot':['vitre-deep','vitre-glass']}
    got={k:ev(VIT,ids[k]) for k in want}
    chk('chaque famille a le fond de vitre qui lui revient (Fresnel, lentille, réflecteur, LED) et un reflet de verre sauf sur les LED', all(got[k]['mats']==want[k] for k in want), {k:got[k]['mats'] for k in want})
    chk('éteint : le disque lumineux est effacé (opacité 0), il ne cache plus la vitre', all(got[k]['op']==0 and got[k]['tr'] and got[k]['dw'] is False for k in want), {k:(got[k]['op'],got[k]['tr']) for k in want})
    chk('les fonds de vitre sont des matières éclairées (visibles sous la lumière de travail, noires dans le noir)', ev("(()=>{let n=0,bad=0;APP.scene.traverse(m=>{if(m.isMesh&&/^vitre-/.test(m.material.name||'')){n++;if(m.material.type!=='MeshStandardMaterial')bad++}});return [n,bad]})()")[1]==0)
    ev("(()=>{APP.camera.position.set(0,.9,4.6);APP.orbit.target.set(0,.3,2);APP.orbit.update()})()"); pg.wait_for_timeout(1500)
    c=ev(LENS,ids['pc1k']); l0=ev(LUM,[*c,5]); chk('sous la lumière de travail, la vitre du PC n\'est plus un disque noir', l0[0]>40, l0)
    ev("AI.run('set_show',{live:true})"); pg.wait_for_timeout(2500); l1=ev(LUM,[*c,5]); chk('dans le noir, appareil éteint : la vitre s\'assombrit avec la salle (rien ne brille tout seul ; il ne reste que la veilleuse du mode spectacle)', l1[0]<l0[0]*.75 and l1[0]<45, (l0,l1))
    ev(DIMS,[ids['pc1k'],1]); pg.wait_for_timeout(1500); g=ev(VIT,ids['pc1k']); l2=ev(LUM,[*c,5])
    chk('allumé : le disque lumineux repasse devant, la vitre brille', g['op']==1 and l2[0]>150, (g['op'],l2))
    ev(DIMS,[ids['pc1k'],0]); pg.wait_for_timeout(1200); pg.wait_for_timeout(1500); chk('éteint de nouveau : la vitre revient', ev(VIT,ids['pc1k'])['op']<.1, ev(VIT,ids['pc1k'])['op'])
    # ================================================= B. l'ombre de la barre
    gb=got['barre']; chk('barre LED : ce qui est à moins de 62 cm (sa lyre, son socle) ne lui fait plus d\'ombre', abs(gb['self']-.62)<.01 and abs(gb['near']-.62)<.01, gb)
    chk('blinder : pareil, à moins de 36 cm', abs(got['blinder']['self']-.36)<.01 and abs(got['blinder']['near']-.36)<.01, got['blinder'])
    chk('les autres appareils ne changent pas (15 cm)', abs(got['pc1k']['near']-.15)<.001 and abs(got['spot']['near']-.15)<.001, (got['pc1k']['near'],got['spot']['near']))
    # mesure, dans le cas qui donnait l'ombre de Benjamin : beaucoup d'appareils, la barre n'a alors qu'une carte d'ombre légère, qui élargit l'ombre de tout ce qui est près de la source
    ev("STAGE.loadShow({name:'Barre',objs:[],salle:{...APP.VOPEN,ground:true}})"); pg.wait_for_timeout(500); ev("APP.renderer.capabilities.maxTextures=16")          # un espace vide avec son sol nu : rien d'autre que la barre et le sol
    ev("AI.run('add_objects',{items:[{type:'gc-led-100',x:0,z:0,pan:0,tilt:75,dim:1,color:'#ffffff'}"+"".join(",{type:'spot',x:%d,z:-6,pan:180,tilt:30,dim:1,zoom:10}"%(i*2-4) for i in range(5))+"]})"); bid=ev("STAGE.S.objs[0].id"); ev("STAGE.select([])"); ev("STAGE.S.haze=0")
    ev("AI.run('set_show',{live:true})"); ev("(()=>{APP.camera.position.set(.3,2.2,2.6);APP.orbit.target.set(0,.1,.3);APP.orbit.update()})()"); pg.wait_for_timeout(4500)
    kind=ev("(id)=>{const r=STAGE.RT.get(id);return [r.light.castShadow,r.occOK,r.occI!=null]}",bid); chk('la barre a bien une carte d\'ombre légère (pas une ombre réelle) dans cet essai', kind==[False,True,True], kind)
    # la tache au sol, lue le long de l'axe du faisceau tous les 10 cm, vue de dessus : elle s'éteint en douceur, sans coupure
    AXE="""()=>new Promise(res=>requestAnimationFrame(()=>requestAnimationFrame(()=>{const V=APP.persp.position.constructor,c=document.createElement('canvas');c.width=APP.canvas.width;c.height=APP.canvas.height;const g=c.getContext('2d');g.drawImage(APP.canvas,0,0);const out=[];for(let z=.7;z<=3.01;z+=.1){const p=new V(0,0,z).project(APP.camera),x=(p.x+1)/2*c.width|0,y=(1-p.y)/2*c.height|0,d=g.getImageData(x-2,y-2,5,5).data;let s=0;for(let i=0;i<d.length;i+=4)s+=(d[i]+d[i+1]+d[i+2])/3;out.push(Math.round(s/25*10)/10)}res(out)})))"""
    worst=None
    for tilt in (75.5,68,60):
        ev("([id,t])=>{STAGE.byId(id).tilt=t}",[bid,tilt]); ev("(()=>{APP.camera.position.set(0,7,2.01);APP.orbit.target.set(0,0,2);APP.orbit.update()})()"); pg.wait_for_timeout(3500); L=ev(AXE)
        jump=max((L[i]-L[i+1])/max(L[i],1) for i in range(len(L)-1) if L[i]>10); up=max(L[i+1]-L[i] for i in range(len(L)-1)); worst=max(worst or 0,jump)
        chk('inclinaison %s° : la tache s\'éteint en douceur le long de l\'axe (pas de coupure droite, pas de bandes)'%tilt, L[0]>60 and jump<.4 and up<6, (round(jump,2),up,L))
    ev("AI.run('set_show',{live:false})"); pg.wait_for_timeout(300)
    # ================================================= C. les travées qui se montent
    ev("STAGE.loadShow({name:'Travées',objs:[]})"); pg.wait_for_timeout(400)
    F="([L,D,d,w,ser])=>{const r=PONTS.baysFit({type:'travees',series:ser||'prolyte-h30v',lengthMm:L,depthMm:D,...(d?{bayDir:d}:{})},w);return [r.n,r.max,r.all,r.why]}"
    r=ev(F,[8600,6300,None,8]); chk('8,60 m en H30V, 8 travées demandées : 6 au plus (une jonction prend 1 m, et il faut au moins 25 cm entre deux)', r[0]==6 and r[1]==6 and r[2]==[2,3,4,5,6] and '1,00 m' in r[3] and 'Ramené à 6' in r[3] and '25 cm' in r[3], r)
    r=ev(F,[8000,6000,None,8]); chk('8,00 m : 8 travées se montent (jonctions bout à bout), 7 non', r[0]==8 and r[2]==[2,3,4,5,6,8] and r[3]=='', r)
    r=ev(F,[8000,6000,None,7]); chk('… 7 demandées : ramené à 6, et la phrase dit lesquelles se montent', r[0]==6 and 'Ramené à 6' in r[3] and '2, 3, 4, 5, 6, 8' in r[3], r)
    r=ev(F,[8000,6000,'jc',8]); chk('ponts intermédiaires de jardin à cour : c\'est la profondeur (6 m) qui compte', r[0]==6 and '6,00 m' in r[3], r)
    r=ev(F,[1500,3000,None,2]); chk('1,50 m : aucun pont intermédiaire ne tient', r[0]==0 and r[1]==0 and 'Pas la place' in r[3], r)
    r=ev(F,[8600,6300,None,8,'prolyte-h40v']); chk('en H40V le bras fait 60 cm : encore moins de travées (5 au plus sur 8,60 m)', r[1]==5 and '1,20 m' in r[3] and '60 cm' in r[3], r)
    # la fenêtre
    SETM="([k,v])=>{const e=document.querySelector('#modal [data-sp=\"'+k+'\"]');e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}))}"
    ev("PONTS.structOpen()"); pg.wait_for_timeout(200); ev("document.querySelector('#modal [data-pa=stype][data-id=travees]').click()"); pg.wait_for_timeout(150)
    for k,v in [('series','prolyte-h30v'),('lengthMm',8.6),('depthMm',6.3),('heightMm',5),('bays',8)]: ev(SETM,[k,v])
    pg.wait_for_timeout(250); st=ev("(()=>{const e=document.querySelector('#modal [data-sp=bays]');return [e.value,e.max,e.previousElementSibling.textContent,document.querySelector('#modal').textContent.includes('8 travées ne se montent pas'),document.querySelector('#stSum').textContent]})()")
    chk('fenêtre : 8 saisi → 6, le champ dit « 2 à 6 », la raison est écrite, l\'aperçu a 4 + 5 ponts', st[0]=='6' and st[1]=='6' and st[2]=='Travées (2 à 6)' and st[3] and '9 pont(s)' in st[4], st)
    ev(SETM,['lengthMm',1.5]); pg.wait_for_timeout(250); st=ev("(()=>{const b=document.querySelector('#modal [data-pa=sok]');return [b.disabled,document.querySelector('#modal').textContent.includes('Pas la place pour un pont intermédiaire')]})()")
    chk('gril trop petit pour un pont intermédiaire : c\'est dit, et « Poser » est bloqué', st==[True,True], st)
    ev(SETM,['lengthMm',8.6]); ev(SETM,['bays',8]); pg.wait_for_timeout(200); ev("document.querySelector('#modal [data-pa=sok]').click()"); pg.wait_for_timeout(600)
    n=ev("[STAGE.S.sups.filter(s=>s.kind==='truss').length, PONTS.nodes().filter(n=>n.tee).length]"); chk('posé : 9 ponts (4 du cadre + 5 intermédiaires), 10 tés', n==[9,10], n)
    # les tés ne se chevauchent plus : écart entre deux tés voisins du pont de face ≥ 2 bras
    gap=ev("(()=>{const f=STAGE.S.sups.find(s=>/face/.test(s.name)),xs=PONTS.nodes().filter(n=>n.tee&&Math.abs(n.at.y-f.a.y)<5).map(n=>n.at.x).sort((a,b)=>a-b);return xs.slice(1).map((x,i)=>Math.round(x-xs[i]))})()")
    chk('sur le pont de face, deux tés voisins sont à 1,43 m d\'axe en axe : la place de leurs bras (1 m) et d\'un élément', len(gap)==4 and all(abs(g-1433)<3 for g in gap), gap)
    # l'assistant
    ev("STAGE.loadShow({name:'Travées',objs:[]})"); pg.wait_for_timeout(300); r=ev("PONTS.aiStruct({type:'travees',longueur_m:8.6,profondeur_m:6.3,hauteur_m:5,travees:8,gamme:'prolyte-h30v',lointain_m:4})")
    chk('assistant : 8 travées demandées sur 8,60 m → 6 posées, et il est prévenu', r.get('ok') and len(r['ponts'])==9 and 'Ramené à 6' in (r.get('travees_ajustees') or ''), r.get('travees_ajustees'))
    ev("STAGE.loadShow({name:'Travées',objs:[]})"); pg.wait_for_timeout(300); r=ev("PONTS.aiStruct({type:'travees',longueur_m:1.5,profondeur_m:3,hauteur_m:4,travees:2,gamme:'prolyte-h30v'})")
    chk('assistant, gril trop petit : rien n\'est posé, erreur expliquée', 'erreur' in r and 'Pas la place' in r['erreur'] and ev("STAGE.S.sups.length")==0, r)
    # cubes d'angle : ils prennent moins de place
    ev("PONTS.opt&&PONTS.opt('corner','box')"); cb=ev("(()=>{const e=document.querySelector('[data-po=corner]');return !!e})()")
    # ================================================= D. le pupitre
    ev("DESK.toggle(true)"); pg.wait_for_timeout(800)
    css=ev("(()=>{const cs=s=>getComputedStyle(document.querySelector(s)),tok=k=>getComputedStyle(document.documentElement).getPropertyValue(k).trim();const probe=c=>{const d=document.createElement('i');d.style.color=c;document.body.appendChild(d);const v=getComputedStyle(d).color;d.remove();return v};return {bg:cs('#desk').backgroundColor,bgImg:cs('#desk').backgroundImage,panel:probe(tok('--panel')),h3:cs('#desk .dk-col h3').color,mute:probe(tok('--mute')),tab:cs('#desk .dk-tabs a.on').color,acc:probe(tok('--accent')),cmd:cs('#desk .dk-cmd span').color}})()")
    chk('pupitre : fond du logiciel (plus le dégradé violet)', css['bg']==css['panel'] and css['bgImg']=='none', css)
    chk('… titres dans le gris des autres panneaux, onglet actif et invite de commande dans la couleur d\'accent', css['h3']==css['mute'] and css['tab']==css['acc'] and css['cmd']==css['acc'], css)
    old=ev("(()=>{const bad=[];for(const e of document.querySelectorAll('#desk, #desk *')){if(e.tagName==='EM'||e.getAttribute('style'))continue;const c=getComputedStyle(e);for(const k of ['color','backgroundColor','borderTopColor']){const v=c[k];if(/rgb\\(42, 255, 208\\)|rgb\\(185, 168, 255\\)|rgb\\(28, 22, 54\\)|rgb\\(22, 17, 48\\)/.test(v))bad.push(e.className+' '+k+' '+v)}}return bad.slice(0,5)})()")
    chk('… plus aucune couleur de l\'ancien thème (turquoise, lavande, violets) dans le pupitre', not old, old)
    errs=[e for e in errs if 'favicon' not in e]; chk('aucune erreur dans la page', not errs, errs[:3])
    print('TOUT BON' if ok else 'ÉCHECS'); b.close(); sys.exit(0 if ok else 1)
