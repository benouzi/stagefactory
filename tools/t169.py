# 4.72.13 — programmes d'éclairage allégés : le code des projecteurs est écrit une fois (sfSpot) et la boucle n'est plus déroulée. La taille d'un programme ne dépend plus du nombre de projecteurs.
import sys,os,time; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_NOLIVE']='1'
from h import *
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:300],flush=True)
    if not c: bad.append(m)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1200,800,quality='moyenne'); ev=pg.evaluate; pg.wait_for_function("window.STAGE && window.PLAN"); pg.wait_for_timeout(3000); pg.wait_for_function("(()=>{const n=APP.renderer.info.programs.length,t=performance.now();if(window.__pn!==n){window.__pn=n;window.__pt=t}return t-window.__pt>20000})()",timeout=240000,polling=500)
    ev("""()=>{const gl=APP.renderer.getContext(),S=gl.shaderSource.bind(gl);window.__sh=[];gl.shaderSource=function(s,src){if(gl.getShaderParameter(s,gl.SHADER_TYPE)===gl.FRAGMENT_SHADER&&/SpotLight spotLight/.test(src))window.__sh.push({len:src.length,boucle:src.includes('SF_BOUCLE'),fn:(src.match(/void sfSpot\\(/g)||[]).length,appels:(src.match(/sfSpot\\( spotLight/g)||[]).length,deroule:/spotLights\\[ 5 \\]/.test(src)});return S(s,src)}}""")
    t=time.time(); ev("void setTimeout(()=>{STAGE.setLive(true);requestAnimationFrame(()=>requestAnimationFrame(()=>{window.__ok=1}))},0)"); pg.wait_for_function("window.__ok===1",timeout=300000); dt=round(time.time()-t,1); pg.wait_for_timeout(3000)
    sh=ev("window.__sh"); print('    démo, 30 projecteurs :',len(sh),'programmes éclairés ; tailles',sorted(set(x['len']//1000 for x in sh)),'ko ; passage en',dt,'s')
    ok(len(sh)>=10,'les programmes éclairés par les projecteurs sont fabriqués au passage en mode spectacle',len(sh))
    ok(all(x['boucle'] for x in sh),'chaque programme contient la vraie boucle des projecteurs (le code déroulé d\'origine reste écrit en secours, mais la carte ne le lit pas)')
    ok(all(x['fn']==1 for x in sh),'le code d\'éclairage StageFactory est écrit une seule fois par programme')
    ok(max(x['len'] for x in sh)<135000,'programmes de 127 000 caractères au plus pour 32 projecteurs (200 000 avant la 4.72.13 pour 30)',max(x['len'] for x in sh))
    ok(dt<20,'passage en mode spectacle en moins de 20 s dans le bac à sable (26 à 50 s avant)',dt)
    ok(not errs,'aucune erreur (programme refusé par la carte, script)',[e[:200] for e in errs[:2]]); b.close()
print('t169 : tout passe' if not bad else 'ECHECS '+str(bad))
