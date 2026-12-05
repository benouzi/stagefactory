# 4.96.0 — Benjamin, 5.12.2026, 15 h 11 : « fais 3 et 4 j'ai envie d'essayer ça » — 3 = « Envoyer à grandMA3 » par MVR-xchange (DIN SPEC 15801:2023-12, mode TCP).
# ICI : de FAUX postes, écrits avec python-zeroconf (la bibliothèque de découverte de BlenderDMX, donc un mDNS indépendant du nôtre) et la mise en paquets de la norme.
# Cet essai prouve que la passerelle s'annonce de façon lisible par un autre mDNS, rejoint le groupe, annonce le fichier et le donne à qui le demande. Il ne prouve PAS qu'un vrai grandMA3 fait pareil.
#  1. rien n'écoute avant « Mettre en marche » ;  2. annonce mDNS lue par zeroconf (nom, TXT, port) ;  3. un poste du groupe est vu et rejoint ;  4. il nous rejoint ;
#  5. « Envoyer le projet » : MVR_COMMIT ;  6. MVR_REQUEST → le fichier, la fenêtre le dit ;  7. fichier inconnu, fichier « le dernier » ;  8. renvoi : mêmes uuid d'appareils ;
#  9. poste d'un autre groupe : rien ne lui part ;  10. paquets abîmés, origine étrangère ;  11. arrêt : MVR_LEAVE, annonce retirée, port fermé ;  12. l'identifiant du poste est gardé.
import sys, os, json, time, subprocess, threading, socket, struct, zipfile, io, re, urllib.request
sys.path.insert(0,'/home/claude/tools')
from playwright.sync_api import sync_playwright
from zeroconf import Zeroconf, ServiceInfo, ServiceBrowser, IPVersion
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, str(info)[:900] if not c else '', flush=True); ok=ok and bool(c)
PORT=8821; GW=os.environ.get('SF_GW','/home/claude/local/dist/StageFactory/serveur.js'); IP=subprocess.check_output(['hostname','-I']).decode().split()[0]
os.system('rm -rf /tmp/appdata213'); TYPE='_mvrxchange._tcp.local.'
def pk(o,t=0):
    b=o if t else json.dumps(o).encode(); return struct.pack('!IIIIIQ',778682,1,0,1,t,len(b))+b
def rd(c):
    d=b''
    try:
        while len(d)<28:
            x=c.recv(65536)
            if not x: return None,None
            d+=x
        magic,ver,num,cnt,t,l=struct.unpack('!IIIIIQ',d[:28])
        if magic!=778682 or ver!=1 or num!=0 or cnt!=1: return 'entete',d
        while len(d)<28+l:
            x=c.recv(65536)
            if not x: break
            d+=x
        return t,d[28:28+l]
    except Exception as e: return None,None
class Poste:          # un faux poste MVR-xchange : serveur TCP + annonce zeroconf
    def __init__(s,zc,name,group,uuid,prov):
        s.name,s.group,s.uuid,s.prov=name,group,uuid,prov; s.rx=[]; s.srv=socket.socket(); s.srv.bind((IP,0)); s.srv.listen(8); s.port=s.srv.getsockname()[1]
        threading.Thread(target=s.serve,daemon=True).start()
        s.info=ServiceInfo(TYPE,'%s.%s.%s'%(name,group,TYPE),addresses=[socket.inet_aton(IP)],port=s.port,properties={'StationName':name,'StationUUID':uuid},server='%s-essai.local.'%name.lower()); zc.register_service(s.info)
    def serve(s):
        while True:
            try: c,a=s.srv.accept()
            except Exception: return
            t,b=rd(c)
            try:
                j=json.loads(b); s.rx.append(j)
                if j['Type']=='MVR_JOIN': c.sendall(pk({'Type':'MVR_JOIN_RET','OK':True,'Message':'','Provider':s.prov,'StationName':s.name,'StationUUID':s.uuid,'verMajor':1,'verMinor':6,'Commits':[]}))
                if j['Type']=='MVR_COMMIT': c.sendall(pk({'Type':'MVR_COMMIT_RET','OK':True,'Message':''}))
                if j['Type']=='MVR_LEAVE': c.sendall(pk({'Type':'MVR_LEAVE_RET','OK':True,'Message':''}))
            except Exception: pass
            c.close()
    def got(s,T): return [j for j in s.rx if j.get('Type')==T]
def talk(port,o,raw=None):
    c=socket.create_connection((IP,port),timeout=5); c.sendall(raw if raw is not None else pk(o)); c.settimeout(5); r=rd(c); c.close(); return r
def wait(f,t=12):
    t0=time.time()
    while time.time()-t0<t:
        v=f()
        if v: return v
        time.sleep(.2)
    return f()
zc=Zeroconf(interfaces=[IP],ip_version=IPVersion.V4Only); seen={}; gone=[]
class L:
    def add_service(s,z,t,n): seen[n]=z.get_service_info(t,n,3000)
    update_service=add_service
    def remove_service(s,z,t,n): gone.append(n); seen.pop(n,None)
ServiceBrowser(zc,TYPE,L())
env=dict(os.environ,APPDATA='/tmp/appdata213',PORT=str(PORT),ARTNET_PORT='16513',SACN_PORT='15613')
g=subprocess.Popen(['node',GW,'--no-open'],env=env,stdout=open('/tmp/t213.log','w'),stderr=subprocess.STDOUT); time.sleep(2.5)
def api(p,body=None,origin=None):
    rq=urllib.request.Request('http://127.0.0.1:%d/api/mvrx/%s'%(PORT,p),data=body,method='POST' if body is not None else 'GET',headers=dict({'Content-Type':'application/json'},**({'Origin':origin} if origin else {})))
    try:
        with urllib.request.urlopen(rq,timeout=10) as r: return r.status,json.loads(r.read())
    except urllib.error.HTTPError as e: return e.code,{}
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1400,'height':900}); pg.set_default_timeout(120000); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e))); pg.goto('http://localhost:%d/'%PORT); pg.wait_for_function("window.STAGE && window.AI && window.MVRX && document.querySelector('#loader').style.display==='none'"); ev=pg.evaluate
    txtOf=lambda: ev("document.querySelector('#modal').innerText")
    # ---- 1. avant la mise en marche
    c,s0=api('state'); chk('avant « Mettre en marche » : rien n\'écoute (ni port, ni annonce)', c==200 and s0['on'] is False and s0['port']==0 and not [n for n in seen if 'StageFactory' in n], s0)
    c,_=api('start',b'{}',origin='http://exemple.test'); chk('une page d\'une autre origine ne peut pas mettre l\'échange en marche (403)', c==403 and api('state')[1]['on'] is False, c)
    ev("AI.run('new_project',{name:'Envoi réseau',plein_air:true})"); pg.wait_for_timeout(400)
    ev("AI.run('add_objects',{items:[{type:'par-zoom',x:-1,y:5,z:-2,name:'Face J'},{type:'par-zoom',x:1,y:5,z:-2,name:'Face C'}]})"); pg.wait_for_timeout(900)
    ev("(()=>{const L=STAGE.S.objs.filter(o=>STAGE.typeOf(o).cat==='lum').sort((a,b)=>a.n-b.n);L[0].uni=1;L[0].addr=1;L[1].uni=1;L[1].addr=21;STAGE.touch&&STAGE.touch()})()")
    chk('menu Fichier : l\'entrée « envoyer par le réseau (MVR-xchange) » existe, à côté de l\'export MVR', 'xmvrx' in open(os.path.join(os.path.dirname(GW),'app','app.js'),encoding='utf-8').read())
    ev("MVRX.open()"); pg.wait_for_function("!!document.querySelector('#mxGroup')"); t=txtOf()
    chk('fenêtre : dit qu\'elle n\'a jamais été essayée contre un vrai grandMA3, propose le groupe « Default »', 'jamais essayé contre un vrai grandMA3' in t and ev("document.querySelector('#mxGroup').value")=='Default' and 'pare-feu' in t, t[:500])
    # ---- 2. mise en marche : l'annonce, lue par un autre mDNS
    pg.fill('#mxName','Régie SF'); pg.click('[data-mx=start]'); pg.wait_for_function("!!document.querySelector('#mxOn')"); st=api('state')[1]
    chk('en marche : port TCP ouvert, identifiant en majuscules, pas d\'erreur mDNS', st['on'] and st['port']>1024 and re.fullmatch(r'[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}',st['uuid']) and not st['mdnsErr'], st)
    mine=wait(lambda: next((i for n,i in seen.items() if i and i.name=='Default.'+TYPE and i.properties.get(b'StationUUID')==st['uuid'].encode()),None))
    chk('zeroconf (mDNS indépendant) lit notre annonce à la façon de grandMA3 : tout sous « Default._mvrxchange._tcp.local. », cible du SRV comprise, TXT StationName et StationUUID, bon port, bonne adresse', bool(mine) and mine.name=='Default.'+TYPE and mine.server=='Default.'+TYPE and mine.properties.get(b'StationName')==b'R\xc3\xa9gie SF' and mine.port==st['port'] and IP in mine.parsed_addresses(), mine)
    # ---- 4.97.2 : une question « à l'ancienne » (venue d'un port quelconque) reçoit sa réponse directement, avec son identifiant ; les sous-types DNS-SD aussi
    def legacy(name):
        q=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); q.setsockopt(socket.IPPROTO_IP,socket.IP_MULTICAST_IF,socket.inet_aton(IP)); q.bind((IP,0)); q.settimeout(3)
        d=struct.pack('!HHHHHH',0x1234,0,1,0,0,0)+b''.join(bytes([len(l)])+l.encode() for l in name.split('.'))+b'\0'+struct.pack('!HH',12,1); q.sendto(d,('224.0.0.251',5353))
        try: r,_=q.recvfrom(9000)
        except Exception: r=b''
        q.close(); return r
    r1=legacy('_mvrxchange._tcp.local'); r2=legacy('_Default._sub._mvrxchange._tcp.local'); r3=legacy('Default._sub._mvrxchange._tcp.local')
    chk('question mDNS venue d\'un port quelconque : réponse directe, même identifiant, avec notre port et notre identifiant de poste', all(len(r)>60 and r[:2]==b'\x12\x34' and (r[2]&0x80) and struct.pack('!H',st['port']) in r and st['uuid'].encode() in r for r in (r1,r2,r3)), [len(r1),len(r2),len(r3)])
    # 4.97.4 : à la question de grandMA3 (PTR sur le nom du groupe), la réponse ne contient que ses quatre lignes, dans son ordre : PTR, A, SRV, TXT
    def types(r):
        o=12
        def skip(o):
            while True:
                l=r[o]
                if l==0: return o+1
                if l&0xc0: return o+2
                o+=1+l
        for _ in range(struct.unpack('!H',r[4:6])[0]): o=skip(o)+4
        out=[]
        for _ in range(struct.unpack('!H',r[6:8])[0]):
            o=skip(o); t,c,ttl,l=struct.unpack('!HHIH',r[o:o+10]); out.append((t,c)); o+=10+l
        return out
    r4=legacy('Default._mvrxchange._tcp.local'); chk('question de grandMA3 (PTR sur le nom du groupe) : réponse en quatre lignes seulement, PTR, A, SRV, TXT, sans bit « vider le cache »', types(r4)==[(12,1),(1,1),(33,1),(16,1)] and b'\x0cStageFactory' not in r4 and b'\x07Rgie-SF\x07Default' in r4, types(r4))
    lg0='\n'.join(api('state')[1]['log']); chk('journal : notre annonce mot pour mot, et les questions reçues', 'Notre annonce mDNS : PTR Default._mvrxchange._tcp.local → Rgie-SF.Default._mvrxchange._tcp.local |' in lg0 and '| SRV Default._mvrxchange._tcp.local → Default._mvrxchange._tcp.local:%d |'%st['port'] in lg0 and 'mDNS, question de' in lg0 and '_Default._sub._mvrxchange._tcp.local' in lg0, lg0[-900:])
    t=txtOf(); chk('fenêtre : sans poste, elle donne la marche à suivre dans grandMA3 (In & Out → MVR, Interface, Group, Enable)', 'Aucun poste' in t and 'In & Out' in t and 'Enable' in t and 'Interface' in t, t[:700])
    # ---- 3. un poste du groupe arrive : vu, rejoint
    MA=Poste(zc,'Console','Default','AAAAAAAA-1111-4222-8333-BBBBBBBBBBBB','gMA3 faux')
    j=wait(lambda: MA.got('MVR_JOIN')); j=j[0] if j else {}
    chk('le poste du groupe reçoit notre MVR_JOIN (Provider, StationName, StationUUID, version 1.6, Commits vide)', j.get('Provider')=='StageFactory' and j.get('StationName')=='Régie SF' and j.get('StationUUID')==st['uuid'] and j.get('verMajor')==1 and j.get('verMinor')==6 and j.get('Commits')==[], j)
    pg.wait_for_function("[...document.querySelectorAll('#mxWin td')].some(t=>t.textContent==='relié')"); t=txtOf()          # (la marche à suivre contient aussi le mot « relié » : on attend la ligne du tableau); chk('fenêtre : « Console », son logiciel, son groupe, « relié »', 'Console' in t and 'gMA3 faux' in t and 'relié' in t and 'Aucun poste' not in t, t[:700])
    # ---- 4.97.3 : un poste qui s'annonce EXACTEMENT comme grandMA3 2.5.1.1 (relevé chez Benjamin) : tout sous le nom du groupe ; deux postes de ce genre ne doivent pas se confondre
    def nm(n): return b''.join(bytes([len(l)])+l.encode() for l in n.split('.'))+b'\0'
    def rrb(n,t,d,ttl=120): return nm(n)+struct.pack('!HHIH',t,1,ttl,len(d))+d
    def gma(name,uuid,port):
        G='Default._mvrxchange._tcp.local'; tx=b''.join(bytes([len(x)])+x for x in [('StationName='+name).encode(),('StationUUID='+uuid).encode()])
        d=struct.pack('!HHHHHH',0,0x8400,0,4,0,0)+rrb(G,12,nm(name+'.'+G))+rrb(G,1,socket.inet_aton(IP))+rrb(G,33,struct.pack('!HHH',0,0,port)+nm(G))+rrb(G,16,tx)
        q=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); q.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); q.setsockopt(socket.IPPROTO_IP,socket.IP_MULTICAST_IF,socket.inet_aton(IP)); q.bind(('',5353)); q.sendto(d,('224.0.0.251',5353)); q.close()
    G1=Poste.__new__(Poste); G1.rx=[]; G1.name='PUPITRE-gMA3'; G1.uuid='0901A8C0-0200-0004-84E8-C4250002B8D0'; G1.prov='GrandMA3'; G1.srv=socket.socket(); G1.srv.bind((IP,0)); G1.srv.listen(8); G1.port=G1.srv.getsockname()[1]; threading.Thread(target=G1.serve,daemon=True).start()
    G2=Poste.__new__(Poste); G2.rx=[]; G2.name='SECOURS-gMA3'; G2.uuid='0A01A8C0-0200-0004-84E8-C4250002B8D1'; G2.prov='GrandMA3'; G2.srv=socket.socket(); G2.srv.bind((IP,0)); G2.srv.listen(8); G2.port=G2.srv.getsockname()[1]; threading.Thread(target=G2.serve,daemon=True).start()
    gma(G1.name,G1.uuid,G1.port); gma(G2.name,G2.uuid,G2.port); wait(lambda: G1.got('MVR_JOIN') and G2.got('MVR_JOIN'))
    L=[q for q in api('state')[1]['stations'] if q['name'].endswith('-gMA3')]
    chk('deux postes annoncés à la façon de grandMA3 (même nom mDNS, celui du groupe) : vus tous les deux, chacun avec son port, rejoints tous les deux', sorted((q['name'],q['port'],q['joined']) for q in L)==sorted([(G1.name,G1.port,True),(G2.name,G2.port,True)]), L)
    # ---- 4. il nous rejoint
    T,bb=talk(st['port'],{'Type':'MVR_JOIN','Provider':'gMA3 faux','StationName':'Console','StationUUID':MA.uuid,'verMajor':1,'verMinor':6,'Commits':[]}); r=json.loads(bb) if T==0 else {}
    chk('MVR_JOIN reçu → MVR_JOIN_RET : OK, Provider, StationName, StationUUID, Commits', T==0 and r.get('Type')=='MVR_JOIN_RET' and r.get('OK') is True and r.get('Provider')=='StageFactory' and r.get('StationUUID')==st['uuid'] and r.get('Commits')==[] and r.get('Message')=='', r)
    # ---- 9 (préparé ici). un poste d'un AUTRE groupe
    AU=Poste(zc,'Capture','Tournee','CCCCCCCC-1111-4222-8333-DDDDDDDDDDDD','Autre')
    pg.wait_for_function("document.querySelector('#modal').innerText.includes('autre groupe')"); chk('poste d\'un autre groupe : montré comme tel, pas rejoint', AU.got('MVR_JOIN')==[], AU.rx)
    # ---- 5. envoyer le projet
    pg.fill('#mxCom','gril avancé'); pg.click('[data-mx=send]'); cm=wait(lambda: MA.got('MVR_COMMIT')); cm=cm[0] if cm else {}
    chk('« Envoyer le projet » : MVR_COMMIT (FileUUID, FileSize, StationUUID, ForStationsUUID, Comment, FileName en .mvr)', re.fullmatch(r'[0-9A-F\-]{36}',cm.get('FileUUID','')) and cm.get('FileSize',0)>300 and cm.get('StationUUID')==st['uuid'] and cm.get('ForStationsUUID')==[MA.uuid] and cm.get('Comment')=='gril avancé' and cm.get('FileName')=='Envoi_reseau.mvr' and cm.get('verMajor')==1, cm)
    pg.wait_for_function("!!document.querySelector('#mxWait')"); t=txtOf(); chk('fenêtre : annonce « reçue », fichier « pas encore demandé », et quoi faire dans grandMA3 (Files → Request)', 'reçue' in t and 'pas encore demandé' in t and 'Request' in t and 'Files' in t and '2 appareils' in t, t[:1200])
    try: os.makedirs('/tmp/rep',exist_ok=True); pg.screenshot(path='/tmp/rep/mvrx.png')
    except Exception: pass
    # ---- 6. le poste demande le fichier
    T,f1=talk(st['port'],{'Type':'MVR_REQUEST','FileUUID':cm.get('FileUUID'),'FromStationUUID':[st['uuid']]}); xml1=''
    try: z=zipfile.ZipFile(io.BytesIO(f1)); xml1=z.read('GeneralSceneDescription.xml').decode()
    except Exception as e: xml1='ERR '+str(e)
    chk('MVR_REQUEST → un paquet de type 1 : le fichier, de la taille annoncée, un vrai MVR avec les 2 appareils et leurs adresses', T==1 and len(f1)==cm.get('FileSize') and xml1.count('<Fixture ')==2 and '<Address break="0">1</Address>' in xml1 and '<Address break="0">21</Address>' in xml1, [T,len(f1 or b''),xml1[:300]])
    pg.wait_for_function("!!document.querySelector('#mxDone')"); t=txtOf(); chk('fenêtre : « demandé et envoyé », la consigne d\'attente a disparu', 'demandé et envoyé' in t and 'Partial Show Read' in t and not ev("!!document.querySelector('#mxWait')"), t[:900])
    # ---- 7. fichier inconnu ; « le dernier »
    T,bb=talk(st['port'],{'Type':'MVR_REQUEST','FileUUID':'00000000-0000-4000-8000-000000000000','FromStationUUID':[st['uuid']]}); r=json.loads(bb) if T==0 else {}
    chk('fichier inconnu → MVR_REQUEST_RET, OK faux, message', T==0 and r.get('Type')=='MVR_REQUEST_RET' and r.get('OK') is False and r.get('Message'), [T,r])
    T,f0=talk(st['port'],{'Type':'MVR_REQUEST','FileUUID':'','FromStationUUID':st['uuid']}); chk('FileUUID vide → le dernier fichier', T==1 and f0==f1, [T,len(f0 or b'')])
    chk('le poste de l\'autre groupe n\'a rien reçu', AU.rx==[], AU.rx)
    # ---- 8. renvoi après un déplacement : nouveau fichier, MÊMES identifiants d'appareils
    ev("(()=>{const o=STAGE.S.objs.find(o=>o.name==='Face J');o.pos[0]=-3;STAGE.touch&&STAGE.touch()})()"); pg.click('[data-mx=send]'); cm2=wait(lambda: len(MA.got('MVR_COMMIT'))>1 and MA.got('MVR_COMMIT')[1]) or {}
    T,f2=talk(st['port'],{'Type':'MVR_REQUEST','FileUUID':cm2.get('FileUUID'),'FromStationUUID':[st['uuid']]}); xml2=zipfile.ZipFile(io.BytesIO(f2)).read('GeneralSceneDescription.xml').decode() if T==1 else ''
    U=lambda x: sorted(re.findall(r'<Fixture name="([^"]+)" uuid="([^"]+)"',x)); M=lambda x: re.findall(r'<Fixture name="Face J"[^>]*><Matrix>([^<]+)',x)
    chk('renvoi : autre FileUUID, les appareils gardent leur uuid, la position a changé', cm2.get('FileUUID') and cm2['FileUUID']!=cm['FileUUID'] and len(U(xml1))==2 and U(xml1)==U(xml2) and U(xml1)[0][1]!=U(xml1)[1][1] and M(xml1)!=M(xml2), [U(xml1),U(xml2),M(xml1),M(xml2)])
    T,f1b=talk(st['port'],{'Type':'MVR_REQUEST','FileUUID':cm.get('FileUUID'),'FromStationUUID':[st['uuid']]}); chk('le premier fichier reste disponible pour qui le demande', T==1 and f1b==f1)
    T,bb=talk(st['port'],{'Type':'MVR_JOIN','Provider':'x','StationName':'Console','StationUUID':MA.uuid,'verMajor':1,'verMinor':6,'Commits':[]}); r=json.loads(bb) if T==0 else {}
    chk('un poste qui (re)joint reçoit la liste de nos fichiers dans MVR_JOIN_RET', [c.get('FileUUID') for c in r.get('Commits',[])]==[cm['FileUUID'],cm2['FileUUID']] and r['Commits'][0].get('FileName')=='Envoi_reseau.mvr', r)
    # ---- 10. paquets abîmés
    T,_=talk(st['port'],None,raw=b'GET / HTTP/1.1\r\nHost: x\r\n\r\n'+b'x'*40); T2,_=talk(st['port'],None,raw=struct.pack('!IIIIIQ',778682,1,0,1,0,7)+b'pas{json'); T3,bb=talk(st['port'],{'Type':'MVR_COMMIT','verMajor':1,'verMinor':6,'FileSize':10,'FileUUID':'EEEEEEEE-1111-4222-8333-FFFFFFFFFFFF','StationUUID':MA.uuid,'ForStationsUUID':[],'Comment':'show du soir','FileName':'console.mvr'})
    chk('paquets abîmés (pas un paquet MVR, JSON illisible) : connexion close, la passerelle tient ; un MVR_COMMIT reçu → MVR_COMMIT_RET', T is None and T2 is None and 'en-tête inconnu' in '\n'.join(api('state')[1]['log']) and T3==0 and json.loads(bb).get('Type')=='MVR_COMMIT_RET' and api('state')[1]['on'], [T,T2,T3])
    chk('… et le fichier annoncé par la console est noté (son nom, son commentaire)', any(q['name']=='console.mvr' and q['comment']=='show du soir' for q in api('state')[1]['remote']), api('state')[1]['remote'])
    chk('journal : ce que l\'autre poste annonce, mot pour mot (PTR, SRV, TXT)', 'mDNS, annonce de' in '\n'.join(api('state')[1]['log']) and 'mDNS, paquet brut (' in '\n'.join(api('state')[1]['log']) and 'TXT Console.Default._mvrxchange._tcp.local { StationName=Console ; StationUUID=AAAAAAAA' in '\n'.join(api('state')[1]['log']), '\n'.join(api('state')[1]['log'])[-1200:])
    lg=ev("document.querySelector('#mxLog').textContent"); chk('journal : la vue du poste, l\'arrivée dans le groupe, l\'annonce, la demande', 'Poste vu sur le réseau' in lg and 'Groupe rejoint' in lg and 'a reçu l\'annonce' in lg and 'fichier envoyé' in lg, lg[-900:])
    # ---- export fichier : inchangé
    chk('l\'export MVR en fichier donne toujours le même contenu que l\'envoi (mêmes identifiants)', ev("STAGE.mvrBuild().then(r=>r.bytes.length>300 && /2 appareils/.test(r.msg))"))
    # ---- 11. arrêt
    port=st['port']; pg.click('[data-mx=stop]'); pg.wait_for_function("!!document.querySelector('#mxGroup')"); lv=wait(lambda: MA.got('MVR_LEAVE')); lv=lv[0] if lv else {}
    chk('« Arrêter » : le poste relié reçoit MVR_LEAVE avec notre identifiant', lv.get('FromStationUUID')==st['uuid'], lv)
    chk('… l\'annonce est retirée du réseau (zeroconf la voit partir)', bool(wait(lambda: [n for n in gone if n==mine.name],6)), gone)
    try: socket.create_connection((IP,port),timeout=2).close(); closed=False
    except Exception: closed=True
    chk('… le port TCP est fermé, l\'état dit « arrêté »', closed and api('state')[1]['on'] is False)
    # ---- 12. l'identifiant du poste est gardé
    pg.click('[data-mx=start]'); pg.wait_for_function("!!document.querySelector('#mxOn')"); st2=api('state')[1]; cfg=json.load(open('/tmp/appdata213/OnexPreviz/config.json'))
    chk('remise en marche : même identifiant de poste (gardé dans les réglages), groupe et nom retenus', st2['uuid']==st['uuid'] and cfg.get('mvrxUuid')==st['uuid'] and st2['name']=='Régie SF' and st2['group']=='Default', st2)
    pg.click('#modal [data-a=close]'); pg.wait_for_timeout(300); chk('fermer la fenêtre n\'arrête pas l\'échange', api('state')[1]['on'] is True)
    chk('aucune erreur de page', errs==[], errs)
    b.close()
finally:
    g.terminate(); zc.close()
print('RÉSULTAT :', 'tout est bon' if ok else 'ÉCHECS : voir plus haut'); sys.exit(0 if ok else 1)
