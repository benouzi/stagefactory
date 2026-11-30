# 4.72.9 — passage en mode spectacle sur une carte graphique lente (compilation en parallèle simulée) : l'attente est dite, comptée, et on peut passer outre.
import sys,os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_DV']='1'; os.environ['SF_NOLIVE']='1'
os.environ['SF_INIT']="""try{localStorage.setItem('onex.warm','1')}catch(e){};(()=>{const P=WebGL2RenderingContext.prototype,GE=P.getExtension,GP=P.getProgramParameter,LP=P.linkProgram,T=new WeakMap();window.__delai=0;
P.getExtension=function(n){return n==='KHR_parallel_shader_compile'?{COMPLETION_STATUS_KHR:0x91B1}:GE.call(this,n)};
P.linkProgram=function(p){T.set(p,performance.now());return LP.call(this,p)};
P.getProgramParameter=function(p,n){if(n===0x91B1)return performance.now()-(T.get(p)||0)>=window.__delai;return GP.call(this,p,n)}})()"""
from h import *
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:300],flush=True)
    if not c: bad.append(m)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900); ev=pg.evaluate; pg.wait_for_function("window.STAGE && window.PLAN && window.WS"); pg.wait_for_timeout(2500)
    vis="(()=>{const e=document.querySelector('#busy');return !!e&&getComputedStyle(e).display!=='none'})()"
    ok(ev("STAGE.S.objs.length")==45 and not ev("!!APP.live"),'la démonstration est ouverte, hors mode spectacle')
    # 1. carte lente (12 s par programme) : le panneau compte, propose de passer outre
    ev("window.__delai=12000"); pg.locator('#liveBtn').click(); pg.wait_for_timeout(3500)
    t=ev("document.querySelector('#busy em').textContent"); ok(ev(vis) and 'programme' in t and ' sur ' in t,'au bout de 3 s : le panneau dit où en est la préparation',t)
    pg.wait_for_timeout(4200); ok(ev("getComputedStyle(document.querySelector('#busy button')).display")!='none','après quelques secondes : « Annuler » est proposé',ev("document.querySelector('#busy em').textContent"))
    ok(ev("document.querySelector('#busy button').textContent")=='Annuler' and ev("document.querySelector('#busy .bb i').style.width").endswith('%'),'la barre montre l\'avancement réel',ev("document.querySelector('#busy .bb i').style.width"))
    ev("window.__lk=0;(()=>{const gl=APP.renderer.getContext(),L=gl.linkProgram.bind(gl);gl.linkProgram=function(p){window.__lk++;return L(p)}})()")
    ev("document.querySelector('#busy button').click()"); pg.wait_for_function("getComputedStyle(document.querySelector('#busy')).display==='none'",timeout=90000)
    ok(ev("APP.hold") is False and not ev("!!APP.live"),'« Annuler » : retour à la vue de travail, hors mode spectacle, l\'image repart')
    pg.wait_for_timeout(800); ok(ev("window.__lk")==0,'… sans rien faire compiler à l\'image (pas de gel)',ev("window.__lk"))
    w=ev("STAGE.warmInfo()"); ok(w.get('saute') and not w['ok'] and w['par'],'À propos saura dire que la préparation a été annulée',w)
    # 2. carte moyenne (4 s) : on attend, puis ça passe tout seul
    ev("window.__delai=0"); pg.wait_for_timeout(300)
    ev("STAGE.S.objs.filter(o=>STAGE.typeOf(o).cat==='lum').slice(0,3).forEach(o=>{o.fx='strobe'});STAGE.touch();window.__delai=4000;window.__t0=performance.now()"); pg.locator('#liveBtn').click()
    pg.wait_for_function("!!APP.live && APP.hold===false && getComputedStyle(document.querySelector('#busy')).display==='none'",timeout=60000); dt=ev("performance.now()-window.__t0")
    w=ev("STAGE.warmInfo()"); ok(w['ok'] and not w.get('saute'),'préparation menée au bout sans intervention',[round(dt),w])
    ok(not [e for e in errs if 'Shader Error' not in e],'aucune erreur de script',errs[:3]); b.close()
print('t166 : tout passe' if not bad else 'ECHECS '+str(bad))
