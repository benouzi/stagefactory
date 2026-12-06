# 4.105.0 — Benjamin, 6.12.2026, 15 h 45 : « ça serait super de tout télécharger une bonne fois pour toutes et de tout avoir en local, une option pour faire ça dans StageFactory ».
#  1. l'onglet GDTF Share dit combien d'appareils et quel poids, puis « Tout télécharger » demande confirmation ;  2. la dernière révision de chaque appareil seulement, dans <données>/gdtf-share, rangée par fabricant ;
#  3. une fiche à la fois, pause, reprise, session expirée, fiche en panne, disque plein ;  4. « vérifier les nouveautés » ne prend que le nouveau et le modifié, et retire la révision remplacée ;
#  5. sans connexion, on cherche et on ajoute dans les fiches de ce poste.   Faux GDTF Share (mock-gdtf-share.js, MOCK_ALL) : il compte chaque téléchargement — rien ne doit partir deux fois.
import subprocess, time, os, sys, json, urllib.request
sys.path.insert(0,'/home/claude/tools')
from h import gdtf_bytes
from playwright.sync_api import sync_playwright
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, str(info)[:900] if not c else '', flush=True); ok=ok and bool(c)
PORT=8832; MP=8833; GW=os.environ.get('SF_GW','/home/claude/local/dist/StageFactory/serveur.js'); AD='/tmp/appdata222'; DATA='/tmp/sfdata222'; SH=DATA+'/gdtf-share'; U='benjamin'; PW='S3cret-MdP!'
os.system('rm -rf %s %s'%(AD,DATA)); open('/tmp/t222.gdtf','wb').write(gdtf_bytes()); SZ=os.path.getsize('/tmp/t222.gdtf')
E=lambda rid,uuid,m,f,mod,sz=5000,rev='v1',up='Manuf.',cr='': dict(rid=rid,uuid=uuid,manufacturer=m,fixture=f,revision=rev,uploader=up,creator=cr,lastModified=mod,creationDate=mod,filesize=sz,version='1.2',modes=[{'name':'Default','dmxfootprint':8}])
LIST=[E(10,'U-A','Acme','Spot 300',1600000000,4000,'v2'), E(11,'U-A','Acme','Spot 300',1700000000,5000,'v3'), E(12,'U-B','Acme','Wash: XL "4/3"',1650000000,6000), E(13,'U-C','Autre/Marque','Barre 10',1,7000), E(14,'','Acme','Sans uuid',5,1000,'v1','User')]
base=dict(os.environ,APPDATA=AD,SF_DATA=DATA,GDTF_BASE='http://127.0.0.1:%d/'%MP,PORT=str(PORT),ARTNET_PORT='16522',SACN_PORT='15622',SF_SHARE_GAP='0')
M={'p':None}; G={'p':None}
def mock_on():
    M['p']=subprocess.Popen(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'mock-gdtf-share.js')],env=dict(os.environ,MOCK_PORT=str(MP),MOCK_USER=U,MOCK_PASS=PW,MOCK_FILE='/tmp/t222.gdtf',MOCK_ALL='1',MOCK_LIST=json.dumps(LIST))); time.sleep(.8)
def gw(extra=None):
    if G['p']: G['p'].terminate(); G['p'].wait(); time.sleep(.5)
    G['p']=subprocess.Popen(['node',GW,'--no-open'],env=dict(base,**(extra or {})),stdout=open('/tmp/t222.log','a'),stderr=subprocess.STDOUT); time.sleep(2.5)
def mk(path,body=None):
    rq=urllib.request.Request('http://127.0.0.1:%d%s'%(MP,path),data=json.dumps(body).encode() if body is not None else None,method='POST' if body is not None else 'GET'); return json.loads(urllib.request.urlopen(rq).read())
def api(path,body=None):
    rq=urllib.request.Request('http://127.0.0.1:%d%s'%(PORT,path),data=json.dumps(body).encode() if body is not None else None,method='POST' if body is not None else 'GET',headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(rq,timeout=20) as r: r.body=r.read(); return r
def japi(path,body=None):
    rq=urllib.request.Request('http://127.0.0.1:%d%s'%(PORT,path),data=json.dumps(body).encode() if body is not None else None,method='POST' if body is not None else 'GET',headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(rq,timeout=20) as r: return json.loads(r.read())
def files(): return sorted(os.path.relpath(os.path.join(d,f),SH) for d,_,fs in os.walk(SH) for f in fs if f.endswith('.gdtf')) if os.path.isdir(SH) else []
def wait(f,t=20):
    t0=time.time()
    while time.time()-t0<t:
        try:
            if f(): return True
        except Exception: pass
        time.sleep(.15)
    return False
mock_on(); gw()
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1500,'height':900}); pg.set_default_timeout(120000); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e))); ev=pg.evaluate
    def openlib():
        pg.goto('http://localhost:%d/'%PORT); pg.wait_for_function("window.STAGE && window.FLIB && document.querySelector('#loader').style.display==='none'"); ev("document.querySelector('#modal').style.display='none'"); pg.wait_for_function("!!document.querySelector('#dvRoot .dv-shell') || localStorage.getItem('onex.dv')==='false'"); pg.wait_for_timeout(1200)
        ev("FLIB.toggle(true)"); pg.wait_for_timeout(600); pg.click('[data-ltab=gdtf]'); pg.wait_for_function("!FLIB.L.busy && (!!document.querySelector('#libU') || !!FLIB.L.gdtf)"); pg.wait_for_timeout(300)
    def login():
        pg.fill('#libU',U); pg.fill('#libP',PW); pg.click('[data-la=login]'); pg.wait_for_function("FLIB.L.logged && !FLIB.L.busy && !!FLIB.L.loc"); pg.wait_for_timeout(300)
    loc=lambda: ev("document.querySelector('#libLoc') ? document.querySelector('#libLoc').innerText : ''"); st=lambda: japi('/api/lib/gdtf/local'); state=lambda: st()['state']
    def done(t=30): return wait(lambda: state()!='run' and st()['done']==st()['total'],t)
    SHOT=os.environ.get('SF_SHOT')          # SF_SHOT=/chemin/prefixe : images de l'onglet aux moments clés (pour l'œil, pas un contrôle)
    def shot(n):
        if SHOT: pg.locator('#libPanel').screenshot(path=SHOT+n+'.png')
    # ---- 1. avant toute connexion
    s=st(); chk('passerelle : bibliothèque locale vide au départ, dossier créé dans les données', s['on'] and s['disk']==0 and s['online'] is False and s['dir'].replace('\\','/').endswith('/gdtf-share') and os.path.isdir(SH), s)
    openlib(); chk('pas connecté, rien sur ce poste : le formulaire de connexion, comme avant', ev("!!document.querySelector('#libU') && !FLIB.L.off"))
    login(); t=loc()
    chk('connecté : le bloc « Bibliothèque locale » compte les fiches (dernière révision de chacune : 4, pas 5) et dit qu\'il n\'y a rien sur ce poste', 'Bibliothèque locale' in t and 'propose 4 fiches (dernière révision de chacune)' in t and 'aucune fiche' in t, t)
    chk('… le bouton « Tout télécharger » annonce le nombre et le poids', 'Tout télécharger (4 fiches, 1 Mo)' in t, t)
    s=st(); chk('… côté passerelle : 4 appareils, poids = somme des dernières révisions (19 000 octets), tout reste à prendre', (s['n'],s['bytes'],s['todo'],s['todoBytes'],s['disk'])==(4,19000,4,19000,0), s)
    # ---- 2. confirmation, puis téléchargement
    shot('0-bouton'); pg.click('[data-la=locask]'); pg.wait_for_selector('[data-la=locgo]'); t=loc(); shot('1-confirmation')
    chk('clic : une confirmation avec le nombre, le poids, le dossier et l\'espace libre ; rien n\'est parti', 'Télécharger 4 fiches' in t and 'gdtf-share' in t and 'Espace libre' in t and mk('/__stat')['dl']=={}, [t,mk('/__stat')])
    pg.click('[data-la=locno]'); pg.wait_for_selector('[data-la=locask]'); chk('« Annuler » : retour au bouton, toujours rien de parti', mk('/__stat')['dl']=={} and files()==[])
    pg.click('[data-la=locask]'); pg.click('[data-la=locgo]'); chk('« Lancer » : le téléchargement va au bout', done(), st())
    F=files(); want=['Acme/Sans uuid [14].gdtf','Acme/Spot 300 [11].gdtf','Acme/Wash XL 4 3 [12].gdtf','Autre Marque/Barre 10 [13].gdtf']
    chk('les fiches sont dans gdtf-share, rangées par fabricant, noms nettoyés pour Windows, la dernière révision seulement', F==want, F)
    chk('… chacune téléchargée une seule fois, l\'ancienne révision (rid 10) jamais', mk('/__stat')['dl']=={'11':1,'12':1,'13':1,'14':1}, mk('/__stat'))
    idx=json.load(open(SH+'/index.json')); chk('… index.json : la liste de GDTF Share et les 4 fiches présentes, avec leur taille réelle', len(idx['list'])==5 and sorted(h['rid'] for h in idx['have'].values())==[11,12,13,14] and all(h['sz']==SZ for h in idx['have'].values()), idx['have'])
    pg.wait_for_function("FLIB.L.loc && FLIB.L.loc.state==='done'"); pg.wait_for_timeout(300); t=loc(); chk('l\'onglet : 4 fiches sur ce poste, « À jour », lien « vérifier les nouveautés »', '4 fiches' in t and 'À jour' in t and 'vérifier les nouveautés' in t, t)
    r=api('/api/lib/gdtf/get?rid=11'); chk('une fiche déjà sur ce poste est lue du disque (« Ajouter » ne retélécharge rien)', r.headers.get('X-SF-Local')=='1' and mk('/__stat')['dl']['11']==1, dict(r.headers))
    # ---- 3. mise à jour : une révision nouvelle, un appareil nouveau
    LIST2=LIST+[E(21,'U-A','Acme','Spot 300',1800000000,5500,'v4'), E(22,'U-E','Zeta','Lyre 500',1800000001,9000)]; mk('/__list',LIST2)
    pg.click('[data-la=locup]'); chk('« vérifier les nouveautés » : va au bout', wait(lambda: mk('/__stat')['dl'].get('22')==1) and done(), st())
    F=files(); chk('… seules la révision nouvelle (21) et l\'appareil nouveau (22) sont pris ; la révision remplacée (11) est retirée du disque', mk('/__stat')['dl']=={'11':1,'12':1,'13':1,'14':1,'21':1,'22':1} and 'Acme/Spot 300 [21].gdtf' in F and 'Acme/Spot 300 [11].gdtf' not in F and 'Zeta/Lyre 500 [22].gdtf' in F and len(F)==5, [F,mk('/__stat')])
    pg.wait_for_function("FLIB.L.loc && FLIB.L.loc.state==='done' && FLIB.L.loc.disk===5"); t=ev("document.querySelector('#libPanel').innerText"); chk('… l\'onglet suit : la liste relue compte 7 fichiers, la bibliothèque locale 5 fiches, à jour', '· 7 fichiers' in t and 'Sur ce poste : 5 fiches' in t and 'À jour' in t, t[:500])
    # ---- 4. pause et reprise
    NP=8; LIST3=LIST2+[E(30+i,'U-P%d'%i,'Pausa','Bloc %d'%i,1800000100+i,3000) for i in range(1,NP+1)]; mk('/__list',LIST3); mk('/__delay?ms=700')          # huit fiches lentes : le clic sur Pause (une seconde sous le rendu logiciel) tombe au milieu
    pg.click('[data-la=locup]'); wait(lambda: st()['done']>=1 and state()=='run'); pg.wait_for_selector('[data-la=locpause]'); t=loc(); shot('2-en-cours'); pg.click('[data-la=locpause]'); wait(lambda: state()=='pause'); s=st()
    chk('pendant le téléchargement : barre d\'avancement, compte et nom de la fiche en cours', 'reste' in t and ' / %d'%NP in t and 'Pausa' in t, t)
    chk('« Pause » : la fiche en cours se termine, puis arrêt ; il en reste', s['state']=='pause' and 1<=s['done']<NP and s['todo']==NP-s['done'] and len(files())==5+s['done'], s)
    pg.wait_for_function("FLIB.L.loc && FLIB.L.loc.state==='pause'"); pg.wait_for_timeout(300); t=loc(); chk('… le bouton devient « Reprendre », avec ce qui reste', 'Reprendre (%d fiche'%s['todo'] in t, t)
    pg.click('[data-la=locask]'); chk('« Reprendre » : sans nouvelle confirmation, va au bout', done(40) and len(files())==5+NP, [st(),files()])
    d=mk('/__stat')['dl']; chk('… aucune fiche téléchargée deux fois', all(d.get(str(30+i))==1 for i in range(1,NP+1)) and d['21']==1, d); mk('/__delay?ms=0')
    # ---- 5. une fiche en panne n'arrête pas les autres
    LIST4=LIST3+[E(41,'U-F1','Panne','Casse 1',1800000200,2000), E(42,'U-F2','Panne','Marche 2',1800000201,2000)]; mk('/__list',LIST4); mk('/__fail?rid=41')
    pg.click('[data-la=locup]'); wait(lambda: mk('/__stat')['dl'].get('42')==1); done(); s=st(); pg.wait_for_function("document.querySelector('#libLoc') && document.querySelector('#libLoc').innerText.includes('sans téléchargement')"); t=loc()
    chk('une fiche refusée par GDTF Share : les autres passent, l\'onglet nomme celle qui manque', s['errN']==1 and 'Panne/Marche 2 [42].gdtf' in files() and not any('[41]' in f for f in files()) and '1 fiche sans téléchargement' in t and 'Casse 1' in t and 'réponse 500' in t, [s,t])
    mk('/__fail?rid=0'); pg.wait_for_selector('[data-la=locask]'); pg.click('[data-la=locask]'); pg.click('[data-la=locgo]'); chk('… relancé une fois la panne passée : elle est prise', wait(lambda: 'Panne/Casse 1 [41].gdtf' in files()) and done() and st()['todo']==0, [st(),files()])
    # ---- 6. la session expire en plein téléchargement (identifiants non mémorisés)
    LIST5=LIST4+[E(51,'U-S1','Session','Un',1800000300,2000), E(52,'U-S2','Session','Deux',1800000301,2000)]; mk('/__list',LIST5); mk('/__delay?ms=600'); n0=mk('/__stat')['logins']
    pg.click('[data-la=locup]'); wait(lambda: sum(mk('/__stat')['dl'].get(k,0) for k in ('51','52'))>=1); mk('/__expire'); wait(lambda: state()=='login',15); s=st()
    chk('session fermée par GDTF Share au milieu : arrêt propre, une fiche sur deux prise, le motif est dit', s['state']=='login' and s['done']==1 and 'reconnecte-toi' in s['msg'], s)
    pg.wait_for_selector('#libU'); chk('… l\'onglet revient à la connexion avec l\'explication', 'session GDTF Share a expiré' in ev("document.querySelector('#libPanel').innerText"))
    mk('/__delay?ms=0'); login(); pg.wait_for_selector('[data-la=locask]'); t=loc(); pg.click('[data-la=locask]')
    chk('… reconnecté : « Reprendre », et la fiche qui manquait est prise', 'Reprendre (1 fiche' in t and done() and len([f for f in files() if f.startswith('Session/')])==2, [t,st(),files()])
    # ---- 7. pas assez de place
    COP=[E(62,'U-A','Acme','Spot 300',1800000500,1111,'copie 1','User','bob'), E(64,'U-A','Acme','Spot 300',1800000600,2222,'copie 2','User','bob'), E(63,'U-A','Acme','Spot 300',1800000550,3333,'autre copie','User','lea')]          # même identifiant d'appareil que la fiche du fabricant (rid 21), déposées par deux utilisateurs
    s0=st(); gw({'SF_SHARE_FREE':'1000'}); mk('/__list',LIST5+[E(61,'U-D1','Disque','Plein',1800000400,5000)]+COP); openlib()
    chk('logiciel relancé, pas d\'identifiants mémorisés, des fiches sur ce poste : l\'onglet s\'ouvre sur la bibliothèque locale, avec « se connecter »', ev("FLIB.L.off===true && !!document.querySelector('[data-la=golog]') && !document.querySelector('#libU')"))
    pg.click('[data-la=golog]'); pg.wait_for_selector('#libU'); login(); pg.wait_for_selector('[data-la=locask]'); s=st()
    chk('copies d\'utilisateurs portant l\'identifiant d\'un appareil du fabricant : comptées à part (une par déposant, sa dernière révision), la fiche du fabricant reste', (s['n'],s['todo'],s['todoBytes'],s['have'])==(s0['n']+3,3,5000+2222+3333,s0['have']), [s0,s])
    pg.click('[data-la=locask]'); pg.click('[data-la=locgo]'); seen=True
    try: pg.wait_for_function("document.body.innerText.includes('Pas assez de place')",timeout=6000)
    except Exception: seen=False
    j=japi('/api/lib/gdtf/local/start',{}); chk('disque presque plein : refus dit à l\'écran avec les deux chiffres, rien n\'est téléchargé', seen and j.get('ok') is False and j.get('place') and 'Pas assez de place' in j['error'] and 'il reste' in j['error'] and '61' not in mk('/__stat')['dl'], [seen,j,mk('/__stat')['dl']])
    # ---- 8. sans connexion : GDTF Share injoignable, logiciel relancé
    M['p'].terminate(); M['p'].wait(); gw(); nloc=len(files()); j=japi('/api/lib/gdtf/list')
    chk('hors connexion : la liste rendue est celle des fiches de ce poste', j.get('ok') and j.get('offline') is True and len(j['list'])==nloc and nloc==9+NP and all(e['rid']!=10 for e in j['list']), [j.get('offline'),len(j.get('list',[])),nloc])
    openlib(); pg.wait_for_function("FLIB.L.off===true && !!FLIB.L.loc"); pg.wait_for_timeout(300); t=ev("document.querySelector('#libPanel').innerText")
    shot('4-hors-connexion'); chk('… l\'onglet le dit, liste les fiches de ce poste et permet de chercher', 'Hors connexion' in t and '%d fiches sur ce poste'%(9+NP) in t and 'Zeta' in t and 'se connecter à GDTF Share' in t and 'Tout télécharger' not in t and 'fiches de ce poste' in ev("document.querySelector('#flibQ').placeholder"), t[:700])
    pg.fill('#flibQ','lyre 500'); pg.wait_for_timeout(300); rows=ev("[...document.querySelectorAll('#libRows .librow')].map(r=>r.innerText.replace(/\\s+/g,' '))"); chk('… recherche « lyre 500 » : une fiche', len(rows)==1 and 'Zeta' in rows[0], rows)
    r=api('/api/lib/gdtf/get?rid=22'); body=r.body; chk('… « Ajouter » lit la fiche sur le disque, sans réseau', r.headers.get('X-SF-Local')=='1' and body[:2]==b'PK' and len(body)==SZ, len(body))
    pg.click('[data-la=golog]'); pg.wait_for_selector('#libU'); chk('… « se connecter » montre le formulaire, avec « Rester hors connexion »', ev("!!document.querySelector('[data-la=gooff]')")); pg.click('[data-la=gooff]'); pg.wait_for_function("!document.querySelector('#libU') && FLIB.L.off"); chk('… et on revient à la bibliothèque locale', 'Hors connexion' in ev("document.querySelector('#libPanel').innerText"))
    os.remove(SH+'/Zeta/Lyre 500 [22].gdtf'); gw(); j=japi('/api/lib/gdtf/list'); chk('un fichier retiré à la main du dossier n\'est plus compté', len(j['list'])==8+NP and all(e['rid']!=22 for e in j['list']), len(j['list']))
    # ---- 9. arrêt net : des fiches sont sur le disque mais l'index ne les connaît pas (logiciel tué avant l'enregistrement de l'index)
    G['p'].terminate(); G['p'].wait(); idx=json.load(open(SH+'/index.json')); lost=[k for k,h in idx['have'].items() if h['rid'] in (12,13)]
    for k in lost: del idx['have'][k]
    json.dump(idx,open(SH+'/index.json','w')); open(SH+'/Acme/Reste [99].gdtf.part','wb').write(b'PK moitie')
    open(SH+'/Bloque','w').write('un fichier là où il faudrait un dossier')          # la fiche du fabricant « Bloque » ne pourra pas s'écrire ; « NUL » est un nom que Windows refuse
    mock_on(); mk('/__list',LIST5+[E(61,'U-D1','Disque','Plein',1800000400,5000)]+COP+[E(71,'U-W1','Bloque','Ecriture',1800000700,5000), E(72,'U-W2','NUL','Appareil',1800000701,5000)]); gw(); j=japi('/api/lib/gdtf/login',{'user':U,'password':PW}); japi('/api/lib/gdtf/list?refresh=1'); s=st()
    chk('arrêt net : les fiches déjà sur le disque sont reconnues à leur numéro (pas à reprendre), le reste d\'un téléchargement coupé est retiré', len(lost)==2 and j.get('ok') and s['todo']==6 and s['disk']==8+NP and not os.path.exists(SH+'/Acme/Reste [99].gdtf.part'), [lost,j,s])
    japi('/api/lib/gdtf/local/start',{}); ok9=done(); s=st(); have=sorted(h['rid'] for h in json.load(open(SH+'/index.json'))['have'].values())
    chk('… la mise à jour ne télécharge que ce qui manque vraiment (22 retirée à la main, 61, 63, 64, 71, 72), et l\'index connaît de nouveau les fiches reprises', ok9 and sorted(mk('/__stat')['dl'])==['22','61','63','64','71','72'] and 12 in have and 13 in have, [mk('/__stat'),s,have])
    chk('… une fiche qui ne peut pas s\'écrire sur le disque est signalée et ne bloque pas les autres ; un nom de dossier que Windows refuse est contourné', s['state']=='done' and s['errN']==1 and 'écriture impossible' in s['errs'][0]['why'] and s['todo']==1 and '_NUL/Appareil [72].gdtf' in files() and 71 not in have, [s,[f for f in files() if 'NUL' in f]])
    chk('aucune erreur de page', not errs, errs[:3])
    b.close()
finally:
    for q in (G['p'],M['p']):
        try: q.terminate()
        except Exception: pass
print('\nRÉSULTAT :', 'TOUT PASSE' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
