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
        chk('fenêtre : dit ce qui est validé (la commande) et ce qui ne l\'est pas (sa réception par OSC) ; marche à suivre grandMA3 (In & Out → OSC, Enable Input, Receive Command sur Yes)', 'pas encore marché sur un vrai grandMA3' in t and 'Tester' in t and 'Receive Command' in t and 'Enable Input' in t and 'pas l\'orientation' in t, t[-1500:])
        chk('… 127.0.0.1 et 8000 d\'origine ; l\'appareil sans numéro est signalé', ev("[document.querySelector('#oxHost').value,document.querySelector('#oxPort').value]")==['127.0.0.1','8000'] and '1 appareil sans numéro' in t, t[-600:])
        pg.fill('#oxPort',str(OP)); pg.click('[data-mx=oscOn]'); pg.wait_for_function("!!document.querySelector('#oxOn')"); pg.wait_for_timeout(900)
        chk('ouvrir la fenêtre puis « Suivre les déplacements » : rien ne part tant que rien ne bouge', RX==[] and '0 commande' in ev("document.querySelector('#oxOn').textContent"), RX)
        # ---- 3. un déplacement
        ev("(()=>{const o=STAGE.S.objs.find(q=>q.name==='A');o.pos[0]=-3.25;o.pos[2]=-4;STAGE.touch&&STAGE.touch()})()"); wait(lambda: len(RX)>=1); pg.wait_for_timeout(700)
        exp='Set Fixture %d Property "PosX" -3.25 "PosY" 4 "PosZ" %s'%(N[0],('%g'%(float(mA[2])/1000)))
        chk('A déplacé → UNE commande, à /cmd, type chaîne : « %s »'%exp, RX==[('/cmd',',s',exp)] and not BAD, [RX,BAD])
        mm2=ev("STAGE.mvrBuild().then(async r=>{const Z=await STAGE.zipLib();return new TextDecoder().decode(Z.unzipSync(r.bytes)['GeneralSceneDescription.xml'])})"); m2=[float(q)/1000 for q in re.search(r'<Fixture name="A"[^>]*><Matrix>\{[^}]*\}\{[^}]*\}\{[^}]*\}\{([^}]*)\}',mm2).group(1).split(',')]
        got=[float(q) for q in re.findall(r'"Pos[XYZ]" (-?[\d.]+)',RX[0][2])] if RX else []
        chk('… la position envoyée est celle que le MVR donne au même appareil (mm → m, mêmes axes)', len(got)==3 and all(abs(a-b)<0.0011 for a,b in zip(got,m2)), [got,m2])
        pg.wait_for_function("document.querySelector('#oxOn').textContent.includes('1 commande partie')"); lg=ev("document.querySelector('#oxLog').textContent"); chk('… la fenêtre compte « 1 commande partie », le journal montre la commande', exp in lg, lg[-400:])
        # ---- 4. sans numéro : pas suivi ; sans changement : rien
        RX.clear(); ev("(()=>{const o=STAGE.S.objs.find(q=>q.name==='C');o.pos[0]=6;STAGE.touch&&STAGE.touch()})()"); pg.wait_for_timeout(1000); chk('l\'appareil sans numéro bouge : rien ne part', RX==[], RX)
        ev("(()=>{const o=STAGE.S.objs.find(q=>q.name==='B');o.pos[1]=6.5;STAGE.touch&&STAGE.touch()})()"); wait(lambda: len(RX)>=1); pg.wait_for_timeout(700)
        chk('B monte à 6,5 m → une commande pour B seulement (hauteur dans PosZ)', len(RX)==1 and RX[0][2].startswith('Set Fixture %d Property "PosX" 1 "PosY" 2 "PosZ" '%N[1]) and abs(float(RX[0][2].split('"PosZ" ')[1])-6.5)<0.6, RX)
        # ---- la fenêtre fermée : le suivi continue, et ne la rouvre pas
        pg.click('#modal [data-a=close]'); pg.wait_for_timeout(300); RX.clear(); ev("(()=>{const o=STAGE.S.objs.find(q=>q.name==='A');o.pos[0]=0;STAGE.touch&&STAGE.touch()})()"); wait(lambda: len(RX)>=1); pg.wait_for_timeout(600)
        chk('fenêtre fermée : le suivi continue, et la fenêtre ne se rouvre pas toute seule', len(RX)==1 and ev("document.querySelector('#modal').style.display")=='none', [RX,ev("document.querySelector('#modal').style.display")])
        # ---- 7. arrêt, puis 5. préfixe, 6. tout envoyer
        ev("MVRX.open()"); pg.wait_for_function("!!document.querySelector('#oxOn')"); pg.click('[data-mx=oscOff]'); pg.wait_for_function("!document.querySelector('#oxOn')"); RX.clear()
        ev("(()=>{const o=STAGE.S.objs.find(q=>q.name==='A');o.pos[0]=2;STAGE.touch&&STAGE.touch()})()"); pg.wait_for_timeout(900); chk('« Arrêter le suivi » : plus rien ne part', RX==[], RX)
        pg.fill('#oxPrefix','/gma3/'); pg.click('[data-mx=oscAll]'); wait(lambda: len(RX)>=2); pg.wait_for_timeout(500)
        chk('« Tout envoyer » avec le préfixe gma3 : une commande par appareil numéroté (2), à /gma3/cmd ; pas l\'appareil sans numéro', sorted(m[2].split(' Property')[0] for m in RX)==sorted('Set Fixture %d'%n for n in N) and all(m[0]=='/gma3/cmd' and m[1]==',s' for m in RX), RX)
        chk('… port et préfixe gardés sur ce poste', ev("[localStorage.getItem('onex.oscPort'),localStorage.getItem('onex.oscPrefix')]")==[str(OP),'"gma3"'], ev("[localStorage.getItem('onex.oscPort'),localStorage.getItem('onex.oscPrefix')]"))
        # ---- 8. adresse refusée par la passerelle : dit, le suivi ne se met pas à mentir
        pg.fill('#oxHost','8.8.8.8'); pg.click('[data-mx=oscAll]'); pg.wait_for_function("!!document.querySelector('#oxErr')"); chk('adresse hors réseau local : l\'erreur est affichée', 'hors réseau local' in ev("document.querySelector('#oxErr').textContent"))
        pg.fill('#oxHost','127.0.0.1'); pg.fill('#oxPort','18999'); n0=ev("MVRX.O.sent"); pg.click('[data-mx=oscAll]'); pg.wait_for_function("!document.querySelector('#oxErr')"); t=ev("document.querySelector('#modal').innerText")
        chk('console absente (personne n\'écoute) : l\'envoi part quand même, et la fenêtre rappelle que l\'OSC ne renvoie rien', ev("MVRX.O.sent")==n0+2 and 'pas encore marché' in t, t[-500:])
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
