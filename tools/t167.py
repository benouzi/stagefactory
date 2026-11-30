# 4.72.11 — comportement d'origine : pas de préparation en arrière-plan. Le panneau est affiché AVANT, la première image fait le travail, le panneau se retire, rien ne reste bloqué.
import sys,os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_DV']='1'; os.environ['SF_NOLIVE']='1'
os.environ['SF_INIT']="try{localStorage.setItem('onex.warm','0')}catch(e){}"          # 4.72.15 : ce mode (tout à la première image) n'est plus celui d'origine ; l'essai le garde en état de marche
from h import *
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:300],flush=True)
    if not c: bad.append(m)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900,quality=os.environ.get('SF_Q','moyenne')); ev=pg.evaluate; pg.wait_for_function("window.STAGE && window.PLAN && window.WS"); pg.wait_for_timeout(2500); pg.wait_for_function("(()=>{const n=APP.renderer.info.programs.length,t=performance.now();if(window.__pn!==n){window.__pn=n;window.__pt=t}return t-window.__pt>20000})()",timeout=240000,polling=500)
    ok(ev("STAGE.S.objs.length")==45 and not ev("!!APP.live"),'démonstration ouverte, hors mode spectacle')
    ev("""()=>{window.__j=[];const t0=performance.now();const look=()=>{const e=document.querySelector('#busy');const v=!!e&&getComputedStyle(e).display!=='none';const l=window.__j[window.__j.length-1];if(!l||l.v!==v||l.live!==!!APP.live)window.__j.push({v,live:!!APP.live,t:Math.round(performance.now()-t0),btn:e?getComputedStyle(e.querySelector('button')).display:''});setTimeout(look,15)};look();
      const gl=APP.renderer.getContext(),L=gl.linkProgram.bind(gl);window.__lk=[];gl.linkProgram=function(p){window.__lk.push(Math.round(performance.now()-t0));return L(p)}}""")
    pg.locator('#liveBtn').click(); pg.wait_for_function("!!APP.live && APP.hold===false && window.__j.length>=3 && !window.__j[window.__j.length-1].v",timeout=420000); pg.wait_for_timeout(1500)
    j=ev("window.__j"); lk=ev("window.__lk"); print('   ',j,len(lk),lk[:3],lk[-3:] if lk else '')
    shown=[x for x in j if x['v']]; ok(bool(shown) and not shown[0]['live'],'le panneau est affiché avant que le mode spectacle s\'enclenche',j)
    ok(bool(lk) and min(lk)>=shown[0]['t'],'les programmes d\'éclairage sont préparés APRÈS l\'apparition du panneau',[shown[0]['t'],min(lk) if lk else None])
    ok(all(x['btn']=='none' for x in j if x['v']),'pas de bouton « Annuler » dans ce mode (rien à annuler)')
    ok(ev("!!APP.live") and ev("APP.hold") is False and not j[-1]['v'],'le mode spectacle est enclenché, l\'image tourne, le panneau est retiré')
    w=ev("STAGE.warmInfo()"); ok(not w.get('async'),'aucune préparation en arrière-plan',w)
    n0=len(ev("window.__lk")); ev("STAGE.goLive(false)"); pg.wait_for_timeout(800); ev("void STAGE.goLive(true)"); pg.wait_for_function("!!APP.live && APP.hold===false",timeout=60000); pg.wait_for_timeout(1500)
    print('    programmes créés au deuxième passage (à réduire, lot C) :',len(ev("window.__lk"))-n0); ok(ev("!!APP.live") and ev("APP.hold") is False,'deuxième passage : le mode spectacle revient')
    ok(not [e for e in errs if 'Shader Error' not in e],'aucune erreur de script',errs[:3]); b.close()
print('t167 : tout passe' if not bad else 'ECHECS '+str(bad))
