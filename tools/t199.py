# 4.85.0 — la vue 3D sur un autre écran (Benjamin, 2.12.2026 : « il faut pouvoir l'enlever et la mettre sur un 2e écran »).
# Avant : la 3D restait en grand dans la fenêtre principale, l'autre fenêtre n'en était qu'une copie, et les panneaux étaient cachés.
#  1. la 3D QUITTE la fenêtre principale : son trou sort de la grille, les panneaux prennent la place, la barre de la vue reste ;
#  2. l'autre fenêtre reçoit l'image en direct, à sa taille exacte (redimensionnée : la vue suit) ;
#  3. souris, molette, clic, double-clic et clavier y marchent ; les étiquettes y sont recopiées ;
#  4. retour par le bouton, par le menu, ou en fermant l'autre fenêtre : la disposition d'avant revient, la disposition enregistrée garde la 3D.
import sys, os, json; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else '', flush=True); ok=ok and bool(c)
RECT="(id)=>{const r=PANELS.holder(id).getBoundingClientRect();return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]}"
SCR="(id)=>{const o=STAGE.byId(id),v=new (APP.persp.position.constructor)(o.pos[0],o.pos[1]+.15,o.pos[2]).project(APP.persp);return [Math.round((v.x+1)/2*VW()),Math.round((1-v.y)/2*VH())]}"
FRAMES="()=>new Promise(res=>{const v=document.querySelector('video');let n=0;const f=()=>{n++;v.requestVideoFrameCallback(f)};v.requestVideoFrameCallback(f);setTimeout(()=>{const c=document.createElement('canvas');c.width=160;c.height=90;const x=c.getContext('2d');x.drawImage(v,0,0,160,90);const d=x.getImageData(0,0,160,90).data;let mn=255,mx=0;for(let i=0;i<d.length;i+=4){const l=(d[i]+d[i+1]+d[i+2])/3;mn=Math.min(mn,l);mx=Math.max(mx,l)}res({n,vw:v.videoWidth,vh:v.videoHeight,mn:Math.round(mn),mx:Math.round(mx)})},1500)})"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,950); ev=pg.evaluate; pg.wait_for_function('window.DOCK && window.PLAN && window.PANELS && PANELS.ready && window.WINS')
    ev("STAGE.loadShow({name:'Deux écrans',objs:[]})"); pg.wait_for_timeout(300); ev("PLAN.toggle(true)"); pg.wait_for_timeout(700)
    v0=ev(RECT,'v3d'); p0=ev(RECT,'plan'); vw0=ev("[VW(),VH()]"); lay0=ev("JSON.stringify(PANELS.toJSON())")
    chk('au départ : la vue 3D a sa place dans la fenêtre, le plan à côté', ev("PANELS.has('v3d')") and v0[2]>300 and p0[2]>200 and vw0[0]==v0[2], (v0,p0,vw0))
    chk('barre de la vue : bouton « Autre écran »', ev("(()=>{const b=document.querySelector('#v3Bar [data-vx]');return b&&b.textContent})()")=='⇱ Autre écran')
    # ---- sortir la 3D
    with pg.expect_popup() as pop: ev("document.querySelector('#v3Bar [data-vx]').click()")
    w=pop.value; w.wait_for_selector('video'); w.set_viewport_size({'width':1200,'height':700}); pg.wait_for_timeout(900)
    chk('une vraie fenêtre « StageFactory — vue 3D » s\'ouvre', w.title()=='StageFactory — vue 3D' and ev("WINS.extOpen()") and ev("document.body.classList.contains('ext3d')"))
    chk('la 3D a quitté la fenêtre principale : son trou n\'est plus dans la grille', ev("!PANELS.has('v3d') && PANELS.extOn()"))
    p1=ev(RECT,'plan'); chk('le plan prend la place libérée', p1[2]>p0[2]+300 and p1[0]<v0[0]+20, (p0,p1))
    cov=ev("(()=>{const e=document.elementFromPoint(innerWidth/2,innerHeight/2);return e&&e.id!=='c'&&e.tagName!=='CANVAS'||!!e.closest('#dvRoot')})()"); chk('le canevas 3D n\'est plus visible ici', cov)
    chk('la vue 3D est à la taille exacte de l\'autre fenêtre', ev("[VW(),VH()]")==[1200,700], ev("[VW(),VH()]"))
    chk('la barre de la vue reste, sur toute la largeur, avec « Ramener la 3D ici »', ev("(()=>{const b=document.querySelector('#v3Bar'),r=b.getBoundingClientRect(),x=b.querySelector('[data-vx]');return r.width>=innerWidth-2&&getComputedStyle(b).display!=='none'&&x.classList.contains('on')&&x.textContent.includes('Ramener')})()"))
    chk('les panneaux commencent sous la barre', ev("Math.round(document.querySelector('#dvRoot').getBoundingClientRect().top)")==86)
    # ---- l'image
    w.evaluate("(()=>{const v=document.querySelector('video');window.NF=0;const f=()=>{window.NF++;v.requestVideoFrameCallback(f)};v.requestVideoFrameCallback(f)})()")
    ev("()=>new Promise(async res=>{for(let i=0;i<15;i++){APP.persp.position.x+=.02;APP.renderer.render(APP.scene,APP.persp);await new Promise(r=>setTimeout(r,90))}res(1)})"); f=w.evaluate(FRAMES); f['n']=w.evaluate("window.NF")
    chk('l\'image arrive en direct, à la bonne définition, et n\'est pas noire', f['n']>=3 and f['vw']>=1200 and abs(f['vw']/f['vh']-1200/700)<.02 and f['mx']-f['mn']>20, f)
    w.set_viewport_size({'width':900,'height':600}); pg.wait_for_timeout(700); chk('autre fenêtre redimensionnée : la vue suit', ev("[VW(),VH()]")==[900,600], ev("[VW(),VH()]"))
    w.set_viewport_size({'width':1200,'height':700}); pg.wait_for_timeout(700)
    # ---- souris, molette
    c0=ev("APP.persp.position.toArray().map(v=>+v.toFixed(2))"); w.mouse.move(600,350); w.mouse.down(button='right') if False else w.mouse.down(); w.mouse.move(760,400,steps=6); w.mouse.up(); ev("APP.orbit.update()"); c1=ev("APP.persp.position.toArray().map(v=>+v.toFixed(2))")
    chk('souris : la caméra tourne depuis l\'autre fenêtre', c0!=c1, (c0,c1))
    w.mouse.wheel(0,-500); pg.wait_for_timeout(200); ev("APP.orbit.update()"); c2=ev("APP.persp.position.toArray().map(v=>+v.toFixed(2))"); chk('molette : zoom', c1!=c2, c2)
    # ---- clic, clavier
    oid=ev("(()=>{const t=APP.orbit.target,ty=STAGE.LIB.find(q=>q.cat==='lum').id,o=STAGE.place(ty,{point:{x:t.x,y:0,z:t.z},object:{userData:{}}},true);STAGE.touch();STAGE.select([]);return o.id})()")
    pg.wait_for_timeout(500); xy=ev(SCR,oid); w.mouse.click(xy[0],xy[1]); pg.wait_for_timeout(300)
    chk('clic dans l\'autre fenêtre : l\'objet est sélectionné, son inspecteur s\'ouvre ici', ev("STAGE.UI.sel")==[oid], (xy,ev("STAGE.UI.sel")))
    w.keyboard.press('Delete'); pg.wait_for_timeout(300); chk('clavier : Suppr depuis l\'autre fenêtre supprime l\'objet', ev("(id)=>!STAGE.byId(id)",oid))
    w.keyboard.press('Control+z'); pg.wait_for_timeout(400); chk('clavier : Ctrl + Z le ramène', ev("(id)=>!!STAGE.byId(id)",oid))
    # ---- étiquettes
    ev("(id)=>{STAGE.UI.labels=true;STAGE.select([id])}",oid); pg.wait_for_timeout(700); la=ev("document.querySelectorAll('#labels span').length"); lb=w.evaluate("document.querySelectorAll('#labels span').length")
    chk('les étiquettes sont recopiées dans l\'autre fenêtre, pas affichées ici', la>=1 and lb==la and ev("getComputedStyle(document.querySelector('#labels')).visibility")=='hidden', (la,lb))
    chk('boutons de l\'autre fenêtre : plein écran, ramener', w.evaluate("!!document.querySelector('#fs') && !!document.querySelector('#bk')"))
    # ---- un panneau ouvert pendant que la 3D est ailleurs
    ev("PANELS.show('patch')"); pg.wait_for_timeout(500); chk('un panneau s\'ouvre normalement pendant ce temps', ev("PANELS.has('patch') && !PANELS.has('v3d')"))
    chk('la disposition enregistrée garde la vue 3D (au prochain lancement, tout est normal)', 'v3d' in json.dumps(ev("APP.store.get('dvLayout',null)")))
    # ---- ramener par le bouton
    ev("document.querySelector('#v3Bar [data-vx]').click()"); pg.wait_for_timeout(1200)
    v2=ev(RECT,'v3d'); chk('« Ramener la 3D ici » : l\'autre fenêtre se ferme, la 3D reprend sa place', w.is_closed() and not ev("WINS.extOpen()") and not ev("document.body.classList.contains('ext3d')") and ev("PANELS.has('v3d')") and abs(v2[2]-v0[2])<40 and v2[1]==v0[1], (v0,v2))
    chk('… la vue 3D a la taille de sa zone, le plan est revenu à côté, le panneau ouvert entre-temps est resté', ev("VW()")==v2[2] and ev("PANELS.has('plan') && PANELS.has('patch')") and ev("Math.round(document.querySelector('#dvRoot').getBoundingClientRect().top)")==50, (ev("VW()"),v2))
    chk('le bouton redevient « Autre écran »', ev("document.querySelector('#v3Bar [data-vx]').textContent")=='⇱ Autre écran')
    # ---- fermer l'autre fenêtre elle-même ; le bouton du milieu
    with pg.expect_popup() as pop: ev("WINS.ext3d()")
    w=pop.value; w.wait_for_selector('video'); pg.wait_for_timeout(700); chk('rouverte par le menu', ev("!PANELS.has('v3d') && WINS.extOpen()"))
    chk('au milieu de la fenêtre principale : « La vue 3D est sur l\'autre écran » et son bouton', ev("(()=>{const n=document.querySelector('#extNote');return getComputedStyle(n).display==='block'&&!!n.querySelector('[data-ext3d]')})()"))
    w.close(); pg.wait_for_timeout(1200); chk('fermer l\'autre fenêtre ramène la 3D ici', not ev("WINS.extOpen()") and not ev("document.body.classList.contains('ext3d')") and ev("PANELS.has('v3d')") and ev("VW()")==ev(RECT,'v3d')[2])
    with pg.expect_popup() as pop: ev("WINS.ext3d()")
    w=pop.value; w.wait_for_selector('video'); pg.wait_for_timeout(600); w.evaluate("document.querySelector('#bk').click()"); pg.wait_for_timeout(1200)
    chk('« Ramener » depuis l\'autre fenêtre', w.is_closed() and ev("PANELS.has('v3d')") and not ev("document.body.classList.contains('ext3d')"))
    chk('aucune erreur dans la page', not errs, errs[:4]); b.close()
print('TOUT BON' if ok else 'ÉCHECS : voir plus haut'); sys.exit(0 if ok else 1)
