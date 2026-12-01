# 4.75.0 — LED by garageCube : calculs seuls (node) — découpe, formes, câblage automatique, sens dessiné, regroupement, matériel.
import subprocess, sys
js=r'''
import { gcSplit, gcShape, gcWire, gcBom, GC_SHAPES } from '/home/claude/app/plugins/led-garagecube/gccalc.js';
let ok=true; const chk=(n,c,i)=>{console.log((c?'ok  ':'ÉCHEC ')+n, c?'':JSON.stringify(i)); ok=ok&&!!c;}, D=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
chk('découpe 2,75 m', gcSplit(2.75).join()==='1,1,0.5,0.25'); chk('découpe sans 25 cm', gcSplit(2.75,[1,.5]).join()==='1,1,0.5'); chk('trop court', gcSplit(.2).length===0);
const E={ligne:1,cadre:4,poly:5,etoile:10,zigzag:5,eventail:5,grille:17,spirale:5,paralleles:5,tetra:6,cube:12,octa:12,dodeca:30,icosa:30,pyramide:8,prisme:15,tunnel:20};
for (const [k] of GC_SHAPES){ const s=gcShape(k,{c:1,n:5,w:2,h:1,cols:3,rows:2}); chk('forme '+k+' : '+E[k]+' segments', s.length===E[k], s.length); }
for (const k of ['tetra','cube','octa','dodeca','icosa','pyramide']){ const s=gcShape(k,{c:1.5}); chk(k+' : arêtes égales à 1,5 m, posé au sol', s.every(([a,b])=>Math.abs(D(a,b)-1.5)<.003) && Math.abs(Math.min(...s.flat().map(p=>p[1])))<1e-6); }
const mk=(segs,kind='rgb')=>segs.map(([a,b],i)=>({id:'b'+i,a,b,len:Math.round(D(a,b)*4)/4,kind,diff:'blanc'}));
// un cadre de 4 × 1 m dessiné dans un ordre quelconque et des sens contraires : une seule boucle, 4 branchements directs
let W=gcWire(mk([[[0,0,0],[1,0,0]],[[1,1,0],[1,0,0]],[[0,1,0],[1,1,0]],[[0,1,0],[0,0,0]]]),{});
chk('cadre : un circuit, 3 liaisons directes, pas de rallonge', W.circuits.length===1 && W.direct===3 && !Object.keys(W.cables).length, W);
chk('cadre : des barres retournées par l\'outil', W.circuits[0].items.some(i=>i.flip));
W=gcWire(mk([[[0,0,0],[1,0,0]],[[1,1,0],[1,0,0]],[[0,1,0],[1,1,0]],[[0,1,0],[0,0,0]]]),{keep:true});
chk('sens dessiné : aucune barre retournée', W.circuits.every(c=>c.items.every(i=>!i.flip)));
// deux lignes de 2 m écartées de 1 m : regroupées par une rallonge de 2 m ; sans regroupement : deux circuits
const two=mk([[[0,2,0],[1,2,0]],[[1,2,0],[2,2,0]],[[3,2,0],[4,2,0]],[[4,2,0],[5,2,0]]]);
W=gcWire(two,{}); chk('regroupement : 1 circuit, une rallonge de 2 m', W.circuits.length===1 && W.cables[2]===1, W.cables);
W=gcWire(two,{merge:false}); chk('sans regroupement : 2 circuits', W.circuits.length===2);
// 20 m de blanc pur : 3 circuits (8, 8, 4), 480 canaux au plus
const long=mk(Array.from({length:20},(_,i)=>[[i,3,0],[i+1,3,0]]),'white'); W=gcWire(long,{ctl:'usb',psu:'p4'});
chk('20 m : 3 circuits, 3 contrôleurs USB, 1 alimentation 4 univers', W.circuits.map(c=>c.len).join()==='8,8,4' && W.nCtl===3 && W.groups.length===1 && W.circuits.every(c=>c.ch<=512), [W.nCtl,W.groups]);
chk('adresses qui se suivent', W.circuits[0].items.map(i=>i.addr).slice(0,3).join()==='1,61,121');
const B=gcBom(long,W); chk('matériel : 20 barres blanc pur, 40 pièces de montage', B.rows.some(r=>r[0]==='Barre sfx-01 1 m blanc pur'&&r[1]===20) && B.rows.some(r=>r[0].startsWith('Pièce de montage')&&r[1]===40) && B.kg===8, B.rows);
W=gcWire(mk([[[0,0,0],[1,0,0]],[[7,0,0],[8,0,0]]]),{man:[['b0','b1']]}); chk('saut de 6 m imposé à la main : alerte', W.alerts.length===1, W.alerts);
process.exit(ok?0:1);
'''
open('/tmp/t178.mjs','w').write(js); r=subprocess.run(['node','/tmp/t178.mjs'],capture_output=True,text=True); print(r.stdout[-3000:], r.stderr[-800:]); print('TOUT BON' if r.returncode==0 else 'ÉCHECS'); sys.exit(r.returncode)
