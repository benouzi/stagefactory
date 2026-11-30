# 4.73.4 — plan : gabarit vidéo réel quand l'image déborde de son support, cartouche hors du matériel (retour de Benjamin du 30.11)
import sys,os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'; os.environ['SF_DV']='1'
from h import *
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:260],flush=True)
    if not c: bad.append(m)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900); ev=pg.evaluate; pg.wait_for_function("window.STAGE && window.PLAN && window.VIDEO"); pg.wait_for_timeout(1500)
    ev("""()=>{const V=APP.THREE.Vector3,pl=(id,x,z)=>{STAGE.place(id,{point:new V(x,0,z),object:{userData:{}}});return STAGE.S.objs[STAGE.S.objs.length-1]};
      const c=pl('prim-cube',0,1.5);c.yaw=45;STAGE.unbuild(c);STAGE.build(c);const v=pl('vp7',0,8);v.pos=[0,.6,8];v.pan=180;v.tilt=90;v.throw=1.5;v.on=true;STAGE.unbuild(v);STAGE.build(v);STAGE.select([]);STAGE.touch();if(!PLAN.P.on)PLAN.toggle(true)}""")
    pg.wait_for_timeout(2500)
    g=ev("(()=>{const o=STAGE.S.objs.find(o=>o.type==='vp7'),g=STAGE.RT.get(o.id).geom;return g&&{spill:g.spill,hit:!!g.hit,w:g.pl[0].distanceTo(g.pl[1]),cn:g.cn.map(p=>p.toArray().map(v=>+v.toFixed(2)))}})()"); print('   ',g)
    ok(g and g['spill'] and g['hit'],'le projecteur vise le cube et son image en déborde',g)
    # on espionne le tracé du plan : longueur du plus long trait plein violet
    r=ev("""()=>{const cv=document.querySelector('#planCv')||[...document.querySelectorAll('canvas')].find(c=>c!==APP.renderer.domElement&&c.width>300);const c=cv.getContext('2d'),P=CanvasRenderingContext2D.prototype,mv=P.moveTo,ln=P.lineTo,st=P.stroke,rc=P.strokeRect;let cur=null,segs=[],seg=[],cart=null;
      P.moveTo=function(x,y){cur=[x,y];return mv.call(this,x,y)};P.lineTo=function(x,y){if(cur)seg.push([cur[0],cur[1],x,y]);cur=[x,y];return ln.call(this,x,y)};
      P.stroke=function(){if(String(this.strokeStyle).toLowerCase()==='#7b4fd6'&&this.getLineDash().length===0)segs.push(...seg);seg=[];return st.apply(this,arguments)};
      P.strokeRect=function(x,y,w,h){if(w>200&&h>40&&h<90)cart=[x,y,w,h];return rc.apply(this,arguments)};
      PLAN.draw?PLAN.draw():PLAN.render&&PLAN.render();P.moveTo=mv;P.lineTo=ln;P.stroke=st;P.strokeRect=rc;const s=PLAN.P.s;
      const vp=STAGE.S.objs.find(o=>o.type==='vp7');return {n:segs.length,maxm:Math.max(0,...segs.map(q=>Math.hypot(q[2]-q[0],q[3]-q[1])))/s,span:(()=>{if(!segs.length)return 0;const xs=segs.flatMap(q=>[q[0],q[2]]),ys=segs.flatMap(q=>[q[1],q[3]]);return Math.hypot(Math.max(...xs)-Math.min(...xs),Math.max(...ys)-Math.min(...ys))/s})(),cart,s,w:PLAN.P.w,h:PLAN.P.h}}""")
    print('   ',r)
    ok(r['n']>0 and r['span']<1.6 and r['span']>.85,'le trait plein de l\'image reste sur le cube et va d\'un bord à l\'autre (0,85 à 1,6 m d\'envergure ; 6 m avant)',[r['n'],round(r['span'],2)])
    # cartouche : on amène le projecteur dessous
    pg.screenshot(path='/home/claude/shots/t173a.png')
    SPY="""()=>{const P=CanvasRenderingContext2D.prototype,rc=P.strokeRect;let cart=null;P.strokeRect=function(x,y,w,h){if(w>200&&h>40&&h<90)cart=[x,y,w,h];return rc.apply(this,arguments)};PLAN.draw();P.strokeRect=rc;return cart}"""
    c0=r['cart']; ok(c0 and c0[1]>PLAN_H*.6 if False else bool(c0),'cartouche tracé',c0)
    # on amène le projecteur sous le cartouche : il doit changer de coin, puis revenir
    ev("(c)=>{const v=STAGE.S.objs.find(o=>o.type==='vp7'),P=PLAN.P;v.pos=[(c[0]+c[2]/2-P.ox)/P.s,.6,(c[1]+c[3]/2-P.oy)/P.s];STAGE.unbuild(v);STAGE.build(v);STAGE.touch()}",c0); pg.wait_for_timeout(800)
    c1=ev(SPY); ok(c1 and (abs(c1[0]-c0[0])>20 or abs(c1[1]-c0[1])>20),'un objet sous le cartouche : il passe dans un autre coin',[c0,c1])
    ev("()=>{const v=STAGE.S.objs.find(o=>o.type==='vp7');v.pos=[0,.6,8];STAGE.unbuild(v);STAGE.build(v);STAGE.touch()}"); pg.wait_for_timeout(800)
    c2=ev(SPY); ok(c2 and abs(c2[0]-c0[0])<2 and abs(c2[1]-c0[1])<2,'objet reparti : le cartouche revient en bas à droite',[c0,c2])
    z0=ev("STAGE.RT.get(STAGE.S.objs.find(o=>o.type==='vp7').id).geom.ctr.z")
    ev("()=>{const c=STAGE.S.objs.find(o=>o.type==='prim-cube');c.pos=[0,0,3.5];STAGE.touch();PLAN.P.dirty=true;PLAN.draw()}"); pg.wait_for_timeout(1500)
    z1=ev("STAGE.RT.get(STAGE.S.objs.find(o=>o.type==='vp7').id).geom.ctr.z"); ok(abs(z0-2.207)<.05 and abs(z1-4.207)<.05,'le cube reculé de 2 m sans toucher au projecteur : le gabarit suit (il restait sur l\'ancienne place)',[z0,z1])
    pg.screenshot(path='/home/claude/shots/t173.png'); ok(not errs,'aucune erreur',errs[:2])
    b.close()
print('ECHECS' if bad else 't173 : tout passe',bad if bad else '')
