# 4.75.0 — outil LED by garageCube : tracé à la souris (3D, plan, face), formes, instances, effets, câblage, matériel, image (essai, source vidéo, Art-Net reçu), sauvegarde.
import sys, os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else ''); ok=ok and bool(c)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900); ev=pg.evaluate
    pg.wait_for_function('window.DOCK && window.GCLED && window.PLAN && window.DMX'); ev("try{PLAN.P.on&&PLAN.toggle(false)}catch(e){}"); ev("DOCK.setDomain('led')"); pg.wait_for_timeout(600)
    chk('onglet LED : le panneau s\'ouvre', ev("getComputedStyle(document.querySelector('#gcPanel')).display")=='block')
    chk('quinze outils LED dans la barre', ev("[...document.querySelectorAll('#rail [data-t]')].map(b=>b.dataset.t).filter(t=>t.startsWith('gc')).length")==15)
    # --- tracé à la souris dans la vue 3D, sur le plan de face
    ev("(()=>{APP.camera.position.set(0,2,9);APP.orbit.target.set(0,2,-2);APP.orbit.update()})()"); pg.wait_for_timeout(300)
    pg.click('#rail [data-t="gcdraw"]'); chk('outil de tracé armé', ev("GCLED.mode")=='draw')
    sc=lambda x,y,z: ev("(p)=>{const v=GCLED.group.position.clone().set(p[0],p[1],p[2]).project(APP.camera),r=APP.canvas.getBoundingClientRect();return [r.left+(v.x+1)/2*r.width,r.top+(1-v.y)/2*r.height]}",[x,y,z])
    for pt in [(1,1,-2),(3.5,1,-2),(3.5,2.26,-2)]:
        x,y=sc(*pt); pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(120)
    pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    bars=ev("GCLED.gc().bars.map(b=>[b.len,b.a,b.b])")
    chk('2,5 m → 1 + 1 + 0,5 ; puis 1,26 m aimanté à 1,25 → 1 + 0,25', [x[0] for x in bars]==[1,1,.5,1,.25], bars)
    chk('angle droit gardé (x constant sur le montant)', abs(bars[3][1][0]-3.5)<.02 and abs(bars[4][2][1]-2.25)<.03, bars[3:])
    # glisser tourne toujours la vue : pas de point posé
    x,y=sc(-2,3,-2); pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move(x+60,y+10,steps=4); pg.mouse.up(); pg.wait_for_timeout(200)
    chk('glisser ne pose pas de point', ev("GCLED.U.pts.length")==0 and ev("GCLED.gc().bars.length")==5)
    ev("(()=>{APP.camera.position.set(0,2,9);APP.orbit.target.set(0,2,-2);APP.orbit.update()})()"); pg.wait_for_timeout(300)
    # --- sélection et déplacement à la souris
    pg.click('#rail [data-t="gcsel"]'); x,y=sc(1.5,1,-2); pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(200)
    chk('clic : une barre choisie', ev("GCLED.U.sel.size")==1)
    pg.mouse.dblclick(x,y); pg.wait_for_timeout(200); chk('double-clic : toute la ligne', ev("GCLED.U.sel.size")==5)
    x2,y2=sc(1.5,2,-2); pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move((x+x2)/2,(y+y2)/2,steps=3); pg.mouse.move(x2,y2,steps=3); pg.mouse.up(); pg.wait_for_timeout(300)
    a=ev("GCLED.gc().bars[0].a"); chk('glisser : la ligne monte de 1 m', abs(a[1]-2)<.06 and abs(a[0]-1)<.06, a)
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(500); chk('annuler : retour à 1 m de haut', abs(ev("GCLED.gc().bars[0].a[1]")-1)<.01)
    # --- réglages par barre
    ev("GCLED.tool('sel'); GCLED.U.sel=new Set(GCLED.gc().bars.slice(0,2).map(b=>b.id)); GCLED.panel()")
    pg.select_option('#gcPanel [data-gb="diff"]','nu'); pg.select_option('#gcPanel [data-gb="kind"]','white'); pg.wait_for_timeout(300)
    chk('diffuseur et type par barre', ev("GCLED.gc().bars.map(b=>b.kind+b.diff).join()")=='whitenu,whitenu,rgbblanc,rgbblanc,rgbblanc')
    chk('blanc pur 1 m : 60 points, 60 canaux', ev("GCLED.RTB.get(GCLED.gc().bars[0].id).np")==60 and ev("GCLED.wire().circuits[0].items[0].ch")==60)
    # --- plan : clic à plat, bascule du plan de dessin
    ev("GCLED.tool(null); GCLED.gc().bars.length=0; GCLED.gc().rev++; PLAN.toggle(true)"); pg.wait_for_timeout(700); ev("GCLED.tool('draw')"); pg.wait_for_timeout(300)
    pp=lambda x,z: ev("(p)=>{const r=PLAN.cv.getBoundingClientRect();return [r.left+PLAN.P.ox+p[0]*PLAN.P.s, r.top+PLAN.P.oy+p[1]*PLAN.P.s]}",[x,z])
    for pt in [(-1,1),(1,1)]:
        x,y=pp(*pt); pg.mouse.click(x,y); pg.wait_for_timeout(150)
    pg.keyboard.press('Enter'); bs=ev("GCLED.gc().bars.map(b=>[b.a,b.b])")
    chk('plan : 2 m à plat, au sol', len(bs)==2 and ev("GCLED.gc().plane.k")=='sol' and abs(bs[0][0][2]-1)<.05 and abs(bs[0][0][1])<.001, bs)
    ev("PLAN.setView('face')"); pg.wait_for_timeout(500)
    fp=lambda x,y: ev("(p)=>{const r=PLAN.cv.getBoundingClientRect();return [r.left+PLAN.P.ox+p[0]*PLAN.P.s, r.top+PLAN.P.oy-p[1]*PLAN.P.s]}",[x,y])
    for pt in [(0,1),(0,3)]:
        x,y=fp(*pt); pg.mouse.click(x,y); pg.wait_for_timeout(150)
    pg.keyboard.press('Enter'); bs=ev("GCLED.gc().bars.slice(2).map(b=>[b.a,b.b])")
    chk('vue de face : 2 m debout', len(bs)==2 and ev("GCLED.gc().plane.k")=='face' and abs(bs[1][1][1]-3)<.05 and abs(bs[0][0][2]+2)<.001, bs)
    ev("PLAN.setView('plan'); PLAN.toggle(false); GCLED.tool(null); GCLED.gc().bars.length=0; GCLED.gc().rev++")
    # --- formes
    n=ev("(()=>{const G=GCLED,U=G.U,o={}; G.gc().plane={k:'face',v:-2}; for(const k of ['poly','etoile','grille','tetra','cube','octa','dodeca','icosa']){const n0=G.gc().bars.length; U.shape={...U.shape,kind:k,n:5,c:1,cols:3,rows:2}; U.sc=[0,1,-2]; G.addShape(); o[k]=G.gc().bars.length-n0;} return o})()")
    chk('formes : nombre de barres', n=={'poly':5,'etoile':10,'grille':17,'tetra':6,'cube':12,'octa':12,'dodeca':30,'icosa':30}, n)
    chk('solides : face vers l\'extérieur, connecteurs comptés par arête', ev("GCLED.gc().bars.filter(b=>b.solid).length")==90 and ev("GCLED.gc().bars.filter(b=>b.or==='ext').length")==90)
    # --- instances
    ev("(()=>{const G=GCLED; G.gc().bars.length=0; G.gc().rev++; G.U.shape={...G.U.shape,kind:'cadre',w:1,h:1}; G.U.sc=[0,2,-2]; G.addShape(); G.U.rep={n:4,dx:1.5,dy:0,dz:0,rot:0,link:true,piv:'sel'}; G.repeat();})()")
    chk('répéter : 4 cadres, 3 instances, 16 barres', ev("[GCLED.gc().bars.length,GCLED.gc().inst.length,GCLED.count]")==[4,3,16])
    ev("GCLED.U.sel=new Set(GCLED.gc().bars.map(b=>b.id)); GCLED.move(GCLED.group.position.clone().set(0,1,0))"); pg.wait_for_timeout(200)
    chk('le motif monte : les instances suivent', ev("Math.min(...GCLED.eff().map(b=>Math.min(b.a[1],b.b[1])))")==2.5)
    ev("(()=>{const G=GCLED,i=G.gc().inst[0]; G.select(G.eff().find(b=>b.inst===i.id).id); G.detach();})()")
    chk('détacher : 8 barres réelles, 2 instances', ev("[GCLED.gc().bars.length,GCLED.gc().inst.length,GCLED.count]")==[8,2,16])
    # --- effets
    ev("(()=>{const G=GCLED; G.U.sel=new Set(G.gc().bars.slice(0,4).map(b=>b.id)); G.U.ef.r0=0; G.U.ef.r1=90; G.effect('prog');})()")
    chk('rotation progressive 0 → 90', ev("GCLED.gc().bars.slice(0,4).map(b=>b.roll)")==[0,30,60,90])
    ev("GCLED.U.ef.dx=0; GCLED.U.ef.dy=0; GCLED.U.ef.dz=.5; GCLED.effect('esc')"); chk('décalage en escalier', ev("GCLED.gc().bars.slice(0,4).map(b=>b.a[2])")==[-2,-1.5,-1,-.5])
    # --- câblage
    ev("(()=>{const G=GCLED,g=G.gc(); g.bars.length=0; g.inst.length=0; g.rev++; g.plane={k:'face',v:-2}; G.tool('draw'); const V=(x,y)=>G.group.position.clone().set(x,y,-2); G.click(V(-5,2),true); G.click(V(5,2),true); G.finish(); G.tool(null);})()")
    w=ev("(()=>{const W=GCLED.wire();return {c:W.circuits.map(c=>[c.len,c.ch,c.uni,c.t2,c.items.map(i=>i.addr)]),al:W.alerts,cab:W.cables}})()")
    chk('10 m : un circuit de 8 m (480 canaux, T2 au milieu) puis 2 m', [x[:4] for x in w['c']]==[[8,480,1,4],[2,120,2,-1]] and w['c'][0][4][:3]==[1,61,121], w)
    ev("GCLED.gc().wire.from=[-5,0,-2]; GCLED.gc().rev++"); al=ev("GCLED.wire().alerts")
    chk('alimentation trop loin du second circuit : alerte', len(al)==1 and 'Circuit 2' in al[0], al)
    ev("GCLED.gc().wire.from=null; GCLED.tool('wire'); const ids=GCLED.gc().bars.map(b=>b.id); GCLED.wireClick(ids[9]); GCLED.wireClick(ids[8]); GCLED.tool(null)")
    w=ev("GCLED.wire().circuits.map(c=>[c.man,c.items.length,c.links.length])"); chk('circuit à la main : 2 barres, passe en premier', w[0][:2]==[True,2] and len(w)==2, w)
    rows=ev("(()=>{GCLED.U.tab='mat';GCLED.panel();return [...document.querySelectorAll('#gcPanel table tr')].map(r=>r.innerText.replace(/\\s+/g,' ').trim())})()")
    chk('matériel : 10 barres de 1 m, 20 pièces de montage, 2 T1, 1 T2', any(r=='Barre sfx-01 1 m RVB 10' for r in rows) and any(r.endswith('(vis M4) 20') for r in rows) and any('(T1) 2' in r for r in rows) and any('(T2) 1' in r for r in rows), rows)
    h=ev("GCLED.docHtml()"); chk('fiche : deux vues, circuits, matériel', h.count('<svg')==2 and 'Ordre de branchement' in h and 'Contrôleur Art-Net' in h)
    # --- image : Art-Net reçu
    ev("(()=>{const g=GCLED.gc(); g.wire.man=[]; g.rev++; g.img.mode='artnet'; g.bright=1; const u=new Uint8Array(512); u[0]=255;u[1]=0;u[2]=0; u[60]=0;u[61]=255;u[62]=0; DMX.inject(1,u);})()"); pg.wait_for_timeout(600)
    px=ev("(()=>{const ids=GCLED.wire().circuits[0].items.map(i=>i.id),r0=GCLED.RTB.get(ids[0]),r1=GCLED.RTB.get(ids[1]);return [[...r0.buf.slice(0,6)],[...r1.buf.slice(0,3)]]})()")
    chk('Art-Net reçu : pixel 1 rouge, barre 2 pixel 1 vert', px==[[255,0,0,0,0,0],[0,255,0]], px)
    # --- image : source vidéo
    ev("(()=>{GCLED.U.tab='img';GCLED.gc().img.mode='video';GCLED.gc().rev++;GCLED.panel()})()"); pg.click('#gcPanel [data-ga="newsrc"]'); pg.wait_for_timeout(1500)
    chk('source invisible créée et choisie', ev("!!GCLED.gc().img.src && STAGE.LEDX.cfg(STAGE.S.objs.find(o=>o.id===GCLED.gc().img.src)).virtual===true"))
    ev("(()=>{const o=STAGE.S.objs.find(o=>o.id===GCLED.gc().img.src); STAGE.LEDX.cfg(o).content='mire'; })()"); pg.wait_for_timeout(1500)
    lit=ev("[...GCLED.RTB.values()].reduce((s,r)=>s+r.buf.reduce((a,b)=>a+b,0),0)"); chk('les barres lisent l\'image de la source', ev("GCLED.U.live")=='ok' and lit>1000, [ev("GCLED.U.live"),lit])
    # --- sauvegarde, rechargement
    ev("GCLED.gc().img.mode='test'"); s=ev("STAGE.serialize()"); ev("STAGE.loadShow(STAGE.blankShow())"); pg.wait_for_timeout(600); chk('projet vide : plus de barres', ev("GCLED.count")==0 and ev("GCLED.RTB.size")==0)
    ev("(s)=>STAGE.loadShow(JSON.parse(s))",s); pg.wait_for_timeout(800); chk('rechargé : 10 barres, 2 circuits', ev("[GCLED.count,GCLED.RTB.size,GCLED.wire().circuits.length]")==[10,10,2])
    ev("DOCK.setDomain('lum')"); pg.wait_for_timeout(400); chk('autre onglet : panneau fermé, outil rendu', ev("getComputedStyle(document.querySelector('#gcPanel')).display")=='none' and ev("GCLED.mode")==None)
    chk('aucune erreur', not errs, errs[:4]); b.close()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
