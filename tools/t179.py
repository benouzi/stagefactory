# 4.75.0 — LED by garageCube, gestes : longueur tapée, clavier (Ctrl+A, Ctrl+D, Suppr, flèches), boutons du panneau, circuit à la main à la souris, clic sur un circuit, exemples, mode spectacle sans projecteur.
import sys, os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else ''); ok=ok and bool(c)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900); ev=pg.evaluate
    pg.wait_for_function('window.DOCK && window.GCLED && window.PLAN && window.DMX'); ev("try{PLAN.P.on&&PLAN.toggle(false)}catch(e){}"); ev("DOCK.setDomain('led')"); pg.wait_for_timeout(500)
    ev("(()=>{APP.camera.position.set(0,2,9);APP.orbit.target.set(0,2,-2);APP.orbit.update()})()"); pg.wait_for_timeout(300)
    sc=lambda x,y,z: ev("(p)=>{const v=GCLED.group.position.clone().set(p[0],p[1],p[2]).project(APP.camera),r=APP.canvas.getBoundingClientRect();return [r.left+(v.x+1)/2*r.width,r.top+(1-v.y)/2*r.height]}",[x,y,z])
    ck=lambda x,y,z: (lambda q:(pg.mouse.move(q[0],q[1]),pg.mouse.down(),pg.mouse.up(),pg.wait_for_timeout(150)))(sc(x,y,z))
    # longueur tapée : un point, le curseur à droite, « 1.75 » Entrée
    pg.click('#gcPanel [data-ga="draw"]'); ck(0.5,1,-2); x,y=sc(2,1,-2); pg.mouse.move(x,y); pg.wait_for_timeout(150)
    pg.keyboard.type('1.75'); chk('la bulle montre la longueur tapée', '1.75' in ev("document.querySelector('#gcTip').textContent"))
    pg.keyboard.press('Enter'); pg.wait_for_timeout(200); pg.keyboard.press('Enter')
    bs=ev("GCLED.gc().bars.map(b=>b.len)"); chk('1,75 m tapé → 1 + 0,5 + 0,25', bs==[1,.5,.25], bs)
    chk('le segment part vers le curseur (horizontal)', abs(ev("GCLED.gc().bars[2].b[0]")-2.25)<.01 and abs(ev("GCLED.gc().bars[2].b[1]")-1)<.01)
    # clavier
    pg.click('#gcPanel [data-ga="sel"]'); pg.keyboard.press('Control+a'); chk('Ctrl+A : 3 barres', ev("GCLED.U.sel.size")==3)
    pg.keyboard.press('Control+d'); pg.wait_for_timeout(200); chk('Ctrl+D : 6 barres, la copie est choisie', ev("[GCLED.count,GCLED.U.sel.size]")==[6,3])
    y0=ev("GCLED.gc().bars[3].a[1]"); pg.keyboard.press('Shift+ArrowUp'); pg.wait_for_timeout(150); chk('Maj+flèche : 25 cm', abs(ev("GCLED.gc().bars[3].a[1]")-y0-.25)<.001)
    pg.keyboard.press('Delete'); pg.wait_for_timeout(150); chk('Suppr : retour à 3 barres', ev("GCLED.count")==3)
    chk('le projet garde ses objets (Suppr n\'a rien touché d\'autre)', ev("STAGE.S.objs.length")==0)
    # boutons du panneau : forme, répéter, effets
    pg.click('#gcPanel [data-gt="for"]'); pg.select_option('#gcPanel [data-gq="kind"]','cube'); pg.fill('#gcPanel [data-gq="c"]','1.5'); pg.locator('#gcPanel [data-gq="c"]').press('Tab'); pg.click('#gcPanel [data-ga="shape"]'); pg.wait_for_timeout(300)
    chk('bouton « Poser la forme » : cube de 1,5 m = 24 barres', ev("GCLED.count")==27 and ev("GCLED.U.sel.size")==24, ev("[GCLED.count,GCLED.U.sel.size]"))
    pg.fill('#gcPanel [data-gp="n"]','3'); pg.locator('#gcPanel [data-gp="n"]').press('Tab'); pg.click('#gcPanel [data-ga="repeat"]'); pg.wait_for_timeout(300); chk('bouton « Répéter » : 2 instances', ev("GCLED.gc().inst.length")==2 and ev("GCLED.count")==75)
    pg.click('#gcPanel [data-gt="eff"]'); pg.click('#gcPanel button[data-ge="rhas"]'); pg.wait_for_timeout(200); chk('effet « au hasard » appliqué au motif', ev("GCLED.gc().bars.filter(b=>b.roll).length")>10)
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(500); chk('annulé', ev("GCLED.gc().bars.filter(b=>b.roll).length")==0)
    # câblage : clic sur une ligne de circuit, circuit à la main à la souris
    ev("(()=>{const g=GCLED.gc(); g.bars.length=0; g.inst.length=0; g.wire.man=[]; g.rev++; g.plane={k:'face',v:-2}; GCLED.tool('draw'); const V=(x,y)=>GCLED.group.position.clone().set(x,y,-2); GCLED.click(V(-2,1),true); GCLED.click(V(2,1),true); GCLED.finish(); GCLED.click(V(-2,3),true); GCLED.click(V(2,3),true); GCLED.finish(); GCLED.tool('sel'); GCLED.gc().wire.merge=false; GCLED.gc().rev++})()")
    pg.click('#gcPanel [data-gt="cab"]'); pg.wait_for_timeout(200); chk('deux lignes de 4 m : 2 circuits', ev("document.querySelectorAll('#gcPanel [data-gci]').length")==2)
    pg.click('#gcPanel [data-gci="1"]'); pg.wait_for_timeout(200); chk('clic sur le circuit 2 : ses 4 barres choisies', ev("GCLED.U.sel.size")==4 and ev("[...GCLED.U.sel].every(id=>GCLED.wire().by.get(id).c.n===2)"))
    pg.click('#gcPanel [data-ga="wire"]'); chk('outil de circuit à la main', ev("GCLED.mode")=='wire')
    ck(1.5,3,-2); ck(1.5,1,-2); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    w=ev("GCLED.wire().circuits.map(c=>[!!c.man,c.items.length,c.links.map(l=>l.cables)])"); chk('circuit à la main à la souris : 2 barres, une rallonge de 5 m (2 m d\'écart + marge → 5)', w[0][0] and w[0][1]==2 and len(w)==3, w)
    chk('sorti de l\'outil par Entrée', ev("GCLED.mode")=='sel')
    # exemples, mode spectacle
    ev("STAGE.loadShow(STAGE.blankShow())"); pg.wait_for_timeout(300); pg.click('#gcPanel [data-gt="for"]')
    for k,n in [('tunnel',64),('sculpture',54),('ciel',27),('fresque',31)]:
        pg.click('#gcPanel [data-gx="%s"]'%k); pg.wait_for_timeout(250)
    chk('quatre exemples posés', ev("GCLED.count")==176, ev("GCLED.count"))
    pg.keyboard.press('Escape'); pg.keyboard.press('Control+z'); pg.wait_for_timeout(500); chk('un Ctrl+Z enlève le dernier exemple entier', ev("GCLED.count")==145, ev("GCLED.count"))
    ev("STAGE.setLive(true)"); pg.wait_for_timeout(1500); chk('mode spectacle : pas de veilleuse ni de sortie forcée, les barres comptent comme lumière', ev("APP.live===true && !APP.liveGuard"))
    # sélection au cadre (Maj + glisser dans le vide) et pivot d'une barre par un bout
    ev("(()=>{STAGE.setLive(false); STAGE.loadShow(STAGE.blankShow())})()"); pg.wait_for_timeout(400)
    ev("(()=>{const g=GCLED.gc(); g.plane={k:'face',v:-2}; GCLED.tool('draw'); const V=(x,y)=>GCLED.group.position.clone().set(x,y,-2); GCLED.click(V(-1,1),true); GCLED.click(V(1,1),true); GCLED.finish(); GCLED.click(V(-1,3),true); GCLED.click(V(0,3),true); GCLED.finish(); GCLED.tool('sel'); APP.camera.position.set(0,2,9);APP.orbit.target.set(0,2,-2);APP.orbit.update()})()"); pg.wait_for_timeout(400)
    x0,y0=sc(-1.6,.5,-2); x1,y1=sc(1.6,1.5,-2); pg.keyboard.down('Shift'); pg.mouse.move(x0,y0); pg.mouse.down(); pg.mouse.move((x0+x1)/2,(y0+y1)/2,steps=3); pg.mouse.move(x1,y1,steps=3); pg.mouse.up(); pg.keyboard.up('Shift'); pg.wait_for_timeout(200)
    chk('cadre : les 2 barres du bas seulement', ev("GCLED.U.sel.size")==2 and ev("[...GCLED.U.sel].every(id=>GCLED.gc().bars.find(b=>b.id===id).a[1]===1)"), ev("GCLED.U.sel.size"))
    ev("GCLED.select(null)"); x,y=sc(-.5,3,-2); pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(150)
    x,y=sc(-.07,3,-2); x2,y2=sc(-1,4,-2); pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move((x+x2)/2,(y+y2)/2,steps=3); pg.mouse.move(x2,y2,steps=3); pg.mouse.up(); pg.wait_for_timeout(300)
    bb=ev("GCLED.gc().bars[2]"); chk('pivot : la barre du haut se dresse autour de son entrée, 1 m gardé', bb['a']==[-1,3,-2] and abs(bb['b'][0]+1)<.02 and abs(bb['b'][1]-4)<.02, bb)
    # plan : glisser une barre ; conflit d'univers avec le patch ; outil de l'assistant
    ev("(()=>{STAGE.loadShow(STAGE.blankShow()); })()"); pg.wait_for_timeout(300)
    r=ev("AI.TOOLS.find(t=>t.name==='led_garagecube').execute({action:'forme',forme:'cadre',largeur:2,hauteur:1,centre:[0,2,-2],plan:'face'})"); chk('assistant : cadre 2 × 1 = 6 barres, un circuit', r['barres']==6 and len(r['circuits'])==1, r)
    r=ev("AI.TOOLS.find(t=>t.name==='led_garagecube').execute({action:'repeter',exemplaires:3,decalage:[0,0,-1]})"); chk('assistant : répété 3 fois = 18 barres', r['barres']==18, r['barres'])
    ev("(()=>{const t=STAGE.LIBALL().find(t=>t.cat==='lum'&&!t.noDmx); const o=STAGE.defaults(t); o.uni=1; o.addr=1; STAGE.S.objs.push(o); STAGE.build(o); GCLED.U.tab='cab'; GCLED.gc().rev++; GCLED.panel()})()"); pg.wait_for_timeout(300)
    chk('alerte : univers 1 partagé avec un projecteur du patch', 'Univers 1' in ev("document.querySelector('#gcPanel').innerText"))
    ev("PLAN.toggle(true)"); pg.wait_for_timeout(700); ev("PLAN.setView('face'); GCLED.tool('sel'); GCLED.select(null)"); pg.wait_for_timeout(500)
    fp=lambda x,y: ev("(p)=>{const r=PLAN.cv.getBoundingClientRect();return [r.left+PLAN.P.ox+p[0]*PLAN.P.s, r.top+PLAN.P.oy-p[1]*PLAN.P.s]}",[x,y])
    y0=ev("GCLED.gc().bars[0].a[1]"); x,y=fp(-.5,1.5); x2,y2=fp(-.5,2.5); pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move((x+x2)/2,(y+y2)/2,steps=3); pg.mouse.move(x2,y2,steps=3); pg.mouse.up(); pg.wait_for_timeout(300)
    chk('vue de face du plan : glisser une barre la monte de 1 m', abs(ev("GCLED.gc().bars[0].a[1]")-y0-1)<.06, [y0, ev("GCLED.gc().bars[0].a")])
    ev("PLAN.setView('plan'); PLAN.toggle(false)")
    chk('aucune erreur', not errs, errs[:4]); b.close()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
