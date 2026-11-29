# 4.72.5 — projecteurs fixes génériques : l'étrier tourne avec le pan, le corps bascule entre ses molettes, autour de son milieu ; la lumière part toujours dans la bonne direction.
import sys,os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:300],flush=True)
    if not c: bad.append(m)
T=['par-led','par-zoom','decoupe','decoupe-l','fresnel','pc1k','poursuite','barre','blinder']
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900); ev=pg.evaluate; pg.wait_for_function("window.STAGE && window.PLAN && window.WS"); pg.wait_for_timeout(2000)
    for hung in (False,True):
        for pan,tilt in ((40,60),(-120,25),(0,90)):
            R=ev("""([T,pan,tilt,hung])=>{const V=APP.THREE.Vector3,out={};STAGE.S.objs.length=0;for(const [id] of STAGE.RT)0;
              T.forEach((id,i)=>{STAGE.place(id,{point:new V(i*1.2-5,0,2),object:{userData:{}}});const o=STAGE.S.objs[STAGE.S.objs.length-1];if(hung){o.hang='fixe';o.pos[1]=3}o.pan=pan;o.tilt=tilt;STAGE.unbuild(o);STAGE.build(o)});
              STAGE.select([]);STAGE.render();STAGE.tick&&STAGE.tick(.016);STAGE.render();
              for(const o of STAGE.S.objs){const r=STAGE.RT.get(o.id);r.root.updateMatrixWorld(true);const q=new APP.THREE.Quaternion(),rq=r.root.getWorldQuaternion(new APP.THREE.Quaternion()).invert();
                const loc=v=>v.applyQuaternion(rq);          // tout est exprimé dans le repère de l'appareil
                const ax=r.arm?loc(new V(1,0,0).applyQuaternion(r.arm.getWorldQuaternion(q))):null, hx=loc(new V(1,0,0).applyQuaternion(r.head.getWorldQuaternion(q))), dir=loc(new V(0,-1,0).applyQuaternion(r.head.getWorldQuaternion(q))), want=STAGE.dirOf(pan,tilt);
                // milieu du corps, dans le repère de la tête
                const inv=r.head.matrixWorld.clone().invert(),bb=new APP.THREE.Box3();r.head.traverse(m=>{if(m.isMesh&&m.geometry&&m.visible){m.geometry.computeBoundingBox();bb.union(m.geometry.boundingBox.clone().applyMatrix4(new APP.THREE.Matrix4().multiplyMatrices(inv,m.matrixWorld)))}});
                const c=bb.getCenter(new V()),s=bb.getSize(new V()),hp=r.head.getWorldPosition(new V()),ap=r.arm?r.arm.getWorldPosition(new V()):null;
                // demi-largeur de l'étrier (repère de l'étrier) face à la demi-largeur du corps
                let aw=0;if(r.arm){const ia=r.arm.matrixWorld.clone().invert(),ab=new APP.THREE.Box3();r.arm.traverse(m=>{if(m.isMesh){m.geometry.computeBoundingBox();ab.union(m.geometry.boundingBox.clone().applyMatrix4(new APP.THREE.Matrix4().multiplyMatrices(ia,m.matrixWorld)))}});aw=ab.getSize(new V()).x/2}
                const ws=r.head.getWorldScale(new V());
                out[o.type]={arm:!!r.arm,par:ax?ax.dot(hx):0,armPan:ax?Math.atan2(-ax.z,ax.x)*180/Math.PI:null,dirErr:dir.distanceTo(want),cy:c.y/s.y,piv:ap?ap.distanceTo(hp):9,aw,hw:s.x*ws.x/2,len:s.y*ws.y,bn:!!r.bNode}}
              return out}""",[T,pan,tilt,hung])
            tag='%s pan %d tilt %d'%('accroché' if hung else 'posé',pan,tilt)
            ok(all(R[t]['arm'] for t in T),tag+' : chaque projecteur fixe a un étrier articulé')
            ok(all(abs(R[t]['par'])>.999 for t in T),tag+' : l\'axe des molettes de l\'étrier est celui de la bascule du corps',{t:round(R[t]['par'],4) for t in T})
            d=lambda a:abs((a-pan+180)%360-180); ok(all(d(R[t]['armPan'])<.5 for t in T),tag+' : l\'étrier a tourné du pan demandé',{t:round(R[t]['armPan'],1) for t in T})
            ok(all(R[t]['dirErr']<1e-3 for t in T),tag+' : la lumière part dans la direction demandée',{t:round(R[t]['dirErr'],5) for t in T})
            ok(all(abs(R[t]['cy'])<.03 and R[t]['piv']<1e-4 for t in T),tag+' : le corps bascule autour de son milieu, au niveau des molettes',{t:round(R[t]['cy'],3) for t in T})
            ok(all(R[t]['hw']<=R[t]['aw']+.01 and R[t]['aw']<R[t]['hw']+.09 for t in T),tag+' : l\'étrier est à la largeur du corps (ni dedans, ni loin)',{t:[round(R[t]['hw'],3),round(R[t]['aw'],3)] for t in T})
    # les lyres gardent leur articulation
    L=ev("""()=>{const V=APP.THREE.Vector3;STAGE.S.objs.length=0;STAGE.place('spot',{point:new V(0,0,2),object:{userData:{}}});const o=STAGE.S.objs[0],r=STAGE.RT.get(o.id);return [!!r.yoke,!r.arm]}""")
    ok(L==[True,True],'lyre : inchangée (socle fixe, lyre qui tourne, tête qui bascule)',L)
    ok(not errs,'aucune erreur de script',errs[:3]); b.close()
print('t164 : tout passe' if not bad else 'ECHECS '+str(bad))
