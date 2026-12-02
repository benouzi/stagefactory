# 4.80.0 — l'outil d'effets des barres LED (demande de Benjamin, 1.12.2026 : « le contenu d'effet sur les barres me plaît, j'aimerais faire plein d'effets différents, changer les couleurs,
# et envoyer en Art-Net » ; « j'ai particulièrement apprécié le chenillard sur du tunnel car il va de face au lointain, une option reverse et glitch pourrait être sympa »).
#  A. le calcul seul (gcfx.js, avec Node) : 25 effets × 9 directions × 5 répartitions de couleur sans valeur hors de 0–1 ; le chenillard d'avant garde exactement son allure ;
#     inversé, du milieu, par barre ; les quatre mélanges du second effet ; le glitch ; la musique ; un réglage est toujours remis en ordre (bornes, 5 couleurs au plus) ;
#  B. dans la page : un projet d'avant garde son effet ; « Tunnel qui file » allume les cadres un par un de la face au lointain, « inversé » du lointain à la face ;
#     chaque réglage du panneau agit, sans réécrire le panneau sous le curseur ; second effet par-dessus ; glitch ; mémoires (garder, nommer, rappeler, remplacer, supprimer) ;
#     fondu d'une mémoire à l'autre ; Ctrl+Z ; le projet rouvert retrouve réglage et mémoires ; barres blanc pur ; ce qui part en Art-Net est bien ce que montrent les barres ;
#     l'assistant règle les mêmes choses par l'outil « led_garagecube ».
import sys, os, json, time, base64, subprocess; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'; os.environ['SF_BASE']='http://localhost/'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else '', flush=True); ok=ok and bool(c)
FX=os.path.join(APP,'plugins/led-garagecube/gcfx.js')
# ---------------------------------------------------------------- A. le calcul seul
JS=r"""
import * as M from '%s';
const R={}, near=(a,b,t=.012)=>a.every((v,i)=>Math.abs(v-b[i])<=t);
const pt=(d,o={})=>({D:Array(9).fill(d),B:Array(9).fill(o.B??d),x:o.x??d*4,y:o.y??1+d,z:o.z??-d*5,g:d,bi:o.bi??0,bn:8,j:o.j??0,rb:o.rb??.3,id:o.id??7,ng:Array(9).fill(8),nd:Array(9).fill(160)});
const E=t=>({au:M.gcAudio(null,t),sens:1});
// 1. toutes les combinaisons : rien hors de 0–1, rien d'indéfini
{ let n=0,bad=[]; for(const f of M.GC_FX) for(const d of M.GC_DIRS) for(const c of M.GC_COLM) for(const fl of [0,1,2,3,4,5,6,7]){ const K=M.gcLook({a:{fx:f[0],dir:d[0],colm:c[0],rev:!!(fl&1),sym:!!(fl&2),quant:!!(fl&4)},b:{on:true,fx:'etinc',mix:M.GC_MIX[fl%%4][0]},glitch:fl>5?.8:0});
    for(const t of [0,.37,1.91,12.5,3601.2]) for(const x of [0,.123,.5,.999,1]){ const o=M.gcEval(K,pt(x,{bi:fl,j:fl*3,id:fl*17+3}),t,E(t)); n++; if(!o.every(v=>Number.isFinite(v)&&v>=0&&v<=1)) bad.push([f[0],d[0],c[0],fl,t,x,o]); } }
  R.plage={n,bad:bad.slice(0,3)}; }
// 2. plein feu rouge, éteint
R.blanc=M.gcEval(M.gcLook({a:{fx:'blanc',pal:['#ff0000']}}),pt(.4),1,E(1)); R.off=M.gcEval(M.gcLook({a:{fx:'off'}}),pt(.4),1,E(1));
// 3. le chenillard des projets d'avant : même formule qu'avant la 4.80 (fenêtre en triangle, ambre)
{ const K=M.gcLegacy('chen',1); let worst=0; for(const t of [0,.5,1.3,2.9,7.77]) for(let bi=0;bi<8;bi++) for(const j of [0,7,19]){ const d=(bi+(j+.5)/20)/8, q=Math.max(0,1-Math.abs((((d-(t*.25%%1))%%1+1.5)%%1)-.5)*6), o=M.gcEval(K,pt(d,{bi,j}),t,E(t)); worst=Math.max(worst,Math.abs(o[0]-q),Math.abs(o[1]-q*.75),Math.abs(o[2]-q*.3)); }
  R.legacy={worst,look:K.a}; R.legacy2=M.gcLegacy('feu',2).a; R.legacy3=M.gcLegacy('truc',undefined).a.fx; }
// 4. inversé, du milieu, par barre
{ const A=M.gcLook({a:{fx:'chen',dir:'z'}}), I=M.gcLook({a:{fx:'chen',dir:'z',rev:true}}), S=M.gcLook({a:{fx:'vague',dir:'x',sym:true}}), Q=M.gcLook({a:{fx:'degrade',dir:'x',quant:true,speed:0}}); let r=0,s=0;
  for(const t of [.2,1.7,3.3]) for(const d of [0,.2,.45,.8,1]){ r=Math.max(r,...M.gcEval(A,pt(d),t,E(t)).map((v,i)=>Math.abs(v-M.gcEval(I,pt(1-d),t,E(t))[i]))); s=Math.max(s,...M.gcEval(S,pt(d),t,E(t)).map((v,i)=>Math.abs(v-M.gcEval(S,pt(1-d),t,E(t))[i]))); }
  R.rev=r; R.sym=s; R.quant=[M.gcEval(Q,pt(.1,{B:.6}),0,E(0)).slice(),M.gcEval(Q,pt(.9,{B:.6}),0,E(0)).slice(),M.gcEval(Q,pt(.9,{B:.1}),0,E(0)).slice()]; }
// 5. le second effet : les quatre mélanges
{ const mk=(mix,fxb='blanc',level=1)=>M.gcEval(M.gcLook({a:{fx:'blanc',pal:['#ff0000']},b:{on:true,fx:fxb,pal:['#0000ff'],mix,level}}),pt(.3),1,E(1)).slice();
  R.mix={add:mk('add'),max:mk('max'),over:mk('over'),over5:mk('over','blanc',.5),mulOn:mk('mul'),mulOff:mk('mul','off'),mulOff5:mk('mul','off',.5),off:M.gcEval(M.gcLook({a:{fx:'blanc',pal:['#ff0000']},b:{on:false,fx:'blanc',pal:['#0000ff']}}),pt(.3),1,E(1)).slice()}; }
// 6. le glitch : à zéro rien ne change ; à fond, par instants des barres décrochent (noir, éclat blanc, couleurs permutées)
{ const C=M.gcLook({a:{fx:'blanc',pal:['#ff0000']}}), G=M.gcLook({a:{fx:'blanc',pal:['#ff0000']},glitch:1}); let dif=0,noir=0,blanc=0,perm=0,tot=0;
  for(let k=0;k<300;k++) for(let bi=0;bi<8;bi++){ const t=k*.1+.05, o=M.gcEval(G,pt(.5,{bi}),t,E(t)); tot++; if(!near(o,[1,0,0])) dif++; if(near(o,[0,0,0])) noir++; if(near(o,[.95,.95,.95])) blanc++; if(near(o,[0,0,1])) perm++; }
  R.glitch={tot,dif,noir,blanc,perm,zero:M.gcEval(C,pt(.5),3.33,E(3.33)).slice()};
  const D=M.gcLook({a:{fx:'chen',dir:'z'},glitch:0}), D2=M.gcLook({a:{fx:'chen',dir:'z'}}); R.glitch.same=JSON.stringify(D)===JSON.stringify(D2); }
// 7. un réglage est toujours remis en ordre
{ const K=M.gcLook({a:{fx:'nimporte',speed:99,size:-4,sharp:7,dir:'w',colm:'zz',pal:['#111111','#222222','#333333','#444444','#555555','#666666','#777777']},b:{fx:'pluie',on:1,mix:'zz',level:5},glitch:-2,sens:99});
  R.norm=K; R.norm2=M.gcLook({a:{fx:'feu',pal:['rouge','#12345']}}).a.pal; R.norm3=M.gcLook(null); R.idem=M.GC_LOOKS.every(l=>JSON.stringify(M.gcLook(M.gcLook(l[1])))===JSON.stringify(M.gcLook(l[1])));
  R.noms=[new Set(M.GC_LOOKS.map(l=>l[0])).size===M.GC_LOOKS.length,new Set(M.GC_FX.map(f=>f[0])).size===M.GC_FX.length,['arc','vague','balai','feu','chen','scint','ordre','blanc','off'].every(i=>M.GC_FX.some(f=>f[0]===i)),M.GC_FX.length,M.GC_PALS.every(p=>p[1].length>=1&&p[1].length<=5),M.GC_FX.every(f=>f[5].length>=1&&f[5].length<=5)]; }
// 8. changer d'effet : direction, répartition et palette suivent le nouvel effet, sauf ce qu'on a réglé soi-même
{ const a=M.gcLook({}).a, f=M.gcSetFx(a,'feu'), c=M.gcSetFx({...a,pal:['#00ff00'],dir:'r',speed:2.5},'feu'), r=M.gcSetFx(a,'rideau'), r2=M.gcSetFx(r,'vague'); R.setfx={f,c,r:r.sym,r2:r2.sym}; }
// 9. la musique : le niveau remplit les barres, le battement les fait éclater ; sans musique, un faux tempo
{ const A={st:{el:null,clockOn:true,lvl:.5,bass:.4,mid:.3,high:.2,beat:1,nb:3,spec:null}}, au=M.gcAudio(A,2), e={au,sens:1}, V=M.gcLook({a:{fx:'vu',dir:'y'}}), B=M.gcLook({a:{fx:'beat'}}), S=M.gcLook({a:{fx:'spectre'}});
  const lum=o=>Math.max(...o); R.mus={on:au.on,bas:lum(M.gcEval(V,pt(.2),2,e)),haut:lum(M.gcEval(V,pt(.9),2,e)),beat:lum(M.gcEval(B,pt(.5),2,e)),beat0:lum(M.gcEval(B,pt(.5),2,{au:{...au,beat:0},sens:1})),spec:lum(M.gcEval(S,pt(.1),2,e)),faux:M.gcAudio(null,1.3).on,fauxLvl:[0,.4,.9,1.6,2.2].map(t=>M.gcAudio(null,t).lvl)}; }
// 10. la palette : dégradé d'un bout à l'autre, ou qui boucle
R.pal=[M.gcPal(['#ff0000','#0000ff'],0).slice(),M.gcPal(['#ff0000','#0000ff'],1).slice(),M.gcPal(['#ff0000','#0000ff'],.5).slice(),M.gcPal(['#ff0000','#0000ff'],.75,true).slice(),M.gcPal(['#00ff00'],.3).slice()];
R.texte=[M.gcLookText(M.gcLook({a:{fx:'chen'},b:{on:true,fx:'etinc'},glitch:.3})),M.gcLookText(M.gcLook({a:{fx:'feu'}}))];
console.log(JSON.stringify(R));
""" % FX
r=subprocess.run(['node','--input-type=module','-e',JS],capture_output=True,text=True)
if r.returncode: print(r.stderr[-1500:])
R=json.loads(r.stdout) if r.returncode==0 else {}
near=lambda a,b,t=.012: all(abs(x-y)<=t for x,y in zip(a,b))
if R:
    chk('A1. 25 effets × 9 directions × 5 répartitions × sens × temps : jamais hors de 0–1', R['plage']['n']>40000 and not R['plage']['bad'], R['plage'])
    chk('A2. plein feu rouge = rouge ; éteint = noir', near(R['blanc'],[1,0,0]) and near(R['off'],[0,0,0]), (R['blanc'],R['off']))
    chk('A3. le chenillard d\'avant garde exactement son allure (écart < 1 %)', R['legacy']['worst']<.01 and R['legacy']['look']['dir']=='trace' and R['legacy']['look']['sharp']==0, R['legacy'])
    chk('A3. un projet d\'avant garde son effet et sa vitesse ; un effet inconnu devient l\'arc-en-ciel', R['legacy2']['fx']=='feu' and R['legacy2']['speed']==2 and R['legacy3']=='arc', (R['legacy2'],R['legacy3']))
    chk('A4. « inversé » : l\'effet est le même, vu de l\'autre bout', R['rev']<1e-9, R['rev'])
    chk('A4. « du milieu » : symétrique', R['sym']<1e-9, R['sym'])
    chk('A4. « par barre » : toute la barre prend la couleur de sa marche', near(R['quant'][0],R['quant'][1],1e-9) and not near(R['quant'][1],R['quant'][2],.05), R['quant'])
    m=R['mix']; chk('A5. mélanges : ajouter, le plus fort, par-dessus, masque', near(m['add'],[1,0,1]) and near(m['max'],[1,0,1]) and near(m['over'],[0,0,1]) and near(m['over5'],[.5,0,.5]) and near(m['mulOn'],[1,0,0]) and near(m['mulOff'],[0,0,0]) and near(m['mulOff5'],[.5,0,0]) and near(m['off'],[1,0,0]), m)
    g=R['glitch']; chk('A6. glitch à zéro : rien ne change', near(g['zero'],[1,0,0]) and g['same'], g)
    chk('A6. glitch à fond : des barres décrochent (noir, éclat blanc, couleurs permutées), pas tout le temps', .1<g['dif']/g['tot']<.7 and g['noir']>20 and g['blanc']>10 and g['perm']>20, g)
    n=R['norm']; chk('A7. un réglage est remis en ordre (bornes, effet et direction connus, 5 couleurs au plus)', n['a']['fx']=='arc' and n['a']['speed']==3 and n['a']['size']==.1 and n['a']['sharp']==1 and n['a']['dir']=='x' and n['a']['colm']=='fx' and len(n['a']['pal'])==5 and n['b']['fx']=='pluie' and n['b']['on'] is True and n['b']['mix']=='add' and n['b']['level']==1 and n['glitch']==0 and n['sens']==4, n)
    chk('A7. couleurs illisibles : la palette de l\'effet ; rien du tout : l\'arc-en-ciel, sans second effet', R['norm2']==['#ff0000','#ff8c1a'] and R['norm3']['a']['fx']=='arc' and R['norm3']['b']['on'] is False and R['norm3']['b']['fx']=='etinc', (R['norm2'],R['norm3']))
    chk('A7. réglages tout faits : valides, noms uniques ; 25 effets, les 9 d\'avant toujours là ; palettes de 1 à 5 couleurs', R['idem'] and R['noms']==[True,True,True,25,True,True], R['noms'])
    s=R['setfx']; chk('A8. changer d\'effet : palette, direction et répartition suivent', s['f']['fx']=='feu' and s['f']['pal']==['#ff0000','#ff8c1a'] and s['f']['dir']=='y' and s['f']['colm']=='fx', s['f'])
    chk('A8. … sauf ce qu\'on a réglé soi-même ; vitesse gardée ; le rideau part du milieu', s['c']['pal']==['#00ff00'] and s['c']['dir']=='r' and s['c']['speed']==2.5 and s['r'] is True and s['r2'] is False, s)
    u=R['mus']; chk('A9. musique : le niveau remplit le bas, pas le haut ; le battement fait éclater', u['on'] and u['bas']>.9 and u['haut']<.05 and u['beat']>.8 and u['beat0']<.05 and u['spec']>0, u)
    chk('A9. sans musique : un faux tempo, niveaux entre 0 et 1', u['faux'] is False and all(0<=v<=1 for v in u['fauxLvl']), u)
    chk('A10. palette : d\'un bout à l\'autre, et en boucle', near(R['pal'][0],[1,0,0]) and near(R['pal'][1],[0,0,1]) and near(R['pal'][2],[.5,0,.5]) and near(R['pal'][3],[.5,0,.5]) and near(R['pal'][4],[0,1,0]), R['pal'])
    chk('A10. résumé d\'un réglage', R['texte']==['Chenillard + Étincelles · glitch','Feu'], R['texte'])
else: chk('A. le calcul tourne avec Node', False, r.stderr[-400:])

# ---------------------------------------------------------------- B. dans la page
# l'état des barres à un instant donné : par barre, sa profondeur (z du milieu), la somme de ses canaux, son premier point
SNAP="(t)=>{GCLED.U.t=t;GCLED.U.fd=null;GCLED.paint(true);const o=[];for(const [id,r] of GCLED.RTB){let s=0;for(let i=0;i<r.buf.length;i++)s+=r.buf[i];o.push({z:Math.round((r.a.z+r.u.z*r.L/2)*100)/100,s,n:r.buf.length,p:[r.buf[0],r.buf[1],r.buf[2]]})}return o}"
LOOK="()=>JSON.parse(JSON.stringify(GCLED.look))"
SET="([sel,v])=>{const e=document.querySelector('#gcPanel '+sel);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));const still=e.isConnected;e.dispatchEvent(new Event('change',{bubbles:true}));return still}"
CLICK="(sel)=>{const e=document.querySelector('#gcPanel '+sel);if(!e)return false;e.click();return true}"
ART=[]
def art(route):
    try: ART.append(json.loads(route.request.post_data or '{}'))
    except Exception as e: ART.append({'err':str(e)})
    route.fulfill(status=200,content_type='application/json',body='{"ok":true}')
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,950); ev=pg.evaluate; pg.route('**/api/artnet/out',art)
    pg.wait_for_function('window.DOCK && window.GCLED && window.PLAN && window.PLUGINS && PLUGINS.ready'); ev("try{PLAN.P.on&&PLAN.toggle(false)}catch(e){}"); pg.wait_for_timeout(300)
    # ---- B1. un projet d'avant la 4.80 : il n'a que « fx » et « speed » ; il garde son chenillard, qui va de la face au lointain dans l'ordre du tracé
    ev("DOCK.setDomain('led')"); ev("GCLED.example('tunnel')"); pg.wait_for_timeout(400)
    old=ev("(()=>{const g=GCLED.gc();delete g.look;delete g.mems;delete g.fade;g.fx='chen';g.speed=2;return STAGE.serialize()})()")
    ev("STAGE.loadShow({name:'Vide',objs:[]})"); pg.wait_for_timeout(200); ev("d=>STAGE.loadShow(JSON.parse(d))",old); pg.wait_for_timeout(500)
    L=ev(LOOK); chk('B1. projet d\'avant : chenillard gardé, vitesse 2, ordre du tracé', L['a']['fx']=='chen' and L['a']['speed']==2 and L['a']['dir']=='trace' and L['a']['sharp']==0 and L['b']['on'] is False and ev("GCLED.count")==64, L['a'])
    zs=[]; 
    for k in range(8):
        s=ev(SNAP,(k+.5)/8/.5); mx=max(s,key=lambda q:q['s']); zs.append(mx['z'])          # vitesse 2 : un tour en 2 s
    chk('B1. il file de la face (z = 0) au lointain (z = −7), cadre après cadre', zs==[0,-1,-2,-3,-4,-5,-6,-7], zs)
    s=ev(SNAP,.3); chk('B1. sa couleur : ambre, à la luminosité réglée (80 %)', max(q['p'][0] for q in s)>150 and all(q['p'][2]<=q['p'][1]<=q['p'][0] for q in s), [q['p'] for q in s[:4]])
    # ---- B2. le panneau : « Des effets lumineux », un réglage tout fait
    ev("GCLED.U.open=true;GCLED.U.tab='img';GCLED.panel()"); pg.wait_for_timeout(300)
    t=ev("document.querySelector('#gcPanel').innerText"); chk('B2. le panneau : « Des effets lumineux », mémoires, effet, ensemble, sortie vers les vraies barres', all(x in t.upper() for x in ['DES EFFETS LUMINEUX'.upper(),'MÉMOIRES','EFFET','ENSEMBLE','GLITCH','SORTIE VERS LES VRAIES BARRES']) and 'Contenu d\'essai' not in t, t[:300])
    fam=ev("[...document.querySelectorAll('#gcPanel [data-gl=fx] optgroup')].map(g=>[g.label,g.children.length])"); chk('B2. la liste des effets, par famille (25 en tout)', [f[0] for f in fam]==['Couleurs','Mouvements','Hasard','Musique'] and sum(f[1] for f in fam)==25, fam)
    names=ev("[...document.querySelectorAll('#gcPanel [data-gl=ready] option')].map(o=>o.textContent)"); it=names.index('Tunnel qui file')-1
    pg.select_option('#gcPanel [data-gl=ready]',str(it)); pg.wait_for_timeout(300); L=ev(LOOK)
    chk('B2. « Tunnel qui file » : chenillard de la face au lointain, par barre', L['a']['fx']=='chen' and L['a']['dir']=='z' and L['a']['quant'] is True and L['a']['rev'] is False, L['a'])
    per=4/L['a']['speed']; lit=[]; 
    for k in range(8):
        s=ev(SNAP,(k+.5)/8*per); on=sorted(set(q['z'] for q in s if q['s']>0)); lit.append(on)
    chk('B2. les cadres s\'allument un par un, de la face au lointain', lit==[[0],[-1],[-2],[-3],[-4],[-5],[-6],[-7]], lit)
    s=ev(SNAP,.5/8*per); chk('B2. le cadre allumé l\'est en entier (8 barres, tous leurs points)', sum(1 for q in s if q['s']>0)==8 and all(min(q['p'])>=0 and q['s']>q['n']*40 for q in s if q['s']>0), [q for q in s if q['s']>0][:2])
    # ---- B3. « inversé » : du lointain à la face
    pg.check('#gcPanel [data-gl=rev]'); pg.wait_for_timeout(200); lit=[]
    for k in range(8):
        s=ev(SNAP,(k+.5)/8*per); lit.append(sorted(set(q['z'] for q in s if q['s']>0)))
    chk('B3. « inversé » : du lointain à la face', ev(LOOK)['a']['rev'] is True and lit==[[-7],[-6],[-5],[-4],[-3],[-2],[-1],[0]], lit)
    pg.uncheck('#gcPanel [data-gl=rev]'); pg.uncheck('#gcPanel [data-gl=quant]'); pg.wait_for_timeout(200); s=ev(SNAP,2.5/8*per); n=len(set(q['z'] for q in s if q['s']>0))
    chk('B3. sans « par barre » : une fenêtre qui glisse, plusieurs cadres à la fois', ev(LOOK)['a']['quant'] is False and n>=2, n)
    pg.check('#gcPanel [data-gl=sym]'); pg.wait_for_timeout(200); s=ev(SNAP,.3); zl=sorted(set(q['z'] for q in s if q['s']>0)); chk('B3. « du milieu » : symétrique entre la face et le lointain', ev(LOOK)['a']['sym'] is True and zl==sorted(-7-z for z in zl) and len(zl)>=2, zl); pg.uncheck('#gcPanel [data-gl=sym]')
    # ---- B4. chaque réglage agit ; un curseur ne fait pas réécrire le panneau
    pg.select_option('#gcPanel [data-gl=fx]','vague'); pg.wait_for_timeout(200); chk('B4. choisir un effet', ev(LOOK)['a']['fx']=='vague')
    pg.select_option('#gcPanel [data-gl=dir]','r'); pg.wait_for_timeout(200); chk('B4. choisir une direction', ev(LOOK)['a']['dir']=='r')
    st=[ev(SET,['[data-gl=speed]','2.5']),ev(SET,['[data-gl=size]','3']),ev(SET,['[data-gl=sharp]','0.9'])]; L=ev(LOOK)['a']
    chk('B4. vitesse, taille, netteté : le réglage suit, le panneau n\'est pas réécrit sous le curseur', (L['speed'],L['size'],L['sharp'])==(2.5,3,.9) and st==[True,True,True], (L,st))
    pg.select_option('#gcPanel [data-gl=palset]',label='Feu'); pg.wait_for_timeout(200); chk('B4. palette toute faite', ev(LOOK)['a']['pal']==['#ff0000','#ff8c1a','#ffe14d'], ev(LOOK)['a']['pal'])
    chk('B4. ajouter une couleur', ev(CLICK,'[data-ga=paladd]') and len(ev(LOOK)['a']['pal'])==4); ev(CLICK,'[data-ga=paladd]'); chk('B4. cinq couleurs au plus : plus de bouton +', len(ev(LOOK)['a']['pal'])==5 and not ev(CLICK,'[data-ga=paladd]'))
    for i in range(4): ev(CLICK,'[data-ga=paldel]')
    chk('B4. retirer des couleurs : il en reste toujours une', ev(LOOK)['a']['pal']==['#ff0000'] and not ev(CLICK,'[data-ga=paldel]'), ev(LOOK)['a']['pal'])
    live=ev("(()=>{const e=document.querySelector('#gcPanel [data-gpc=\"0\"]');e.value='#00ff00';e.dispatchEvent(new Event('input',{bubbles:true}));return [e.isConnected,GCLED.look.a.pal[0]]})()")
    chk('B4. choisir une couleur : les barres suivent pendant le choix, sans fermer le sélecteur', live==[True,'#00ff00'], live)
    pg.select_option('#gcPanel [data-gl=fx]','blanc'); pg.select_option('#gcPanel [data-gl=colm]','fixe'); pg.wait_for_timeout(200); s=ev(SNAP,1.2)
    chk('B4. plein feu vert : tous les points en vert, à 80 %', all(q['p']==[0,204,0] for q in s) and ev(LOOK)['a']['colm']=='fixe', s[0])
    tx=ev("(()=>{const o=[];for(const r of GCLED.RTB.values()){const d=r.g2.getImageData(0,0,r.cv.width,1).data;o.push([r.cv.width,d[0],d[1],d[2],d[3],d[d.length-4],d[d.length-3],d[d.length-2]])}return o})()")
    chk('B4. … et la texture de chaque barre porte la couleur, d\'un bout à l\'autre', len(tx)==64 and all(q==[20,0,255,0,255,0,255,0] for q in tx), tx[0])
    ev(SET,['[data-gk=bright]','0.5']); s=ev(SNAP,1.2); chk('B4. la luminosité agit sur ce qui part vers les barres', all(q['p']==[0,127,0] for q in s), s[0]); ev(SET,['[data-gk=bright]','0.8'])
    pg.select_option('#gcPanel [data-gl=colm]','barre'); pg.select_option('#gcPanel [data-gl=palset]',label='Néon'); pg.wait_for_timeout(200); s=ev(SNAP,1.2); chk('B4. répartition « une par barre » : des barres de couleurs différentes, chacune unie', len(set(tuple(q['p']) for q in s))>8, len(set(tuple(q['p']) for q in s)))
    pg.select_option('#gcPanel [data-gl=fx]','arc'); pg.wait_for_timeout(200); t=ev("document.querySelector('#gcPanel').innerText"); chk('B4. l\'arc-en-ciel a ses propres couleurs : pas de palette, et le panneau le dit', ev("!document.querySelector('#gcPanel [data-gpc]')") and 'ses propres couleurs' in t)
    pg.select_option('#gcPanel [data-gl=fx]','off'); pg.wait_for_timeout(200); s=ev(SNAP,1.2); chk('B4. éteint : tout à zéro, et plus de réglages inutiles', all(q['s']==0 for q in s) and ev("!document.querySelector('#gcPanel [data-gl=dir]')"))
    # ---- B5. un second effet par-dessus
    pg.select_option('#gcPanel [data-gl=fx]','blanc'); pg.select_option('#gcPanel [data-gl=colm]','fixe'); pg.select_option('#gcPanel [data-gl=palset]',label='Blanc'); ev(SET,['[data-gpc="0"]','#ff0000']); pg.wait_for_timeout(200)
    ev(CLICK,'[data-ga=layb]'); pg.wait_for_timeout(200); chk('B5. « Par-dessus » : éteint au départ, une case pour l\'ajouter', ev("!!document.querySelector('#gcPanel [data-gl=on]') && !document.querySelector('#gcPanel [data-gl=fx]')") and ev(LOOK)['b']['on'] is False)
    pg.check('#gcPanel [data-gl=on]'); pg.wait_for_timeout(200); pg.select_option('#gcPanel [data-gl=fx]','blanc'); pg.select_option('#gcPanel [data-gl=colm]','fixe'); ev(SET,['[data-gpc="0"]','#0000ff']); pg.wait_for_timeout(200); L=ev(LOOK)
    chk('B5. le second effet se règle à part : le fond reste rouge', L['b']['on'] is True and L['b']['fx']=='blanc' and L['b']['pal']==['#0000ff'] and L['a']['pal']==['#ff0000'] and L['a']['fx']=='blanc', L)
    s=ev(SNAP,1); chk('B5. mélange « ajouter » : rouge + bleu = magenta', s[0]['p']==[204,0,204], s[0]['p'])
    pg.select_option('#gcPanel [data-gl=mix]','over'); ev(SET,['[data-gl=level]','0.5']); s=ev(SNAP,1); chk('B5. mélange « par-dessus » à 50 % : moitié rouge, moitié bleu', s[0]['p']==[102,0,102], s[0]['p'])
    pg.uncheck('#gcPanel [data-gl=on]'); pg.wait_for_timeout(200); s=ev(SNAP,1); chk('B5. second effet enlevé : le fond seul', s[0]['p']==[204,0,0] and ev(LOOK)['b']['on'] is False, s[0]['p'])
    b1=ev("[...document.querySelectorAll('#gcPanel .seg .b')].map(b=>b.textContent)"); chk('B5. les deux boutons disent ce qui joue', b1==['Fond : Plein feu','Par-dessus : aucun'], b1); ev(CLICK,'[data-ga=laya]'); pg.wait_for_timeout(150)
    # ---- B6. glitch
    st=ev(SET,['[data-gl=glitch]','1']); G=[]
    for k in range(60): G+= [tuple(q['p']) for q in ev(SNAP,k*.1+.05)]
    chk('B6. glitch à fond : par instants des barres passent au noir, au blanc, ou changent de couleur', ev(LOOK)['glitch']==1 and st and (0,0,0) in G and (193,193,193) in G and (0,0,204) in G and G.count((204,0,0))>len(G)*.3, (len(G),len(set(G))))
    ev(SET,['[data-gl=glitch]','0']); chk('B6. glitch à zéro : plus rien ne décroche', all(q['p']==[204,0,0] for k in range(20) for q in ev(SNAP,k*.1+.05)))
    # ---- B7. les mémoires
    chk('B7. pas de mémoire au départ', ev("GCLED.gc().mems.length")==0 and ev("document.querySelectorAll('#gcPanel [data-gm]').length")==0)
    ev(CLICK,'[data-ga=memadd]'); pg.wait_for_timeout(200); m=ev("GCLED.gc().mems"); chk('B7. « + Mémoire » garde le réglage, avec un nom tout fait', len(m)==1 and m[0]['n']=='Plein feu' and m[0]['look']['a']['pal']==['#ff0000'], m)
    pg.fill('#gcPanel [data-gmn="0"]','Rouge'); pg.dispatch_event('#gcPanel [data-gmn="0"]','change'); pg.wait_for_timeout(200); chk('B7. la nommer', ev("GCLED.gc().mems[0].n")=='Rouge' and ev("document.querySelector('#gcPanel [data-gm=\"0\"]').textContent")=='1 · Rouge')
    ev(SET,['[data-gpc="0"]','#0000ff']); pg.wait_for_timeout(150); chk('B7. changer le réglage ne touche pas à la mémoire', ev("GCLED.gc().mems[0].look.a.pal[0]")=='#ff0000' and ev("!document.querySelector('#gcPanel [data-gm=\"0\"]').classList.contains('on')"))
    ev(CLICK,'[data-ga=memadd]'); pg.wait_for_timeout(200); pg.fill('#gcPanel [data-gmn="1"]','Bleu'); pg.dispatch_event('#gcPanel [data-gmn="1"]','change'); pg.wait_for_timeout(200)
    chk('B7. deux mémoires ; celle qui joue est allumée', ev("GCLED.gc().mems.map(m=>m.n)")==['Rouge','Bleu'] and ev("[...document.querySelectorAll('#gcPanel [data-gm]')].map(b=>b.classList.contains('on'))")==[False,True])
    # fondu : de bleu à rouge en 2 s
    ev(SET,['[data-gk=fade]','2']); pg.wait_for_timeout(200); chk('B7. réglage du fondu', ev("GCLED.gc().fade")==2)
    ev(CLICK,'[data-gm="0"]'); f=ev("(()=>{const U=GCLED.U,f=U.fd;if(!f)return null;const rd=()=>{GCLED.paint(true);const r=[...GCLED.RTB.values()][0];return [r.buf[0],r.buf[1],r.buf[2]]};U.t=f.t0+1;const mid=rd();U.t=f.t0+.5;const q=rd();U.t=f.t0+2.05;const end=rd();return {dur:f.dur,mid,q,end,fd:U.fd===null}})()")
    chk('B7. rappel en fondu : à mi-chemin moitié bleu moitié rouge, puis rouge', f and f['dur']==2 and f['mid']==[102,0,102] and f['q']==[51,0,153] and f['end']==[204,0,0] and f['fd'], f)
    chk('B7. le réglage est celui de la mémoire, qui s\'allume', ev(LOOK)['a']['pal']==['#ff0000'] and ev("[...document.querySelectorAll('#gcPanel [data-gm]')].map(b=>b.classList.contains('on'))")==[True,False])
    ev(SET,['[data-gk=fade]','0']); ev(CLICK,'[data-gm="1"]'); chk('B7. fondu à zéro : d\'un coup', ev("GCLED.U.fd")==None and ev(SNAP,1)[0]['p']==[0,0,204])
    ev(SET,['[data-gpc="0"]','#00ff00']); pg.wait_for_timeout(150); ev(CLICK,'[data-ga=memset]'); pg.wait_for_timeout(200); chk('B7. « Y mettre le réglage actuel » remplace la mémoire choisie', ev("GCLED.gc().mems[1].look.a.pal[0]")=='#00ff00' and ev("GCLED.gc().mems[0].look.a.pal[0]")=='#ff0000')
    ev(CLICK,'[data-ga=memdel]'); pg.wait_for_timeout(200); chk('B7. supprimer une mémoire', ev("GCLED.gc().mems.map(m=>m.n)")==['Rouge'])
    ev("STAGE.undo()"); pg.wait_for_timeout(400); chk('B7. Ctrl+Z la rend', ev("GCLED.gc().mems.map(m=>m.n)")==['Rouge','Bleu'], ev("GCLED.gc().mems.map(m=>m.n)"))
    # ---- B8. Ctrl+Z sur un réglage ; le panneau ne se réécrit pas tout seul
    pg.wait_for_timeout(1000); pg.select_option('#gcPanel [data-gl=fx]','feu'); pg.wait_for_timeout(1000); pg.select_option('#gcPanel [data-gl=fx]','pluie'); pg.wait_for_timeout(300); a=ev(LOOK)['a']['fx']; ev("STAGE.undo()"); pg.wait_for_timeout(400); b2=ev(LOOK)['a']['fx']
    chk('B8. Ctrl+Z revient à l\'effet d\'avant', (a,b2)==('pluie','feu'), (a,b2))
    ev("document.querySelector('#gcPanel h4').dataset.temoin='1'"); pg.wait_for_timeout(2600); chk('B8. un effet qui bouge ne fait pas réécrire le panneau', ev("document.querySelector('#gcPanel h4').dataset.temoin")=='1')
    # ---- B9. effets de musique : le panneau dit ce qu'il suit
    pg.select_option('#gcPanel [data-gl=fx]','vu'); pg.wait_for_timeout(200); t=ev("document.querySelector('#gcPanel').innerText")
    chk('B9. effet de musique sans musique : le panneau prévient, et offre la réaction à la musique', 'Aucune musique ne joue' in t and ev("!!document.querySelector('#gcPanel [data-gl=sens]')"))
    ev("AUDIO.test(1,1,1,true)"); s=ev(SNAP,1); hi=[q for q in s if q['s']>0]; chk('B9. avec du son (niveau à fond) : les barres se remplissent', len(hi)>40, len(hi)); ev("AUDIO.test(0,0,0,false)")
    ev(SET,['[data-gl=sens]','2']); chk('B9. réaction à la musique', ev(LOOK)['sens']==2)
    # ---- B10. le projet rouvert retrouve tout
    ev("(async()=>{const m=await import('/plugins/led-garagecube/gcfx.js');GCLED.setLook({a:{fx:'comete',dir:'ang',rev:true,pal:['#112233','#ffffff'],speed:1.7},b:{on:true,fx:'pluie',mix:'max',level:.6},glitch:.25},0)})()"); pg.wait_for_timeout(300)
    want=ev(LOOK); proj=ev("STAGE.serialize()"); ev("STAGE.loadShow({name:'Vide',objs:[]})"); pg.wait_for_timeout(300); n0=ev("GCLED.count"); ev("d=>STAGE.loadShow(JSON.parse(d))",proj); pg.wait_for_timeout(500)
    chk('B10. projet rouvert : même réglage, mêmes mémoires, même fondu', n0==0 and ev(LOOK)==want and ev("GCLED.gc().mems.map(m=>m.n)")==['Rouge','Bleu'] and ev("GCLED.gc().fade")==0, (ev(LOOK),want))
    chk('B10. le fichier garde aussi l\'ancien champ, pour une version d\'avant', json.loads(proj)['ext']['gc']['fx']=='arc' and 'look' in json.loads(proj)['ext']['gc'])
    # ---- B11. ce qui part en Art-Net est ce que montrent les barres
    ev("(async()=>{GCLED.setLook({a:{fx:'blanc',colm:'fixe',pal:['#ff8000']}},0)})()"); pg.wait_for_timeout(200); ev("GCLED.U.open=true;GCLED.U.tab='img';GCLED.panel()"); pg.wait_for_timeout(200)
    ART.clear(); pg.check('#gcPanel [data-go=on]'); t0=time.time()
    while len(ART)<3 and time.time()-t0<30: pg.wait_for_timeout(250)          # le rythme d'envoi suit celui de l'affichage, lent dans le navigateur d'essai
    w=ev("GCLED.wire().circuits.map(c=>c.uni)"); off=ev("(APP.store.get('dmx',{}).artOff ?? 1)"); last=ART[-1] if ART else {}
    u=dict((n,base64.b64decode(d)) for n,d in last.get('u',[])); first=u.get(w[0]-off,b'')
    chk('B11. des envois Art-Net qui se suivent, un univers par circuit', len(ART)>=3 and sorted(u)==[x-off for x in w] and last.get('ip')=='255.255.255.255', (len(ART),sorted(u),w))
    chk('B11. les canaux envoyés sont ceux des barres : orange à 80 %, sur 480 canaux, le reste à zéro', list(first[:6])==[204,102,0,204,102,0] and len(first)==512 and first[479]==0 and first[477:480]==bytes([204,102,0]) and all(v==0 for v in first[480:]), list(first[:9]))
    t=ev("document.querySelector('#gcPanel').innerText"); chk('B11. le panneau dit qu\'il envoie', 'Envoi de 8 univers' in t, t[-200:])
    pg.uncheck('#gcPanel [data-go=on]'); pg.wait_for_timeout(1500); n=len(ART); pg.wait_for_timeout(1500); chk('B11. case décochée : plus d\'envoi', len(ART)==n)
    # ---- B12. barres blanc pur : un canal par point, la plus forte des trois couleurs
    ev("GCLED.api({action:'vider'})"); ev("GCLED.api({action:'ligne',points:[[0,1,0],[2,1,0]],type:'blanc'})"); pg.wait_for_timeout(400); ev("GCLED.setLook({a:{fx:'blanc',colm:'fixe',pal:['#ff0000']}},0)"); s=ev(SNAP,1)
    chk('B12. barres blanc pur : 60 points par mètre, un canal chacun, au niveau de la couleur', len(s)==2 and all(q['n']==60 and q['s']==60*204 for q in s), s)
    # ---- B13. l'assistant : l'outil « led_garagecube »
    ev("GCLED.api({action:'vider'})"); ev("GCLED.example('tunnel')"); pg.wait_for_timeout(400)
    r=ev("GCLED.api({action:'image',contenu:'chen',direction:'z',par_barre:true,inverse:true,couleurs:['#00FF00'],vitesse:2,glitch:.3,dessus:{contenu:'Étincelles',melange:'max',niveau:.7},garder:'Essai IA'})"); L=ev(LOOK)
    chk('B13. régler un effet par l\'outil : fond, second effet, glitch', L['a']['fx']=='chen' and L['a']['dir']=='z' and L['a']['quant'] and L['a']['rev'] and L['a']['pal']==['#00ff00'] and L['a']['speed']==2 and L['glitch']==.3 and L['b']['on'] and L['b']['fx']=='etinc' and L['b']['mix']=='max' and L['b']['level']==.7, L)
    chk('B13. … la mémoire demandée est gardée, et « lire » rend le tout', r['image']['memoires'][-1]['nom']=='Essai IA' and r['image']['effet']['fond']['contenu']=='chen' and r['image']['effet']['dessus']['melange']=='max' and r['image']['mode']=='test', r['image'])
    r=ev("GCLED.api({action:'image',tout_fait:'tunnel qui file'})"); chk('B13. un réglage tout fait, par son nom', ev(LOOK)['a']['dir']=='z' and ev(LOOK)['a']['rev'] is False and ev(LOOK)['b']['on'] is False, ev(LOOK)['a'])
    r=ev("GCLED.api({action:'image',memoire:'essai ia'})"); chk('B13. rappeler une mémoire par son nom', ev(LOOK)['a']['pal']==['#00ff00'] and ev(LOOK)['b']['on'] is True)
    r=ev("GCLED.api({action:'image',memoire:'1'})"); chk('B13. … ou par son numéro', ev(LOOK)['a']['pal']==['#ff0000'], ev(LOOK)['a'])
    r=ev("GCLED.api({action:'image',dessus:{actif:false},mode:'video'})"); chk('B13. enlever le second effet ; changer de mode', ev(LOOK)['b']['on'] is False and r['image']['mode']=='video')
    r=ev("GCLED.api({action:'image',contenu:'feu'})"); chk('B13. régler un effet ramène aux effets lumineux', r['image']['mode']=='test' and r['image']['contenu']=='feu')
    r=ev("GCLED.api({action:'image',contenu:'tralala'})"); chk('B13. effet inconnu : une erreur claire, avec la liste', 'erreur' in r and len(r.get('effets',[]))==25 and ev(LOOK)['a']['fx']=='feu', r.get('erreur'))
    r=ev("GCLED.api({action:'image',memoire:'99'})"); chk('B13. mémoire inconnue : une erreur, avec la liste', 'erreur' in r and len(r.get('memoires',[]))==3, r)
    r=ev("GCLED.api({action:'image',oublier_memoire:'Essai IA',fondu:3})"); chk('B13. oublier une mémoire, régler le fondu', [m['nom'] for m in r['image']['memoires']]==['Rouge','Bleu'] and r['image']['fondu_s']==3, r['image'])
    # ---- B14. une image ou le DMX à la place des effets : rien ne casse ; et la peinture reste légère
    ev("GCLED.gc().img.mode='video'"); s1=ev(SNAP,1); ev("GCLED.gc().img.mode='artnet'"); s2=ev(SNAP,1); ev("GCLED.gc().img.mode='test'")
    chk('B14. sans source ni DMX : barres noires, pas d\'erreur', all(q['s']==0 for q in s1+s2))
    ev("GCLED.setLook({a:{fx:'plasma'},b:{on:true,fx:'etinc'},glitch:.5},0)"); ms=ev("(()=>{const t0=performance.now();for(let i=0;i<100;i++){GCLED.U.t=i*.04;GCLED.paint(true)}return (performance.now()-t0)/100})()")
    chk('B14. une image de 1280 points, deux effets et du glitch : moins de 8 ms', ms<8, ms); print('   peinture : %.2f ms par image'%ms)
    bad=[e for e in errs if 'WebSocket' not in e and 'ERR_' not in e and '404' not in e and 'Failed to load resource' not in e]
    chk('aucune erreur dans la page', not bad, bad[:4])
    b.close()
print('TOUT BON' if ok else 'ÉCHECS : voir plus haut'); sys.exit(0 if ok else 1)
