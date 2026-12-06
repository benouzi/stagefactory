# 4.102.0 — effets façon « phasers » de grandMA3 (Benjamin, 5.12.2026 : « plus d'effets, plus proche de gm3 »). app/phaser.js + onglet et pool « Effets » du pupitre.
# Le calcul (formes, répartition des phases), l'entrée dans le programmeur, les mémoires et les presets, le rendu (l'intensité, le pan et la couleur réellement appliqués aux appareils),
# les commandes (Effect 2, At Speed, At Phase, At Width, Effect Off) et les gestes à la vraie souris dans le pool et l'onglet. Le moteur est avancé à la main (T), comme dans t40.
import sys,json; sys.path.insert(0,'/home/claude/tools')
from h import *
ok=True
def P(*a): print(*a, flush=True)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1900,1000,'basse'); ev=pg.evaluate
    pg.wait_for_function("window.WS && window.DESK && window.ENG && window.AI && window.AUDIO && window.RIG && window.DMX && STAGE.LED && window.PHASER",timeout=120000)
    ev("APP.renderer.setAnimationLoop(null)")
    ev("window.__e=[];window.addEventListener('error',e=>__e.push('ERR '+e.message));window.addEventListener('unhandledrejection',e=>__e.push('REJ '+(e.reason&&e.reason.message||e.reason)))")
    ev("window.T=(s=1)=>{for(let k=0;k<Math.round(s*30);k++){ENG.frame(1/30);STAGE.tick(1/30);}}; window.mk=(n)=>{const S=STAGE.S;ENG.reset(true);STAGE.loadShow({name:'t',objs:[],cues:[],follow:false});const t=STAGE.LIBALL().find(q=>q.cat==='lum'&&q.mover);for(let i=0;i<n;i++){const o=STAGE.defaults(t);o.n=i+1;o.pos=[i-2,6,-3];o.hang='fixe';o.dim=0;o.pan=0;o.tilt=0;o.color='#ffffff';o.grp=i<3?'A':'B';S.objs.push(o);STAGE.build(o);}STAGE.touch();T(.1);ENG.dropProg();STAGE.select([]);T(.1);DESK.render();return S.objs.map(o=>o.id)}; window.O=n=>STAGE.S.objs.find(o=>o.n===n); window.cmd=c=>{DESK.command(c);T(.1);return DESK.D.msg}; window.R=(v,d=2)=>Math.round(v*10**d)/10**d; window.PH=PHASER; window.K=DESK.K; window.ph=(n,a)=>PH.get(O(n),a); window.cd=n=>STAGE.RT.get(O(n).id).cdim;1")
    def step(name, js, expect=None):
        global ok
        try: r=ev("(async()=>{try{return await (async()=>{%s})()}catch(e){return 'EXC '+e.message+' | '+(e.stack||'').split('\\n').slice(1,3).join(' ')}})()"%js)
        except Exception as e: r='PY '+str(e)[:300]
        e2=ev("window.__e.splice(0)") if not str(r).startswith('PY') else []
        good = (expect is None or r==expect) and not (isinstance(r,str) and r.startswith(('EXC','PY'))) and not e2 and not errs
        ok = ok and good
        P('ok  ' if good else 'ÉCHEC ',name,'' if good else '-> '+json.dumps(r,ensure_ascii=False)[:800]+' attendu '+json.dumps(expect,ensure_ascii=False)[:500], '' if good else e2, '' if good else errs[:3]); errs.clear(); return r
    def click(sel, **k): pg.click(sel, **k); ev("T(.1)"); pg.wait_for_timeout(120)
    step('le module est là ; six nouveaux paramètres entrent dans le programmeur et les mémoires',"DESK.toggle(true);mk(6);return ['phdim','phpan','phtilt','phzoom','phiris','phcol'].every(k=>STAGE.LKEYS.includes(k))&&PH.TPL.length>=15",True)
    # ---- le calcul
    step('formes : sinus, rampe, triangle, carré et impulsion avec largeur',"const w=PH.wave;return [R(w('sin',0,1)),R(w('sin',.5,1)),R(w('sin',.25,1)),w('ramp',.25,1),w('iramp',.25,1),w('tri',.25,1),w('tri',.75,1),w('sq',.2,.5),w('sq',.7,.5),R(w('bump',.25,.5)),w('bump',.6,.5),R(w('sin',.125,.25)),w('sin',.5,.25)]",[0,1,.5,.25,.75,.5,.5,1,0,1,0,1,0])
    step('aléatoire : une valeur par cycle, la même pour un même appareil et un même cycle, différente d\'un cycle à l\'autre',"const w=PH.wave,a=w('rnd',.1,1,3,5),b=w('rnd',.8,1,3,5),c=w('rnd',.1,1,3,6);return [a===b,a!==c,a>=0&&a<1]",[True,True,True])
    step('répartition : rang → place dans la vague (blocs, ailes, groupes, sens)',"const s=(n,o)=>PH.spread(n,o).map(v=>R(v,3));return [s(6),s(6,{bloc:2}),s(6,{ailes:2}),s(6,{grp:2}),s(4,{inv:true}),[...PH.spread(6,{mel:true})].sort().map(v=>R(v,3)),s(1)]",[[0,.167,.333,.5,.667,.833],[0,0,.333,.333,.667,.667],[0,.333,.667,.667,.333,0],[0,.5,0,.5,0,.5],[.75,.5,.25,0],[0,.167,.333,.5,.667,.833],[0]])
    # ---- pose par la commande, programmeur, rendu
    step('Effect 1 (Vague) sur 6 appareils : un effet d\'intensité par appareil, phases réparties dans l\'ordre',"cmd('fixture 1 thru 6 at 100');const m=cmd('effect 1');return [[1,2,3,4,5,6].map(n=>R(ph(n,'dim').p,3)),ph(1,'dim').f,ph(1,'dim').r,ENG.inProg(O(3).id,'phdim'),/Vague/.test(m)]",[[0,.167,.333,.5,.667,.833],'sin',30,True,True])
    step('le calcul rend, pour chaque appareil, sa part de la valeur de base',"PH.setClock(0);const a=[1,2,3,4,5,6].map(n=>R(PH.run(O(n)).dim,2));PH.setClock(1);const b=R(PH.run(O(1)).dim,3);return [a,b]",[[.05,.29,.76,1,.76,.29],1])
    step('rendu : l\'intensité appliquée aux appareils suit la vague (elle diffère de l\'un à l\'autre et bouge dans le temps)',"PH.setClock(0);T(1);const a=[1,2,3,4].map(cd);T(.5);const b=[1,2,3,4].map(cd);return [new Set(a.map(v=>R(v,2))).size>=3,a.some((v,i)=>Math.abs(v-b[i])>.05),a.every(v=>v>=0&&v<=1.001)]",[True,True,True])
    step('la feuille des appareils montre l\'effet, en rouge (programmeur)',"DESK.render();const td=document.querySelector('#desk .dq-sheet tbody tr:nth-child(1)').lastElementChild;return [td.textContent,td.className]",['~Dim','pg'])
    step('Clear, deux fois : l\'effet disparaît avec le programmeur, l\'intensité ne bouge plus',"cmd('clear');cmd('clear');T(2);const a=[1,2,3].map(n=>R(cd(n),4));T(.5);return [O(1).phdim===undefined,PH.run(O(1)),a.join()===[1,2,3].map(n=>R(cd(n),4)).join()]",[True,None,True])
    # ---- mémoires
    step('une mémoire garde l\'effet ; la séquence coupée (Off), l\'effet s\'arrête ; rappelée, elle le relance',"mk(6);cmd('fixture 1 thru 6 at 100');cmd('effect 2');cmd('store cue 1');cmd('clearall');T(.5);const a=!!O(1).phdim;cmd('off');T(.5);const b=O(1).phdim;cmd('goto cue 1');T(1);return [a,b,ph(1,'dim').f,ph(4,'dim').p,!!STAGE.S.cues[0].s[O(1).id].phdim]",[True,'','bump',.5,True])
    step('Effect Off puis Store Cue 2 : la mémoire 2 arrête l\'effet (elle enregistre « pas d\'effet »), la 1 le relance',"cmd('fixture 1 thru 6');const m=cmd('effect off');cmd('store cue 2');cmd('clearall');cmd('goto cue 1');T(3);const a=!!O(1).phdim;cmd('goto cue 2');T(3);const b=O(1).phdim;cmd('goto cue 1');T(3);return [a,b,!!O(1).phdim,STAGE.S.cues[1].s[O(1).id].phdim,/arrêtés/.test(m)]",[True,'',True,'',True])
    # ---- pan, tilt, zoom, couleur
    step('Effect 7 (Balayage) : pan, tous ensemble ; Effect 8 (Vague de pan) : phases réparties',"mk(6);cmd('fixture 1 thru 6');cmd('effect 7');const a=new Set([1,2,3,4,5,6].map(n=>ph(n,'pan').p)).size;PH.setClock(.75);const v=R(PH.run(O(1)).pan,1);cmd('effect 8');return [a,v,new Set([1,2,3,4,5,6].map(n=>ph(n,'pan').p)).size,[ph(1,'pan').lo,ph(1,'pan').hi]]",[1,0,6,[-40,40]])
    step('rendu : la tête bouge vraiment (pan appliqué à l\'appareil)',"PH.setClock(0);T(1.5);const r=STAGE.RT.get(O(1).id),a=r.cpan;T(.6);return [Math.abs(a)<=41,Math.abs(r.cpan-a)>1,O(1).pan]",[True,True,0])
    step('Effect 10 (Cercle) : pan et tilt, le tilt décalé d\'un quart de tour',"cmd('effect 10');return [R(ph(1,'tilt').p-ph(1,'pan').p,3),R(ph(3,'tilt').p-ph(3,'pan').p,3),PH.list(O(1)).join()]",[.25,.25,'pan,tilt'])
    step('Effect 13 (Zoom pulsé) : bornes = la plage de zoom du modèle',"cmd('effect 13');const z=STAGE.typeOf(O(1)).zoom,q=ph(1,'zoom');return [q.lo===z[0],q.hi===z[1]]",[True,True])
    step('Effect 15 (Arc-en-ciel) : une couleur calculée par appareil, différente de l\'un à l\'autre ; rendue sur la lampe',"cmd('effect 15');PH.setClock(0);const h=n=>{const c=PH.run(O(n)).col;const q={};c.getHSL(q);return R(q.h,2)};const a=[h(1),h(2),h(4)];cmd('at 100');const lv=APP.live;APP.live=true;PH.setClock(0);T(.1);const L=STAGE.RT.get(O(4).id).light.color,c=[L.r<.3,L.g>.5,L.b>.5];APP.live=lv;return [a,c]",[[0,.17,.5],[True,True,True]])
    step('Effect 16 (Deux couleurs) : de la couleur de l\'appareil vers le bleu',"cmd('clearall');cmd('fixture 1');cmd('couleur rouge');cmd('effect 16');return ph(1,'color').c",['#ff1e1e','#2a4dff'])
    # ---- commandes de réglage
    step('At Speed 120 · At Width 25 · At Phase 0 Thru 180 : sur tous les effets de la sélection',"mk(6);cmd('fixture 1 thru 6 at 100');cmd('effect 1');cmd('at speed 120');cmd('at width 25');const m=cmd('at phase 0 thru 180');return [ph(2,'dim').r,ph(2,'dim').w,[1,2,3,4,5,6].map(n=>R(ph(n,'dim').p,3)),/180/.test(m)]",[120,.25,[0,.083,.167,.25,.333,.417],True])
    step('sans effet sur la sélection, At Speed le dit',"mk(3);cmd('fixture 1');return /Aucun effet/.test(cmd('at speed 90'))",True)
    step('At Phase 0 Thru 360 remet la répartition d\'une vague complète (elle est retenue pour les effets suivants)',"mk(6);cmd('fixture 1 thru 6 at 100');cmd('effect 1');cmd('at phase 0 thru 360');return DESK.D.fxo.ph",[0,360])
    # ---- pool d'effets (vraie souris)
    ev("mk(6);cmd('fixture 1 thru 6 at 100')"); click('#desk [data-pf="fx"]')
    step('pool « Effets » : une case par recette, numérotée, et une case vide',"const t=[...document.querySelectorAll('#desk [data-dfx]')];return [t.length===PH.TPL.length+1,t[0].querySelector('i').textContent+t[0].querySelector('b').textContent,t[t.length-1].className]",[True,'E.1Vague','tile empty'])
    click('#desk [data-dfx="2"]'); step('clic sur « Chenillard net » : posé sur la sélection',"return [ph(1,'dim').f,ph(1,'dim').w,ENG.inProg(O(6).id,'phdim')]",['sq',.2,True])
    # ---- onglet Effets (vraie souris)
    click('#desk [data-ef="10"]')
    step('onglet Effets : Paramètre, Forme, Vitesse, Bas, Haut, Largeur, Phase, Blocs, Ailes, Tempo',"const t=document.querySelector('#desk .dq-encs').innerText.replace(/\\s+/g,' ');return ['Paramètre','Forme','Vitesse','Bas','Haut','Largeur','Phase','Blocs','Ailes','Tempo','Arrêter'].filter(w=>!t.includes(w))",[])
    pg.select_option('#desk select[data-fx=f]','tri'); ev("T(.1)"); step('Forme : Triangle, la largeur revient à celle de la forme',"return [ph(1,'dim').f,ph(1,'dim').w===undefined,ph(3,'dim').p>0]",['tri',True,True])
    step('Vitesse à 200 BPM, Bas à 30 %, Haut à 80 %',"const set=(k,v)=>{const r=document.querySelector('#desk input[data-fx='+k+']');r.value=v;r.dispatchEvent(new Event('input',{bubbles:true}));r.dispatchEvent(new Event('change',{bubbles:true}));T(.1)};set('r',200);set('lo',30);set('hi',80);return [ph(1,'dim').r,ph(1,'dim').lo,ph(1,'dim').hi,ph(6,'dim').r]",[200,.3,.8,200])
    pg.fill('#desk input[data-fx=bloc]','2'); pg.keyboard.press('Tab'); ev("T(.1)"); step('Blocs = 2 : les appareils vont deux par deux',"return [[1,2,3,4,5,6].map(n=>R(ph(n,'dim').p,3)),DESK.D.fxo.ph]",[[0,0,.333,.333,.667,.667],[0,360]])
    click('#desk [data-fxb=inv]'); step('⇄ : sens inverse',"return [1,2,3,4,5,6].map(n=>R(ph(n,'dim').p,3))",[.667,.667,.333,.333,0,0])
    pg.select_option('#desk select[data-fx=attr]','pan'); ev("T(.1)"); pg.select_option('#desk select[data-fx=f]','sin'); ev("T(.1)")
    step('Paramètre : Pan, puis une forme : l\'effet de départ est posé, à côté de celui d\'intensité',"return [ph(1,'pan').f,[ph(1,'pan').lo,ph(1,'pan').hi],!!ph(1,'dim'),PH.list(O(1)).join()]",['sin',[-30,30],True,'dim,pan'])
    click('#desk [data-fxb=stop]'); step('Arrêter : le pan s\'arrête, l\'intensité continue',"return [O(1).phpan||'',!!ph(1,'dim')]",['',True])          # 4.104.1 : sans mémoire en marche derrière, l'arrêt est définitif — la clé disparaît de l'appareil au lieu de rester vide au programmeur
    click('#desk [data-fxb=tap]'); pg.wait_for_timeout(480); click('#desk [data-fxb=tap]'); pg.wait_for_timeout(480); click('#desk [data-fxb=tap]')
    step('Tap, trois fois à une demi-seconde : tempo autour de 100 BPM (le navigateur piloté ajoute son délai)',"const v=PH.bpm();return [v>=70&&v<=130,STAGE.S.dsk.bpm===v]",[True,True])
    pg.select_option('#desk select[data-fx=attr]','dim'); ev("T(.1)"); click('#desk [data-fxb=sync]')
    step('« Au tempo » : l\'effet suit le tempo général',"const q=ph(1,'dim');return [q.s,q.m,q.r===undefined]",[1,1,True])
    click('#desk [data-fxb=stopall]'); step('Tout arrêter',"return [1,2,3].map(n=>PH.has(O(n)))",[False,False,False])
    # ---- recette enregistrée
    ev("cmd('effect 4');cmd('at speed 44')"); click('#desk [data-pf="fx"]'); click('#desk [data-dk=armS]'); click('#desk .tile.empty[data-dfx]')
    step('● Store puis la case vide : la recette de la sélection est enregistrée dans le projet',"const f=STAGE.S.dsk.fx;return [f.length,f[0].a[0].a,f[0].a[0].r,PH.pool().length===PH.TPL.length+1]",[1,'dim',44,True])
    step('… elle se repose sur une autre sélection ; elle est dans le fichier du projet',"cmd('clearall');cmd('fixture 2');cmd('effect '+PH.pool().length);return [ph(2,'dim').r,JSON.parse(STAGE.serialize()).dsk.fx.length]",[44,1])
    click('#desk [data-dk=armD]'); click('#desk [data-dfx="0"]'); step('✕ Delete sur une recette d\'origine : refusé, et dit',"return [PH.TPL.length>=15,/origine/.test(DESK.D.msg)]",[True,True])
    # ---- presets, anciens effets, lien grandMA3, enregistrement
    step('un preset Dimmer garde l\'effet d\'intensité ; appliqué ailleurs, il le pose',"mk(6);cmd('fixture 1 thru 3 at 100');cmd('effect 1');cmd('store preset 1.1 \"Vague\"');const p=K.pool(1)[0];cmd('clearall');cmd('fixture 1 thru 3');cmd('preset 1.1');return [!!p.vals,Object.keys(p.vals).length,!!ph(2,'dim'),R(O(2).dim)]",[True,3,True,1])
    step('les anciens effets marchent toujours, à côté',"cmd('fx vague');cmd('effect 7');DESK.render();return [O(1).fx,document.querySelector('#desk .dq-sheet tbody tr:nth-child(1)').lastElementChild.textContent]",['vague','~Dim ~Pan Vague'])
    step('le lien grandMA3 ignore les effets sans se tromper sur le reste',"const L=MA3.plan('prog');return [L.some(c=>/ph|~/.test(c)),L.includes('At 100')]",[False,True])
    step('le projet rouvert est identique ; ses effets tournent',"const a=STAGE.serialize();STAGE.loadShow(JSON.parse(a));T(.2);return [a===STAGE.serialize(),!!ph(1,'dim')]",[True,True])
    step('aucune erreur de page pendant l\'essai',"return window.__e.length",0)
    b.close()
print('\nRÉSULTAT :', 'TOUT PASSE' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
