# 4.101.0 — refonte du pupitre « plus proche de gm3 » (Benjamin, 5.12.2026). Feuille des appareils, pools numérotés (groupes, presets par famille), références mémoire → preset,
# barre d'encodeurs avec répartition, syntaxe MA de la ligne de commande, temps et déclenchements des mémoires, exécuteurs. Le moteur est avancé à la main (T), comme dans t40.
# Les gestes d'interface (clics sur la feuille, les cases, les onglets, les encodeurs) sont faits à la vraie souris.
import sys,json; sys.path.insert(0,'/home/claude/tools')
from h import *
ok=True
def P(*a): print(*a, flush=True)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1900,1000,'basse'); ev=pg.evaluate
    pg.wait_for_function("window.WS && window.DESK && window.ENG && window.AI && window.AUDIO && window.RIG && window.DMX && STAGE.LED",timeout=120000)
    ev("APP.renderer.setAnimationLoop(null)")
    ev("window.__e=[];window.addEventListener('error',e=>__e.push('ERR '+e.message));window.addEventListener('unhandledrejection',e=>__e.push('REJ '+(e.reason&&e.reason.message||e.reason)))")
    ev("window.T=(s=1)=>{for(let k=0;k<Math.round(s*30);k++){ENG.frame(1/30);STAGE.tick(1/30);}}; window.mk=(n)=>{const S=STAGE.S;ENG.reset(true);STAGE.loadShow({name:'t',objs:[],cues:[],follow:false});const t=STAGE.LIBALL().find(q=>q.cat==='lum'&&q.mover);for(let i=0;i<n;i++){const o=STAGE.defaults(t);o.n=i+1;o.pos=[i-2,6,-3];o.hang='fixe';o.dim=0;o.pan=0;o.tilt=0;o.color='#ffffff';o.grp=i<3?'A':'B';S.objs.push(o);STAGE.build(o);}STAGE.touch();T(.1);ENG.dropProg();STAGE.select([]);T(.1);DESK.render();return S.objs.map(o=>o.id)}; window.O=n=>STAGE.S.objs.find(o=>o.n===n); window.cmd=c=>{DESK.command(c);T(.1);return DESK.D.msg}; window.R=(v,d=2)=>Math.round(v*10**d)/10**d; window.dims=()=>STAGE.S.objs.map(o=>R(o.dim)); window.K=DESK.K")
    def step(name, js, expect=None):
        global ok
        try: r=ev("(async()=>{try{return await (async()=>{%s})()}catch(e){return 'EXC '+e.message+' | '+(e.stack||'').split('\\n').slice(1,3).join(' ')}})()"%js)
        except Exception as e: r='PY '+str(e)[:300]
        e2=ev("window.__e.splice(0)") if not str(r).startswith('PY') else []
        good = (expect is None or r==expect) and not (isinstance(r,str) and r.startswith(('EXC','PY'))) and not e2 and not errs
        ok = ok and good
        P('ok  ' if good else 'ÉCHEC ',name,'' if good else '-> '+json.dumps(r,ensure_ascii=False)[:700]+' attendu '+json.dumps(expect,ensure_ascii=False)[:500], '' if good else e2, '' if good else errs[:3]); errs.clear(); return r
    def click(sel, **k): pg.click(sel, **k); ev("T(.1)"); pg.wait_for_timeout(120)
    step('le pupitre s\'ouvre : cinq colonnes, barre d\'encodeurs, ligne de commande',"DESK.toggle(true);mk(6);const d=document.querySelector('#desk');return [d.querySelectorAll('.dq-main > .dk-col').length,!!d.querySelector('#dqEnc .dq-keys'),!!d.querySelector('#dkCmd'),d.querySelectorAll('.dq-fams a').length]",[5,True,True,8])
    # ---- feuille des appareils
    step('feuille : une ligne par appareil, colonnes Dim Pan Tilt Coul. Zoom Gobo Iris Effet',"const t=document.querySelector('#desk .dq-sheet table');return [t.querySelectorAll('tbody tr').length,[...t.querySelectorAll('th')].map(x=>x.textContent).join(' ')]",[6,'N° Nom Dim Pan Tilt Coul. Zoom Gobo Iris Effet'])
    pg.click('#desk .dq-sheet tbody tr:nth-child(2)'); pg.click('#desk .dq-sheet tbody tr:nth-child(5)', modifiers=['Shift']); ev("T(.1)")
    step('clic sur la ligne 2, Maj+clic sur la ligne 5 : la plage 2 à 5 est sélectionnée, dans l\'ordre',"return STAGE.selObjs().map(o=>o.n)",[2,3,4,5])
    pg.click('#desk .dq-sheet tbody tr:nth-child(3)'); ev("T(.1)")
    step('… un clic sur une ligne sélectionnée la retire',"return STAGE.selObjs().map(o=>o.n)",[2,4,5])
    step('valeur du programmeur en rouge dans la feuille',"cmd('fixture 2 at 40');DESK.render();const tr=document.querySelector('#desk .dq-sheet tbody tr:nth-child(2)');return [tr.children[2].textContent,tr.children[2].className,document.querySelector('#desk .dq-sheet tbody tr:nth-child(1)').children[2].className]",['40','pg','z'])
    click('#desk [data-vw=grid]'); step('bascule Grille : les pastilles numérotées reviennent',"return [document.querySelectorAll('#desk .dk-fix i').length,!!document.querySelector('#desk .dq-sheet')]",[6,False]); click('#desk [data-vw=sheet]')
    # ---- syntaxe MA : répartition, relatif, attributs
    step('At 0 Thru 100 : répartition sur la sélection',"mk(6);cmd('fixture 1 thru 6 at 0 thru 100');return dims()",[0,.2,.4,.6,.8,1])
    step('At 0 Thru 100 Thru 0 : trois points',"cmd('fixture 1 thru 5 at 0 thru 100 thru 0');return dims().slice(0,5)",[0,.5,1,.5,0])
    step('At + 10, At - 5 : relatif',"mk(6);cmd('fixture 1 thru 2 at 50');cmd('at + 10');const a=dims().slice(0,2);cmd('at - 5');return [a,dims().slice(0,2)]",[[.6,.6],[.55,.55]])
    step('Full, Zero, ordre décroissant « 6 Thru 4 »',"cmd('fixture 3 full');cmd('fixture 4 zero');cmd('6 thru 4 at 10 thru 30');return [O(3).dim,O(4).dim,R(O(6).dim),R(O(5).dim)]",[1,.3,.1,.2])
    step('Attribute "Pan" At -30 Thru 30 : éventail ; « -30 » collé est une valeur, pas un écart',"mk(5);cmd('fixture 1 thru 5');cmd('attribute \"Pan\" at -30 thru 30');return STAGE.S.objs.map(o=>o.pan)",[-30,-15,0,15,30])
    step('Attribute "Tilt" At 45 puis At - 5 (détaché : écart)',"cmd('attribute \"tilt\" at 45');cmd('attribute \"tilt\" at - 5');return [O(1).tilt,ENG.inProg(O(1).id,'tilt')]",[40,True])
    step('ColorRGB_R / G / B, en pour cent',"cmd('attribute \"ColorRGB_R\" at 100');cmd('attribute \"ColorRGB_G\" at 50');cmd('attribute \"ColorRGB_B\" at 0');return O(1).color","#ff7f00")
    step('attribut inconnu : dit lesquels existent, ne change rien',"const m=cmd('attribute \"Frost9\" at 3');return /inconnu/.test(m)&&/ColorRGB_R/.test(m)",True)
    step('Fixture 3 Off : l\'appareil quitte le programmeur et reprend ses valeurs d\'avant',"const a=[O(3).tilt,ENG.inProg(O(3).id,'tilt')];cmd('fixture 3 off');return [a,O(3).pan,O(3).tilt,O(3).color,!!ENG.prog()[O(3).id]]",[[40,True],0,0,'#ffffff',False])
    step('Off Attribute "Pan" : un seul paramètre sort, pour la sélection',"cmd('fixture 1 + 2');cmd('off attribute \"pan\"');return [O(1).pan,ENG.inProg(O(1).id,'pan'),ENG.inProg(O(1).id,'tilt'),O(4).pan]",[0,False,True,15])
    # ---- groupes
    step('groupes principaux numérotés (A = 1, B = 2) ; Group 1 + 2, Group 1 Thru 2',"mk(6);cmd('group 2');const a=STAGE.selObjs().map(o=>o.n);cmd('group 1 + 2');const b=STAGE.selObjs().length;cmd('group 1 thru 2 at 20');return [K.groups().map(g=>g.n+g.name+g.ids.length),a,b,dims()]",[['1A3','2B3'],[4,5,6],6,[.2]*6])
    step('Store Group 5 "Pairs" : groupe libre, dans l\'ordre de la sélection ; les groupes principaux ne bougent pas',"cmd('fixture 6 + 4 + 2');const m=cmd('store group 5 \"Pairs\"');const g=K.groups().find(q=>q.n===5);return [g.name,g.ids.map(id=>STAGE.byId(id).n),!!g.free,O(2).grp,O(6).grp,/Groupe 5/.test(m)]",['Pairs',[6,4,2],True,'A','B',True])
    step('… Group 5 At 10 Thru 30 suit cet ordre',"cmd('clearall');cmd('group 5 at 10 thru 30');return [R(O(6).dim),R(O(4).dim),R(O(2).dim)]",[.1,.2,.3])
    step('Store Group (sans numéro) : première case libre ; Label, Copy, Move, Delete',"cmd('fixture 1');cmd('store group');const a=K.groups().map(g=>g.n);cmd('label group 3 \"Solo\"');cmd('copy group 3 at 8');cmd('move group 5 at 9');cmd('delete group 3');return [a,K.groups().map(g=>g.n+g.name)]",[[1,2,3,5],['1A','2B','8Solo (copie)','9Pairs (copie)']])
    step('le pool affiche les cases numérotées ; un clic sélectionne le groupe',"DESK.render();return [...document.querySelectorAll('#desk [data-gn]')].map(b=>b.dataset.gn+':'+b.querySelector('b').textContent)",['1:A','2:B','8:Solo (copie)','9:Pairs (copie)'])
    click('#desk [data-gn="9"]'); step('… clic sur la case 9 : ses trois appareils, dans l\'ordre enregistré',"return STAGE.selObjs().map(o=>o.n)",[6,4,2])
    click('#desk [data-gn="1"]', modifiers=['Shift']); step('… Maj+clic sur la case 1 : ajoute le groupe A',"return STAGE.selObjs().map(o=>o.n)",[6,4,2,1,3])
    step('ancienne écriture : store group "Duo" (nom seul) reste le groupe principal',"cmd('fixture 5 + 6');cmd('store group \"Duo\"');return [O(5).grp,O(6).grp,K.groups().map(g=>g.n+g.name+g.ids.length)]",['Duo','Duo',['1A3','2B1','3Duo2','8Solo (copie)1','9Pairs (copie)3']])
    step('le projet enregistré garde les pools ; rouvert, il est identique',"const a=STAGE.serialize(),d=JSON.parse(a);STAGE.loadShow(JSON.parse(a));T(.1);return [d.dsk.groups.length,Object.keys(d.dsk.gnum).sort().join(),a===STAGE.serialize()]",[2,'A,B',True])
    step('un projet où le pupitre n\'a rien enregistré ne reçoit aucune donnée de pupitre',"mk(4);DESK.render();cmd('group 1 at 50');return 'dsk' in JSON.parse(STAGE.serialize())",False)
    # ---- presets
    step('pools : Color par défaut, 12 presets d\'origine puis des cases vides numérotées',"mk(6);DESK.render();const t=[...document.querySelectorAll('#desk [data-dpl]')];return [t.length,t.slice(0,3).map(b=>b.querySelector('i').textContent+b.querySelector('b').textContent),t[12].className]",[15,['4.1Blanc chaud','4.2Blanc froid','4.3Rouge'],'tile empty'])
    click('#desk [data-pf="6"]'); step('onglet Focus : les anciens « faisceaux » (zoom) y sont, comme sur la console',"return [...document.querySelectorAll('#desk [data-dpl]:not(.empty) b')].map(b=>b.textContent)",['Serré','Moyen','Large'])
    step('Preset 6.3 (Large) : zoom au maximum du modèle',"cmd('fixture 1');cmd('preset 6.3');const z=STAGE.typeOf(O(1)).zoom;return O(1).zoom===z[1]",True)
    step('Store Preset 1.1 : intensité, valable pour tout appareil ; Preset 1.1 sur d\'autres',"cmd('clearall');cmd('fixture 1 at 35');cmd('store preset 1.1 \"Bas\"');cmd('fixture 4 thru 5');cmd('preset 1.1');const p=K.pool(1)[0];return [p.name,p.u,R(O(4).dim),R(O(5).dim)]",['Bas',{'dim':.35},.35,.35])
    step('Store Preset 2.9 : positions par appareil ; appliqué à un appareil hors preset : la moyenne',"cmd('clearall');cmd('fixture 1 thru 2');cmd('attribute \"pan\" at 10 thru 30');cmd('attribute \"tilt\" at 40');cmd('store preset 2.9 \"Duo\"');const p=K.pool(2)[8];cmd('clearall');cmd('fixture 1 + 6');cmd('preset 2.9');return [Object.keys(p.map).length,O(1).pan,O(6).pan,O(6).tilt]",[2,10,20,40])
    step('Store Preset 4.20 "Lagon" : la case demandée, les cases entre deux restent vides',"cmd('clearall');cmd('fixture 3');cmd('couleur cyan');cmd('store preset 4.20 \"Lagon\"');const P=K.pool(4);return [P.length,P[19].name,P[19].color,P[12],P[18]]",[20,'Lagon','#19d3ff',None,None])
    step('Delete Preset 4.2 : la case se vide, les numéros des autres ne bougent pas',"cmd('delete preset 4.2');const P=K.pool(4);return [P[1],P[2].name,P[19].name]",[None,'Rouge','Lagon'])
    step('Label, Copy, Move sur les presets',"cmd('label preset 4.20 \"Lagon bleu\"');cmd('copy preset 4.3 at 4.2');cmd('move preset 4.20 at 4.13');const P=K.pool(4);return [P[1].name,P[12].name,P.length]",['Rouge (copie)','Lagon bleu',13])
    step('pool vide : Preset 5.1 le dit ; nom de pool : Preset Color.3',"const a=cmd('fixture 1');const m=cmd('preset 5.1');cmd('preset color.3');return [/introuvable/.test(m),O(1).color]",[True,'#ff1e1e'])
    step('preset « All » : tout ce que tient le programmeur',"cmd('clearall');cmd('fixture 2');cmd('at 70');cmd('couleur vert');cmd('attribute \"pan\" at 33');cmd('store preset 21.1 \"Look vert\"');cmd('clearall');cmd('fixture 5');cmd('preset 21.1');return [R(O(5).dim),O(5).color,O(5).pan]",[.7,'#3cff6a',33])
    DR="DESK.render();"
    step('case d\'un preset : numéro, pastille de couleur, nom',DR+"cmd('preset 4');const b=document.querySelector('#desk [data-dpl=\"2\"]');return [b.querySelector('i').textContent,b.querySelector('b').textContent,!!b.querySelector('em')]",['4.3','Rouge',True])
    ev("cmd('clearall');cmd('fixture 1 thru 2')"); click('#desk [data-dpl="2"]'); step('clic sur la case Rouge : appliqué à la sélection ; la feuille montre le NOM du preset',DR+"const td=document.querySelector('#desk .dq-sheet tbody tr:nth-child(1)').children[5];return [O(1).color,O(2).color,/Rouge/.test(td.textContent),td.className]",['#ff1e1e','#ff1e1e',True,'pg'])
    # ---- références mémoire → preset
    step('Store : la mémoire retient d\'où vient la valeur (les deux appareils)',"cmd('at 80');const m=cmd('store cue 1');const c=STAGE.S.cues[0];return [Object.keys(c.r||{}).length,/liée/.test(m)]",[2,True])
    step('… forme de la référence : { appareil : { color : "pool:identifiant" } }, rien pour l\'intensité (réglée à la main)',"const c=STAGE.S.cues[0],r=c.r[O(1).id];return [Object.keys(r),/^4:\\d+$/.test(r.color)]",[['color'],True])
    step('modifier le preset (Store Preset 4.3 /Overwrite en bleu) : la mémoire suit, l\'appareil aussi',"cmd('clearall');T(1);const a=O(1).color;cmd('fixture 6');cmd('couleur bleu');const m=cmd('store preset 4.3 /overwrite');cmd('clearall');T(1);return [a,STAGE.S.cues[0].s[O(1).id].color,O(1).color,/mises à jour/.test(m)]",['#ff1e1e','#2a4dff','#2a4dff',True])
    step('une valeur retouchée après le preset n\'est plus une référence',"cmd('fixture 3');cmd('preset 4.5');cmd('attribute \"ColorRGB_B\" at 50');cmd('store cue 2');return STAGE.S.cues[1].r===undefined||!STAGE.S.cues[1].r[O(3).id]",True)
    step('la case du preset signale qu\'une mémoire s\'en sert',DR+"return document.querySelector('#desk [data-dpl=\"2\"]').classList.contains('ref')",True)
    # ---- temps et déclenchements
    step('Cue 1 Thru 2 CueFade 2 · Cue 2 CueDelay 1',"cmd('clearall');cmd('cue 1 thru 2 cuefade 2');cmd('cue 2 cuedelay 1');return [STAGE.S.cues[0].fade,STAGE.S.cues[1].fade,STAGE.S.cues[1].delay]",[2,2,1])
    step('délai : la cue 2 attend une seconde avant de fondre',"mk(3);cmd('fixture 1 at 10');cmd('store cue 1');cmd('clearall');cmd('fixture 1 at 100');cmd('store cue 2');cmd('clearall');cmd('cue 2 cuefade 1');cmd('cue 2 cuedelay 1');cmd('goto cue 1');T(3);cmd('goto cue 2');T(.8);const a=R(O(1).dim);T(.8);const b=O(1).dim;T(1);return [a,b>.1&&b<1,O(1).dim]",[.1,True,1])
    step('Trig Follow : la cue 2 part seule à la fin du fondu de la 1',"cmd('cue 2 cuedelay 0');cmd('cue 2 trig follow');cmd('cue 1 cuefade 1');cmd('off');T(.2);cmd('goto cue 1');T(.5);const a=ENG.cueOf(0);T(1);const b=ENG.cueOf(0);T(1.5);return [a,b,O(1).dim,STAGE.S.cues[1].trig]",[0,1,1,'follow'])
    step('Trig Time 2 : la cue 2 part deux secondes après le départ de la 1',"cmd('cue 2 trig time 2');cmd('off');T(.2);cmd('goto cue 1');T(1.7);const a=ENG.cueOf(0);T(.6);return [a,ENG.cueOf(0),STAGE.S.cues[1].tt]",[0,1,2])
    step('Trig Go : retour au départ à la main',"cmd('cue 2 trig go');cmd('goto cue 1');T(4);return [ENG.cueOf(0),STAGE.S.cues[1].trig===undefined]",[0,True])
    step('Pause : le fondu attend, puis reprend',"cmd('cue 2 cuefade 2');cmd('go+');T(.5);cmd('pause');const a=O(1).dim;T(2);const b=O(1).dim;cmd('pause');T(2);return [a>.1&&a<1,a===b,O(1).dim]",[True,True,1])
    step('Goto Cue 1 Fade 0 : fondu imposé ; Top',"cmd('goto cue 1 fade 0');T(.1);const a=R(O(1).dim);cmd('go+');T(3);cmd('top');T(3);return [a,ENG.cueOf(0),R(O(1).dim)]",[.1,0,.1])
    step('Store Cue 2 /Remove : retire de la mémoire ce que tient le programmeur',"cmd('fixture 1 at 5');const m=cmd('store cue 2 /remove');return [STAGE.S.cues[1].s[O(1).id]===undefined,/allégée/.test(m)]",[True,True])
    step('Copy Cue 1 At 3 · Move Cue 3 At 1',"cmd('clearall');cmd('copy cue 1 at 3');const a=STAGE.S.cues.map(c=>c.name);cmd('move cue 3 at 1');return [a.length,STAGE.S.cues[0].name]",[3,'Cue 1 (copie)'])
    step('feuille de séquence : colonnes Trig, Fondu, Délai ; changer Trig par la liste',DR+"const th=[...document.querySelectorAll('#desk .dk-cues th')].map(x=>x.textContent).join('|');const s=document.querySelector('#desk [data-ctr=\"1\"]');s.value='follow';s.dispatchEvent(new Event('change',{bubbles:true}));return [th,STAGE.S.cues[1].trig]",['N°|Nom|Trig||Fondu|Délai|','follow'])
    # ---- exécuteurs
    step('Go+ Sequence 2, Toggle, FaderMaster',"mk(3);cmd('fixture 1 at 50');cmd('store cue 1');cmd('clearall');cmd('store sequence \"B\"');cmd('fixture 2 at 60');cmd('store');cmd('clearall');cmd('off sequence 2');T(.2);cmd('go+ sequence 2');T(3);const a=R(O(2).dim);cmd('fadermaster sequence 2 at 50');T(.2);const b=R(O(2).dim);cmd('toggle sequence 2');T(.2);return [a,b,ENG.cueOf(1)]",[.6,.3,-1])
    step('exécuteur : fader Temp et touches au choix (réglage enregistré avec le projet)',"STAGE.S.xseq[0].ex={f:'temp',k:['go','pause','toggle']};DESK.render();const x=document.querySelectorAll('#desk .ex')[1];return [[...x.querySelectorAll('.exb .b')].map(b=>b.title.split(' : ')[0]),JSON.parse(STAGE.serialize()).xseq[0].ex.f]",[['Go+','Pause','Toggle'],'temp'])
    step('… fader Temp : monter lance la séquence, redescendre à zéro la coupe',"const f=document.querySelector('#desk [data-dxm=\"1\"]');f.value=.8;f.dispatchEvent(new Event('input',{bubbles:true}));T(3);const a=[ENG.cueOf(1),R(O(2).dim)];const g=document.querySelector('#desk [data-dxm=\"1\"]');g.value=0;g.dispatchEvent(new Event('input',{bubbles:true}));T(.3);return [a,ENG.cueOf(1)]",[[0,.48],-1])
    click('#desk [data-dxk="1:toggle"]'); step('… touche On/Off à la souris',"T(.2);return ENG.cueOf(1)",0)
    # ---- encodeurs
    ev("mk(5);cmd('fixture 1 thru 5')"); click('#desk [data-ef="2"]')
    step('onglet Position : encodeurs Pan et Tilt, et le pavé',"return [[...document.querySelectorAll('#desk .dq-encs .enc label span')].map(x=>x.textContent),!!document.querySelector('#desk #dkPad')]",[['Pan','Tilt'],True])
    step('encodeur Pan à 40 : toute la sélection, en rouge',"const r=document.querySelector('#desk input[data-dp=pan]');r.value=40;r.dispatchEvent(new Event('input',{bubbles:true}));r.dispatchEvent(new Event('change',{bubbles:true}));T(.1);DESK.render();return [STAGE.S.objs.map(o=>o.pan),document.querySelector('#desk .dq-encs .enc').classList.contains('act')]",[[40]*5,True])
    click('#desk [data-al="><"]')
    step('Répartir « >< » : l\'écart donné à l\'encodeur ouvre un éventail autour du milieu',"const r=document.querySelector('#desk input[data-dp=pan]');r.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));r.value=60;r.dispatchEvent(new Event('input',{bubbles:true}));r.dispatchEvent(new Event('change',{bubbles:true}));T(.1);return STAGE.S.objs.map(o=>o.pan)",[20,30,40,50,60])
    click('#desk [data-al="off"]')
    click('#desk .dq-encs .enc label span[data-ea=pan]'); step('clic sur le nom de l\'encodeur : le paramètre quitte le programmeur',"return [STAGE.S.objs.map(o=>o.pan),ENG.inProg(O(1).id,'pan')]",[[0]*5,False])
    click('#desk .dq-encs .enc b[data-ev=tilt]'); step('clic sur la valeur : la ligne de commande se prépare',"return [document.querySelector('#dkCmd').value,document.activeElement.id]",['Attribute "Tilt" At ','dkCmd'])
    pg.keyboard.type('33'); pg.keyboard.press('Enter'); ev("T(.1)"); step('… taper 33 puis Entrée',"return STAGE.S.objs.map(o=>o.tilt)",[33]*5)
    click('#desk [data-ef="4"]'); step('onglet Color : Couleur, Rouge, Vert, Bleu, Roue, CTO',"return [...document.querySelectorAll('#desk .dq-encs .enc label span')].map(x=>x.textContent)",['Couleur','Rouge','Vert','Bleu','Roue','CTO'])
    step('encodeur Vert à 0 sur du blanc : magenta',"const r=document.querySelector('#desk input[data-dp=cg]');r.value=0;r.dispatchEvent(new Event('input',{bubbles:true}));r.dispatchEvent(new Event('change',{bubbles:true}));T(.1);return O(1).color","#ff00ff")
    click('#desk [data-ef="1"]')
    # ---- touches armées
    ev("cmd('clearall');cmd('fixture 1 + 3')"); click('#desk [data-dk=armS]'); click('#desk [data-pf="1"]'); click('#desk [data-dpl="3"]')
    step('● Store puis une case vide du pool Dimmer : la sélection y est enregistrée (première valeur : l\'état actuel)',"const p=K.pool(1)[3];return [!!p,DESK.D.arm]",[True,''])
    click('#desk [data-dk=armD]'); click('#desk [data-dpl="3"]'); step('✕ Delete puis la case : supprimée',"return [K.pool(1)[3]===undefined||K.pool(1)[3]===null,DESK.D.arm]",[True,''])
    # ---- ancienne syntaxe, toujours là
    step('ancienne syntaxe : 1 thru 3 @ 50 · couleur bleu · group B at 30 · fx vague · 1 à 2 @ 10',"mk(6);cmd('1 thru 3 @ 50');cmd('couleur bleu');cmd('group B at 30');cmd('fx vague');cmd('1 à 2 @ 10');return [dims(),O(1).color,O(4).fx]",[[.1,.1,.5,.3,.3,.3],'#2a4dff','vague'])
    step('aucune erreur de page pendant l\'essai',"return window.__e.length",0)
    b.close()
print('\nRÉSULTAT :', 'TOUT PASSE' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
