# 4.81.0 — cinq points validés par Benjamin le 2.12.2026 (« fais de 1 à 5 »), côté barres LED et mur LED :
#  A. un effet par groupe de barres : créer un groupe avec la sélection, le régler à part, l'effet s'étale sur ses barres à lui ; barres supprimées ou détachées ; Ctrl+Z ; mémoires qui gardent les groupes ;
#  B. rappeler une mémoire d'effet au clavier : Maj + 1 à 9 (pas pendant une saisie) ;
#  C. enchaîner les mémoires : toutes les n secondes, tous les n temps, à la suite ou au hasard ;
#  D. la conduite : « Enregistrer l'état » garde les effets des barres, lancer la mémoire les rappelle avec son fondu ; case pour s'en passer ;
#  E. deux murs LED du même nom se distinguent par leur numéro dans les listes ;
#  F. l'assistant : régler l'effet d'un groupe, lancer l'enchaînement ;  G. le projet rouvert retrouve tout ; un projet de la 4.80 s'ouvre comme avant.
import sys, os, json, time; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else '', flush=True); ok=ok and bool(c)
SNAP="(t)=>{GCLED.rebuild();GCLED.U.t=t;GCLED.U.fd=null;GCLED.U.zfd={};GCLED.paint(true);const o=[];for(const [id,r] of GCLED.RTB)o.push({id,z:Math.round((r.a.z+r.u.z*r.L/2)*100)/100,p:[r.buf[0],r.buf[1],r.buf[2]],bn:r.fx.bn,zk:r.zk||''});return o}"
SET="([sel,v])=>{const e=document.querySelector('#gcPanel '+sel);if(!e)return false;if(e.type==='checkbox')e.checked=v;else e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));return true}"
CLICK="(sel)=>{const e=document.querySelector('#gcPanel '+sel);if(!e||e.disabled)return false;e.click();return true}"
KEY="([code,shift])=>{const e=new KeyboardEvent('keydown',{code,key:code.slice(-1),shiftKey:shift,bubbles:true,cancelable:true});window.dispatchEvent(e);return e.defaultPrevented}"
UNI="(c)=>GCLED.setLook({a:{fx:'blanc',colm:'fixe',pal:[c]}},0)"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1400,900); ev=pg.evaluate
    pg.wait_for_function('window.DOCK && window.GCLED && window.PLAN && window.PLUGINS && PLUGINS.ready && window.ENG && STAGE.LEDX'); ev("try{PLAN.P.on&&PLAN.toggle(false)}catch(e){}"); pg.wait_for_timeout(300)
    ev("DOCK.setDomain('led')"); ev("GCLED.example('tunnel')"); pg.wait_for_timeout(400); ev("GCLED.U.open=true;GCLED.U.tab='img';GCLED.panel()"); ev(UNI,'#0000ff'); pg.wait_for_timeout(200)
    E=ev("GCLED.eff().map(b=>b.id)"); I=ev("GCLED.gc().inst.map(i=>i.id)"); f0=[x for x in E if '/' not in x]; f1=[x for x in E if x.startswith(I[0]+'/')]
    # ---- A. groupes
    chk('A. sans sélection, le bouton « + Groupe » attend', ev("document.querySelector('#gcPanel [data-ga=zadd]').disabled") and ev("document.querySelectorAll('#gcPanel [data-gg]').length")==1)
    ev("ids=>{GCLED.U.sel=new Set(ids);GCLED.panel()}",f0); chk('A. créer un groupe avec les 8 barres du premier cadre', ev(CLICK,'[data-ga=zadd]') and ev("GCLED.gc().zones.map(z=>[z.n,z.ids.length])")==[['Groupe 1',8]] and ev("GCLED.U.zid")==ev("GCLED.gc().zones[0].id"))
    t=ev("document.querySelector('#gcPanel').innerText"); chk('A. le panneau dit qu\'on règle le groupe', 'ceux du groupe « Groupe 1 » (8 barres)' in t, t[:200])
    ev(SET,['[data-gpc="0"]','#ff0000']); pg.wait_for_timeout(150); s=ev(SNAP,1); z0=[q for q in s if q['z']==0]; au=[q for q in s if q['z']!=0]
    chk('A. le groupe joue son réglage (rouge), les autres barres le réglage général (bleu)', len(z0)==8 and all(q['p']==[204,0,0] for q in z0) and len(au)==56 and all(q['p']==[0,0,204] for q in au), (z0[0],au[0]))
    chk('A. l\'effet d\'un groupe s\'étale sur ses barres à lui (8), celui des autres sur les leurs (56)', all(q['bn']==8 for q in z0) and all(q['bn']==56 for q in au))
    ev("GCLED.setLook({a:{fx:'chen',dir:'trace',quant:true,sharp:1,pal:['#ffffff'],colm:'fixe'}},0,GCLED.U.zid)"); lit=[sum(1 for q in ev(SNAP,(k+.5)/8*4) if q['z']==0 and q['p'][0]>0) for k in range(8)]
    chk('A. un chenillard dans le groupe : ses 8 barres s\'allument l\'une après l\'autre', lit==[1]*8, lit)
    pg.fill('#gcPanel [data-gzn]','Cadre de face'); pg.dispatch_event('#gcPanel [data-gzn]','change'); pg.wait_for_timeout(150); chk('A. nommer le groupe', ev("GCLED.gc().zones[0].n")=='Cadre de face' and 'Cadre de face' in ev("[...document.querySelectorAll('#gcPanel [data-gg]')].map(b=>b.textContent).join('|')"))
    ev("GCLED.U.sel=new Set()"); ev(CLICK,'[data-ga=zsel]'); chk('A. « Voir ses barres » sélectionne les 8 barres', sorted(ev("[...GCLED.U.sel]"))==sorted(f0))
    ev(CLICK,'[data-gg=""]'); pg.wait_for_timeout(150); ev(SET,['[data-gpc="0"]','#00ff00']); pg.wait_for_timeout(150); s=ev(SNAP,1.3); chk('A. revenir aux autres barres : on règle le réglage général, pas le groupe', all(q['p']==[0,204,0] for q in s if q['z']!=0) and ev("GCLED.gc().zones[0].look.a.fx")=='chen')
    # un second groupe avec une copie ; barres supprimées, détachées
    ev("ids=>{GCLED.U.sel=new Set(ids);GCLED.panel()}",f1); ev(CLICK,'[data-ga=zadd]'); ev(UNI.replace('},0)','},0,GCLED.U.zid)'),'#ff00ff'); z=ev("GCLED.gc().zones.map(z=>[z.n,z.ids.length])")
    chk('A. un second groupe, avec les barres d\'une copie', z==[['Cadre de face',8],['Groupe 1',8]], z)
    f2=[x for x in E if x.startswith(I[1]+'/')]; ev("ids=>{GCLED.U.sel=new Set(ids);GCLED.panel()}",f1[:3]+f2[:2]); ev(CLICK,'[data-ga=zset]'); z=ev("GCLED.gc().zones.map(z=>z.ids.length)"); chk('A. « Y mettre la sélection » : le groupe devient la sélection', z==[8,5], z)
    pg.wait_for_timeout(1000); ev("ids=>{GCLED.U.sel=new Set(ids);GCLED.detach()}",f1[:1]); zi=ev("GCLED.gc().zones[1].ids"); ex=set(ev("GCLED.eff().map(b=>b.id)")); chk('A. copie détachée : ses barres restent dans le groupe, sous leur nouveau nom', len(zi)==5 and all(x in ex for x in zi), zi)
    s=ev(SNAP,1); chk('A. … et jouent toujours l\'effet du groupe', sum(1 for q in s if q['p']==[204,0,204])==5, sum(1 for q in s if q['p']==[204,0,204]))
    ev("ids=>{GCLED.U.sel=new Set(ids);GCLED.del()}",f2); zi=ev("GCLED.gc().zones[1].ids"); ex=set(ev("GCLED.eff().map(b=>b.id)")); chk('A. copie supprimée : ses barres quittent le groupe', len(zi)==3 and all(x in ex for x in zi), zi)
    ev("STAGE.undo()"); pg.wait_for_timeout(300); chk('A. Ctrl+Z rend les barres et le groupe', len(ev("GCLED.gc().zones[1].ids"))==5 and ev("GCLED.count")==64)
    pg.wait_for_timeout(1000); ev("GCLED.U.zid=GCLED.gc().zones[1].id;GCLED.panel()"); ev(CLICK,'[data-ga=zdel]'); s=ev(SNAP,1); chk('A. groupe supprimé : ses barres rejouent le réglage général', len(ev("GCLED.gc().zones"))==1 and sum(1 for q in s if q['p']==[204,0,204])==0 and ev("GCLED.U.zid")==None)
    ev("STAGE.undo()"); pg.wait_for_timeout(300); chk('A. Ctrl+Z rend le groupe', len(ev("GCLED.gc().zones"))==2); Z0=ev("GCLED.gc().zones[0].id"); AU=lambda s: [q['p'] for q in s if q['zk']==''][0]; GR=lambda s: [q['p'] for q in s if q['zk']==Z0][0]
    # mémoires avec groupes
    ev(UNI,'#111111'); ev("GCLED.setLook({a:{fx:'blanc',colm:'fixe',pal:['#ff0000']}},0,GCLED.gc().zones[0].id)"); ev("GCLED.keepMem('Un')"); ev(UNI,'#00ff00'); ev("GCLED.setLook({a:{fx:'blanc',colm:'fixe',pal:['#0000ff']}},0,GCLED.gc().zones[0].id)"); ev("GCLED.keepMem('Deux')"); ev(UNI,'#ffffff'); ev("GCLED.keepMem('Trois')")
    ev("GCLED.gc().fade=0;GCLED.panel()"); ev(CLICK,'[data-gm="0"]'); s=ev(SNAP,1); chk('A. une mémoire garde le réglage général et celui des groupes', GR(s)==[204,0,0] and AU(s)==[13,13,13] and ev("[...document.querySelectorAll('#gcPanel [data-gm]')].map(b=>b.classList.contains('on'))")==[True,False,False], s[0])
    # ---- B. clavier
    pv=ev(KEY,['Digit2',True]); s=ev(SNAP,1); chk('B. Maj + 2 rappelle la mémoire 2', pv and ev("GCLED.U.mem")==1 and AU(s)==[0,204,0] and GR(s)==[0,0,204], (pv,ev("GCLED.U.mem")))
    chk('B. Maj + 9 sans mémoire 9, ou 2 sans Maj : rien pour les mémoires', not ev(KEY,['Digit9',True]) and ev("GCLED.U.mem")==1 and (ev(KEY,['Digit3',False]) or True) and ev("GCLED.U.mem")==1)
    ev("DOCK.setDomain('lum')"); pg.wait_for_timeout(200); ev(KEY,['Digit3',True]); chk('B. … et cela marche depuis un autre onglet', ev("GCLED.U.mem")==2); ev("DOCK.setDomain('led')"); ev("GCLED.U.open=true;GCLED.U.tab='img';GCLED.panel()"); pg.wait_for_timeout(200)
    ev("document.querySelector('#gcPanel [data-gmn]').focus()"); ev(KEY,['Digit1',True]); chk('B. pendant une saisie : rien', ev("GCLED.U.mem")==2); ev("document.activeElement.blur()")
    t=ev("document.querySelector('#gcPanel [data-gm=\"0\"]').title"); chk('B. la bulle de la mémoire rappelle la touche', 'Maj + 1' in t, t)
    # ---- C. enchaînement
    ev("APP.renderer.setAnimationLoop(null)")          # le temps est mené à la main à partir d'ici
    chk('C. la ligne « Enchaîner » apparaît dès deux mémoires', ev(SET,['[data-gy=on]',True]) and ev(SET,['[data-gy=n]','2']) and ev("GCLED.gc().seq")=={'on':True,'by':'s','n':2,'order':'suite'}, ev("GCLED.gc().seq"))
    ev("GCLED.recall(0,0)"); seq=[]
    for k in range(7): ev("GCLED.seqTick(1.01)"); seq.append(ev("GCLED.U.mem"))
    chk('C. toutes les 2 secondes, la mémoire suivante, en boucle', seq==[0,1,1,2,2,0,0], seq)
    s=ev(SNAP,1); chk('C. … et les barres la jouent', AU(s)==[13,13,13], AU(s))
    ev(SET,['[data-gy=by]','beat']); ev(SET,['[data-gy=n]','2']); ev("GCLED.recall(0,0)"); seq=[]
    for t in [10.1,10.6,11.1,11.6,12.1,12.6]: ev("t=>{GCLED.U.t=t;GCLED.seqTick(0)}",t); seq.append(ev("GCLED.U.mem"))
    chk('C. tous les 2 temps (sans musique : 120 à la minute)', seq==[0,0,1,1,2,2], seq)
    ev(SET,['[data-gy=order]','hasard']); ev(SET,['[data-gy=by]','s']); ev(SET,['[data-gy=n]','1']); seq=[]
    for k in range(12): a0=ev("GCLED.U.mem"); ev("GCLED.seqTick(1.01)"); seq.append((a0,ev("GCLED.U.mem")))
    chk('C. au hasard : jamais deux fois la même de suite', all(a!=c for a,c in seq) and len(set(c for a,c in seq))==3, seq)
    ev(SET,['[data-gy=on]',False]); a0=ev("GCLED.U.mem"); ev("GCLED.seqTick(5)"); chk('C. case décochée : plus rien ne bouge', ev("GCLED.U.mem")==a0)
    # ---- D. la conduite
    ev("GCLED.recall(1,0)"); r=ev("ENG.store(0,undefined,{look:true})"); c=ev("STAGE.S.cues[STAGE.S.cues.length-1]"); n0=ev("STAGE.S.cues.length")-1
    chk('D. « Enregistrer l\'état » garde les effets des barres dans la mémoire de la conduite', c.get('ext',{}).get('gc',{}).get('look',{}).get('a',{}).get('pal')==['#00ff00'] and len(c['ext']['gc'].get('z',{}))==2, c.get('ext'))
    ev("GCLED.recall(2,0)"); ev("i=>ENG.go(0,i)",n0); f=ev("GCLED.U.fd&&GCLED.U.fd.dur"); s=ev(SNAP,1)
    chk('D. lancer cette mémoire rappelle les effets, avec son temps de fondu', f==c.get('fade',1.5) and AU(s)==[0,204,0] and GR(s)==[0,0,204] and ev("GCLED.U.mem")==1, (f,s[20]))
    ev(SET,['[data-gy=cue]',False]); ev("GCLED.recall(2,0)"); ev("i=>ENG.go(0,i)",n0); s=ev(SNAP,1); r=ev("ENG.store(0,undefined,{look:true})"); c2=ev("STAGE.S.cues[STAGE.S.cues.length-1]")
    chk('D. case décochée : la conduite ne touche plus aux effets, et ne les enregistre plus', AU(s)==[204,204,204] and 'gc' not in (c2.get('ext') or {}), (s[20],c2.get('ext'))); ev(SET,['[data-gy=cue]',True])
    # ---- F. l'assistant
    r=ev("GCLED.api({action:'image',groupe:'cadre de face',contenu:'feu',vitesse:2})"); chk('F. régler l\'effet d\'un groupe par l\'outil', ev("GCLED.gc().zones[0].look.a.fx")=='feu' and ev("GCLED.gc().zones[0].look.a.speed")==2 and ev("GCLED.look.a.fx")=='blanc' and [g['nom'] for g in r['image']['groupes']]==['Cadre de face','Groupe 1'], r.get('erreur'))
    r=ev("GCLED.api({action:'image',groupe:'inconnu',contenu:'feu'})"); chk('F. groupe inconnu : une erreur, avec la liste', 'erreur' in r and r.get('groupes')==['Cadre de face','Groupe 1'], r)
    r=ev("GCLED.api({action:'image',enchainer:true,enchainer_toutes_les:8,enchainer_unite:'temps'})"); chk('F. lancer l\'enchaînement par l\'outil', ev("GCLED.gc().seq")=={'on':True,'by':'beat','n':8,'order':'hasard'} and 'toutes les 8 temps' in r['image']['enchainer'], r['image'].get('enchainer'))
    # ---- G. projet rouvert ; projet de la 4.80
    want=ev("JSON.stringify([GCLED.gc().zones,GCLED.gc().seq,GCLED.gc().cue,GCLED.gc().mems])"); proj=ev("STAGE.serialize()"); ev("STAGE.loadShow({name:'Vide',objs:[]})"); pg.wait_for_timeout(200); ev("d=>STAGE.loadShow(JSON.parse(d))",proj); pg.wait_for_timeout(400)
    chk('G. projet rouvert : groupes, enchaînement, mémoires et conduite retrouvés', ev("JSON.stringify([GCLED.gc().zones,GCLED.gc().seq,GCLED.gc().cue,GCLED.gc().mems])")==want and json.loads(proj)['cues'][n0]['ext']['gc']['look']['a']['pal']==['#00ff00'])
    d=json.loads(proj); g=d['ext']['gc']; [g.pop(k,None) for k in ('zones','seq','cue')]; [m.pop('z',None) for m in g['mems']]; ev("STAGE.loadShow({name:'Vide',objs:[]})"); ev("d=>STAGE.loadShow(d)",d); pg.wait_for_timeout(400); ev("GCLED.recall(0,0)"); s=ev(SNAP,1)
    chk('G. projet de la 4.80 (sans groupes) : il s\'ouvre, ses mémoires jouent sur toutes les barres', ev("GCLED.gc().zones")==[] and ev("GCLED.gc().seq.on") is False and ev("GCLED.gc().cue") is True and all(q['p']==[13,13,13] and q['bn']==64 for q in s), s[0])
    # ---- E. deux murs LED du même nom
    ev("STAGE.loadShow({name:'Murs',objs:[]})"); ev("STAGE.LEDX.addWall();STAGE.LEDX.addWall();STAGE.LEDX.addWall()"); ev("(()=>{const W=STAGE.LEDX.walls();W[1].name=W[0].name='Écran'})()"); W=ev("STAGE.LEDX.walls().map(o=>[o.name,o.n,STAGE.LEDX.label(o)])")
    chk('E. deux murs renommés pareil : leur numéro les distingue ; le troisième garde son nom seul', W[0][2]=='Écran · n° %s'%W[0][1] and W[1][2]=='Écran · n° %s'%W[1][1] and W[0][2]!=W[1][2] and W[2][2]==W[2][0], W)
    ev("STAGE.LEDX.toggle(true,STAGE.LEDX.walls()[0].id)"); pg.wait_for_timeout(300); o=ev("[...document.querySelectorAll('#ledPanel [data-la=pick] option')].map(o=>o.textContent)"); chk('E. la liste du panneau Mur LED les montre ainsi', o==[W[0][2],W[1][2],W[2][2]], o)
    ev("STAGE.LEDX.toggle(false)"); ev("DOCK.setDomain('led')"); ev("GCLED.example('tunnel')"); ev("GCLED.gc().img.mode='video';GCLED.U.open=true;GCLED.U.tab='img';GCLED.panel()"); pg.wait_for_timeout(300); o=ev("[...document.querySelectorAll('#gcPanel [data-gi=src] option')].map(o=>o.textContent)")
    chk('E. … et la liste des sources des barres aussi', W[0][2]+' (mur LED)' in o and W[1][2]+' (mur LED)' in o, o)
    # les nouveaux réglages ne prennent pas la place de ceux qui existaient (la 4.81 en cours de travail avait cassé l'onglet Formes et la zone d'image par des noms en double : vu par t179)
    ev("GCLED.gc().img.zone=[-1,1,0,2];GCLED.U.zid=null;GCLED.panel()"); pg.wait_for_timeout(200); n=ev("document.querySelectorAll('#gcPanel input[data-gz]').length"); ev("document.querySelector('#gcPanel input[data-gz]').click()")
    chk('un clic dans la zone d\'image ne change pas de groupe', n==4 and ev("GCLED.U.zid")==None, (n,ev("GCLED.U.zid")))
    ev("GCLED.U.tab='for';GCLED.panel()"); pg.select_option('#gcPanel [data-gq="kind"]','cube'); pg.wait_for_timeout(150); chk('l\'onglet Formes règle toujours la forme, pas l\'enchaînement', ev("GCLED.U.shape.kind")=='cube' and 'kind' not in ev("GCLED.gc().seq"), ev("GCLED.gc().seq"))
    chk('aucune erreur dans la page', not errs, errs[:4]); b.close()
print('TOUT BON' if ok else 'ÉCHECS : voir plus haut'); sys.exit(0 if ok else 1)
