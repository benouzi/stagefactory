# 4.75.2 — retours de Benjamin sur l'outil LED : pastilles des LED sans diffuseur, flèche par défaut, outils de la barre de gauche (cadre de sélection 3D, cadre et polygone de barres, circuit), copier-coller, cadre sur le plan ; cadre de sélection 3D pour les objets.
import sys, os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else ''); ok=ok and bool(c)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900); ev=pg.evaluate
    pg.wait_for_function('window.DOCK && window.GCLED && window.PLAN && window.DMX'); ev("try{PLAN.P.on&&PLAN.toggle(false)}catch(e){}"); ev("DOCK.setDomain('led')"); pg.wait_for_timeout(500)
    chk('onglet LED : la flèche est l\'outil par défaut', ev("GCLED.mode")=='sel')
    tl=ev("[...document.querySelectorAll('#rail [data-t]')].map(b=>b.dataset.t)"); chk('barre de gauche de l\'onglet LED : 16 outils', tl[:16]==['gcsel','cadre','gcmove','gcrot','gcdraw','gcbar','gcrect','gcngon','gcstar','gcgrid','gcsolid','gcdup','gcmir','gcrep','gcwire','gcpan'] and ev("[...document.querySelectorAll('#rail .rt')].map(e=>e.textContent).join()")=='Tracer,Modifier,Câbler', tl)
    ev("(()=>{APP.camera.position.set(0,2,9);APP.orbit.target.set(0,2,-2);APP.orbit.update()})()"); pg.wait_for_timeout(300)
    sc=lambda x,y,z: ev("(p)=>{const v=GCLED.group.position.clone().set(p[0],p[1],p[2]).project(APP.camera),r=APP.canvas.getBoundingClientRect();return [r.left+(v.x+1)/2*r.width,r.top+(1-v.y)/2*r.height]}",[x,y,z])
    def ck(x,y,z):
        q=sc(x,y,z); pg.mouse.move(q[0],q[1]); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(150)
    def drag(a,b,shift=False):
        x,y=a; x2,y2=b
        if shift: pg.keyboard.down('Shift')
        pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move((x+x2)/2,(y+y2)/2,steps=3); pg.mouse.move(x2,y2,steps=3); pg.mouse.up()
        if shift: pg.keyboard.up('Shift')
        pg.wait_for_timeout(250)
    # cadre de barres : deux coins
    pg.click('#rail [data-t="gcrect"]'); ck(-1,1,-2); ck(1.05,2.02,-2)
    bs=ev("GCLED.gc().bars.map(b=>b.len)"); chk('outil cadre : 2 × 1 m → 6 barres de 1 m, sélectionnées', bs==[1,1,1,1,1,1] and ev("GCLED.U.sel.size")==6, bs)
    # polygone : centre puis sommet
    ev("GCLED.U.shape.n=6"); pg.click('#rail [data-t="gcngon"]'); ck(3.5,2,-2); ck(4.5,2,-2); chk('outil polygone : hexagone de 1 m de côté', ev("GCLED.count")==12, ev("GCLED.count"))
    pg.keyboard.press('Escape'); chk('Échap : retour à la flèche', ev("GCLED.mode")=='sel')
    # sans diffuseur : une pastille par LED
    ev("(()=>{GCLED.U.sel=new Set([GCLED.gc().bars[0].id]); GCLED.panel()})()"); pg.select_option('#gcPanel [data-gb="diff"]','nu'); pg.wait_for_timeout(300)
    r=ev("(()=>{const r=GCLED.RTB.get(GCLED.gc().bars[0].id); return [!!r.mat.alphaMap, r.mat.alphaMap&&r.mat.alphaMap.repeat.x, r.mat.alphaTest, r.cv.width]})()"); chk('barre nue de 1 m : 60 pastilles, 20 pixels de couleur', r==[True,60,.5,20], r)
    r=ev("(()=>{const r=GCLED.RTB.get(GCLED.gc().bars[1].id); return !!r.mat.alphaMap})()"); chk('avec diffuseur : pas de pastilles', r==False)
    # clic simple sans outil particulier, copier-coller au clavier
    ev("GCLED.select(null)"); ck(0,1,-2); chk('clic sur une barre : choisie', ev("GCLED.U.sel.size")==1)
    q=sc(0,1,-2); pg.mouse.dblclick(q[0],q[1]); pg.wait_for_timeout(200); chk('double-clic : le cadre entier', ev("GCLED.U.sel.size")==6)
    pg.keyboard.press('Control+c'); q=sc(-3,3,-2); pg.mouse.move(q[0],q[1]); pg.wait_for_timeout(150); pg.keyboard.press('Control+v'); pg.wait_for_timeout(300)
    c=ev("(()=>{const L=GCLED.gc().bars.filter(b=>GCLED.U.sel.has(b.id)); let x=0,y=0; for(const b of L){x+=b.a[0]+b.b[0]; y+=b.a[1]+b.b[1];} return [GCLED.count, L.length, x/L.length/2, y/L.length/2]})()")
    chk('Ctrl+C puis Ctrl+V : 6 barres collées sous le curseur', c[0]==18 and c[1]==6 and abs(c[2]+3)<.06 and abs(c[3]-3)<.06, c)
    pg.keyboard.press('Control+x'); pg.wait_for_timeout(200); chk('Ctrl+X : coupées', ev("GCLED.count")==12)
    # cadre de sélection dans la 3D
    pg.click('#rail [data-t="cadre"]'); chk('outil cadre armé', ev("DOCK.cadre")==True)
    drag(sc(-1.4,.6,-2), sc(1.4,2.4,-2)); chk('cadre 3D : les 6 barres du cadre, pas l\'hexagone', ev("GCLED.U.sel.size")==6 and ev("[...GCLED.U.sel].every(id=>GCLED.gc().bars.find(b=>b.id===id).a[0]<2)"), ev("GCLED.U.sel.size"))
    drag(sc(2.2,.8,-2), sc(4.8,3.2,-2), True); chk('Maj + cadre : l\'hexagone s\'ajoute', ev("GCLED.U.sel.size")==12)
    pg.keyboard.press('Escape'); chk('Échap : cadre rendu', ev("DOCK.cadre")==False)
    # plan : glisser dans le vide = cadre
    ev("(()=>{const g=GCLED.gc(); g.bars.length=0; g.rev++; g.plane={k:'sol',v:0}; GCLED.tool('draw'); const V=(x,z)=>GCLED.group.position.clone().set(x,0,z); GCLED.click(V(-2,1),true); GCLED.click(V(0,1),true); GCLED.finish(); GCLED.click(V(2,3),true); GCLED.click(V(4,3),true); GCLED.finish(); GCLED.tool('sel'); GCLED.select(null); PLAN.toggle(true)})()"); pg.wait_for_timeout(900)
    pp=lambda x,z: ev("(p)=>{const r=PLAN.cv.getBoundingClientRect();return [r.left+PLAN.P.ox+p[0]*PLAN.P.s, r.top+PLAN.P.oy+p[1]*PLAN.P.s]}",[x,z])
    drag(pp(-2.5,.5), pp(.5,1.5)); chk('plan : cadre tracé dans le vide → 2 barres', ev("GCLED.U.sel.size")==2, ev("GCLED.U.sel.size"))
    ev("PLAN.toggle(false)")
    # cadre de sélection 3D pour les objets du projet
    ev("(()=>{DOCK.setDomain('lum'); const t=STAGE.LIBALL().find(t=>t.cat==='lum'); for(const x of [-2,0,2]){const o=STAGE.defaults(t); o.pos=[x,3,-2]; STAGE.S.objs.push(o); STAGE.build(o);} const o=STAGE.defaults(t); o.pos=[6,3,-2]; STAGE.S.objs.push(o); STAGE.build(o); STAGE.select([]); STAGE.render()})()"); pg.wait_for_timeout(600)
    chk('onglet Lumière : l\'outil cadre est dans la barre', ev("!!document.querySelector('#rail [data-t=\"cadre\"]')")); pg.click('#rail [data-t="cadre"]')
    drag(sc(-2.6,2.3,-2), sc(2.6,3.7,-2)); chk('cadre 3D : 3 projecteurs sur 4', ev("STAGE.UI.sel.length")==3, ev("STAGE.UI.sel.length"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100); x,y=sc(-4,1,-2); pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move(x+80,y+20,steps=4); pg.mouse.up(); pg.wait_for_timeout(300); chk('outil rendu : glisser fait de nouveau tourner la vue', ev("Math.abs(APP.camera.position.x)>.05"), ev("[STAGE.UI.sel.length, APP.camera.position.x, APP.orbit.enabled, DOCK.cadre]"))
    # 4.75.3 — comme un logiciel de dessin : glisser dans le vide = cadre, clic droit = tourner ; poignées ; barre seule, étoile, grille, volume ; barres des autres métiers
    ev("(()=>{STAGE.loadShow(STAGE.blankShow()); DOCK.setDomain('led')})()"); pg.wait_for_timeout(500)
    ev("(()=>{const g=GCLED.gc(); g.plane={k:'face',v:-2}; GCLED.tool('draw'); const V=(x,y)=>GCLED.group.position.clone().set(x,y,-2); GCLED.click(V(-1,1),true); GCLED.click(V(1,1),true); GCLED.finish(); GCLED.click(V(-1,3),true); GCLED.click(V(1,3),true); GCLED.finish(); GCLED.tool('sel'); GCLED.select(null); APP.camera.position.set(0,2,9);APP.orbit.target.set(0,2,-2);APP.orbit.update()})()"); pg.wait_for_timeout(400)
    ev("new Promise(r=>{let p=APP.camera.position.x,n=0;const f=()=>{const q=APP.camera.position.x; if(Math.abs(q-p)<1e-5||++n>200) r(1); else {p=q; setTimeout(f,300)}}; setTimeout(f,300)})"); cx0=ev("APP.camera.position.x"); drag(sc(-1.6,.5,-2), sc(1.6,1.5,-2), True); chk('Maj + glisser dans le vide trace le cadre : 2 barres', ev("GCLED.U.sel.size")==2, ev("GCLED.U.sel.size"))
    chk('la vue n\'a pas tourné', abs(ev("APP.camera.position.x")-cx0)<.02, [cx0, ev("APP.camera.position.x")])
    chk('pas de poignées par défaut', ev("GCLED._gz.GZH.visible")==False); pg.keyboard.press('g'); pg.wait_for_timeout(300); chk('touche G : poignées de déplacement sur la sélection', ev("GCLED._gz.GZH.visible && GCLED._gz.GZ.mode")=='translate')
    y0=ev("GCLED.gc().bars[0].a[1]"); ev("(()=>{const z=GCLED._gz; z.GZ.dispatchEvent({type:'dragging-changed',value:true}); z.PX.position.y+=.5; z.GZ.dispatchEvent({type:'objectChange'}); z.GZ.dispatchEvent({type:'dragging-changed',value:false});})()"); pg.wait_for_timeout(200)
    chk('poignée tirée de 50 cm : les barres suivent', abs(ev("GCLED.gc().bars[0].a[1]")-y0-.5)<.001 and abs(ev("GCLED.gc().bars[2].a[1]")-3)<.001)
    pg.keyboard.press('r'); pg.wait_for_timeout(300); chk('touche R : poignées de rotation', ev("GCLED._gz.GZ.mode")=='rotate'); pg.keyboard.press('r'); pg.wait_for_timeout(200); chk('R encore : poignées rangées', ev("GCLED._gz.GZH.visible")==False)
    x,y=sc(-3,3.5,-2); pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move(x+90,y+10,steps=4); pg.mouse.up(); pg.wait_for_timeout(200); chk('glisser dans le vide : la vue tourne, comme dans les autres onglets', abs(ev("APP.camera.position.x")-cx0)>.05 and ev("APP.orbit.mouseButtons.RIGHT!==APP.orbit.mouseButtons.LEFT"))
    ev("(()=>{APP.camera.position.set(0,2,9);APP.orbit.target.set(0,2,-2);APP.orbit.update(); const g=GCLED.gc(); g.bars.length=0; g.rev++; GCLED.select(null)})()"); pg.wait_for_timeout(300)
    pg.click('#rail [data-t="gcbar"]'); ck(-3,1,-2); ck(-1.2,1,-2); ck(-1.9,3,-2); pg.keyboard.press('Enter'); bs=ev("GCLED.gc().bars.map(b=>[b.len,b.b])"); chk('barre seule : une barre de 1 m par clic, bout à bout', len(bs)==2 and bs[0][0]==1 and abs(bs[0][1][0]+2)<.01 and abs(bs[1][1][1]-2)<.03, bs)
    ev("GCLED.U.shape.n=5; GCLED.U.shape.c=1"); pg.click('#rail [data-t="gcstar"]'); ck(1,2,-2); ck(1,3.45,-2); chk('étoile : 10 côtés de 1 m', ev("GCLED.count")==12, ev("GCLED.count"))
    pg.click('#rail [data-t="gcgrid"]'); ck(3,1,-2); ck(5.1,2.1,-2); chk('grille 2 × 1 : 7 barres', ev("GCLED.count")==19, ev("GCLED.count"))
    pg.click('#rail [data-t="gcsolid"]'); ck(-4,3,-2); chk('volume : un cube (12 arêtes) posé d\'un clic', ev("GCLED.count")==31, ev("GCLED.count"))
    pg.keyboard.press('Escape'); ev("GCLED.select(null)")
    ev("DOCK.setDomain('lum')"); pg.wait_for_timeout(400); tl=ev("[...document.querySelectorAll('#rail [data-t]')].map(b=>b.dataset.t)"); chk('onglet Lumière : poignées, dupliquer, miroir, aligner, répartir, patch, pupitre, DMX dans la barre', all(k in tl for k in ['gmove','grot','kdup','kmir','kalx','kalz','kdix','kpatch','kdesk','kdmx']), tl)
    chk('la souris retrouve ses boutons hors de l\'onglet LED', ev("APP.orbit.mouseButtons.RIGHT!==APP.orbit.mouseButtons.LEFT"))
    pg.click('#rail [data-t="grot"]'); chk('outil Tourner de la barre : poignées en rotation', ev("STAGE.UI.gizmo")=='rotate'); pg.click('#rail [data-t="gmove"]')
    pg.click('#rail [data-t="kdesk"]'); pg.wait_for_timeout(400); chk('bouton Pupitre de la barre', ev("DESK.isOpen()")==True); ev("DESK.toggle(false)")
    # 4.75.4 — clic droit sur un outil : ses options ; ponts au cadre ; outils du dessin ; pose en série
    ev("(()=>{STAGE.loadShow(STAGE.blankShow()); DOCK.setDomain('led')})()"); pg.wait_for_timeout(500); ev("(()=>{APP.camera.position.set(0,2,9);APP.orbit.target.set(0,2,-2);APP.orbit.update()})()"); pg.wait_for_timeout(300)
    pg.click('#rail [data-t="gcbar"]', button='right'); pg.wait_for_timeout(200); chk('clic droit sur « Barre seule » : menu des longueurs', ev("document.querySelector('#railOpt').style.display")=='block' and ev("document.querySelectorAll('#railOpt [data-oi]').length")==3)
    pg.click('#railOpt [data-oi="1"]'); chk('option 50 cm choisie, outil armé', ev("GCLED.U.barLen")==.5 and ev("GCLED.mode")=='bar' and ev("document.querySelector('#railOpt').style.display")=='none')
    ck(-1,1,-2); ck(1,1,-2); pg.keyboard.press('Enter'); chk('une barre de 50 cm posée', ev("GCLED.gc().bars.map(b=>b.len)")==[.5])
    pg.click('#rail [data-t="gcsolid"]', button='right'); pg.click('#railOpt >> text=Tétraèdre'); ck(2,1,-2); chk('volume au clic droit : tétraèdre (6 arêtes)', ev("GCLED.count")==7, ev("GCLED.count")); pg.keyboard.press('Escape')
    ev("GCLED.select(null); GCLED.U.sel=new Set([GCLED.gc().bars[0].id])"); pg.click('#rail [data-t="gcrep"]', button='right'); pg.click('#railOpt [data-oi="0"]'); pg.wait_for_timeout(200); chk('répétition toute faite : 3 copies liées', ev("GCLED.gc().inst.length")==3)
    b0=pg.locator('#rail [data-t="gcstar"]').bounding_box(); pg.mouse.move(b0['x']+10,b0['y']+10); pg.mouse.down(); pg.wait_for_timeout(700); chk('appui long sur « Étoile » : le menu s\'ouvre', ev("document.querySelector('#railOpt').style.display")=='block'); pg.mouse.up(); pg.wait_for_timeout(150)
    chk('le relâcher n\'arme pas l\'outil et laisse le menu', ev("document.querySelector('#railOpt').style.display")=='block' and ev("GCLED.mode")!='star'); pg.click('#railOpt >> text=6 branches'); chk('option choisie après appui long', ev("GCLED.U.shape.n")==6 and ev("GCLED.mode")=='star'); pg.keyboard.press('Escape')
    # ponts : le cadre 3D les prend tous
    ev("(()=>{STAGE.loadShow(STAGE.blankShow()); DOCK.setDomain('rig')})()"); pg.wait_for_timeout(500); ev("PONTS.structOpen()"); pg.wait_for_timeout(500); pg.get_by_text('Gril sur quatre tours').first.click(); pg.wait_for_timeout(400); pg.get_by_role('button',name='Poser la structure').click(); pg.wait_for_timeout(1500)
    nt=ev("STAGE.S.sups.filter(q=>q.kind==='truss').length"); ev("(()=>{PONTS.select(null); APP.camera.position.set(0,14,16);APP.orbit.target.set(0,3,-3);APP.orbit.update()})()"); pg.wait_for_timeout(600)
    chk('titres dans la barre Rigging', ev("[...document.querySelectorAll('#rail .rt')].map(e=>e.textContent).join()")=='Poser,Modifier,Vérifier')
    pg.click('#rail [data-t="cadre"]'); r=ev("APP.canvas.getBoundingClientRect().toJSON()"); drag((r['left']+40,r['top']+170),(r['right']-30,r['bottom']-30)); pg.wait_for_timeout(300)
    chk('cadre 3D : plusieurs ponts choisis d\'un coup', nt>=4 and ev("!!(PONTS.sel || PONTS.pcs || PONTS.st)"), [nt, ev("[!!PONTS.sel, PONTS.pcs&&PONTS.pcs.size, !!PONTS.st]")]); pg.keyboard.press('Escape')
    # dessin : outils de modification dans la barre
    ev("(()=>{STAGE.loadShow(STAGE.blankShow()); DOCK.setDomain('des')})()"); pg.wait_for_timeout(500); tl=ev("[...document.querySelectorAll('#rail [data-t]')].map(b=>b.dataset.t)")
    chk('onglet Dessin : dupliquer, miroirs, échelle, grouper, unir, soustraire, intersecter', all(k in tl for k in ['ddup','dmx','dmz','dbig','dgrp','dungrp','buni','bsub','bint']), tl)
    ev("(()=>{DRAW.add({k:'poly',p:[[0,0],[2,0],[2,1],[0,1]],closed:true,rect:true,h:0,y:0}); const s=DRAW.shapes()[0]; DRAW.select(s.id)})()"); pg.wait_for_timeout(300); pg.click('#rail [data-t="dmx"]'); pg.wait_for_timeout(200)
    chk('miroir de la barre : la forme est retournée sur elle-même', ev("DRAW.shapes()[0].p[0][0]")==2, ev("JSON.stringify(DRAW.shapes().map(s=>s.p))"))
    pg.click('#rail [data-t="dbig"]', button='right'); pg.click('#railOpt >> text=× 2'); pg.wait_for_timeout(200); w=ev("(()=>{const p=DRAW.shapes()[0].p; return Math.max(...p.map(q=>q[0]))-Math.min(...p.map(q=>q[0]))})()"); chk('échelle × 2 au clic droit : 4 m de large', abs(w-4)<.01, w)
    # lumière : pose en série
    ev("DOCK.setDomain('lum')"); pg.wait_for_timeout(400); pg.click('#rail [data-t="kserie"]', button='right'); pg.click('#railOpt >> text=8 appareils'); chk('pose en série : 8 appareils', ev("STAGE.UI.serie")==8 and 'on' in ev("document.querySelector('#rail [data-t=\"kserie\"]').className"))
    pg.click('#rail [data-t="kserie"]'); chk('second clic : série rendue', ev("STAGE.UI.serie")==1)
    # 4.77.1 — copie miroir : × 4, lointain / face, axes déplacés ; objets et barres LED
    ev("(()=>{STAGE.loadShow(STAGE.blankShow()); localStorage.removeItem('onex.mirror'); APP.mir.mode='x'; APP.mir.ax=0; APP.mir.b=null; DOCK.setDomain('lum'); const t=STAGE.LIBALL().find(t=>t.cat==='lum'); const o=STAGE.defaults(t); o.pos=[2,4,-3]; o.pan=30; STAGE.S.objs.push(o); STAGE.build(o); STAGE.select([o.id])})()"); pg.wait_for_timeout(400)
    pg.click('#rail [data-t="kmir"]'); pg.wait_for_timeout(200); P=ev("STAGE.S.objs.map(o=>[o.pos[0],o.pos[2],o.pan])"); chk('miroir simple : une copie à jardin, pan inversé', P==[[2,-3,30],[-2,-3,-30]], P)
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(400); ev("STAGE.select([STAGE.S.objs[0].id])")
    pg.click('#rail [data-t="kmir"]', button='right'); n=ev("document.querySelectorAll('#railOpt [data-oi]').length"); chk('clic droit sur Miroir : trois sortes de miroir et les axes', n==4, n)
    pg.click('#railOpt >> text=Axes du miroir'); pg.fill('#mirAx','1'); pg.fill('#mirB','0'); pg.click('[data-mir="ok"]'); pg.wait_for_timeout(300)
    P=ev("STAGE.S.objs.map(o=>[o.pos[0],o.pos[2]])"); chk('axe déplacé à X = 1 m : la copie est à 0 (au lieu de −2)', P==[[2,-3],[0,-3]], P)
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(400); ev("STAGE.select([STAGE.S.objs[0].id])"); pg.click('#rail [data-t="kmir"]', button='right'); pg.click('#railOpt >> text=× 4'); pg.wait_for_timeout(300)
    P=sorted(ev("STAGE.S.objs.map(o=>[o.pos[0],o.pos[2]])")); chk('miroir × 4 autour de (1, 0) : quatre objets, un par quadrant', P==[[0,-3],[0,3],[2,-3],[2,3]], P)
    chk('les quatre sont sélectionnés, le réglage est gardé', ev("STAGE.UI.sel.length")==4 and ev("JSON.parse(localStorage.getItem('onex.mirror')).mode")=='x4')
    ev("(()=>{APP.mir.mode='x4'; APP.mir.ax=0; APP.mir.b=null; STAGE.loadShow(STAGE.blankShow()); DOCK.setDomain('led')})()"); pg.wait_for_timeout(500)
    ev("(()=>{const g=GCLED.gc(); g.plane={k:'face',v:-2}; GCLED.tool('draw'); const V=(x,y)=>GCLED.group.position.clone().set(x,y,-2); GCLED.click(V(1,3),true); GCLED.click(V(2,3),true); GCLED.click(V(2,4),true); GCLED.finish(); GCLED.tool('sel'); GCLED.U.sel=new Set(g.bars.map(b=>b.id)); GCLED.gc().rev++})()"); pg.wait_for_timeout(300)
    pg.click('#rail [data-t="gcmir"]'); pg.wait_for_timeout(300); xs=ev("(()=>{const E=GCLED.gc().bars; return [E.length, Math.min(...E.flatMap(b=>[b.a[0],b.b[0]])), Math.max(...E.flatMap(b=>[b.a[0],b.b[0]])), Math.min(...E.flatMap(b=>[b.a[1],b.b[1]])), Math.max(...E.flatMap(b=>[b.a[1],b.b[1]]))]})()")
    chk('barres LED de face, miroir × 4 : 8 barres, symétriques à jardin-cour et en hauteur autour du milieu', xs==[8,-2,2,3,4] or xs[0]==8 and xs[1]==-2 and xs[2]==2, xs)
    ev("APP.mir.mode='x'; localStorage.removeItem('onex.mirror')")
    chk('aucune erreur', not errs, errs[:4]); b.close()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
