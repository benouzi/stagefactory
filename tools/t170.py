# 4.72.15 — mode spectacle : préparation visible programme par programme, plus rien à fabriquer à l'image ensuite, ni aux changements de mémoire.
import sys,os,time; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_NOLIVE']='1'; os.environ['SF_DV']='1'
from h import *
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:330],flush=True)
    if not c: bad.append(m)
Q=os.environ.get('SF_Q','moyenne')
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900,quality=Q); ev=pg.evaluate; pg.wait_for_function("window.STAGE && window.PLAN && window.WS"); pg.wait_for_timeout(3000); pg.wait_for_function("(()=>{const n=APP.renderer.info.programs.length,t=performance.now();if(window.__pn!==n){window.__pn=n;window.__pt=t}return t-window.__pt>20000})()",timeout=240000,polling=500)
    ev("""()=>{const gl=APP.renderer.getContext(),L=gl.linkProgram.bind(gl),S=gl.shaderSource.bind(gl);window.__lk=[];window.__src=new WeakMap();window.__ph='travail';const t0=performance.now();
      gl.shaderSource=function(s,src){s.__n=src.length;s.__lit=/SpotLight spotLight/.test(src);s.__sh=(src.match(/getShadow\( spotShadowMap\[ \d+ \]/g)||[]).length;s.__b=src.includes('for ( int sfJ =');return S(s,src)};
      gl.linkProgram=function(p){let lit=false,n=0,sh=0,bc=false;for(const s of gl.getAttachedShaders(p)){n+=s.__n||0;if(s.__lit){lit=true;sh=s.__sh;bc=s.__b}}window.__lk.push({ph:window.__ph,hold:!!APP.hold,lit,n,sh,bc,t:Math.round(performance.now()-t0)});return L(p)};
      window.__j=[];const look=()=>{const e=document.querySelector('#busy');const v=!!e&&getComputedStyle(e).display!=='none';const txt=e?e.querySelector('em').textContent:'';const l=window.__j[window.__j.length-1];if(!l||l.v!==v||l.txt!==txt)window.__j.push({v,txt,live:!!APP.live,t:Math.round(performance.now()-t0)});setTimeout(look,20)};look()}""")
    ev("window.__ph='spectacle'"); t=time.time(); pg.locator('#liveBtn').click()
    pg.wait_for_function("!!APP.live && APP.hold===false && window.__j.length>=3 && !window.__j[window.__j.length-1].v",timeout=420000); dt=round(time.time()-t,1); pg.wait_for_timeout(4000)
    j=ev("window.__j"); lk=ev("window.__lk"); sp=[x for x in lk if x['ph']=='spectacle']; lit=[x for x in sp if x['lit']]
    print('    qualité',Q,': passage en',dt,'s ;',len(sp),'programmes dont',len(lit),'éclairés par les projecteurs ; ombres par programme',sorted(set(x['sh'] for x in lit)))
    cpt=[x['txt'] for x in j if x['v'] and ' sur ' in x['txt']]; ok(len(cpt)>=1,'le panneau affiche l\'avancement « n programmes sur N »',cpt[:2]+cpt[-1:])
    ok(len(lit)>=8 and all(x['hold'] for x in lit),'tous les programmes éclairés sont fabriqués PENDANT le panneau, aucun à l\'image',[len(lit),len([x for x in lit if not x['hold']])])
    ok(len(set(x['sh'] for x in lit))==1,'ils sont fabriqués une seule fois, avec leur nombre d\'ombres définitif',sorted(set(x['sh'] for x in lit)))
    ok(all(x['bc'] for x in lit),'tous utilisent la vraie boucle des projecteurs')
    fin=[x['t'] for x in j if not x['v']][-1]; apres=[x for x in lk if x['t']>fin and x['ph']=='spectacle']; apres=[x for x in apres if x['lit'] or x['n']>60000]; ok(len(apres)==0,'plus aucun programme d\'éclairage ni gros programme fabriqué une fois le panneau retiré (4.73 : restent quelques programmes d\'ombre de 27 ko, textures découpées des personnages de la démo)',[(x['n'],x['lit'],x['t']-fin) for x in apres][:6])
    # les mémoires : le nombre de projecteurs allumés change, les programmes ne sont pas refaits
    for i in (0,1,2,3,4,5):
        ev("(i)=>{window.__ph='cue'+i;STAGE.goCue(i)}",i); pg.wait_for_timeout(5000)
    lk=ev("window.__lk"); cu=[x for x in lk if x['ph'].startswith('cue') and x['lit']]; ok(len(cu)==0,'six mémoires de suite : aucun programme d\'éclairage refabriqué',[(x['ph'],x['sh']) for x in cu][:6])
    ok(not errs,'aucune erreur',[e[:200] for e in errs[:2]]); b.close()
print('t170 : tout passe' if not bad else 'ECHECS '+str(bad))
