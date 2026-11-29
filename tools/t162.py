# 4.72.2 — panneau de chargement : annoncé avant le travail, retiré seulement une fois les premières images affichées.
import sys,os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_DV']='1'; os.environ['SF_NOLIVE']='1'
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
    ok((not j[2]['v']) and j[2]['objs']==37 and j[2]['t']>j[1]['t'],'il disparaît une fois la démonstration chargée et affichée (37 objets)',j)
    ok(ev("!!APP.live") is False,'et la démonstration ne s\'ouvre pas en mode spectacle')
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(800); ok(ev("STAGE.S.objs.length")==0,'Ctrl+Z revient au projet vierge')
    ok(not errs,'aucune erreur de console',errs[:3]); b.close()
print('t162 :', 'RATÉ '+str(bad) if bad else 'tout passe'); sys.exit(1 if bad else 0)
