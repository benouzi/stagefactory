# 4.97.0 — Benjamin, 5.12.2026 : « StageFactory pourrait commander grandMA3 onPC, je place mes fixtures et ça les place en même temps ? » → suivi en direct des positions par OSC.
# ICI : une FAUSSE console (une prise UDP qui lit l'OSC). Cet essai prouve que le logiciel envoie, à l'adresse /cmd, la commande relevée sur le forum de MA Lighting, pour le bon appareil,
# avec la position du MVR, et seulement quand un appareil bouge. Il ne prouve PAS que grandMA3 accepte cette commande.
#  1. la passerelle : adresse locale seulement, port, adresse OSC, texte ;  2. la fenêtre : marche à suivre, rien ne part à l'ouverture ni à la mise en marche ;
#  3. un déplacement → UNE commande, pour le bon numéro, en mètres, axes du MVR ;  4. appareil sans numéro : pas suivi ;  5. préfixe ;  6. « Tout envoyer » ;  7. arrêt ;  8. console absente : pas d'erreur inventée.
import sys, os, json, time, subprocess, socket, threading, zipfile, io, re, urllib.request
sys.path.insert(0,'/home/claude/tools')
from playwright.sync_api import sync_playwright
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, str(info)[:900] if not c else '', flush=True); ok=ok and bool(c)
PORT=8823; OP=18023; GW=os.environ.get('SF_GW','/home/claude/local/dist/StageFactory/serveur.js'); os.system('rm -rf /tmp/appdata214')
RX=[]; BAD=[]
def osc(d):          # lit un message OSC à un argument chaîne ; rend (adresse, types, texte) ou None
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
env=dict(os.environ,APPDATA='/tmp/appdata214',PORT=str(PORT),ARTNET_PORT='16514',SACN_PORT='15614')
g=subprocess.Popen(['node',GW,'--no-open'],env=env,stdout=open('/tmp/t214.log','w'),stderr=subprocess.STDOUT); time.sleep(2.5)
def send(body,origin=None):
    rq=urllib.request.Request('http://127.0.0.1:%d/api/osc/send'%PORT,data=json.dumps(body).encode(),method='POST',headers=dict({'Content-Type':'application/json'},**({'Origin':origin} if origin else {})))
    try:
        with urllib.request.urlopen(rq,timeout=10) as r: return r.status,json.loads(r.read())
    except urllib.error.HTTPError as e: return e.code,{}
def wait(f,t=6):
    t0=time.time()
    while time.time()-t0<t:
        if f(): return True
        time.sleep(.1)
    return bool(f())
try:
    # ---- 1. la passerelle
    c,j=send({'host':'8.8.8.8','port':8000,'msgs':[{'addr':'/cmd','s':'x'}]}); chk('passerelle : une adresse hors réseau local est refusée', c==200 and 'hors réseau local' in j.get('error',''), j)
    c,j=send({'host':'console.local','port':8000,'msgs':[{'addr':'/cmd','s':'x'}]}); chk('… un nom de machine aussi (IP en chiffres seulement)', 'adresse IP' in j.get('error',''), j)
    c,j=send({'host':'127.0.0.1','port':80,'msgs':[{'addr':'/cmd','s':'x'}]}); chk('… un port sous 1024 aussi', 'Port OSC' in j.get('error',''), j)
    c,j=send({'host':'127.0.0.1','port':OP,'msgs':[{'addr':'/cmd','s':'x'}]},origin='http://exemple.test'); chk('… une page d\'une autre origine aussi (403)', c==403, c)
    c,j=send({'host':'127.0.0.1','port':OP,'msgs':[{'addr':'cmd','s':'a'},{'addr':'/cmd','s':'deux\nlignes'},{'addr':'/cmd','s':'Go+ Sequence 1'},{'addr':'/cmd','s':'é'*3}]}); wait(lambda: len(RX)==2)
    chk('… adresse sans « / » et texte à plusieurs lignes : refusés ; les autres partent, en OSC valide (multiples de 4, type « ,s », accents)', j=={'ok':True,'n':2,'refus':2} and RX==[('/cmd',',s','Go+ Sequence 1'),('/cmd',',s','ééé')] and not BAD, [j,RX,BAD])
    RX.clear()
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1400,'height':1000}); pg.set_default_timeout(120000); errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e))); pg.goto('http://localhost:%d/'%PORT); pg.wait_for_function("window.STAGE && window.AI && window.MVRX && document.querySelector('#loader').style.display==='none'"); ev=pg.evaluate
        ev("AI.run('new_project',{name:'Suivi',plein_air:true})"); pg.wait_for_timeout(400)
        ev("AI.run('add_objects',{items:[{type:'par-zoom',x:-1,y:5,z:-2,name:'A'},{type:'par-zoom',x:1,y:5,z:-2,name:'B'},{type:'par-zoom',x:3,y:5,z:-2,name:'C'}]})"); pg.wait_for_timeout(900)
        N=ev("(()=>{const o=n=>STAGE.S.objs.find(q=>q.name===n);o('C').n=0;STAGE.touch&&STAGE.touch();return [o('A').n,o('B').n]})()")
        # la position que l'export MVR donne à l'appareil A (en mm) : la commande OSC doit donner la même, en mètres
        mm=ev("STAGE.mvrBuild().then(async r=>{const Z=await STAGE.zipLib();const x=new TextDecoder().decode(Z.unzipSync(r.bytes)['GeneralSceneDescription.xml']);return x})"); mA=re.search(r'<Fixture name="A"[^>]*><Matrix>\{[^}]*\}\{[^}]*\}\{[^}]*\}\{([^}]*)\}',mm).group(1).split(',')
        # ---- 2. la fenêtre
        ev("MVRX.open()"); pg.wait_for_function("!!document.querySelector('#oxHost')"); t=ev("document.querySelector('#modal').innerText")
        chk('fenêtre : dit ce qui est validé (la commande) et ce qui ne l\'est pas (sa réception par OSC) ; marche à suivre grandMA3 (In & Out → OSC, Enable Input, Receive Command sur Yes)', 'Essayé avec grandMA3 onPC 2.5.1' in t and 'reste à sa place dans grandMA3' in t and 'Tester' in t and 'Receive Command' in t and 'Enable Input' in t and 'pas l\'orientation' in t, t[-1500:])
        chk('… 127.0.0.1 et 8000 d\'origine ; l\'appareil sans numéro est signalé', ev("[document.querySelector('#oxHost').value,document.querySelector('#oxPort').value]")==['127.0.0.1','8000'] and '1 appareil sans numéro' in t, t[-600:])
        pg.fill('#oxPort',str(OP)); pg.click('[data-mx=oscOn]'); pg.wait_for_function("!!document.querySelector('#oxOn')"); pg.wait_for_timeout(900)
        chk('ouvrir la fenêtre puis « Suivre les déplacements » : rien ne part tant que rien ne bouge', RX==[] and '0 commande' in ev("document.querySelector('#oxOn').textContent"), RX)
        # ---- 3. un déplacement. 4.99.1 : UNE COMMANDE PAR AXE (la forme à trois propriétés laissait PosX en place sur grandMA3 2.5.1.1), seulement les axes qui ont changé pendant le geste,
        #         puis la position finale en entier, deux fois, une fois l'appareil immobile.
        FORME=re.compile(r'^Set Fixture \d+ Property "Pos[XYZ]" -?\d+(\.\d+)?$')
        def etat(L):          # ce qu'une console aurait retenu : la dernière valeur de chaque axe, par appareil
            E={}
            for a,t,c in L:
                m=re.match(r'Set Fixture (\d+) Property "(Pos[XYZ])" (-?[\d.]+)$',c); E.setdefault(int(m.group(1)),{})[m.group(2)]=float(m.group(3))
            return E
        ev("(()=>{const o=STAGE.S.objs.find(q=>q.name==='A');o.pos[0]=-3.25;o.pos[2]=-4;STAGE.touch&&STAGE.touch()})()"); wait(lambda: len(RX)>=2); pg.wait_for_timeout(300); live=list(RX)
        chk('A déplacé en X et en profondeur → pendant le geste, deux commandes, une par axe changé, rien pour la hauteur', [c for a,t,c in live]==['Set Fixture %d Property "PosX" -3.25'%N[0],'Set Fixture %d Property "PosY" 4'%N[0]] and all(a=='/cmd' and t==',s' for a,t,c in live) and not BAD, [live,BAD])
        wait(lambda: len(RX)>=8,5); pg.wait_for_timeout(1200); fin=[c for a,t,c in RX[2:]]; zA='%g'%(float(mA[2])/1000)
        chk('… puis, l\'appareil immobile, la position finale repart en entier, deux fois (3 axes × 2), et plus rien ensuite', fin==['Set Fixture %d Property "PosX" -3.25'%N[0],'Set Fixture %d Property "PosY" 4'%N[0],'Set Fixture %d Property "PosZ" %s'%(N[0],zA)]*2, fin)
        chk('… toutes les commandes ont la forme validée à la main sur grandMA3 : une seule propriété', all(FORME.match(c) for a,t,c in RX), [c for a,t,c in RX if not FORME.match(c)])
        mm2=ev("STAGE.mvrBuild().then(async r=>{const Z=await STAGE.zipLib();return new TextDecoder().decode(Z.unzipSync(r.bytes)['GeneralSceneDescription.xml'])})"); m2=[float(q)/1000 for q in re.search(r'<Fixture name="A"[^>]*><Matrix>\{[^}]*\}\{[^}]*\}\{[^}]*\}\{([^}]*)\}',mm2).group(1).split(',')]
        E=etat(RX).get(N[0],{}); got=[E.get('PosX'),E.get('PosY'),E.get('PosZ')]
        chk('… la position retenue par la console est celle que le MVR donne au même appareil (mm → m, mêmes axes)', None not in got and all(abs(a-b)<0.0011 for a,b in zip(got,m2)), [got,m2])
        pg.wait_for_function("document.querySelector('#oxOn').textContent.includes('8 commandes parties')"); lg=ev("document.querySelector('#oxLog').textContent"); chk('… la fenêtre compte les commandes parties, le journal les montre', 'Set Fixture %d Property "PosX" -3.25'%N[0] in lg, lg[-400:])
        # ---- 4. sans numéro : pas suivi ; un seul axe change : une seule commande pendant le geste
        RX.clear(); ev("(()=>{const o=STAGE.S.objs.find(q=>q.name==='C');o.pos[0]=6;STAGE.touch&&STAGE.touch()})()"); pg.wait_for_timeout(2600); chk('l\'appareil sans numéro bouge : rien ne part, ni pendant ni après', RX==[], RX)
        ev("(()=>{const o=STAGE.S.objs.find(q=>q.name==='B');o.pos[1]=6.5;STAGE.touch&&STAGE.touch()})()"); wait(lambda: len(RX)>=1); pg.wait_for_timeout(300); l1=[c for a,t,c in RX]
        chk('B monte à 6,5 m → une seule commande pendant le geste, pour B, sur PosZ', len(l1)==1 and l1[0].startswith('Set Fixture %d Property "PosZ" '%N[1]) and abs(float(l1[0].split('"PosZ" ')[1])-6.5)<0.6, l1)
        wait(lambda: len(RX)>=7,5); pg.wait_for_timeout(1200); EB=etat(RX).get(N[1],{}); chk('… et sa position finale complète repart deux fois : X 1, Y 2, hauteur ~6,5', len(RX)==7 and EB.get('PosX')==1 and EB.get('PosY')==2 and abs(EB.get('PosZ',0)-6.5)<0.6, [len(RX),EB])
        # ---- un geste qui dure : la confirmation n'arrive qu'après le dernier mouvement
        RX.clear()
        for i in range(6): ev("(()=>{const o=STAGE.S.objs.find(q=>q.name==='A');o.pos[0]=-3+%d*0.5;STAGE.touch&&STAGE.touch()})()"%i); pg.wait_for_timeout(300)
        pend=[c for a,t,c in RX]; wait(lambda: len(RX)>=len(pend)+6,5); pg.wait_for_timeout(1200); EA=etat(RX).get(N[0],{})
        chk('glissé en six pas : pendant le geste, seulement des « PosX » ; la position finale (X −0,5) est celle qui reste', len(pend)>=4 and all('"PosX"' in c for c in pend) and EA.get('PosX')==-0.5 and [c for a,t,c in RX][-3:]==['Set Fixture %d Property "PosX" -0.5'%N[0],'Set Fixture %d Property "PosY" 4'%N[0],'Set Fixture %d Property "PosZ" %s'%(N[0],zA)], [pend,EA])
        # ---- plus de quatre appareils déplacés ensemble (un pont entier) : rien pendant le geste, tout à la fin
        ev("AI.run('add_objects',{items:[1,2,3,4,5,6].map(i=>({type:'par-zoom',x:-6+i,y:5,z:6,name:'G'+i}))})"); pg.wait_for_timeout(1200); ev("MVRX.oscOff();MVRX.oscOn()"); pg.wait_for_timeout(500); RX.clear()
        ev("(()=>{for(const o of STAGE.S.objs)if(/^G\\d/.test(o.name))o.pos[2]=3;STAGE.touch&&STAGE.touch()})()"); pg.wait_for_timeout(500); mid=len(RX); wait(lambda: len(RX)>=36,6); pg.wait_for_timeout(1300); EG=etat(RX)
        chk('six appareils déplacés d\'un coup : rien pendant le geste, puis chacun reçoit sa position finale complète, deux fois (6 × 3 × 2 = 36)', mid==0 and len(RX)==36 and len(EG)==6 and all(v.get('PosY')==-3 for v in EG.values()), [mid,len(RX),EG])
        ev("STAGE.S.objs.filter(o=>/^G\\d/.test(o.name)).forEach(o=>{o.n=0});STAGE.touch&&STAGE.touch()"); pg.wait_for_timeout(300)
        # ---- la fenêtre fermée : le suivi continue, et ne la rouvre pas
        pg.click('#modal [data-a=close]'); pg.wait_for_timeout(300); RX.clear(); ev("(()=>{const o=STAGE.S.objs.find(q=>q.name==='A');o.pos[0]=0;STAGE.touch&&STAGE.touch()})()"); wait(lambda: len(RX)>=1); pg.wait_for_timeout(2600)
        chk('fenêtre fermée : le suivi continue (1 commande pendant le geste + 6 de confirmation), et la fenêtre ne se rouvre pas toute seule', len(RX)==7 and ev("document.querySelector('#modal').style.display")=='none', [RX,ev("document.querySelector('#modal').style.display")])
        # ---- 7. arrêt, puis 5. préfixe, 6. tout envoyer
        ev("MVRX.open()"); pg.wait_for_function("!!document.querySelector('#oxOn')"); pg.click('[data-mx=oscOff]'); pg.wait_for_function("!document.querySelector('#oxOn')"); RX.clear()
        ev("(()=>{const o=STAGE.S.objs.find(q=>q.name==='A');o.pos[0]=2;STAGE.touch&&STAGE.touch()})()"); pg.wait_for_timeout(2600); chk('« Arrêter le suivi » : plus rien ne part, pas même une confirmation', RX==[], RX)
        pg.fill('#oxPrefix','/gma3/'); pg.click('[data-mx=oscAll]'); wait(lambda: len(RX)>=6); pg.wait_for_timeout(500)
        chk('« Tout envoyer » avec le préfixe gma3 : trois commandes (une par axe) par appareil numéroté (2 × 3), à /gma3/cmd ; pas les appareils sans numéro', len(RX)==6 and sorted(set(m[2].split(' Property')[0] for m in RX))==sorted('Set Fixture %d'%n for n in N) and all(m[0]=='/gma3/cmd' and m[1]==',s' and FORME.match(m[2]) for m in RX), RX)
        chk('… port et préfixe gardés sur ce poste', ev("[localStorage.getItem('onex.oscPort'),localStorage.getItem('onex.oscPrefix')]")==[str(OP),'"gma3"'], ev("[localStorage.getItem('onex.oscPort'),localStorage.getItem('onex.oscPrefix')]"))
        # ---- 8. adresse refusée par la passerelle : dit, le suivi ne se met pas à mentir
        pg.fill('#oxHost','8.8.8.8'); pg.click('[data-mx=oscAll]'); pg.wait_for_function("!!document.querySelector('#oxErr')"); chk('adresse hors réseau local : l\'erreur est affichée', 'hors réseau local' in ev("document.querySelector('#oxErr').textContent"))
        pg.fill('#oxHost','127.0.0.1'); pg.fill('#oxPort','18999'); n0=ev("MVRX.O.sent"); pg.click('[data-mx=oscAll]'); pg.wait_for_function("!document.querySelector('#oxErr')"); t=ev("document.querySelector('#modal').innerText")
        chk('console absente (personne n\'écoute) : l\'envoi part quand même, et la fenêtre rappelle que l\'OSC ne renvoie rien', ev("MVRX.O.sent")==n0+6 and 'Essayé avec grandMA3 onPC 2.5.1' in t, t[-500:])
        # ---- 4.99 : « Tester » — qui écoute sur le port ; message d'essai
        RX.clear(); pg.fill('#oxPort',str(OP)); pg.click('[data-mx=oscTest]'); pg.wait_for_function("!!document.querySelector('#oxTest')"); wait(lambda: len(RX)>=1); t=ev("document.querySelector('#oxTest').textContent")
        chk('« Tester » sur le port de la fausse console : « un programme écoute », et le message d\'essai lui arrive (/stagefactory/essai)', 'Un programme écoute sur le port UDP %d'%OP in t and len(RX)==1 and RX[0][0]=='/stagefactory/essai' and RX[0][1]==',s' and RX[0][2].startswith('Essai StageFactory'), [t,RX])
        pg.fill('#oxPort','18997'); pg.click('[data-mx=oscTest]'); pg.wait_for_function("document.querySelector('#oxTest').textContent.includes('AUCUN')"); t=ev("document.querySelector('#oxTest').textContent")
        chk('« Tester » sur un port où personne n\'écoute : dit en clair que les commandes partent dans le vide', 'AUCUN programme n\'écoute sur le port UDP 18997' in t and 'dans le vide' in t and 'Essai : AUCUN' in ev("document.querySelector('#oxLog').textContent"), t)
        pg.fill('#oxHost','192.168.77.77'); pg.click('[data-mx=oscTest]'); pg.wait_for_function("document.querySelector('#oxTest').textContent.includes('autre poste')"); chk('« Tester » vers un autre poste : dit qu\'il ne peut pas le voir d\'ici', True)
        c,j=send({'host':'8.8.8.8','port':8000,'msgs':[]}); rq=urllib.request.Request('http://127.0.0.1:%d/api/osc/probe'%PORT,data=b'{"host":"8.8.8.8","port":8000}',method='POST',headers={'Content-Type':'application/json'}); jj=json.loads(urllib.request.urlopen(rq,timeout=10).read())
        chk('la route d\'essai refuse une adresse hors réseau local', 'réseau local' in jj.get('error',''), jj)
        pg.fill('#oxHost','127.0.0.1'); pg.fill('#oxPort','18999')
        try: os.makedirs('/tmp/rep',exist_ok=True); pg.click('[data-mx=oscOn]'); pg.wait_for_function("!!document.querySelector('#oxOn')"); pg.screenshot(path='/tmp/rep/osc.png',full_page=True)
        except Exception as e: print(e)
        chk('aucune erreur de page', errs==[], errs)
        b.close()
finally:
    g.terminate()
print('RÉSULTAT :', 'tout est bon' if ok else 'ÉCHECS : voir plus haut'); sys.exit(0 if ok else 1)
