# vue rapprochée des modèles génériques (posés et accrochés), pan/tilt donnés : python3 tools/vg.py <nom> <pan> <tilt>
import sys,os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
nom=sys.argv[1]; pan=float(sys.argv[2]); tilt=float(sys.argv[3])
T=['par-led','par-zoom','decoupe','decoupe-l','fresnel','pc1k','poursuite','barre','blinder','wash','spot']
with sync_playwright() as p:
    b,pg,errs=open_app(p,1800,1000); ev=pg.evaluate; pg.wait_for_function("window.STAGE && window.PLAN && window.WS"); pg.wait_for_timeout(2000); ev("(()=>{try{if(PLAN.P.on)PLAN.toggle(false)}catch(e){}})()"); pg.wait_for_timeout(600)
    ev("""([T,pan,tilt])=>{T.forEach((id,i)=>{const x=(i-(T.length-1)/2)*1.1;STAGE.place(id,{point:new APP.THREE.Vector3(x,0,2),object:{userData:{}}});let o=STAGE.S.objs[STAGE.S.objs.length-1];o.pan=pan;o.tilt=tilt;
      STAGE.place(id,{point:new APP.THREE.Vector3(x,0,2),object:{userData:{}}});o=STAGE.S.objs[STAGE.S.objs.length-1];o.hang='fixe';o.pos=[x,2.2,2];o.pan=pan;o.tilt=tilt;});
      for(const o of STAGE.S.objs)STAGE.build?STAGE.unbuild(o)||STAGE.build(o):0;STAGE.select([]);STAGE.render()}""",[T,pan,tilt]); pg.wait_for_timeout(800)
    def cam(px,py,pz,tx,ty,tz,f):
        ev("([p,t])=>{const o=APP.orbit||APP.controls;APP.camera.position.set(...p);if(o){o.target.set(...t);o.update()}else APP.camera.lookAt(...t);STAGE.render()}",[[px,py,pz],[tx,ty,tz]]); pg.wait_for_timeout(700); pg.screenshot(path='/home/claude/shots/vg-%s-%s.png'%(nom,f),clip={'x':56,'y':90,'width':1390,'height':610})
    X=lambda i:(i-(len(T)-1)/2)*1.1
    for n,i in (('par',0.5),('dec',2.5),('fre',4.5),('pours',6),('barre',7.5),('lyres',9.5)):
        cx=X(i); cam(cx+.5,1.0,4.3,cx,.35,2,'sol-'+n); cam(cx+.5,1.5,4.3,cx,1.95,2,'acc-'+n)
    print('erreurs',errs[:3]); b.close()
