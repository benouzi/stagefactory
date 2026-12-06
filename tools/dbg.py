import sys,json,os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_APP']='/tmp/appfz'
from h import *
with sync_playwright() as p:
    b,pg,errs=open_app(p,1900,1000,'basse'); ev=pg.evaluate
    pg.wait_for_function("window.WS && window.DESK && window.ENG && window.AI && window.AUDIO && window.RIG && window.DMX && STAGE.LED",timeout=120000)
    ev("APP.renderer.setAnimationLoop(null)")
    ev("window.T=(s=1)=>{for(let k=0;k<Math.round(s*30);k++){ENG.frame(1/30);STAGE.tick(1/30);}}; window.mk=(n)=>{const S=STAGE.S;ENG.reset(true);STAGE.loadShow({name:'t',objs:[],cues:[],follow:false});const t=STAGE.LIBALL().find(q=>q.cat==='lum'&&q.mover);for(let i=0;i<n;i++){const o=STAGE.defaults(t);o.n=i+1;o.pos=[i-2,6,-3];o.hang='fixe';o.dim=0;o.pan=0;o.tilt=0;o.color='#ffffff';o.grp=i<3?'A':'B';S.objs.push(o);STAGE.build(o);}STAGE.touch();T(.1);ENG.dropProg();STAGE.select([]);T(.1);DESK.render();return S.objs.map(o=>o.id)}; window.O=n=>STAGE.S.objs.find(o=>o.n===n); window.cmd=c=>{DESK.command(c);T(.1);return DESK.D.msg}")
    print(ev(sys.argv[1])); print(errs[:3]); b.close()
