# 4.72.6 — décalage d'optique réaliste : plage relevée ou plage type (plus jamais sans limite), zone combinée, image qui glisse sans trapèze, corps immobile, schéma, visée.
import sys,os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'; os.environ['SF_DV']='1'
from h import *
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:330],flush=True)
    if not c: bad.append(m)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1700,1000); ev=pg.evaluate; pg.wait_for_function("window.STAGE && window.PLAN && window.WS && window.VIDEO"); pg.wait_for_timeout(2500)
    SHF="(id,o={})=>{const t=STAGE.LIBALL().find(t=>t.id===id);return STAGE.vpShift(o,t)}"
    s=ev(SHF,'c-barco-i600-4k8'); ok(s and s['v']==[-55,55] and s['h']==[-15,15] and s.get('max') and not s.get('typ'),'Barco I600 : plage du fabricant (110 % / 30 % de la demi-image = ±55 % / ±15 % de l\'image)',s)
    s=ev(SHF,'c-panasonic-pt-rq35k'); ok(s and s['v']==[-55,55] and s['h']==[-20,20],'Panasonic PT-RQ35K : ±55 % / ±20 %',s)
    s=ev(SHF,'c-panasonic-pt-frq60'); ok(s and s['v']==[-48,71] and s['h']==[-27,34],'Panasonic PT-FRQ60 : plage dissymétrique de la fiche',s)
    s=ev("(id)=>{const t=STAGE.LIBALL().find(t=>t.id===id);return STAGE.vpShift({hang:'fixe'},t)}",'c-panasonic-pt-frq60'); ok(s['v']==[-71,48] and s.get('hung'),'… retournée quand il est suspendu',s)
    for i,v,h in (('c-barco-g62-w11',[-50,50],[-15,15]),('c-barco-g100-w22',[-60,60],[-25,25]),('c-epson-eb-pu2220b',[-60,60],[-18,18]),('c-epson-eb-pq2220b',[-58,58],[-16,16]),('c-epson-eb-l30000u',[-65,65],[-30,30]),('c-panasonic-pt-mz882',[-67,67],[-35,35]),('c-panasonic-pt-vmz71',[0,44],[-20,20]),('c-panasonic-pt-rz120',[-16,50],[-10,30]),('c-christie-4k22-hs',[-70,70],[-25,25])):
        s=ev(SHF,i); ok(bool(s) and s['v']==v and s['h']==h and not s.get('typ'),i+' : plage du fabricant',s)
    r=ev("([sh,h,v,m])=>STAGE.shiftFit(sh,h,v,m||undefined)",[{'v':[0,44],'h':[-20,20]},0,-10,'v']); ok(r[1]==0,'optique qui ne se décale que vers le haut : rien vers le bas',r)
    L="([id,k])=>{const t=STAGE.LIBALL().find(t=>t.id===id),l=(t.lenses||[]).find(l=>Math.abs(l.throw[0]-k)<.035);return l?STAGE.vpShift({lens:l.id},t):null}"
    s=ev(L,['c-christie-dwu23-hs',.84]); ok(bool(s) and s['v']==[-13.5,13.5] and s['h']==[-5.5,5.5] and not s.get('typ'),'Christie DWU23-HS, optique 0,84–1,02 : sa plage propre (étroite)',s)
    s=ev(L,['c-christie-dwu23-hs',1.5]); ok(bool(s) and s['v']==[-60,60] and s['h']==[-25,25],'Christie DWU23-HS, optique 1,5–2,0 : ±60 % / ±25 %',s)
    s=ev(L,['c-digital-projection-m-vision-27000-wu',1.5]); ok(bool(s) and s['v']==[-30,50] and s['h']==[-15,15],'Digital Projection M-Vision 27000, optique 1,5–2,0 : +50 / −30 % et ±15 %',s)
    n=ev("()=>['c-christie-dwu23-hs','c-digital-projection-m-vision-21000-wu-ii'].map(id=>{const t=STAGE.LIBALL().find(t=>t.id===id);return [(t.lenses||[]).length,(t.lenses||[]).filter(l=>l.shift).length]})"); ok(all(a>0 and b>=a-1 for a,b in n),'ces séries : la plage est connue optique par optique',n)
    s=ev(SHF,'c-barco-udx-4k40-flex'); ok(bool(s) and s['v']==[-50,65] and not s.get('typ'),'Barco UDX-4K40 FLEX : plage de la plateforme UDX',s)
    s=ev(SHF,'vp12'); ok(s and s.get('typ') and s['v']==[-50,50] and s['h']==[-20,20],'générique : plage type, annoncée comme telle (plus de curseur sans limite)',s)
    s=ev(SHF,'vpust'); ok(s and s.get('none') and s.get('typ'),'générique ultra-courte focale : pas de décalage',s); s=ev("(id)=>{const t=STAGE.LIBALL().find(t=>t.id===id);return STAGE.vpShift({lens:'ET-D3LEU100'},t)}",'c-panasonic-pt-rz21k'); ok(s.get('typ') and not s.get('none'),'optique ultra-courte interchangeable non relevée : plage type, pas « aucun décalage »',s)
    s=ev(SHF,'c-christie-crimson-wu31'); ok(s and s.get('typ'),'référence dont la plage n\'est pas relevée : plage type, marquée',s)
    n=ev("()=>STAGE.LIBALL().filter(t=>t.cat==='vid'&&t.res&&t.throw).map(t=>STAGE.vpShift({},t)).filter(s=>!s||(!s.none&&(s.v[1]-s.v[0]>200||s.h[1]-s.h[0]>120))).length"); ok(n==0,'aucun vidéoprojecteur sans limite de décalage',n)
    n=ev("()=>STAGE.LIBALL().filter(t=>t.cat==='vid'&&t.res&&t.throw&&!STAGE.vpShift({},t).typ).length"); print('    références avec plage relevée :',n); ok(n>=77,'au moins 77 vidéoprojecteurs sur 95 ont une plage relevée',n)
    # zone combinée
    F="([sh,h,v,m])=>STAGE.shiftFit(sh,h,v,m||undefined)"; I={'v':[-55,55],'h':[-15,15]}
    ok(ev(F,[I,0,55,''])==[0,55,False] and ev(F,[I,15,0,''])==[15,0,False],'zone : chaque axe atteint son maximum quand l\'autre est au repos')
    r=ev(F,[I,7.5,55,'v']); ok(r==[7.5,27.5,True],'zone : à mi-course en horizontal, le vertical s\'arrête à mi-course (l\'axe bougé s\'arrête, l\'autre ne bouge pas)',r)
    r=ev(F,[I,15,55,'']); ok(r[2] and abs(abs(r[0])/15+abs(r[1])/55-1)<.02,'zone : un point hors zone est ramené sur son bord',r)
    r=ev(F,[{'v':[68,78],'h':[-12,12]},0,0,'']); ok(r[1]==68,'optique à décalage imposé (68…78 %) : le repos est le bord de sa plage',r)
    r=ev(F,[{'v':[-55,55],'h':[-15,15],'zone':'rect'},15,55,'']); ok(r==[15,55,False],'zone « rect » (axes indépendants) respectée quand la notice le dit',r)
    # géométrie : l'image glisse, reste rectangulaire, le corps ne tourne pas
    ev("""()=>{const V=APP.THREE.Vector3;STAGE.place('ecran',{point:new V(0,0,-2),object:{userData:{}}});STAGE.place('c-barco-i600-4k8',{point:new V(0,0,3),object:{userData:{}}});const o=STAGE.S.objs[STAGE.S.objs.length-1];o.hang='fixe';o.pos=[0,2,2];o.pan=180;o.tilt=90;o.throw=1.6;window.__o=o;STAGE.unbuild(o);STAGE.build(o);STAGE.select([o.id])}"""); pg.wait_for_timeout(600)
    G="""([h,v])=>{const o=window.__o,r=STAGE.RT.get(o.id);o.lsh=h;o.lsv=v;r.dirty=true;STAGE.goLive&&0;STAGE.tick(.016);STAGE.render();const g=r.geom;const q=r.head.getWorldQuaternion(new APP.THREE.Quaternion());return {cn:g.cn.map(p=>p.toArray()),W:g.W,H:g.H,q:q.toArray(),lens:r.vpLensG.position.toArray(),pan:o.pan,tilt:o.tilt,op:[g.op.lsh,g.op.lsv]}}"""
    ev("STAGE.setLive(true)"); pg.wait_for_timeout(2500)
    a=ev(G,[0,0]); c=ev(G,[10,-18]); print('   ',a['cn'],c['cn'],c['op'])
    rect=lambda cn: abs(cn[0][1]-cn[1][1])<.01 and abs(cn[2][1]-cn[3][1])<.01 and abs(cn[0][0]-cn[3][0])<.01 and abs(cn[1][0]-cn[2][0])<.01 and max(abs(p[2]-cn[0][2]) for p in cn)<.01
    ok(rect(a['cn']) and rect(c['cn']),'décalée, l\'image reste un rectangle sur le mur (pas de trapèze)')
    w=lambda cn: abs(cn[1][0]-cn[0][0]); hh=lambda cn: abs(cn[2][1]-cn[1][1]); cx=lambda cn: sum(p[0] for p in cn)/4; cy=lambda cn: sum(p[1] for p in cn)/4
    ok(abs(w(a['cn'])-w(c['cn']))<.01 and abs(hh(a['cn'])-hh(c['cn']))<.01,'… de la même taille',[w(a['cn']),w(c['cn'])])
    ok(abs(abs(cx(c['cn'])-cx(a['cn']))-.10*w(a['cn']))<.02 and abs(abs(cy(c['cn'])-cy(a['cn']))-.18*hh(a['cn']))<.02,'… déplacée de 10 % de sa largeur et 18 % de sa hauteur',[cx(c['cn'])-cx(a['cn']),cy(c['cn'])-cy(a['cn'])])
    ok(max(abs(x-y) for x,y in zip(a['q'],c['q']))<1e-6 and a['pan']==c['pan'] and a['tilt']==c['tilt'],'le corps du projecteur n\'a pas tourné')
    ok(abs(c['lens'][0])>.005 and abs(c['lens'][1])>.01 and a['lens'][:2]==[0,0],'sur le modèle 3D, l\'optique a glissé devant le corps',c['lens'])
    # Inspecteur : curseurs bornés, schéma, arrêt au bord de la zone
    ev("STAGE.setLive(false);(()=>{const o=window.__o;o.lsh=0;o.lsv=0;STAGE.select([]);STAGE.select([o.id]);STAGE.render()})()"); pg.wait_for_timeout(900)
    R=ev("()=>[...document.querySelectorAll('#console input[data-k=lsh],#console input[data-k=lsv]')].map(e=>[e.dataset.k,+e.min,+e.max])"); ok(R==[['lsh',-15,15],['lsv',-55,55]],'Inspecteur : les curseurs s\'arrêtent à la plage de l\'appareil',R)
    ok(ev("!!document.querySelector('#console .shz svg polygon') && /fabricant/.test(document.querySelector('#console .shz small').textContent)"),'Inspecteur : schéma de la zone, avec l\'origine de la plage')
    S="([k,v])=>{const e=document.querySelector('#console input[data-k='+k+']');e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));return [window.__o.lsh,window.__o.lsv,+e.value,e.parentElement.querySelector('[data-v]').textContent]}"
    r=ev(S,['lsh',7.5]); r=ev(S,['lsv',-55]); ok(r[0]==7.5 and r[1]==-27.5 and r[2]==-27.5 and '27,5' in r[3],'curseur V poussé à fond avec H à mi-course : il s\'arrête à mi-course, et l\'affiche',r)
    d=ev("()=>{const c=document.querySelector('#console .shz circle');return [+c.getAttribute('cx'),+c.getAttribute('cy')]}"); ok(d[0]>60 and d[1]>46,'le point du schéma suit',d)
    ev("document.querySelector('#console .shz').scrollIntoView({block:'center'})"); pg.wait_for_timeout(400); pg.screenshot(path=OUT+'/t165-insp.png')
    # visée : le décalage d'abord, l'inclinaison seulement pour le reste
    r=ev("""()=>{const V=APP.THREE.Vector3;STAGE.place('ecran',{point:new V(9,0,-2),object:{userData:{}}});const sc=STAGE.S.objs[STAGE.S.objs.length-1];STAGE.tick(0);STAGE.render();const o=window.__o;window.__t=[];const T=STAGE.toast;VIDEO.aim(o,sc,'shift');return [o.lsh,o.lsv,o.pan,o.tilt]}"""); pg.wait_for_timeout(500)
    msg=ev("(()=>{const e=document.querySelector('#toast,.toast');return e?e.textContent:''})()"); print('   ',r,msg[:260])
    ok(abs(r[0])/15+abs(r[1])/55<=1.01 and (abs(r[0])>1 or abs(r[1])>1),'visée d\'un écran désaxé : le décalage reste dans la zone',r)
    ok('incliné' in msg and 'trapèze' in msg,'… et le message dit de combien le projecteur a été incliné en plus',msg[:160])
    ok(not errs,'aucune erreur de script',errs[:3]); b.close()
print('t165 : tout passe' if not bad else 'ECHECS '+str(bad))
