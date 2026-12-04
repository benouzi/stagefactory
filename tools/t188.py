# 4.79.1 — retours de Benjamin (1.12.2026, essais de l'Alpha 1) :
#  A. la « source invisible » des barres LED restait dessinée dans la salle, même supprimée (unbuild était appelé avec l'objet au lieu de son identifiant : l'ancien rendu restait, en double) ;
#  B. une source invisible n'est pas du matériel de la salle : ni cliquable dans la vue, ni sur le plan, ni poids, ni puissance, ni liste de matériel, ni légende, ni DXF, ni MVR — mais elle reste dans la liste des objets ;
#  C. décocher « Source invisible » la fait revenir partout, recocher l'efface partout ;
#  D. dans la liste des objets, la section d'un module se replie comme les autres groupes, et s'en souvient ;
#  E. un modèle de la bibliothèque qu'on modifie ne laisse plus l'ancien rendu de ses objets dans la salle (même faute).
import sys, os, json, zipfile, io; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else ''); ok=ok and bool(c)
# maillages d'un objet dans la scène : [combien, combien de visibles, combien de racines distinctes posées dans la scène]
MESH="""(id)=>{let n=0,v=0;const R=new Set();APP.scene.traverse(m=>{if(!m.isMesh||m.userData.oid!==id)return;n++;let s=true,top=m;for(let p=m;p&&p!==APP.scene;p=p.parent){if(!p.visible)s=false;top=p}if(s)v++;R.add(top.uuid)});return [n,v,R.size]}"""
ECRAN="""(p)=>{const v=new APP.THREE.Vector3(p[0],p[1],p[2]).project(APP.camera),r=APP.canvas.getBoundingClientRect();return [r.left+(v.x+1)/2*r.width,r.top+(1-v.y)/2*r.height]}"""
# couleur du plan 2D à un point de la salle (x, profondeur) : somme rouge + vert + bleu (encre sombre : petit)
PIX="""(p)=>{const c=PLAN.cv,P=PLAN.P,k=c.width/c.getBoundingClientRect().width,d=c.getContext('2d').getImageData(Math.round((P.ox+p[0]*P.s)*k),Math.round((P.oy+p[1]*P.s)*k),1,1).data;return d[0]+d[1]+d[2]}"""
POIDS="STAGE.S.objs.reduce((s,o)=>s+STAGE.weightOf(o),0)"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900); ev=pg.evaluate
    pg.wait_for_function('window.DOCK && window.GCLED && window.PLAN && window.OBJLIST && window.LAYERS && window.FILES && window.PLUGINS && PLUGINS.ready'); ev("try{PLAN.P.on&&PLAN.toggle(false)}catch(e){}"); pg.wait_for_timeout(400)
    # un cube derrière l'endroit où se posera la source (0, 1 à 4 m de haut, profondeur −8,6), pour viser « à travers » elle
    cube=ev("(()=>{const o=STAGE.place('prim-cube',{point:new APP.THREE.Vector3(0,0,-9.6),object:{userData:{}}},true);o.pos=[0,2,-9.6];STAGE.unbuild(o.id);STAGE.build(o);STAGE.touch();STAGE.select([]);return o.id})()"); pg.wait_for_timeout(400)
    box=ev("(id)=>{const B=new APP.THREE.Box3().setFromObject(STAGE.RT.get(id).root);return [B.min.toArray(),B.max.toArray()]}",cube)
    chk('(repère de l\'essai : le cube est derrière le plan de la source, dans son cadre)', box[1][2]<-8.65 and box[0][0]>-3 and box[1][0]<3 and box[0][1]>1 and box[1][1]<4, box)
    cc=[(box[0][i]+box[1][i])/2 for i in range(3)]
    ev("GCLED.api({action:'forme',forme:'cadre',largeur:2,hauteur:1,centre:[0,2.5,-2]})"); pg.wait_for_timeout(500)
    chk('des barres LED sont posées', ev("GCLED.count")==6, ev("GCLED.count"))
    w0=ev(POIDS); g0=ev("APP.rows.gear().length"); dxf0=ev("FILES.dxf().text"); leg0=ev("LAYERS.legendRows().map(r=>r.name)")
    # ---- A. créer la source invisible : rien de dessiné, rien ne reste après suppression
    ev("(()=>{DOCK.setDomain('led');GCLED.U.open=true;GCLED.U.tab='img';GCLED.gc().img.mode='video';GCLED.gc().rev++;GCLED.panel()})()"); pg.wait_for_timeout(400)
    ev("document.querySelector('#gcPanel [data-ga=newsrc]').click()"); pg.wait_for_timeout(1200)
    src=ev("GCLED.gc().img.src"); o=ev("(id)=>{const o=STAGE.byId(id);return o&&{name:o.name,virtual:o.led.virtual,pos:o.pos}}",src)
    chk('source invisible créée et choisie par les barres', bool(o) and o['virtual'] is True and o['name']=='Source LED garageCube', o)
    m=ev(MESH,src); chk('A. rien de la source n\'est dessiné dans la salle (un seul rendu, aucun maillage visible)', m[0]>0 and m[1]==0 and m[2]==1, m)
    pg.wait_for_timeout(600); chk('A. les barres lisent bien son image', ev("GCLED.U.live")=='ok', ev("GCLED.U.live"))
    chk('A. le panneau propose de régler son contenu', ev("!!document.querySelector('#gcPanel [data-ga=cfgsrc]')"))
    # une deuxième source : un autre nom, invisible elle aussi ; on la supprime aussitôt et les barres reprennent la première
    ev("document.querySelector('#gcPanel [data-ga=newsrc]').click()"); pg.wait_for_timeout(900); s2=ev("GCLED.gc().img.src"); n2=ev("(id)=>STAGE.byId(id).name",s2); m=ev(MESH,s2)
    chk('A. une deuxième source porte un autre nom, et n\'est pas dessinée non plus', s2!=src and n2=='Source LED garageCube 2' and m[1]==0 and m[2]==1, [n2,m])
    ev("(a)=>{STAGE.select([a[0]]);STAGE.removeSel();GCLED.gc().img.src=a[1];GCLED.gc().rev++;STAGE.touch()}",[s2,src]); pg.wait_for_timeout(500); chk('A. la deuxième supprimée : rien d\'elle ne reste', ev(MESH,s2)==[0,0,0], ev(MESH,s2))
    # ---- B. pas du matériel
    chk('B. poids nul, total du projet inchangé', ev("(id)=>STAGE.weightOf(STAGE.byId(id))",src)==0 and abs(ev(POIDS)-w0)<1e-9, [ev("(id)=>STAGE.weightOf(STAGE.byId(id))",src), ev(POIDS), w0])
    G=ev("APP.rows.gear()"); chk('B. absente de la liste de matériel', len(G)==g0 and not any('Mur LED' in str(r[1]) for r in G), G)
    chk('B. absente de la légende du plan', ev("LAYERS.legendRows().map(r=>r.name)")==leg0, ev("LAYERS.legendRows().map(r=>r.name)"))
    chk('B. absente du DXF', ev("FILES.dxf().text")==dxf0)
    with pg.expect_download() as dl: ev("STAGE.runAct('xmvrgo')")          # 4.91 : « xmvr » ouvre d'abord la fenêtre des fiches GDTF manquantes ; « xmvrgo » exporte
    xml=zipfile.ZipFile(dl.value.path()).read('GeneralSceneDescription.xml').decode('utf-8'); chk('B. absente du MVR (le cube, lui, y est)', 'Source LED garageCube' not in xml and xml.count('<SceneObject ')==1, xml[:600])
    chk('B. toujours dans la liste des objets (c\'est là qu\'on la choisit)', ev("(id)=>OBJLIST.rows().some(r=>r.id===id)",src))
    chk('B. pas rangée parmi les « sans poids connu »', ev("(id)=>{OBJLIST.O.f=['now'];OBJLIST.redraw();const r=OBJLIST.shown.some(r=>r.id===id);OBJLIST.O.f=[];OBJLIST.redraw();return !r}",src))
    # clic dans la vue 3D : à travers la source on atteint le cube ; sur la source seule, rien
    ev("(()=>{DOCK.setDomain('scene');GCLED.U.open=false;GCLED.panel();DOCK.view('3d');APP.camera.position.set(0,2.5,-5);APP.orbit.target.set(0,2.5,-8.6);APP.orbit.update();STAGE.select([])})()"); pg.wait_for_timeout(700)
    x,y=ev(ECRAN,cc); pg.mouse.click(x,y); pg.wait_for_timeout(500); chk('B. clic « à travers » la source : c\'est le cube derrière qui est choisi', ev("STAGE.UI.sel")==[cube], ev("STAGE.UI.sel.map(i=>STAGE.byId(i).name)"))
    ev("STAGE.select([])"); x,y=ev(ECRAN,[-2.2,3.3,-8.6]); pg.mouse.click(x,y); pg.wait_for_timeout(500); chk('B. clic sur la source seule : rien n\'est choisi', ev("STAGE.UI.sel")==[], ev("STAGE.UI.sel.map(i=>STAGE.byId(i).name)"))
    # cadre de sélection dans la vue 3D : le cube, pas la source
    ev("(()=>{DOCK.setDomain('lum');STAGE.select([]);document.querySelector('#rail [data-t=cadre]').click()})()"); pg.wait_for_timeout(300); chk('(repère de l\'essai : outil cadre armé)', ev("DOCK.cadre")==True)
    p0=ev(ECRAN,[-2.8,.6,-8.6]); p1=ev(ECRAN,[2.8,3.9,-8.6]); pg.mouse.move(*p0); pg.mouse.down(); pg.mouse.move((p0[0]+p1[0])/2,(p0[1]+p1[1])/2,steps=3); pg.mouse.move(*p1,steps=3); pg.mouse.up(); pg.wait_for_timeout(400)
    chk('B. cadre de sélection 3D : le cube, pas la source', ev("STAGE.UI.sel")==[cube], ev("STAGE.UI.sel.map(i=>STAGE.byId(i).name)")); pg.keyboard.press('Escape'); ev("STAGE.select([]); DOCK.setDomain('scene')")
    # plan 2D : ni dessinée, ni cliquable
    ev("DOCK.view('split')"); pg.wait_for_timeout(1200); ev("PLAN.setView('plan'); PLAN.fit(); PLAN.draw()"); pg.wait_for_timeout(500); ev("PLAN.draw()")
    h=ev("(()=>{const h=PLAN.hit(2.2,-8.6);return h?h.id:null})()"); c1=ev(PIX,[2.2,-8.6])
    chk('B. plan : rien à choisir à sa place', h!=src, h); chk('B. plan : rien de dessiné à sa place', c1>450, c1)
    # ---- C. décocher « Source invisible » : elle revient partout ; recocher : elle s'efface partout
    coche="(v)=>{STAGE.LEDX.toggle(true,'%s');const c=document.querySelector('#ledPanel [data-lk=virtual]');c.checked=v;c.dispatchEvent(new Event('change',{bubbles:true}))}"%src
    ev(coche,False); pg.wait_for_timeout(700); ev("PLAN.P.dirty=true;PLAN.draw()"); pg.wait_for_timeout(300)
    m=ev(MESH,src); c2=ev(PIX,[2.2,-8.6]); w1=ev(POIDS)
    chk('C. décochée : le mur est dessiné (un seul rendu)', m[1]>=2 and m[2]==1, m)
    chk('C. décochée : il pèse, il est sur le plan, dans la liste de matériel et la légende', w1>w0+100 and c2<200 and ev("(()=>{const h=PLAN.hit(2.2,-8.6);return h?h.id:null})()")==src and len(ev("APP.rows.gear()"))==g0+1 and len(ev("LAYERS.legendRows()"))==len(leg0)+1, [w1,w0,c2])
    ev(coche,True); pg.wait_for_timeout(700); ev("PLAN.P.dirty=true;PLAN.draw()"); pg.wait_for_timeout(300)
    m=ev(MESH,src); chk('C. recochée : plus rien de dessiné, plus de poids, plus sur le plan', m[1]==0 and m[2]==1 and abs(ev(POIDS)-w0)<1e-9 and ev(PIX,[2.2,-8.6])>450 and len(ev("APP.rows.gear()"))==g0, [m,ev(POIDS),ev(PIX,[2.2,-8.6])])
    # 4.80 : le panneau d'une source invisible ne montre plus que ce qui la concerne (avant : celui d'un mur, qui annonçait « 0 kg ») — ni dalles, ni poids, ni accroche
    t=ev("document.querySelector('#ledPanel').innerText"); chk('C. le panneau d\'une source invisible ne parle ni de poids ni d\'accroche', ' kg' not in t and 'Accroche' not in t and 'invisible' in t and 'FORMAT DE L\'IMAGE' in t.upper(), t[:300])
    ev("STAGE.LEDX.toggle(false)")
    # ---- A (suite). supprimer la source : rien ne reste
    ev("(id)=>{STAGE.select([id]);STAGE.removeSel()}",src); pg.wait_for_timeout(600)
    chk('A. supprimée : plus aucun maillage d\'elle dans la salle', ev(MESH,src)==[0,0,0], ev(MESH,src))
    ev("(()=>{DOCK.setDomain('led');GCLED.U.open=true;GCLED.U.tab='img';GCLED.panel()})()"); pg.wait_for_timeout(300)
    chk('A. supprimée : le panneau ne propose plus de la régler, et dit qu\'il n\'y a pas d\'image', ev("!document.querySelector('#gcPanel [data-ga=cfgsrc]')") and ev("GCLED.U.live")=='nosrc')
    ev("STAGE.undo()"); pg.wait_for_timeout(700); m=ev(MESH,src); chk('A. annuler la suppression : la source revient, toujours invisible, et les barres la relisent', m[0]>0 and m[1]==0 and m[2]==1 and ev("GCLED.gc().img.src")==src, m)
    # ---- D. la section du module se replie dans la liste des objets
    ev("(()=>{DOCK.setDomain('scene');GCLED.U.open=false;GCLED.panel();DOCK.view('3d');OBJLIST.win(true)})()"); pg.wait_for_timeout(900)
    L="(()=>{const t=document.querySelector('.olxw tr[data-plgfold]');return t?[t.innerText.replace(/\\s+/g,' ').trim(),document.querySelectorAll('.olxw [data-plgrow]').length,!!t.querySelector('b')]:null})()"
    a=ev(L); chk('D. titre de section du module, avec sa flèche, lignes visibles', bool(a) and a[0].startswith('▾') and 'LED BY GARAGECUBE' in a[0].upper() and a[1]>=2 and a[2], a)
    nlig=a[1] if a else 0
    pg.locator('.olxw tr[data-plgfold]').first.click(); pg.wait_for_timeout(500); c=ev(L)
    chk('D. un clic sur le titre replie la section ; le titre garde le résumé', bool(c) and c[0].startswith('▸') and c[1]==0 and 'barres LED' in c[0], c)
    chk('D. l\'état est gardé (réglage du poste)', ev("APP.store.get('plgFold',{})['led-garagecube']")==True)
    ev("STAGE.render(); OBJLIST.redraw()"); pg.wait_for_timeout(300); chk('D. la section reste repliée quand la liste se redessine', ev(L)[1]==0)
    pg.locator('.olxw tr[data-plgfold]').first.click(); pg.wait_for_timeout(500); d=ev(L)
    chk('D. un second clic la déplie', bool(d) and d[0].startswith('▾') and d[1]==nlig and not ev("APP.store.get('plgFold',{})['led-garagecube']"), d)
    pg.locator('.olxw [data-plgrow]').nth(1).click(); pg.wait_for_timeout(500); chk('D. un clic sur une ligne ouvre toujours le module', ev("DOCK.D.dom")=='led' and ev("GCLED.U.sel.size")>0)
    ev("(()=>{try{OBJLIST.win(false)}catch(e){};DOCK.setDomain('scene');GCLED.U.open=false;GCLED.panel()})()")
    # ---- E. modifier un modèle de la bibliothèque : ses objets sont refaits, sans double
    ev("STAGE.runAct('libnew')"); pg.wait_for_timeout(300); pg.select_option('#nm_fam','micro'); pg.fill('#nm_brand','Essai'); pg.fill('#nm_model','Micro t188'); pg.fill('#nm_w','0,3'); pg.click('#modal [data-a=libok]'); pg.wait_for_timeout(400)
    tid=ev("(STAGE.LIBALL().find(t=>t.userCat)||{}).id"); chk('E. modèle créé dans la bibliothèque', bool(tid), tid)
    mic=ev("(t)=>{const o=STAGE.place(t,STAGE.hitAt(2,2),true);STAGE.select([]);return o.id}",tid); pg.wait_for_timeout(300); m0=ev(MESH,mic)
    chk('E. un objet de ce modèle est posé (un rendu)', m0[0]>0 and m0[2]==1, m0)
    ev("(t)=>{const m=document.querySelector('#modal');m.style.display='flex';m.innerHTML='<div><button id=\"t188e\" data-a=\"libedit\" data-id=\"'+t+'\">x</button></div>';document.querySelector('#t188e').click()}",tid); pg.wait_for_timeout(300)
    chk('E. la fiche du modèle s\'ouvre pour le modifier', ev("document.querySelector('#nm_model')?.value")=='Micro t188')
    pg.fill('#nm_w','0,45'); pg.click('#modal [data-a=libok]'); pg.wait_for_timeout(500); m1=ev(MESH,mic)
    chk('E. modèle modifié : l\'objet posé a toujours un seul rendu (pas d\'ancien rendu resté dans la salle)', m1[2]==1 and m1[0]==m0[0] and abs(ev("(id)=>STAGE.weightOf(STAGE.byId(id))",mic)-.45)<1e-6, [m0,m1])
    chk('unbuild accepte aussi l\'objet lui-même', ev("(id)=>{const o=STAGE.byId(id);STAGE.unbuild(o);const a=STAGE.RT.has(id);STAGE.build(o);return !a&&STAGE.RT.has(id)}",mic) and ev(MESH,mic)[2]==1)
    chk('aucune erreur de page', not errs, errs[:4]); b.close()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
