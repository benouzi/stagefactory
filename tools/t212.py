# 4.95.0 — Benjamin, 5.12.2026, 14 h 26 : « il faudrait pouvoir se rappeler du mot de passe et identifiant GDTF Share car je dois le retaper à chaque fois ».
#  1. sans cocher « Se souvenir » : rien n'est gardé (comme avant) ;  2. coché : identifiants gardés dans les réglages de la passerelle, jamais renvoyés à la page ;
#  3. logiciel relancé : la liste GDTF Share s'ouvre sans rien taper ;  4. session fermée par GDTF Share : reconnexion toute seule (liste et téléchargement) ;
#  5. mot de passe changé chez GDTF Share : c'est dit, l'identifiant est prérempli ;  6. « oublier mes identifiants » ;  7. la recherche depuis une fiche (FLIB.find) profite aussi de la mémorisation.
import subprocess, time, os, sys, json, urllib.request
sys.path.insert(0,'/home/claude/tools')
from h import gdtf_bytes
from playwright.sync_api import sync_playwright
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, str(info)[:700] if not c else '', flush=True); ok=ok and bool(c)
PORT=8816; MP=8817; GW=os.environ.get('SF_GW','/home/claude/local/dist/StageFactory/serveur.js'); AD='/tmp/appdata212'; CF=AD+'/OnexPreviz/config.json'; U='benjamin'; PW='S3cret-MdP!'
os.system('rm -rf '+AD); open('/tmp/t212.gdtf','wb').write(gdtf_bytes())
env=dict(os.environ,APPDATA=AD,GDTF_BASE='http://127.0.0.1:%d/'%MP,PORT=str(PORT),ARTNET_PORT='16512',SACN_PORT='15612')
mock=subprocess.Popen(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'mock-gdtf-share.js')],env=dict(os.environ,MOCK_PORT=str(MP),MOCK_USER=U,MOCK_PASS=PW,MOCK_M='Acme',MOCK_F='Spot 300',MOCK_FILE='/tmp/t212.gdtf'))
G={'p':None}
def gw():
    if G['p']: G['p'].terminate(); G['p'].wait(); time.sleep(.5)
    G['p']=subprocess.Popen(['node',GW,'--no-open'],env=env,stdout=open('/tmp/t212.log','a'),stderr=subprocess.STDOUT); time.sleep(2.5)
mk=lambda path: json.loads(urllib.request.urlopen('http://127.0.0.1:%d%s'%(MP,path)).read())
cfg=lambda: (json.load(open(CF)) if os.path.exists(CF) else {})
gw()
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1500,'height':900}); pg.set_default_timeout(120000); errs=[]; seen=[]
    pg.on('pageerror',lambda e: errs.append(str(e))); pg.on('response',lambda r: '/api/lib/gdtf/' in r.url and r.request.method in ('GET','POST') and 'gdtf/get' not in r.url and seen.append(r.text()))
    def openlib():
        pg.goto('http://localhost:%d/'%PORT); pg.wait_for_function("window.STAGE && window.FLIB && document.querySelector('#loader').style.display==='none'"); pg.evaluate("document.querySelector('#modal').style.display='none'"); pg.wait_for_function("!!document.querySelector('#dvRoot .dv-shell') || localStorage.getItem('onex.dv')==='false'"); pg.wait_for_timeout(1200)          # 4.96 : sur une machine lente, les panneaux n'étaient pas prêts au bout de 1,2 s et la fenêtre ouverte trop tôt restait cachée
        pg.evaluate("FLIB.toggle(true)"); pg.wait_for_timeout(600); pg.click('[data-ltab=gdtf]'); pg.wait_for_function("!FLIB.L.busy && (!!document.querySelector('#libU') || !!FLIB.L.gdtf)"); pg.wait_for_timeout(300)
    ev=pg.evaluate; F="(u)=>fetch(u).then(r=>r.json())"
    # ---- 1. sans cocher
    openlib(); st=ev("[!!document.querySelector('#libK'),document.querySelector('#libK').checked,document.querySelector('#libU').value,document.querySelector('#libPanel').innerText]")
    chk('la connexion a une case « Se souvenir de moi sur cet ordinateur », décochée au départ, et dit où le mot de passe serait gardé (sans chiffrement)', st[0] and st[1] is False and st[2]=='' and 'Se souvenir de moi' in st[3] and 'sans chiffrement' in st[3] and 'ordinateur partagé' in st[3], st)
    pg.fill('#libU',U); pg.fill('#libP',PW); pg.click('[data-la=login]'); pg.wait_for_function("FLIB.L.gdtf && FLIB.L.gdtf.length===4")
    chk('connecté sans cocher : rien n\'est gardé sur l\'ordinateur', 'gdtfPass' not in cfg() and 'gdtfUser' not in cfg() and ev(F,'/api/lib/gdtf/saved')=={'user':'','has':False}, cfg())
    gw(); openlib(); chk('logiciel relancé, rien de mémorisé : il faut retaper (comme avant)', ev("!!document.querySelector('#libU') && !FLIB.L.gdtf") and ev("document.querySelector('#libU').value")=='')
    # ---- 2. coché
    pg.fill('#libU',U); pg.fill('#libP',PW); pg.check('#libK'); pg.click('[data-la=login]'); pg.wait_for_function("FLIB.L.gdtf && FLIB.L.gdtf.length===4"); pg.wait_for_timeout(300)
    c=cfg(); chk('coché : identifiant et mot de passe gardés dans les réglages de la passerelle', c.get('gdtfUser')==U and c.get('gdtfPass')==PW, c)
    chk('… le fichier de réglages n\'est lisible que par le compte (droits 600)', oct(os.stat(CF).st_mode & 0o777)=='0o600', oct(os.stat(CF).st_mode & 0o777))
    chk('… la fenêtre le dit : « (benjamin, mémorisé) », avec « oublier mes identifiants »', 'benjamin, mémorisé' in ev("document.querySelector('#libPanel .libsrc').textContent") and ev("!!document.querySelector('#libPanel [data-la=forget]')"), ev("document.querySelector('#libPanel .libsrc').textContent"))
    sv=ev(F,'/api/lib/gdtf/saved'); chk('… la page ne reçoit que l\'identifiant, jamais le mot de passe', sv=={'user':U,'has':True} and not any(PW in t for t in seen), sv)
    # ---- 3. logiciel relancé : rien à taper
    n0=mk('/__stat')['logins']; gw(); seen.clear(); openlib(); pg.wait_for_function("FLIB.L.gdtf && FLIB.L.gdtf.length===4",timeout=30000)
    chk('logiciel relancé : la liste GDTF Share s\'ouvre toute seule, sans formulaire', ev("!document.querySelector('#libU')") and mk('/__stat')['logins']==n0+1 and 'benjamin, mémorisé' in ev("document.querySelector('#libPanel .libsrc').textContent"), [mk('/__stat'),n0])
    chk('… toujours sans que le mot de passe passe par la page', not any(PW in t for t in seen), seen[:2])
    # ---- 7. la recherche depuis une fiche (export MVR, bibliothèque) en profite : passerelle relancée, fenêtre des bibliothèques jamais ouverte
    gw(); pg.goto('http://localhost:%d/'%PORT); pg.wait_for_function("window.STAGE && window.FLIB && document.querySelector('#loader').style.display==='none'"); r=ev("FLIB.find('Acme','Spot 300')")
    chk('« Chercher sur GDTF Share » depuis une fiche, sans avoir ouvert la fenêtre : la liste arrive, pas de « connecte-toi »', isinstance(r,dict) and not r.get('msg') and len(r.get('list') or r.get('hits') or [])>=1, r)
    # ---- 4. GDTF Share ferme la session : reconnexion toute seule
    n1=mk('/__stat')['logins']; mk('/__expire'); r=ev("fetch('/api/lib/gdtf/get?rid=11').then(async r=>[r.status,(await r.arrayBuffer()).byteLength])")
    chk('session fermée par GDTF Share, puis téléchargement d\'une fiche : la passerelle se reconnecte seule et la fiche arrive', r==[200,len(gdtf_bytes())] and mk('/__stat')['logins']==n1+1, [r,mk('/__stat'),n1])
    mk('/__expire'); r=ev(F,'/api/lib/gdtf/list?refresh=1'); chk('… pareil pour la liste (actualiser)', r.get('ok') is True and len(r['list'])==4 and mk('/__stat')['logins']==n1+2, [r.get('ok'),mk('/__stat')])
    # ---- 5. le mot de passe a changé chez GDTF Share
    mk('/__pass?p=Nouveau-MdP-2'); mk('/__expire'); t0=mk('/__stat')['tries']; gw(); openlib();          # logiciel relancé : la liste gardée en mémoire par la passerelle n'est plus là, il faut une vraie connexion
    pg.wait_for_function("!!document.querySelector('#libU')"); txt=ev("document.querySelector('#libPanel').innerText")
    chk('mot de passe changé chez GDTF Share : le formulaire revient, avec le motif, l\'identifiant prérempli et la case cochée', 'identifiants mémorisés ont été refusés' in txt and ev("document.querySelector('#libU').value")==U and ev("document.querySelector('#libK').checked") and ev("document.querySelector('#libP').value")=='', txt[:300])
    chk('… un seul essai de reconnexion par demande (pas de boucle : GDTF Share pourrait bloquer le compte)', mk('/__stat')['tries']-t0<=2, [mk('/__stat'),t0])
    pg.fill('#libP','Nouveau-MdP-2'); pg.click('[data-la=login]'); pg.wait_for_function("FLIB.L.gdtf && FLIB.L.gdtf.length===4"); chk('retapé avec la case cochée : le nouveau mot de passe remplace l\'ancien', cfg().get('gdtfPass')=='Nouveau-MdP-2' and cfg().get('gdtfUser')==U, cfg())
    # ---- 6. oublier
    pg.click('#libPanel [data-la=forget]'); pg.wait_for_function("!document.querySelector('#libPanel [data-la=forget]')"); c=cfg()
    chk('« oublier mes identifiants » : effacés des réglages ; on reste connecté pour cette fois', 'gdtfPass' not in c and 'gdtfUser' not in c and ev("FLIB.L.gdtf.length")==4 and 'mémorisé' not in ev("document.querySelector('#libPanel .libsrc').textContent"), c)
    gw(); openlib(); chk('… logiciel relancé : le formulaire, vide, case décochée', ev("!!document.querySelector('#libU')") and ev("document.querySelector('#libU').value")=='' and ev("document.querySelector('#libK').checked") is False)
    # la clé de l'assistant, dans le même fichier, n'est pas touchée par tout cela
    ev("fetch('/api/ai/key',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({key:'sk-ant-essai-0123456789abcdef0123'})}).then(r=>r.json())"); pg.fill('#libU',U); pg.fill('#libP','Nouveau-MdP-2'); pg.check('#libK'); pg.click('[data-la=login]'); pg.wait_for_function("FLIB.L.gdtf && FLIB.L.gdtf.length===4"); pg.click('#libPanel [data-la=forget]'); pg.wait_for_timeout(400)
    chk('la clé de l\'assistant, gardée dans le même fichier, n\'est ni effacée ni modifiée par la mémorisation ou l\'oubli', cfg().get('aiKey')=='sk-ant-essai-0123456789abcdef0123' and 'gdtfPass' not in cfg(), list(cfg().keys()))
    chk('aucune erreur dans la page', not errs, errs[:3]); b.close()
finally:
    G['p'] and G['p'].terminate(); mock.kill()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
