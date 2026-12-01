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
    tl=ev("[...document.querySelectorAll('#rail [data-t]')].map(b=>b.dataset.t)"); chk('barre de gauche : flèche, cadre, tracé, cadre de barres, polygone, circuit, panneau', tl[:7]==['gcsel','cadre','gcdraw','gcrect','gcngon','gcwire','gcpan'], tl)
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
    chk('aucune erreur', not errs, errs[:4]); b.close()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
