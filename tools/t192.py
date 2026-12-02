# 4.80.0 — relecture du module LED et du mur LED (carte blanche de Benjamin, 1.12.2026 : « refais le module LED et le mur LED en mode effort max ») : un essai par défaut trouvé,
# et des suites d'opérations au hasard (graine fixe) après lesquelles tout doit rester cohérent et Ctrl+Z rendre exactement l'état d'avant.
#  A. annuler le premier tracé de barres ne remet plus les réglages du module à zéro ; les mémoires d'effets restent dans le fichier même sans barre ; un projet sans barre ni mémoire n'emporte rien du module ;
#  B. circuits à la main : une instance supprimée emporte ses barres ; une instance détachée reste dans son circuit ;
#  C. un nouveau mur LED ne prend jamais un nom déjà pris ;
#  D. mur LED : Ctrl+Z rend la valeur d'avant pour un curseur, une couleur, un texte (avant : rien), en un seul pas ; même chose pour les curseurs de l'outil d'effets ;
#  E. barres LED : 70 opérations au hasard (4.81 : groupes de barres compris) ;  F. murs LED et sources invisibles : 30 opérations au hasard.
import sys, os, json, time, random; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else '', flush=True); ok=ok and bool(c)
GESTE="([sel,vals])=>{const e=document.querySelector(sel);if(!e)return false;for(const v of vals){e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}e.dispatchEvent(new Event('change',{bubbles:true}));return true}"          # un geste : la valeur change plusieurs fois, puis le relâchement
TOP="()=>document.querySelector('#undoBtn').title"
# ---- invariants des barres
INVB=r"""()=>{ const out=[], G=GCLED, g=G.gc(); G.rebuild(); const E=G.eff(), W=G.wire(), st=G.stats();
  if(G.RTB.size!==E.length) out.push('RTB '+G.RTB.size+' != barres '+E.length); if(G.group.children.length!==E.length) out.push('3D '+G.group.children.length+' != barres '+E.length);
  const ids=new Set(); for(const b of E){ if(ids.has(b.id)) out.push('id en double '+b.id); ids.add(b.id); const L=Math.hypot(b.b[0]-b.a[0],b.b[1]-b.a[1],b.b[2]-b.a[2]); if(![1,.5,.25].includes(b.len)) out.push('longueur '+b.len); if(!(Math.abs(L-b.len)<.02)) out.push('barre '+b.id+' mesure '+L.toFixed(3)+' pour '+b.len); if(![...b.a,...b.b].every(Number.isFinite)) out.push('coordonnée non finie '+b.id); if(b.pn&&!b.pn.every(Number.isFinite)) out.push('normale non finie '+b.id); }
  const seen=new Map(); for(const c of W.circuits) for(const it of c.items){ if(seen.has(it.id)) out.push('barre dans deux circuits '+it.id); seen.set(it.id,c.n); if(!ids.has(it.id)) out.push('circuit avec une barre inconnue '+it.id); }
  for(const id of ids) if(!seen.has(id)) out.push('barre sans circuit '+id);
  for(const c of W.circuits){ let a=1; for(const it of c.items){ if(it.addr!==a) out.push('adresse C'+c.n+' : '+it.addr+' au lieu de '+a); a+=it.ch; } if(c.ch!==a-1) out.push('canaux C'+c.n); if(c.ch>512) out.push('C'+c.n+' dépasse 512 canaux'); }
  const us=W.circuits.map(c=>c.uni); if(new Set(us).size!==us.length) out.push('univers en double');
  if(st.bars!==E.length) out.push('stats.bars'); const m=E.reduce((s,b)=>s+b.len,0); if(Math.abs(st.m-m)>1e-6) out.push('stats.m'); if(st.ch!==W.ch) out.push('stats.ch');
  for(const id of G.U.sel) if(!ids.has(id)) out.push('sélection fantôme '+id);
  for(const i of g.inst){ if(!g.bars.some(b=>i.of.includes(b.g))) out.push('instance orpheline '+i.id); if(!i.m.every(Number.isFinite)) out.push('matrice non finie'); }
  for(const c of g.wire.man) for(const id of c) if(!ids.has(id)) out.push('circuit à la main : barre inconnue '+id);
  { const vu=new Set(); for(const z of g.zones) for(const id of z.ids){ if(!ids.has(id)) out.push('groupe : barre inconnue '+id); if(vu.has(id)) out.push('barre dans deux groupes '+id); vu.add(id); } for(const r of G.RTB.values()) if(!r.fx||!(r.fx.bn>=1)) { G.paint(true); if(!r.fx) out.push('barre sans préparation d\'effet'); break; } }
  try{ G.paint(true); for(const r of G.RTB.values()) for(let i=0;i<r.buf.length;i++) if(!(r.buf[i]>=0&&r.buf[i]<=255)){ out.push('canal hors plage'); break; } }catch(e){ out.push('peinture : '+e.message); }
  try{ G.panel(); }catch(e){ out.push('panneau : '+e.message); } try{ const h=G.docHtml(); if(!h||h.length<200) out.push('fiche vide'); }catch(e){ out.push('fiche : '+e.message); }
  return out; }"""
OPB=r"""([name,r])=>{ const G=GCLED, g=G.gc(), E=G.eff(), ids=E.map(b=>b.id), pick=n=>{ const o=new Set(); for(let i=0;i<n&&ids.length;i++) o.add(ids[Math.floor(r[i%r.length]*ids.length)%ids.length]); return o; }, F=(a,i)=>a[Math.floor(r[i]*a.length)%a.length];
  const setB=(k,v)=>{ const e=document.querySelector('#gcPanel [data-gb='+k+']'); if(!e) return; e.value=v; e.dispatchEvent(new Event('change',{bubbles:true})); };
  switch(name){
    case 'shape': G.U.shape={...G.U.shape,kind:F(['ligne','cadre','poly','etoile','zigzag','eventail','grille','spirale','paralleles','tetra','cube','octa','dodeca','icosa','pyramide','prisme','tunnel'],0),c:F([.25,.5,1,1.5,2],1),n:3+Math.floor(r[2]*5),w:F([.5,1,2,3],3),h:F([.5,1,2],4),ang:F([30,60,120,360],5),cols:1+Math.floor(r[6]*3),rows:1+Math.floor(r[7]*3),gap:F([.25,.5,1],8),r0:F([0,0,.5],9),vert:r[10]<.3}; G.U.sc=[r[5]*6-3,1+r[6]*3,-r[7]*6]; G.addShape(); break;
    case 'plane': g.plane=r[0]<.4?{k:'sol',v:0}:{k:'face',v:-2}; break;
    case 'selN': G.U.sel=pick(1+Math.floor(r[0]*6)); break;
    case 'selGrow': { const id=ids.length?ids[Math.floor(r[0]*ids.length)]:null; if(id) G.select(id,r[1]<.3); break; }
    case 'selAll': G.U.sel=new Set(ids); break;
    case 'dup': G.dup(); break; case 'mirror': G.mirror(F(['x','z','x4'],0)); break; case 'turn': G.turn(F([15,-15,90,37],0)); break; case 'move': G.move({x:r[0]-.5,y:r[1]-.5,z:r[2]-.5}); break;
    case 'repeat': G.U.rep={n:2+Math.floor(r[0]*3),dx:r[1]*2-1,dy:r[2],dz:-r[3],rot:F([0,12,30,90],4),link:r[5]<.7,piv:r[6]<.3?'pt':'sel'}; G.repeat(); break;
    case 'detach': G.detach(); break; case 'del': G.del(); break;
    case 'effect': G.U.ef={...G.U.ef,r0:r[1]*90,r1:r[2]*360,amp:r[3]*90,cyc:.5+r[4]*2,dx:r[5]-.5,dy:r[6]-.5,dz:r[7]-.5,ang:r[8]*180,ax:F(['x','y','z'],9),k:.5+r[10]*2,wamp:r[11],wax:F(['x','y','z'],1),wal:F(['x','y','z'],2)}; G.effect(F(['prog','rvague','rhas','aim','rzero','esc','vrille','vague','has','eclat'],0)); break;
    case 'copy': G.copy(); break; case 'paste': G.paste(); break;
    case 'kind': G.panel(); setB('kind',F(['rgb','white'],0)); break; case 'diff': G.panel(); setB('diff',F(['blanc','transp','nu'],0)); break; case 'or': G.panel(); setB('or',F(['public','ext','int','haut','bas','libre','pt'],0)); break; case 'roll': G.panel(); setB('roll',String(Math.round(r[0]*360-180))); break;
    case 'zone': { G.U.tab='img'; G.panel(); const e=document.querySelector('#gcPanel [data-ga='+(r[0]<.6?'zadd':r[0]<.8?'zset':'zdel')+']'); if(e&&!e.disabled) e.click(); G.U.tab='des'; G.panel(); break; }
    case 'man': { const id=ids.length?ids[Math.floor(r[0]*ids.length)]:null; if(r[1]<.3) G.U.man=null; if(id) G.wireClick(id); break; }
    case 'look': G.setLook({a:{fx:F(['arc','chen','pluie','plasma','comete','theatre','vu','flashbar','ordre','rideau'],0),dir:F(['x','y','z','r','ang','trace','fil','circ','bar'],1),quant:r[2]<.5,rev:r[3]<.5,sym:r[4]<.3},b:{on:r[5]<.4,fx:F(['etinc','eclair','strobe','neige'],6),mix:F(['add','max','over','mul'],7)},glitch:r[8]<.3?r[9]:0},0); break;
  } }"""
OPSB=['shape']*6+['selN']*5+['selGrow']*5+['selAll']+['dup']*3+['mirror']*2+['turn']*2+['move']*3+['repeat']*4+['detach']*2+['del']*3+['effect']*4+['copy','paste','paste','kind','diff','or','roll','man','man','man','look','look','plane','zone','zone','zone']
SANSB={'selN','selGrow','selAll','copy','look','plane'}; ETATB="()=>JSON.stringify((({rev,...q})=>q)(STAGE.S.ext.gc||{}))"
# ---- invariants des murs
INVW=r"""()=>{ const out=[], L=STAGE.LEDX, W=L.walls(), ids=new Set(STAGE.S.objs.map(o=>o.id));
  const by=new Map(); APP.scene.traverse(m=>{ const id=m.userData&&m.userData.oid; if(!id||!m.isMesh) return; let vis=true, top=m; for(let p=m;p&&p!==APP.scene;p=p.parent){ if(!p.visible) vis=false; top=p; } let q=by.get(id); if(!q){ q={n:0,v:0,roots:new Set()}; by.set(id,q); } q.n++; if(vis) q.v++; q.roots.add(top.uuid); });
  for(const [id,q] of by) if(!ids.has(id)) out.push('rendu fantôme : '+id);
  for(const o of W){ const c=L.cfg(o), q=by.get(o.id)||{n:0,v:0,roots:new Set()}, I=L.info(o);
    if(c.virtual){ if(q.v) out.push('source invisible dessinée : '+o.name); if(o.w!==0) out.push('source invisible avec un poids'); } else { if(q.roots.size!==1) out.push('mur '+o.name+' : '+q.roots.size+' rendus'); if(!q.v) out.push('mur '+o.name+' pas dessiné'); if(Math.abs((o.w||0)-I.kg)>.01) out.push('poids pas à jour : '+o.w+' pour '+I.kg); }
    if(![I.w,I.h,I.kg,I.wmax,I.px,I.py].every(Number.isFinite)||I.w<=0||I.h<=0) out.push('mesures du mur'); if(!(c.cols>=1&&c.cols<=60&&c.rows>=1&&c.rows<=30)) out.push('dalles hors bornes'); if(!L.reg.get(o.id)) out.push('mur sans rendu enregistré'); }
  for(const id of L.reg.keys()) if(!ids.has(id)) out.push('rendu enregistré pour un objet disparu'); for(const id of STAGE.MEDIA.keys()) if(!ids.has(id)) out.push('média gardé pour un objet disparu'); for(const id of STAGE.UI.sel) if(!ids.has(id)) out.push('sélection fantôme');
  try{ L.panel(); }catch(e){ out.push('panneau : '+e.message); } return out; }"""
OPW=r"""([name,r])=>{ const L=STAGE.LEDX, W=L.walls(), F=(a,i)=>a[Math.floor(r[i]*a.length)%a.length], o=W.length?W[Math.floor(r[0]*W.length)%W.length]:null;
  const fire=(sel,v,ev)=>{ const e=document.querySelector('#ledPanel '+sel); if(!e) return ''; if(e.type==='checkbox') e.checked=v; else e.value=v; for(const t of ev||['change']) e.dispatchEvent(new Event(t,{bubbles:true})); return ''; }, open=()=>{ if(!o) return false; L.toggle(true,o.id); return true; };
  switch(name){
    case 'add': { L.addWall(); const n=L.walls().map(o=>o.name), last=n[n.length-1]; if(n.filter(x=>x===last).length>1) return 'nom déjà pris : '+last; break; }
    case 'src': { const o2=L.addSource('Source'); if(L.walls().filter(x=>x.name===o2.name).length>1) return 'nom déjà pris : '+o2.name; break; }
    case 'cols': if(open()) return fire('[data-lk=cols]',String(1+Math.floor(r[1]*40))); break; case 'rows': if(open()) return fire('[data-lk=rows]',String(1+Math.floor(r[1]*20))); break; case 'curve': if(open()) return fire('[data-lk=curve]',String(Math.round(r[1]*240-120))); break;
    case 'virtual': if(open()) return fire('[data-lk=virtual]',r[1]<.5); break; case 'content': if(open()) return fire('[data-lk=content]',F(['plasma','mire','degrade','texte','couleur','spectre','image','video'],1)); break;
    case 'bright': if(open()) return fire('[data-lk=bright]',String(Math.round(r[1]*100)/100),['input','change']); break; case 'color': if(open()) return fire('[data-lk=color]','#'+Math.floor(r[1]*0xffffff).toString(16).padStart(6,'0'),['input','change']); break;
    case 'pos': if(open()) return fire('[data-lk='+F(['x','y','z','yaw'],1)+']',String(Math.round((r[2]*8-4)*10)/10)); break; case 'hang': if(open()) return fire('[data-la=hang]',F(['','0','1','2'],1)); break;
    case 'fmt': { if(!open()) break; const b=[...document.querySelectorAll('#ledPanel [data-lf]')]; if(b.length) F(b,1).click(); break; }
    case 'dup': if(o&&!L.cfg(o).virtual){ STAGE.select([o.id]); STAGE.duplicate(); } break; case 'delsel': if(o&&!L.cfg(o).virtual){ STAGE.select([o.id]); STAGE.removeSel(); } break; case 'remove': if(o) L.remove(o); break;
  } return ''; }"""
OPSW=['add']*3+['src']*2+['cols']*3+['rows']*3+['curve']*2+['virtual']*3+['content']*3+['bright','color']+['pos']*3+['hang']*2+['fmt']*2+['dup']*2+['delsel']*2+['remove']*2
def hasard(ev,errs,nom,graine,n,OPS,OP,INV,ETAT,sans):
    rnd=random.Random(graine); bad=[]
    for i in range(n):
        op=rnd.choice(OPS); r=[rnd.random() for _ in range(12)]; before=ev(ETAT); e0=len(errs); ev("STAGE.pushUndo.k=null"); pb=[]          # deux gestes de suite du même genre se fondent en un pas d'annulation (voulu) : ici on les sépare
        try: m=ev(OP,[op,r])
        except Exception as e: m='EXCEPTION '+str(e)[:200]
        if m: pb.append(m)
        pb+=ev(INV)[:3]; after=ev(ETAT)
        if len(errs)>e0: pb.append('erreur page : '+errs[-1][:160])
        if op not in sans and after!=before:
            ev("STAGE.undo()")
            if ev(ETAT)!=before: pb.append('Ctrl+Z ne rend pas l\'état d\'avant')
            pb+=['après Ctrl+Z : '+x for x in ev(INV)[:1]]; ev("STAGE.redo()")
            if ev(ETAT)!=after: pb.append('Ctrl+Y ne rend pas l\'état d\'après')
            pb+=['après Ctrl+Y : '+x for x in ev(INV)[:1]]
        if pb: bad.append('pas %d, %s : %s'%(i,op,' | '.join(pb)[:300]))
        if len(bad)>=4: break
    chk('%s : %d opérations au hasard, tout reste cohérent et Ctrl+Z / Ctrl+Y rendent l\'état exact'%(nom,n), not bad, bad)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1300,820); ev=pg.evaluate
    pg.wait_for_function('window.DOCK && window.GCLED && window.PLAN && window.PLUGINS && PLUGINS.ready && STAGE.LEDX'); ev("try{PLAN.P.on&&PLAN.toggle(false)}catch(e){}"); pg.wait_for_timeout(300)
    # ---- A. les réglages du module et le premier tracé
    ev("DOCK.setDomain('led')"); ev("GCLED.U.open=true;GCLED.U.tab='cab';GCLED.panel()"); pg.wait_for_timeout(200)
    ev("(()=>{const e=document.querySelector('#gcPanel [data-gw=uni0]');e.value='5';e.dispatchEvent(new Event('change',{bubbles:true}))})()"); ev("GCLED.gc().def.kind='white'"); pg.wait_for_timeout(1000)
    ev("(()=>{const V=APP.camera.position.constructor;GCLED.tool('draw');GCLED.click(new V(0,1,-2));GCLED.click(new V(2,1,-2));GCLED.finish();GCLED.tool('sel')})()"); pg.wait_for_timeout(300)
    n1=ev("GCLED.count"); k1=ev("GCLED.eff().map(b=>b.kind)"); ev("STAGE.undo()"); pg.wait_for_timeout(400); g=ev("(()=>{const g=GCLED.gc();return [GCLED.count,g.wire.uni0,g.def.kind]})()")
    chk('A. annuler le premier tracé : les barres partent, les réglages du module restent (premier univers 5, barres blanc pur)', n1==2 and k1==['white','white'] and g==[0,5,'white'], (n1,k1,g))
    ev("STAGE.redo()"); pg.wait_for_timeout(300); chk('A. Ctrl+Y : les barres reviennent, câblées à partir de l\'univers 5', ev("GCLED.count")==2 and ev("GCLED.wire().circuits.map(c=>c.uni)")==[5])
    ev("GCLED.setLook({a:{fx:'chen',dir:'z'}},0)"); i=ev("GCLED.keepMem('Ma mémoire')"); ev("(()=>{GCLED.U.sel=new Set(GCLED.eff().map(b=>b.id));GCLED.del()})()"); pg.wait_for_timeout(200)
    f=json.loads(ev("STAGE.serialize()")); chk('A. plus aucune barre, mais une mémoire d\'effet : le fichier la garde, et dit qu\'il a besoin du module', i==0 and ev("GCLED.count")==0 and [m['n'] for m in f['ext'].get('gc',{}).get('mems',[])]==['Ma mémoire'] and 'led-garagecube' in f.get('needs',[]), (f['ext'].keys(),f.get('needs')))
    ev("STAGE.loadShow({name:'Vide',objs:[]})"); ev("d=>STAGE.loadShow(d)",f); pg.wait_for_timeout(300); chk('A. projet rouvert : la mémoire est là, avec son réglage', ev("GCLED.gc().mems.map(m=>[m.n,m.look.a.fx,m.look.a.dir])")==[['Ma mémoire','chen','z']])
    ev("STAGE.loadShow({name:'Vide',objs:[]})"); ev("GCLED.gc().wire.uni0=9"); f=json.loads(ev("STAGE.serialize()")); chk('A. ni barre ni mémoire : le fichier n\'emporte rien du module', 'gc' not in f['ext'] and 'led-garagecube' not in f.get('needs',[]), (list(f['ext']),f.get('needs')))
    # ---- B. circuits à la main, instances supprimées ou détachées
    ev("GCLED.example('tunnel')"); pg.wait_for_timeout(400); I=ev("GCLED.gc().inst.map(i=>i.id)"); E=ev("GCLED.eff().map(b=>b.id)"); m0=E[0]; i1=[x for x in E if x.startswith(I[0]+'/')]; i2=[x for x in E if x.startswith(I[1]+'/')]
    ev("ids=>{GCLED.U.man=null;for(const id of ids)GCLED.wireClick(id)}",[m0,i1[0],i2[0],i2[1]]); man=ev("GCLED.gc().wire.man")
    chk('B. un circuit à la main : une barre du motif, trois barres de deux copies', man==[[m0,i1[0],i2[0],i2[1]]], man)
    pg.wait_for_timeout(1000); ev("ids=>{GCLED.U.sel=new Set(ids);GCLED.del()}",i1); man=ev("GCLED.gc().wire.man"); ex=set(ev("GCLED.eff().map(b=>b.id)"))
    chk('B. la copie supprimée emporte sa barre du circuit (avant : son nom y restait)', man==[[m0,i2[0],i2[1]]] and all(x in ex for x in man[0]) and ev("GCLED.count")==56, man)
    ev("STAGE.undo()"); pg.wait_for_timeout(300); chk('B. Ctrl+Z : la copie et sa place dans le circuit reviennent', ev("GCLED.gc().wire.man")==[[m0,i1[0],i2[0],i2[1]]] and ev("GCLED.count")==64); ev("STAGE.redo()"); pg.wait_for_timeout(300)
    ev("ids=>{GCLED.U.sel=new Set(ids);GCLED.detach()}",i2); man=ev("GCLED.gc().wire.man"); ex=set(ev("GCLED.eff().map(b=>b.id)")); W=ev("(()=>{const W=GCLED.wire();return W.circuits.filter(c=>c.man).map(c=>c.items.map(it=>it.id))})()")
    chk('B. la copie détachée reste dans le circuit, sous son nouveau nom (avant : elle en sortait)', len(man)==1 and len(man[0])==3 and man[0][0]==m0 and all(x in ex for x in man[0]) and not any('/' in x for x in man[0][1:]) and W==man, (man,W))
    # ---- C. noms des murs LED
    ev("STAGE.loadShow({name:'Murs',objs:[]})"); pg.wait_for_timeout(200)
    for k in range(3): ev("STAGE.LEDX.addWall()")
    ev("(()=>{const w=STAGE.LEDX.walls()[1];STAGE.select([w.id]);STAGE.removeSel()})()"); ev("STAGE.LEDX.addWall()"); n=ev("STAGE.LEDX.walls().map(o=>o.name)")
    chk('C. un mur supprimé, un mur ajouté : pas deux murs du même nom (avant : deux « Mur LED 3 »)', sorted(n)==['Mur LED 1','Mur LED 2','Mur LED 3'], n)
    # ---- D. Ctrl+Z sur un curseur, une couleur, un texte du mur LED
    w=ev("STAGE.LEDX.walls()[0].id"); ev("id=>STAGE.LEDX.toggle(true,id)",w); pg.wait_for_timeout(300); cf=lambda: ev("id=>{const c=STAGE.LEDX.cfg(STAGE.byId(id));return [c.cols,c.bright,c.color,c.text,c.content]}",w)
    ev("(()=>{const e=document.querySelector('#ledPanel [data-lk=cols]');e.value='20';e.dispatchEvent(new Event('change',{bubbles:true}))})()"); pg.wait_for_timeout(1000); c0=cf()
    chk('D. mur : 20 dalles de large', c0[0]==20, c0); ev(GESTE,['#ledPanel [data-lk=bright]',['0.9','0.6','0.35']]); c1=cf(); t1=ev(TOP)
    chk('D. luminosité : le curseur agit', c1[1]==.35 and c1[0]==20, c1); ev("STAGE.undo()"); pg.wait_for_timeout(300); c2=cf(); t2=ev(TOP)
    chk('D. Ctrl+Z rend la luminosité d\'avant (avant : rien ne bougeait), en un seul pas', c2[1]==c0[1] and c2[0]==20 and 'Mur LED' in t1 and ev("id=>STAGE.LEDX.cfg(STAGE.byId(id)).cols",w)==20, (c0,c2,t1,t2))
    ev("STAGE.undo()"); pg.wait_for_timeout(300); chk('D. le pas d\'avant est bien celui des dalles : pas de pas vide entre les deux', cf()[0]!=20, cf()); ev("STAGE.redo()"); pg.wait_for_timeout(300)
    ev("id=>STAGE.LEDX.toggle(true,id)",w); pg.select_option('#ledPanel [data-lk=content]','couleur'); pg.wait_for_timeout(1000); c0=cf(); ev(GESTE,['#ledPanel [data-lk=color]',['#102030','#405060']]); c1=cf(); ev("STAGE.undo()"); pg.wait_for_timeout(300); c2=cf()
    chk('D. couleur : le choix agit, Ctrl+Z rend la couleur d\'avant', c1[2]=='#405060' and c2[2]==c0[2] and c2[4]=='couleur', (c0,c1,c2))
    ev("id=>STAGE.LEDX.toggle(true,id)",w); pg.select_option('#ledPanel [data-lk=content]','texte'); pg.wait_for_timeout(1000); c0=cf(); ev(GESTE,['#ledPanel [data-lk=text]',['B','Bo','Bonsoir']]); c1=cf(); ev("STAGE.undo()"); pg.wait_for_timeout(300); c2=cf()
    chk('D. texte : la saisie agit, Ctrl+Z rend le texte d\'avant', c1[3]=='Bonsoir' and c2[3]==c0[3] and c2[4]=='texte', (c0,c1,c2))
    # … et les curseurs de l'outil d'effets
    ev("STAGE.loadShow({name:'Barres',objs:[]})"); ev("DOCK.setDomain('led')"); ev("GCLED.example('tunnel')"); pg.wait_for_timeout(400); ev("GCLED.U.open=true;GCLED.U.tab='img';GCLED.panel()"); pg.wait_for_timeout(1000)
    pg.select_option('#gcPanel [data-gl=fx]','vague'); pg.wait_for_timeout(1000); ev(GESTE,['#gcPanel [data-gl=speed]',['1.5','2','2.6']]); s1=ev("GCLED.look.a.speed"); ev("STAGE.undo()"); pg.wait_for_timeout(300); s2=ev("[GCLED.look.a.speed,GCLED.look.a.fx]"); ev("STAGE.undo()"); pg.wait_for_timeout(300); s3=ev("GCLED.look.a.fx")
    chk('D. outil d\'effets : Ctrl+Z rend la vitesse d\'avant en un pas, puis l\'effet d\'avant', s1==2.6 and s2==[1,'vague'] and s3=='arc', (s1,s2,s3))
    # ---- E, F. au hasard
    ev("STAGE.loadShow({name:'Hasard',objs:[]})"); ev("DOCK.setDomain('led')"); ev("GCLED.U.open=true;GCLED.panel()"); ev("APP.renderer.setAnimationLoop(null)")
    hasard(ev,errs,'E. barres LED',7,70,OPSB,OPB,INVB,ETATB,SANSB)
    ev("STAGE.loadShow({name:'Hasard',objs:[]})"); hasard(ev,errs,'F. murs LED et sources invisibles',2,30,OPSW,OPW,INVW,"()=>JSON.stringify(STAGE.S.objs)",set())
    chk('aucune erreur dans la page', not errs, errs[:4]); b.close()
print('TOUT BON' if ok else 'ÉCHECS : voir plus haut'); sys.exit(0 if ok else 1)
