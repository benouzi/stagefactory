# 4.72.2 — panneau de chargement : annoncé avant le travail, retiré seulement une fois les premières images affichées.
import sys,os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_DV']='1'; os.environ['SF_NOLIVE']='1'
os.environ['SF_INIT']="try{localStorage.setItem('onex.warm','1')}catch(e){}"          # 4.72.11 : la préparation en arrière-plan n'est plus le comportement d'origine ; cet essai la vérifie toujours
from h import *
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:300],flush=True)
    if not c: bad.append(m)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900); ev=pg.evaluate; pg.set_default_timeout(240000); pg.wait_for_function("window.STAGE && window.DOCK && window.PLAN && window.WS"); pg.wait_for_timeout(2000)
    vis="(()=>{const e=document.querySelector('#busy');return !!e&&getComputedStyle(e).display!=='none'})()"
    ok(ev(vis) is False,'au repos : pas de panneau')
    # aspect : un travail de 2 s, capture pendant
    ev("void (window.__p=STAGE.busy('Ouverture de la démonstration…',()=>new Promise(r=>setTimeout(r,2500))))"); pg.wait_for_timeout(700); pg.screenshot(path=OUT+'/t162-charge.png')
    tb=pg.locator('#busy b').inner_text(); ts=pg.locator('#busy small').inner_text(); v0=ev(vis); ok(v0 is True and 'Ouverture' in tb and 'carte graphique' in ts,'panneau affiché, avec son explication',[v0,tb,ts])
    ok(ev("getComputedStyle(document.querySelector('#busy .bb i')).animationName")=='busyRun','barre animée')
    ev("window.__p"); pg.wait_for_timeout(600); ok(ev(vis) is False,'retiré à la fin')
    # la démonstration, par le menu, à la vraie souris
    # on note, dans la page, l'état au moment exact où le panneau apparaît puis disparaît
    ev("""()=>{window.__j=[];const t0=performance.now();const look=()=>{const e=document.querySelector('#busy');const v=!!e&&getComputedStyle(e).display!=='none';const l=window.__j[window.__j.length-1];if(!l||l.v!==v)window.__j.push({v,objs:STAGE.S.objs.length,t:Math.round(performance.now()-t0)})};new MutationObserver(look).observe(document.body,{subtree:true,attributes:true,attributeFilter:['style']});look()}""")
    pg.locator('#menus .mn',has_text='Fichier').click(); pg.locator('#menuPop .mi',has_text='Ouvrir la démonstration').click()
    pg.wait_for_function("window.__j.length>=3",timeout=120000); j=ev("window.__j")
    ok(j[1]['v'] and j[1]['objs']==0,'clic sur « Ouvrir la démonstration » : le panneau apparaît AVANT que le chargement commence (0 objet)',j)
    ok((not j[2]['v']) and j[2]['objs']==45 and j[2]['t']>j[1]['t'],'il disparaît une fois la démonstration chargée et affichée (45 objets)',j)
    ok(ev("!!APP.live") is False,'et la démonstration ne s\'ouvre pas en mode spectacle')
    # ---- 4.72.3 : l'éclairage est préparé AVANT la première image ; plus aucun gros programme n'est compilé à l'image
    w=ev("STAGE.warmInfo()"); ok(bool(w) and w['ok'] and w['apres']>w['avant'],'démonstration : les programmes d\'éclairage ont été préparés d\'avance',w)
    cam=ev("APP.camera.position.toArray().map(x=>Math.round(x*10)/10)"); ok(abs(cam[0])<.5 and cam[2]>8,'la caméra est cadrée depuis le public (dans l\'axe, face à la scène)',cam)
    ok(ev("APP.hold") is False,'l\'image n\'est plus suspendue')
    ev("""()=>{const gl=APP.renderer.getContext(),L=gl.linkProgram.bind(gl);window.__lk=[];gl.linkProgram=function(p){let n=0;try{for(const s of gl.getAttachedShaders(p))n+=gl.getShaderSource(s).length}catch(e){}L(p);window.__lk.push([APP.hold?'prepa':'image',Math.round(n/1000)])}}""")
    pg.locator('#liveBtn').click()          # chaque programme est rangé selon que l'image était suspendue (préparation) ou non (image réelle) au moment de sa création
    pg.wait_for_function("APP.live===true && APP.hold===false",timeout=240000); ev("()=>new Promise(r=>{let k=0;const f=()=>++k<8?requestAnimationFrame(f):r();requestAnimationFrame(f)})"); pg.wait_for_timeout(1500)
    lk=ev("window.__lk"); gp=[x for x in lk if x[0]=='prepa' and x[1]>60]; gi=[x for x in lk if x[0]=='image' and x[1]>60]
    ok(len(gp)>=5 and len(gi)==0,'bouton « Mode spectacle » : les gros programmes (30 projecteurs) sont compilés pendant la préparation, aucun à l\'image',{'préparation':len(gp),'image':len(gi)})
    pg.wait_for_function("getComputedStyle(document.querySelector('#busy')).display==='none'",timeout=60000); ok(ev("!!APP.live") is True,'mode spectacle enclenché, panneau retiré')
    pg.locator('#liveBtn').click(); pg.wait_for_timeout(500); ok(ev("!!APP.live") is False,'le bouton l\'éteint, sans attente')
    # changement de configuration par le menu : même panneau
    ev("window.__j=[]"); pg.locator('#menus .mn',has_text='Environnement').click(); pg.wait_for_timeout(300); it=pg.locator('#menuPop .mi',has_text='Concert debout')
    if it.count():
        it.first.click(); pg.wait_for_function("window.__j.length>=2 && window.__j[window.__j.length-1].v===false",timeout=240000); j2=ev("window.__j")
        ok(any(x['v'] for x in j2) and ev("APP.config")=='debout','changement de configuration : panneau affiché puis retiré, configuration changée',[ev("APP.config"),len(j2)])
    else: ok(False,'entrée de menu « Concert debout » introuvable',pg.locator('#menuPop .mi').all_inner_texts()[:8])
    ev("STAGE.undo()"); pg.wait_for_timeout(600)
    for _ in range(6):
        if ev("STAGE.S.objs.length")==0: break
        ev("STAGE.undo()"); pg.wait_for_timeout(500)
    ok(ev("STAGE.S.objs.length")==0,'annuler revient au projet vierge')
    ok(not errs,'aucune erreur de console',errs[:3]); b.close()
print('t162 :', 'RATÉ '+str(bad) if bad else 'tout passe'); sys.exit(1 if bad else 0)
