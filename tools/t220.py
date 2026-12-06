# 4.104.0 — le retour de grandMA3 (Benjamin, 5.12.2026 : « … qui se parlent dans les 2 sens »). La passerelle écoute un port UDP ; la page lit ce qui arrive et l'exécute par la ligne de commande.
# ICI : une FAUSSE console qui ENVOIE de l'OSC (commandes à /cmd, retour d'un fader comme dans l'exemple du manuel) et qui reçoit ce que StageFactory envoie. Cet essai prouve que ce qui arrive
# est lu, exécuté, et pas renvoyé en boucle. Il ne prouve PAS ce que grandMA3 envoie réellement (quelles commandes, quelle forme) : cela, seul le journal de la fenêtre le dira, sur la vraie console.
import sys, os, json, time, subprocess, socket, threading, struct, urllib.request
sys.path.insert(0,'/home/claude/tools')
from playwright.sync_api import sync_playwright
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, str(info)[:1500] if not c else '', flush=True); ok=ok and bool(c)
PORT=8830; OP=18030; IN=19030; GW=os.environ.get('SF_GW','/home/claude/local/dist/StageFactory/serveur.js'); os.system('rm -rf /tmp/appdata220')
RX=[]
def osc(d):
    try:
        def s(o):
            e=d.index(b'\0',o); return d[o:e].decode(), (e+4)//4*4
        a,o=s(0); t,o=s(o); v,o=s(o); return (a,t,v)
    except Exception: return None
u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); u.bind(('127.0.0.1',OP)); tx2=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
ECHO=[0]          # 0 : la console n'envoie rien d'elle-même ; 1 : elle renvoie chaque commande qu'elle exécute, telle quelle (« Send Command ») ; 2 : elle la renvoie sous une autre forme
pad=lambda b: b+b'\0'*(4-len(b)%4)
def listen():
    while True:
        d,_=u.recvfrom(65536); m=osc(d)
        if m:
            RX.append(m[2])
            if ECHO[0]: tx2.sendto(pkt('/cmd',m[2]+(' Please' if ECHO[0]==2 else '')),('127.0.0.1',IN))
threading.Thread(target=listen,daemon=True).start()
def pkt(addr,*args):
    t=','; body=b''
    for a in args:
        if isinstance(a,str): t+='s'; body+=pad(a.encode())
        elif isinstance(a,bool): t+='T' if a else 'F'
        elif isinstance(a,int): t+='i'; body+=struct.pack('>i',a)
        else: t+='f'; body+=struct.pack('>f',a)
    return pad(addr.encode())+pad(t.encode())+body
tx=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
PG=[]
def snd(packet):          # la console envoie un message ; on attend que la passerelle l'ait reçu, puis que la page l'ait lu et traité (elle lit toutes les 250 ms ; plus sous charge)
    gn=lambda: api('/api/osc/inbox?since=999999999')[1]['n']; n0=gn(); tx.sendto(packet,('127.0.0.1',IN)); wait(lambda: gn()>n0,5); n1=gn()
    if PG: wait(lambda: PG[0].evaluate("MA3.L.rxN")>=n1,8); time.sleep(.05)
    else: time.sleep(.5)
def ma(c,addr='/cmd'): snd(pkt(addr,c))
env=dict(os.environ,APPDATA='/tmp/appdata220',PORT=str(PORT),ARTNET_PORT='16520',SACN_PORT='15620')
g=subprocess.Popen(['node',GW,'--no-open'],env=env,stdout=open('/tmp/t220.log','w'),stderr=subprocess.STDOUT); time.sleep(2.5)
def api(path,body=None,origin=None):
    rq=urllib.request.Request('http://127.0.0.1:%d%s'%(PORT,path),data=json.dumps(body).encode() if body is not None else None,method='POST' if body is not None else 'GET',headers=dict({'Content-Type':'application/json'},**({'Origin':origin} if origin else {})))
    try:
        with urllib.request.urlopen(rq,timeout=10) as r: return r.status,json.loads(r.read())
    except urllib.error.HTTPError as e: return e.code,{}
def wait(f,t=8):
    t0=time.time()
    while time.time()-t0<t:
        if f(): return True
        time.sleep(.1)
    return bool(f())
def calme(t=1.2):
    n=-1
    while n!=len(RX): n=len(RX); time.sleep(t)
try:
    # ---- 1. la passerelle
    c,j=api('/api/osc/inbox'); chk('passerelle : rien n\'écoute au départ', c==200 and j['on'] is False and j['msgs']==[], j)
    c,j=api('/api/osc/listen',{'on':True,'port':IN},origin='http://exemple.test'); chk('… une page d\'une autre origine est refusée (403)', c==403, c)
    c,j=api('/api/osc/listen',{'on':True,'port':80}); chk('… un port sous 1024 est refusé', 'Port d\'écoute' in j.get('error',''), j)
    c,j=api('/api/osc/listen',{'on':True,'port':OP}); chk('… un port déjà pris par un autre programme : dit en clair', 'déjà pris' in j.get('error',''), j)
    c,j=api('/api/osc/listen',{'on':True,'port':IN}); chk('… écoute mise en marche', j.get('on') is True and j.get('port')==IN, j)
    tx.sendto(pkt('/cmd','Fixture 1 At 75'),('127.0.0.1',IN)); tx.sendto(pkt('/13.13.1.6.1','FaderMaster',3,63.5),('127.0.0.1',IN)); tx.sendto(pkt('/gma3/Page1/Key201',True),('127.0.0.1',IN)); tx.sendto(b'pas de l\'OSC',('127.0.0.1',IN)); time.sleep(.5)
    c,j=api('/api/osc/inbox?since=0'); M=j['msgs']
    chk('… messages décodés : chaîne, entier, flottant, vrai ; un paquet illisible est gardé en clair, sans rien casser', [(m['addr'],m['types'],m['args']) for m in M[:3]]==[('/cmd','s',['Fixture 1 At 75']),('/13.13.1.6.1','sif',['FaderMaster',3,63.5]),('/gma3/Page1/Key201','T',[True])] and M[3]['types']=='?' and M[3].get('raw'), M)
    c,j2=api('/api/osc/inbox?since=%d'%M[1]['n']); chk('… « since » ne rend que la suite', [m['n'] for m in j2['msgs']]==[M[2]['n'],M[3]['n']], j2)
    c,j=api('/api/osc/listen',{'on':False}); c,j=api('/api/osc/inbox'); chk('… écoute arrêtée', j['on'] is False, j)
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1500,'height':1000}); pg.set_default_timeout(120000); errs=[]
        PG.append(pg); pg.on('pageerror',lambda e: errs.append(str(e))); pg.goto('http://localhost:%d/'%PORT); pg.wait_for_function("window.STAGE && window.AI && window.MVRX && window.MA3 && window.DESK && window.ENG && window.PHASER && document.querySelector('#loader').style.display==='none'"); ev=pg.evaluate
        ev("AI.run('new_project',{name:'Retour',plein_air:true})"); pg.wait_for_timeout(400)
        ev("AI.run('add_objects',{items:[{type:'wash',x:-2,y:5,z:-2,name:'L1'},{type:'wash',x:0,y:5,z:-2,name:'L2'},{type:'wash',x:2,y:5,z:-2,name:'L3'},{type:'wash',x:0,y:0,z:1,name:'SOL'}]})"); pg.wait_for_timeout(900)
        ev("(()=>{const o=n=>STAGE.S.objs.find(q=>q.name===n);['L1','L2','L3'].forEach((n,i)=>{o(n).n=i+1;o(n).hang='pont'});o('SOL').n=4;delete o('SOL').hang;for(const q of STAGE.S.objs){q.dim=0;q.pan=0;q.tilt=0;q.color='#ffffff'}STAGE.select([]);STAGE.touch&&STAGE.touch()})()"); pg.wait_for_timeout(500); ev("ENG.dropProg()"); pg.wait_for_timeout(300)
        O=lambda n,k: ev("STAGE.S.objs.find(q=>q.n===%d).%s"%(n,k)); sel=lambda: ev("STAGE.selObjs().map(o=>o.n)"); lg=lambda n=6: ev("MA3.L.log.slice(-%d).join('\\n')"%n)
        # ---- 2. la fenêtre
        ev("MA3.open()"); pg.wait_for_function("!!document.querySelector('#m3Host')"); pg.fill('#m3Port',str(OP)); pg.dispatch_event('#m3Port','change'); pg.wait_for_timeout(200); t=ev("document.querySelector('#modal').innerText")
        chk('fenêtre : section « Le retour », dit que rien n\'a été essayé sur une vraie console, marche à suivre (deuxième ligne OSC, Send Command sur Yes)', 'LE RETOUR' in t.upper() and 'Jamais essayé avec une vraie console' in t and 'Send Command' in t and 'deuxième ligne' in t and 'tournée à la roue' in t, t[:1500])
        pg.fill('#m3_rxPort',str(IN)); pg.dispatch_event('#m3_rxPort','change'); pg.click('[data-m3=rx]'); pg.wait_for_selector('#m3Rx')
        chk('« Écouter grandMA3 » : à l\'écoute sur le port choisi', str(IN) in ev("document.querySelector('#m3Rx').innerText"))
        # ---- 3. commandes reçues
        ma('Fixture 1 Thru 2'); ma('At 60')
        chk('la console envoie « Fixture 1 Thru 2 » puis « At 60 » : sélection et valeur ici aussi, dans le programmeur', sel()==[1,2] and O(1,'dim')==.6 and O(2,'dim')==.6 and O(3,'dim')==0 and ev("ENG.progCount().v")==2, [sel(),O(1,'dim'),lg()])
        pg.wait_for_timeout(500); chk('deux appareils sélectionnés, fenêtre ouverte : la note de l\'inspecteur (« 2 éléments choisis ») ne s\'écrit plus dans la fenêtre', ev("document.querySelectorAll('#modal .mixn').length")==0 and ev("document.querySelectorAll('#modal .pf').length")>3, ev("document.querySelectorAll('#modal .mixn').length"))
        chk('… le journal montre ce qui est arrivé (←) et ce que cela a donné ici', '← 127.0.0.1' in lg() and '"At 60"' in lg() and 'intensité 60' in lg(), lg())
        ma('Fixture 3'); a=sel(); ma('Fixture 1'); b2=sel(); ma('At 20'); ma('Fixture 2'); c2=sel()
        chk('sélections successives sans valeur entre deux : elles s\'ajoutent (comme sur la console) ; après une valeur, la suivante repart de zéro', a==[3] and b2==[3,1] and c2==[2], [a,b2,c2])
        ma('Attribute "Pan" At Absolute Physical 20'); ma('Attribute "Tilt" At Absolute Physical -45'); ma('Fixture 4'); ma('Attribute "Pan" At Absolute Physical -20'); ma('Attribute "Tilt" At Absolute Physical 135')
        chk('pan et tilt reçus (repère de la fiche) ramenés dans celui d\'ici : lyre suspendue 20 / 45, lyre posée 20 / 45', [O(2,'pan'),O(2,'tilt'),O(4,'pan'),O(4,'tilt')]==[20,45,20,45], [O(2,'pan'),O(2,'tilt'),O(4,'pan'),O(4,'tilt')])
        ma('Fixture 1'); ma('Attribute "ColorRGB_R" At 100'); ma('Attribute "ColorRGB_G" At 0'); ma('Attribute "ColorRGB_B" At 0')
        chk('couleur reçue par ses trois composantes', O(1,'color')=='#ff0000', O(1,'color'))
        ma('Store Cue 1'); ma('ClearAll')
        chk('« Store Cue 1 » puis « ClearAll » reçus : la mémoire est enregistrée ici, programmeur et sélection vidés', ev("STAGE.S.cues.length")==1 and ev("ENG.progCount().v")==0 and sel()==[], [ev("STAGE.S.cues.length"),ev("ENG.progCount().v"),sel()])
        ma('Off Sequence 1'); a=ev("ENG.cueOf(0)"); ma('Go+ Sequence 1'); b2=ev("ENG.cueOf(0)")
        chk('« Off Sequence 1 » puis « Go+ Sequence 1 » reçus : la séquence se coupe puis repart', a==-1 and b2==0, [a,b2])
        d0=ev("MA3.L.rxDone"); ma('Macro 5'); chk('une commande que StageFactory ne connaît pas : dite au journal, pas comptée comme exécutée, rien ne casse', 'pas comprise par StageFactory' in lg(4) and ev("MA3.L.rxDone")==d0 and d0>5, [lg(4),d0])
        snd(pkt('/13.13.1.6.1','FaderMaster',1,40.0))
        chk('retour d\'un fader (la forme de l\'exemple du manuel) : le master de la séquence 1 passe à 40 %', abs(ev("ENG.master(0)")-.4)<.001, ev("ENG.master(0)"))
        snd(pkt('/13.13.1.5.1','FaderMaster',1,77.0))
        chk('… le même message venu d\'un AUTRE objet que les séquences (autre adresse) : écrit au journal, pas appliqué', abs(ev("ENG.master(0)")-.4)<.001 and '/13.13.1.5.1' in lg(2), [ev("ENG.master(0)"),lg(2)])
        snd(pkt('/13.13.1.6.1','Go+',1,'Sequence 1')); c0=ev("ENG.cueOf(0)")
        chk('un autre retour d\'exécuteur (forme inconnue) : seulement écrit au journal, rien n\'est fait', c0==0 and '"Go+"' in lg(3), [c0,lg(3)])
        chk('rien de tout cela n\'est reparti vers la console (ni suivi ni miroir en marche)', RX==[], RX)
        # ---- 4. avec le suivi et le miroir en marche : pas de boucle
        ev("STAGE.select([]);ENG.clearProg()"); pg.wait_for_timeout(300); pg.click('[data-m3=on]'); pg.wait_for_selector('#m3On'); pg.click('[data-m3=mir]'); pg.wait_for_selector('#m3Mir'); calme(.8); RX.clear()
        ma('Fixture 3'); ma('At 35'); calme(1.3)
        chk('suivi en marche : ce que la console vient de régler ici ne lui est PAS renvoyé', RX==[] and O(3,'dim')==.35, RX)
        ma('Off Sequence 1'); ma('Go+ Sequence 1'); calme(.8)
        chk('miroir en marche : un Go venu de la console ne lui est pas renvoyé non plus', RX==[] and ev("ENG.cueOf(0)")==0, RX)
        ev("DESK.command('fixture 2 at 70')"); wait(lambda: 'At 70' in RX); calme(1.3); first=list(RX)
        chk('… mais ce qui est réglé ICI part bien vers la console', 'Fixture 2' in first and 'At 70' in first, first)
        # ---- 4b. la console renvoie tout ce qu'elle exécute, donc aussi nos commandes
        X=lambda: ev("MA3.L.rxTry")          # commandes de la console exécutées ici (le journal ne garde que 300 lignes : on compte)
        ECHO[0]=1; RX.clear(); x0=X(); h0=ev("MA3.L.echoHits"); ev("DESK.command('fixture 1 at 45')"); wait(lambda: RX.count('At 45')==2); calme(1.3); sent=list(RX); hits=ev("MA3.L.echoHits")-h0
        chk('la console renvoie chaque commande reçue : toutes reconnues comme nos échos (même la même deux fois : le rappel de valeur), aucune rejouée ici, rien ne repart', hits==len(sent) and sent.count('At 45')==2 and X()==x0 and O(1,'dim')==.45 and sel()==[1], [hits,sent,X()-x0,lg(8)])
        ECHO[0]=0; RX.clear(); ev("ENG.setMaster(0,.8)"); wait(lambda: 'FaderMaster Sequence 1 At 80' in RX); snd(pkt('/13.13.1.6.1','FaderMaster',1,55.0))
        chk('miroir : le retour d\'un master que nous venons d\'envoyer est ignoré (le fader d\'ici ne saute pas)', abs(ev("ENG.master(0)")-.8)<.001 and 'notre propre réglage de master' in lg(3), [ev("ENG.master(0)"),lg(3)])
        time.sleep(1.8); snd(pkt('/13.13.1.6.1','FaderMaster',1,30.0)); calme(.6)
        chk('… deux secondes plus tard, un master bougé sur la console arrive ici, et ne repart pas', abs(ev("ENG.master(0)")-.3)<.001 and RX==['FaderMaster Sequence 1 At 80'], [ev("ENG.master(0)"),RX])
        # ---- 4c. envoi du show pendant l'écoute : nos propres « Store » ne doivent JAMAIS être rejoués ici
        snap=lambda: ev("JSON.stringify([STAGE.S.cues,STAGE.S.xseq||null,STAGE.S.pal||null,STAGE.S.dsk||null,STAGE.S.objs.map(o=>[o.dim,o.pan,o.tilt,o.color])])")
        ev("STAGE.select([]);ENG.clearProg()"); pg.wait_for_timeout(600); calme(.8); pg.fill('#m3_gap','5'); pg.dispatch_event('#m3_gap','change'); pg.wait_for_timeout(200)
        ECHO[0]=1; RX.clear(); s0=snap(); x0=X(); h0=ev("MA3.L.echoHits"); okS=ev("MA3.sendShow()"); calme(.8); sent=list(RX); hits=ev("MA3.L.echoHits")-h0
        chk('envoi du show, la console renvoie tout : %d commandes parties, autant d\'échos reconnus, la file est vide'%len(sent), okS is True and len(sent)>20 and 'Store Sequence 1 Cue 1 /Overwrite' in sent and hits==len(sent) and ev("MA3.L.showQ.length")==0, [okS,len(sent),hits,ev("MA3.L.showQ.length")])
        chk('… rien n\'a été rejoué ici : mémoires, presets, groupes, programmeur et appareils intacts', snap()==s0 and ev("ENG.progCount().v")==0 and X()==x0, [X()-x0,lg(6)])
        d0=O(1,'dim'); ma('Fixture 1'); ma('At 5')
        chk('… juste après l\'envoi, une commande qui arrive n\'est pas exécutée (retenue), le journal le dit', O(1,'dim')==d0 and 'envoi du show : pas exécutée ici' in lg(3), [O(1,'dim'),lg(3)])
        time.sleep(4.8); ma('Fixture 1'); ma('At 5')
        chk('… quatre secondes de silence plus tard, les commandes de la console sont de nouveau exécutées ; l\'exécution n\'a pas été suspendue', O(1,'dim')==.05 and ev("MA3.L.susp") is False, [O(1,'dim'),lg(4)])
        ma('ClearAll'); calme(.8)
        ECHO[0]=2; RX.clear(); s0=snap(); x0=X(); ev("MA3.sendShow()"); wait(lambda: ev("MA3.L.susp") is True, 12); pg.wait_for_timeout(900)
        chk('la console renvoie nos commandes sous une AUTRE forme : rien n\'est exécuté pendant l\'envoi, puis l\'exécution est suspendue et la fenêtre le dit', ev("MA3.L.susp") is True and snap()==s0 and X()==x0 and ev("!!document.querySelector('#m3Susp')") and 'ATTENTION' in lg(3), [ev("MA3.L.susp"),snap()==s0,X()-x0,ev("!!document.querySelector('#m3Susp')"),lg(3)])
        ECHO[0]=0; ma('Fixture 2'); ma('At 99')
        chk('… suspendue : une commande de la console n\'est plus exécutée', O(2,'dim')!=.99 and 'exécution suspendue' in lg(3), [O(2,'dim'),lg(3)])
        pg.click('[data-m3=resume]'); pg.wait_for_function("!document.querySelector('#m3Susp')"); ma('Fixture 2'); ma('At 12')
        chk('… « Reprendre l\'exécution » : elle l\'est de nouveau', O(2,'dim')==.12 and ev("MA3.L.showQ.length")==0, [O(2,'dim'),lg(4)])
        ma('ClearAll'); calme(.8); RX.clear(); ev("MA3.sendShow()"); time.sleep(4.9)
        chk('la console ne renvoie rien du tout : la liste d\'échos attendus est jetée après l\'envoi, pas de suspension', ev("MA3.L.showQ.length")==0 and ev("MA3.L.susp") is False and len(RX)>20, [ev("MA3.L.showQ.length"),ev("MA3.L.susp")])
        ma('Fixture 3'); ma('At 33'); a=ev("ENG.progCount().v"); ma('ClearAll')
        chk('… et un « ClearAll » tapé ensuite sur la console (le même texte que la première commande du show) est bien exécuté ici', a>=1 and ev("ENG.progCount().v")==0 and 'écho' not in lg(2), [a,ev("ENG.progCount().v"),lg(3)])
        # ---- 5. « Exécuter » décoché, arrêt
        pg.uncheck('#m3_rxDo'); pg.wait_for_timeout(200); ma('Fixture 1'); ma('At 5')
        chk('« Exécuter ici » décoché : les commandes sont écrites au journal, pas exécutées', O(1,'dim')!=.05 and '"At 5"' in lg(3), [O(1,'dim'),lg(3)])
        pg.check('#m3_rxDo'); pg.click('[data-m3=rx]'); pg.wait_for_function("!document.querySelector('#m3Rx')"); n1=ev("MA3.L.log.length"); tx.sendto(pkt('/cmd','At 99'),('127.0.0.1',IN)); time.sleep(.9)
        chk('écoute arrêtée : plus rien n\'est lu', ev("MA3.L.log.length")==n1 and api('/api/osc/inbox')[1]['on'] is False, ev("MA3.L.log.slice(-2)"))
        chk('aucune erreur de page', not errs, errs[:3])
        b.close()
finally:
    g.terminate()
print('\nRÉSULTAT :', 'TOUT PASSE' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
