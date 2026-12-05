# 4.100.0 — Benjamin, 5.12.2026, 22 h 57 : « le plus important serait que les pan et tilt et couleur et intensité etc suivent » → le programmeur de StageFactory pilote celui de grandMA3 (app/ma3.js).
# ICI : une FAUSSE console (une prise UDP qui lit l'OSC). Cet essai prouve que le logiciel envoie, à l'adresse /cmd, les commandes du manuel de grandMA3, pour les bons appareils, avec les bonnes
# valeurs, une commande par message, et seulement quand le programmeur change. Il ne prouve PAS que grandMA3 les accepte : c'est le banc d'essai de la fenêtre, à faire sur la vraie console.
#  1. fenêtre : dit ce qui est validé et ce qui ne l'est pas, rien ne part à l'ouverture ;  2. banc d'essai ;  3. intensité (sélection groupée, rappel de la valeur finale) ;
#  4. couleur ;  5. pan et tilt (lyre suspendue, lyre posée, PAR ignoré) ;  6. zoom ;  7. deux valeurs = deux sélections ;  8. un attribut qui quitte le programmeur ;  9. Clear → ClearAll ;
#  10. familles décochées ;  11. la sélection suit ;  12. état complet ;  13. arrêt ;  14. réglages (inverser, décalage, noms) ;  15. MVR : lyres base droite, PAR inchangé.
import sys, os, json, time, subprocess, socket, threading, re
sys.path.insert(0,'/home/claude/tools')
from playwright.sync_api import sync_playwright
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, str(info)[:1200] if not c else '', flush=True); ok=ok and bool(c)
PORT=8826; OP=18026; GW=os.environ.get('SF_GW','/home/claude/local/dist/StageFactory/serveur.js'); os.system('rm -rf /tmp/appdata216')
RX=[]; BAD=[]
def osc(d):
    try:
        if len(d)%4: return None
        def s(o):
            e=d.index(b'\0',o); return d[o:e].decode(), (e+4)//4*4
        a,o=s(0); t,o=s(o); v,o=s(o); return (a,t,v) if o==len(d) else None
    except Exception: return None
u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); u.bind(('127.0.0.1',OP))
def listen():
    while True:
        d,_=u.recvfrom(65536); m=osc(d); (RX if m else BAD).append(m or d)
threading.Thread(target=listen,daemon=True).start()
env=dict(os.environ,APPDATA='/tmp/appdata216',PORT=str(PORT),ARTNET_PORT='16516',SACN_PORT='15616')
g=subprocess.Popen(['node',GW,'--no-open'],env=env,stdout=open('/tmp/t216.log','w'),stderr=subprocess.STDOUT); time.sleep(2.5)
def wait(f,t=8):
    t0=time.time()
    while time.time()-t0<t:
        if f(): return True
        time.sleep(.1)
    return bool(f())
cmds=lambda: [c for a,t,c in RX]
SEL=re.compile(r'^(ClearSelection|Fixture [\d +Thru]+)$')
vals=lambda L: [c for c in L if not SEL.match(c)]          # les commandes de valeur, sans les sélections
def calme(t=1.6):          # attend que plus rien n'arrive (le rappel de la valeur finale part 0,7 s après le dernier changement)
    n=-1
    while n!=len(RX): n=len(RX); time.sleep(t)
def etat(L):          # ce qu'une console aurait retenu : par appareil, la dernière valeur de chaque attribut
    E={}; sel=[]
    for c in L:
        if c=='ClearSelection': sel=[]; continue
        if c=='ClearAll': sel=[]; E.clear(); continue
        m=re.match(r'^Fixture (.+)$',c)
        if m:
            for part in m.group(1).split(' + '):
                r=[int(x) for x in part.split(' Thru ')]; sel+=list(range(r[0],r[-1]+1))
            continue
        m=re.match(r'^At (-?[\d.]+)$',c)
        if m:
            for n in sel: E.setdefault(n,{})['Dimmer']=float(m.group(1))
            continue
        m=re.match(r'^Attribute "(\w+)" At (?:Absolute Physical )?(-?[\d.]+)$',c)
        if m:
            for n in sel: E.setdefault(n,{})[m.group(1)]=float(m.group(2))
            continue
        m=re.match(r'^Off Attribute "(\w+)"$',c)
        if m:
            for n in sel: E.setdefault(n,{}).pop(m.group(1),None)
            continue
        raise Exception('commande inattendue : '+c)
    return E
try:
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1500,'height':1000}); pg.set_default_timeout(120000); errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e))); pg.goto('http://localhost:%d/'%PORT); pg.wait_for_function("window.STAGE && window.AI && window.MVRX && window.MA3 && window.DESK && window.ENG && document.querySelector('#loader').style.display==='none'"); ev=pg.evaluate
        ev("AI.run('new_project',{name:'Lien',plein_air:true})"); pg.wait_for_timeout(400)
        ev("AI.run('add_objects',{items:[{type:'wash',x:-2,y:5,z:-2,name:'L1'},{type:'wash',x:0,y:5,z:-2,name:'L2'},{type:'wash',x:2,y:5,z:-2,name:'L3'},{type:'par-zoom',x:4,y:5,z:-2,name:'P4'},{type:'wash',x:0,y:0,z:1,name:'SOL'},{type:'par-zoom',x:5,y:5,z:-2,name:'SANS'}]})"); pg.wait_for_timeout(900)
        ev("(()=>{const o=n=>STAGE.S.objs.find(q=>q.name===n);['L1','L2','L3','P4'].forEach((n,i)=>{o(n).n=i+1;o(n).hang='pont';});o('SOL').n=5;delete o('SOL').hang;o('SANS').n=0;for(const q of STAGE.S.objs){q.dim=0;q.pan=0;q.tilt=0;}STAGE.select([]);STAGE.touch&&STAGE.touch()})()"); pg.wait_for_timeout(500)
        ev("ENG.dropProg()"); pg.wait_for_timeout(300)          # le programmeur est vidé SANS rendre leurs anciennes valeurs aux appareils
        cmd=lambda c: ev("DESK.command(%s)"%json.dumps(c))
        # ---- 1. la fenêtre
        chk('menu Fichier : « grandMA3… : lien en direct du programmeur (OSC)… »', ev("APP.cmdLabel('xma3')")=='grandMA3… : lien en direct du programmeur (OSC)…', ev("APP.cmdLabel('xma3')"))
        ev("APP.cmd('xma3')"); pg.wait_for_function("!!document.querySelector('#m3Host')"); t=ev("document.querySelector('#modal').innerText")
        chk('fenêtre : dit que le canal est validé et que ces commandes ne le sont pas encore ; marche à suivre grandMA3 ; banc d\'essai', 'Le canal est validé sur ta console' in t and 'ne le sont pas encore' in t and 'Receive Command' in t and 'Enable Input' in t and 'banc d\'essai' in t.lower() and 'à refaire dans chaque nouveau show' in t, t[:900])
        chk('… l\'appareil sans numéro est signalé ; l\'adresse est celle de la fenêtre MVR-xchange (127.0.0.1, 8000)', '1 appareil sans numéro' in t and ev("[document.querySelector('#m3Host').value,document.querySelector('#m3Port').value]")==['127.0.0.1','8000'], t[-700:])
        pg.fill('#m3Port',str(OP)); pg.dispatch_event('#m3Port','change'); pg.wait_for_timeout(300)
        chk('… le port saisi ici vaut aussi pour la fenêtre MVR-xchange (un seul réglage)', ev("MVRX.O.port")==OP and RX==[], [ev("MVRX.O.port"),RX])
        # ---- 2. le banc d'essai
        pg.click('[data-m3b="0"]'); wait(lambda: len(RX)>=2); pg.click('[data-m3b="1"]'); wait(lambda: len(RX)>=3); pg.click('[data-m3b="4"]'); wait(lambda: len(RX)>=6)
        chk('banc d\'essai : chaque ligne envoie sa commande, une par message, à /cmd, type « ,s »', cmds()==['ClearSelection','Fixture 1','At 50','Attribute "ColorRGB_R" At 100','Attribute "ColorRGB_G" At 0','Attribute "ColorRGB_B" At 0'] and all(a=='/cmd' and t==',s' for a,t,c in RX) and not BAD, [RX,BAD])
        pg.fill('#m3Free','Go+ Sequence 1'); pg.click('[data-m3=free]'); wait(lambda: len(RX)>=7)
        chk('… la commande libre part telle quelle', cmds()[-1]=='Go+ Sequence 1', cmds()[-2:])
        RX.clear()
        # ---- 3. intensité
        pg.click('[data-m3=on]'); pg.wait_for_function("!!document.querySelector('#m3On')"); pg.wait_for_timeout(900)
        chk('« Suivre le programmeur », programmeur vide, rien de sélectionné : rien ne part', RX==[], RX)
        cmd('fixture 1 thru 3 at 50'); wait(lambda: 'At 50' in cmds()); first=list(cmds()); calme()
        chk('fixture 1 thru 3 at 50 → une sélection groupée puis UNE valeur', first[:3]==['ClearSelection','Fixture 1 Thru 3','At 50'], first)
        chk('… puis la valeur finale repart une fois, et plus rien', vals(cmds())==['At 50','At 50'] and etat(cmds())=={1:{'Dimmer':50},2:{'Dimmer':50},3:{'Dimmer':50}}, cmds())
        RX.clear()
        # ---- 4. couleur (rouge de la palette : #ff1e1e)
        cmd('couleur rouge'); wait(lambda: len(vals(cmds()))>=3); calme()
        chk('couleur rouge → trois commandes ColorRGB, en pour cent', vals(cmds())[:3]==['Attribute "ColorRGB_R" At 100','Attribute "ColorRGB_G" At 11.8','Attribute "ColorRGB_B" At 11.8'], cmds())
        RX.clear()
        # ---- 5. pan et tilt
        cmd('fixture 1 thru 5'); cmd('pan 20'); cmd('tilt 45'); wait(lambda: len(vals(cmds()))>=4); calme(); E=etat(cmds())
        chk('lyres suspendues : pan égal, tilt opposé (repère de la fiche GDTF, hypothèse dite dans la fenêtre)', all(E.get(n,{}).get('Pan')==20 and E.get(n,{}).get('Tilt')==-45 for n in (1,2,3)), E)
        chk('… lyre posée au sol : pan opposé, tilt compté depuis le haut', E.get(5)=={'Pan':-20,'Tilt':135}, E)
        chk('… le PAR (pas une lyre) ne reçoit ni pan ni tilt', 4 not in E, E)
        chk('… forme du manuel : Attribute "Pan" At Absolute Physical <degrés>', 'Attribute "Pan" At Absolute Physical 20' in cmds() and 'Attribute "Tilt" At Absolute Physical -45' in cmds(), cmds())
        RX.clear()
        # ---- 6. zoom
        cmd('fixture 4'); cmd('zoom 30'); wait(lambda: len(vals(cmds()))>=1); calme()
        chk('zoom 30 sur le PAR → Attribute "Zoom" At Absolute Physical 30', etat(cmds()).get(4)=={'Zoom':30}, cmds())
        RX.clear()
        # ---- 7. deux valeurs différentes dans le même instant → deux sélections
        ev("(()=>{const o=n=>STAGE.S.objs.find(q=>q.n===n);o(1).dim=.3;o(2).dim=.3;o(3).dim=.6;STAGE.touch()})()"); wait(lambda: len(vals(cmds()))>=2); calme(); E=etat(cmds())
        chk('1 et 2 à 30, 3 à 60 → chacun sa valeur', [E[1]['Dimmer'],E[2]['Dimmer'],E[3]['Dimmer']]==[30,30,60] and 'Fixture 1 + 2' in cmds() and 'Fixture 3' in cmds(), cmds())
        RX.clear()
        # ---- 8. un attribut quitte le programmeur
        ev("(()=>{const o=STAGE.S.objs.find(q=>q.n===4);delete STAGE.S.prog[o.id].zoom})()"); wait(lambda: len(cmds())>=1); calme()
        chk('le zoom du PAR sort du programmeur → Off Attribute "Zoom" sur cet appareil', 'Off Attribute "Zoom"' in cmds() and 'Fixture 4' in cmds(), cmds())
        RX.clear()
        # ---- 9. Clear (deux temps) → ClearAll
        cmd('clear'); pg.wait_for_timeout(700); a=list(cmds()); cmd('clear'); wait(lambda: 'ClearAll' in cmds()); calme()
        chk('Clear, 1er appui (la sélection) : la sélection de grandMA3 est vidée, pas le programmeur', a==['ClearSelection'], a)
        chk('Clear, 2e appui (le programmeur) : ClearAll, une seule fois', cmds().count('ClearAll')==1 and cmds()[-1]=='ClearAll', cmds())
        RX.clear()
        # ---- 10. familles décochées
        pg.uncheck('#m3_col'); pg.uncheck('#m3_pos'); pg.wait_for_timeout(300)
        cmd('fixture 2'); cmd('couleur bleu'); cmd('pan 60'); cmd('at 80'); wait(lambda: len(vals(cmds()))>=1); calme()
        chk('couleur et pan/tilt décochés : seule l\'intensité part', set(vals(cmds()))=={'At 80'}, cmds())
        pg.check('#m3_col'); pg.check('#m3_pos'); wait(lambda: len(vals(cmds()))>=5); calme(); E=etat(cmds())
        chk('… recochés : ce que le programmeur tenait part alors (bleu #2a4dff, pan 60)', E.get(2)=={'Dimmer':80,'ColorRGB_R':16.5,'ColorRGB_G':30.2,'ColorRGB_B':100,'Pan':60}, E)
        RX.clear()
        # ---- 11. la sélection suit
        ev("STAGE.select(STAGE.S.objs.filter(q=>q.n===1||q.n===3).map(q=>q.id))"); wait(lambda: len(cmds())>=2); calme(.8)
        chk('sélectionner 1 et 3 dans StageFactory → même sélection dans grandMA3, sans valeur', cmds()==['ClearSelection','Fixture 1 + 3'], cmds())
        RX.clear(); pg.uncheck('#m3_sel'); pg.wait_for_timeout(300); ev("STAGE.select(STAGE.S.objs.filter(q=>q.n===2).map(q=>q.id))"); pg.wait_for_timeout(1200)
        chk('… « La sélection » décochée : plus rien ne part pour une simple sélection', RX==[], RX)
        pg.check('#m3_sel'); calme(.8); RX.clear()
        # ---- 12. l'état complet
        pg.click('[data-m3=all]'); wait(lambda: len(cmds())>=8); calme(.8); E=etat(cmds())
        chk('« Envoyer l\'état complet » : les cinq appareils numérotés, intensité, couleur, zoom, et pan/tilt pour les lyres', sorted(E)==[1,2,3,4,5] and all({'Dimmer','ColorRGB_R','ColorRGB_G','ColorRGB_B','Zoom'}<=set(E[n]) for n in E) and 'Pan' in E[1] and 'Pan' not in E[4] and E[2]['Dimmer']==80 and E[3]['Dimmer']==0, E)
        RX.clear()
        # ---- 13. arrêt
        pg.click('[data-m3=off]'); pg.wait_for_timeout(400); cmd('fixture 3'); cmd('at 10'); pg.wait_for_timeout(1500)
        chk('suivi arrêté : plus rien ne part', RX==[], RX)
        # ---- 14. réglages : inverser, décalage, noms
        ev("document.querySelector('#m3Adv').open=true"); pg.check('#m3_tiltInv'); pg.fill('#m3_panOff','90'); pg.dispatch_event('#m3_panOff','change'); pg.fill('#m3_aR','Rouge'); pg.dispatch_event('#m3_aR','change'); pg.wait_for_timeout(300)
        r=ev("(()=>{const o=STAGE.S.objs.find(q=>q.n===1);o.pan=20;o.tilt=45;return [MA3.maPan(o),MA3.maTilt(o),MA3.bench(1)[4][1][0],JSON.parse(localStorage.getItem('onex.ma3')).panOff]})()")
        chk('inverser le tilt, décaler le pan de 90°, renommer un attribut : pris en compte et retenus', r==[110,45,'Attribute "Rouge" At 100',90], r)
        ev("Object.assign(MA3.C,MA3.DEF);localStorage.removeItem('onex.ma3')")
        chk('aucune erreur de page, aucun message OSC mal formé', not errs and not BAD, [errs[:3],BAD[:3]])
        # ---- 15. MVR : lyres base droite
        x=ev("STAGE.mvrBuild().then(async r=>{const Z=await STAGE.zipLib();return new TextDecoder().decode(Z.unzipSync(r.bytes)['GeneralSceneDescription.xml'])})")
        mx=lambda n: re.search(r'<Fixture name="%s"[^>]*><Matrix>(\{[^}]*\}\{[^}]*\}\{[^}]*\})'%n,x).group(1)
        num=lambda s: [[round(float(q),3)+0 for q in r.split(',')] for r in re.findall(r'\{([^}]*)\}',s)]
        chk('MVR : lyre suspendue = base droite (repère de la fiche, quel que soit son pan/tilt)', num(mx('L1'))==[[1,0,0],[0,1,0],[0,0,1]], mx('L1'))
        chk('… lyre posée = retournée autour de X', num(mx('SOL'))==[[1,0,0],[0,-1,0],[0,0,-1]], mx('SOL'))
        ev("(()=>{const o=STAGE.S.objs.find(q=>q.name==='P4');o.pan=0;o.tilt=0})()"); x=ev("STAGE.mvrBuild().then(async r=>{const Z=await STAGE.zipLib();return new TextDecoder().decode(Z.unzipSync(r.bytes)['GeneralSceneDescription.xml'])})")
        chk('… un PAR reste tourné vers son point visé, comme avant (droit vers le bas : Z de la fiche vers le haut)', num(mx('P4'))[2]==[0,0,1], mx('P4'))
        b.close()
finally:
    g.terminate()
print('\nRÉSULTAT :', 'TOUT PASSE' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
