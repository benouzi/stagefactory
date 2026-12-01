# 4.72.0 — dossier de données : réglages, projet en cours, fiches GDTF et plans recopiés dans un dossier de l'ordinateur ;
# relus au démarrage dans un navigateur vierge ; Ctrl+S = fichier dans « projets » ; sauvegardes datées ; ce qui n'a pas pu partir repart.
# Lancement : cd /home/claude && bash local/build.sh && python3 tools/t160.py
import sys,os,json,time,subprocess,shutil,base64,glob,socket
sys.path.insert(0,'/home/claude/tools'); from h import gdtf_bytes
from playwright.sync_api import sync_playwright
T='/tmp/t160'; shutil.rmtree(T,ignore_errors=True); os.makedirs(T); DATA=T+'/donnees'; D='/home/claude/local/dist/StageFactory'; OUT='/home/claude/shots'; PORT=8797; U='http://localhost:%d/'%PORT
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']; bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:300],flush=True)
    if not c: bad.append(m)
def wait(f,t=20,step=.25):
    t0=time.time()
    while time.time()-t0<t:
        try:
            v=f()
            if v: return v
        except Exception: pass
        time.sleep(step)
    return None
def up():
    s=socket.socket(); s.settimeout(.3)
    try: s.connect(('127.0.0.1',PORT)); s.close(); return True
    except Exception: return False
def gw(data=DATA):
    env=dict(os.environ,APPDATA=T+'/appdata',PORT=str(PORT),ARTNET_PORT='16471',SACN_PORT='15585',SF_NO_OPEN='1'); env.pop('SF_DATA',None)
    if data: env['SF_DATA']=data
    g=subprocess.Popen(['node',D+'/serveur.js','--no-open'],env=env,stdout=open(T+'/gw.log','a'),stderr=subprocess.STDOUT); wait(up); return g
READY="window.STAGE && window.WS && window.PARC && document.querySelector('#loader').style.display==='none'"
def page(c):
    pg=c.pages[0] if c.pages else c.new_page(); pg.set_default_timeout(240000); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e))); pg.goto(U); pg.wait_for_function(READY); time.sleep(1.5); return pg,errs
rd=lambda f: open(f,encoding='utf8').read()
import urllib.parse
fenc=lambda k: urllib.parse.quote(k,safe="-_.!~'()")
key=lambda k: DATA+'/reglages/'+fenc(k)+'.txt'
G=gdtf_bytes()
with sync_playwright() as p:
    g=gw()
    # ---- 1. premier navigateur : on travaille, tout part dans le dossier
    c=p.chromium.launch_persistent_context(T+'/nav1',args=GL,viewport={'width':1500,'height':900},accept_downloads=True); pg,e1=page(c); ev=pg.evaluate
    st=ev("({on:SF_DISQUE.on,dossier:SF_DISQUE.dossier,premier:!!SF_DISQUE.premier})"); ok(st['on'] and st['dossier']==DATA and st['premier'],'la page est branchée sur le dossier de données',st)
    ev("async (b)=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));await STAGE.importFiles([new File([u],'Acme@TestSpot.gdtf')]);}",base64.b64encode(G).decode()); time.sleep(1)
    tid=ev("STAGE.S.lib.find(t=>t.gdtf).id")
    ev("(id)=>{STAGE.S.name='Essai disque';for(const x of [-2,0,2])STAGE.place(id,{point:new APP.THREE.Vector3(x,0,0),object:{userData:{}}});STAGE.select([]);STAGE.touch();APP.store.set('essai',{a:1,t:'été'})}",tid)
    ok(wait(lambda: os.path.exists(key('onex.show')) and json.loads(json.loads(rd(key('onex.show'))))['name']=='Essai disque',15) is not None,'le projet en cours est écrit dans reglages (même contenu que le navigateur)')
    ok(rd(key('onex.show'))==ev("localStorage.getItem('onex.show')"),'… octet pour octet')
    ok(wait(lambda: json.loads(rd(key('onex.essai')))=={'a':1,'t':'été'},10) is not None,'un réglage aussi')
    ok(wait(lambda: os.path.exists(DATA+'/fiches-gdtf/'+fenc(tid)+'.gdtf') and open(DATA+'/fiches-gdtf/'+fenc(tid)+'.gdtf','rb').read()==G,10) is not None,'la fiche GDTF importée est dans fiches-gdtf, identique')
    b1=wait(lambda: glob.glob(DATA+'/sauvegardes/*Essai disque*.json'),10); ok(bool(b1) and len(json.load(open(b1[0]))['objs'])==3,'une sauvegarde datée du projet est faite',[os.path.basename(x) for x in (b1 or [])])
    ok(wait(lambda: ev("SF_DISQUE.attente()")==0 and ev("localStorage.getItem('sf.disque.attente')") is None,12) is not None,'plus rien en attente')
    # plans : enregistrement direct dans la base du navigateur puis copie au dossier
    ev("()=>new Promise((ok,ko)=>{const r=indexedDB.open('stagefactory',1);r.onupgradeneeded=()=>r.result.createObjectStore('plans');r.onsuccess=()=>{const t=r.result.transaction('plans','readwrite');t.objectStore('plans').put({at:5,data:{kind:'img',url:'data:image/png;base64,AAAA'}},'plan-été');t.oncomplete=()=>{r.result.close();ok()}}})")
    n=ev("SF_DISQUE.seme()"); pf=glob.glob(DATA+'/plans/*.json'); ok(n>=1 and len(pf)==1 and json.load(open(pf[0]))['data']['url'].endswith('AAAA'),'un plan de salle gardé par le navigateur est copié dans plans',[n,[os.path.basename(x) for x in pf]])
    # ---- 2. Ctrl+S : un fichier dans « projets »
    pg.mouse.click(400,400); pg.keyboard.press('Control+s'); f=DATA+'/projets/Essai disque.json'
    toast=wait(lambda: (lambda t: t if 'Projet enregistré' in t else None)(ev("document.querySelector('#toast')?.innerText||''")),10,.1) or ''
    ok(wait(lambda: os.path.exists(f),10) is not None,'Ctrl+S : projets/Essai disque.json')
    d=json.load(open(f))
    ok(len(d['objs'])==3 and base64.b64decode(d.get('gdtfFiles',{}).get(tid,''))==G,'… complet, avec la fiche GDTF dedans')
    ok('Projet enregistré' in toast and 'Essai disque.json' in toast,'le logiciel dit où',toast)
    ev("(id)=>{STAGE.place(id,{point:new APP.THREE.Vector3(4,0,0),object:{userData:{}}});STAGE.select([]);STAGE.touch()}",tid); time.sleep(.3); pg.mouse.click(400,400); pg.keyboard.press('Control+s')
    # l'ancienne version (3 appareils) doit se retrouver dans les sauvegardes : soit « (avant enregistrement) », soit une sauvegarde automatique au contenu identique (la passerelle n'écrit pas deux fois le même projet)
    ok(wait(lambda: len(json.load(open(f))['objs'])==4,10) is not None and wait(lambda: [x for x in glob.glob(DATA+'/sauvegardes/*.json') if len(json.load(open(x))['objs'])==3],5) is not None,'second Ctrl+S : fichier remplacé, l\'ancienne version (3 appareils) est dans les sauvegardes datées',[os.path.basename(x) for x in glob.glob(DATA+'/sauvegardes/*')])
    ok(wait(lambda: len(json.loads(json.loads(rd(key('onex.show'))))['objs'])==4,10) is not None,'sauvegarde automatique à jour (4 appareils)')
    c.close()
    # ---- 3. autre navigateur, vierge : tout revient du dossier AVANT le démarrage du logiciel
    c=p.chromium.launch_persistent_context(T+'/nav2',args=GL,viewport={'width':1500,'height':900}); pg,e2=page(c); ev=pg.evaluate
    ok(ev("APP.store.get('essai',null)")=={'a':1,'t':'été'},'navigateur vierge : le réglage est là dès le démarrage')
    ls=json.loads(ev("APP.store.get('lastShow','null')") or 'null'); ok(bool(ls) and ls.get('name')=='Essai disque' and len(ls['objs'])==4,'… et le dernier projet est proposé à la reprise',ls and ls.get('name'))
    pg.locator('#menus .mn',has_text='Fichier').click(); pg.locator('#menuPop .mi',has_text='Reprendre le dernier projet').click(); time.sleep(4)
    r=ev("(()=>{const t=STAGE.S.lib.find(t=>t.gdtf);return {objs:STAGE.S.objs.length,raw:!!(t&&t.raw),n:t&&t.raw&&t.raw.length}})()"); ok(r['objs']==4 and r['raw'] and r['n']==len(G),'projet repris : la fiche GDTF est relue du dossier (elle n\'était pas dans ce navigateur)',r)
    pl=ev("()=>new Promise(ok=>{SF_DISQUE.blobGet('plans','plan-été').then(j=>ok(j&&j.data&&j.data.url))})"); ok(str(pl).endswith('AAAA'),'le plan se relit du dossier',pl)
    # ---- 4. fenêtre « Projets enregistrés et sauvegardes » : vrais clics
    ev("STAGE.loadShow({name:'Vide',objs:[],cues:[],lib:[],follow:false})"); time.sleep(.5)
    pg.locator('#menus .mn',has_text='Fichier').click(); labels=pg.locator('#menuPop .mi').all_inner_texts()
    ok(any('Enregistrer le projet' in x for x in labels) and any('Revenir au dernier enregistrement' in x for x in labels) and any('Ouvrir le dossier de données' in x for x in labels),'menu Fichier : libellés de la version installée',[x for x in labels if 'nregistr' in x or 'dossier' in x])
    ok(not any('ancienne fenêtre' in x for x in labels),'« Reprendre les réglages de l\'ancienne fenêtre » seulement dans la fenêtre StageFactory')
    pg.locator('#menuPop .mi',has_text='Projets enregistrés et sauvegardes').click(); pg.wait_for_selector('#modal table.dq'); time.sleep(.4); pg.screenshot(path=OUT+'/t160-liste.png')
    txt=pg.locator('#modal').inner_text(); ok('Essai disque' in txt and DATA in txt and pg.locator('#modal .dqbox').nth(1).locator('button',has_text='Ouvrir').count()>=1,'la fenêtre liste le projet enregistré, les sauvegardes et le dossier')
    pg.locator('#modal .dqbox').first.locator('button',has_text='Ouvrir').first.click(); wait(lambda: ev("STAGE.S.name")=='Essai disque',30); time.sleep(1); print('   ',ev("document.querySelector('#toast')?.innerText||''"))
    ok(ev("STAGE.S.name")=='Essai disque' and ev("STAGE.S.objs.length")==4,'« Ouvrir » : le projet enregistré est ouvert',[ev("STAGE.S.name"),ev("STAGE.S.objs.length")])
    pg.keyboard.press('Control+z'); time.sleep(.8); ok(ev("STAGE.S.name")=='Vide','Ctrl+Z revient au projet d\'avant',ev("STAGE.S.name"))
    pg.locator('#menus .mn',has_text='Fichier').click(); pg.locator('#menuPop .mi',has_text='Ouvrir le dossier de données').click(); time.sleep(.6); ok(DATA in ev("document.querySelector('#toast')?.innerText||''"),'« Ouvrir le dossier de données » répond',ev("document.querySelector('#toast')?.innerText||''"))
    # ---- 5. passerelle arrêtée : ce qui n'a pas pu partir repart au démarrage suivant, et passe devant le dossier ; le reste vient du dossier
    time.sleep(1.5); g.terminate(); g.wait(); time.sleep(.5)
    ev("APP.store.set('essai',{a:2,t:'hiver'})"); time.sleep(1.5); pend=ev("localStorage.getItem('sf.disque.attente')")
    ok('onex.essai' in (pend or ''),'passerelle arrêtée : l\'écriture est notée « en attente »',pend); c.close()
    open(key('onex.autre'),'w',encoding='utf8').write(json.dumps('écrit par une autre fenêtre'))
    g=gw(); c=p.chromium.launch_persistent_context(T+'/nav2',args=GL,viewport={'width':1500,'height':900}); pg,e3=page(c); ev=pg.evaluate
    ok(ev("APP.store.get('essai',null)")=={'a':2,'t':'hiver'},'au redémarrage : la valeur en attente passe devant celle du dossier')
    ok(wait(lambda: json.loads(rd(key('onex.essai')))=={'a':2,'t':'hiver'},10) is not None,'… et elle est maintenant dans le dossier')
    ok(ev("APP.store.get('autre',null)")=='écrit par une autre fenêtre','ce qu\'une autre fenêtre a écrit dans le dossier est repris')
    ok(not e1 and not e2 and not e3,'aucune erreur de page',(e1+e2+e3)[:3]); c.close(); g.terminate(); g.wait()
    # ---- 6. sans dossier de données (essais, version « zip ») : rien ne change
    g=gw(None); c=p.chromium.launch_persistent_context(T+'/nav3',args=GL,viewport={'width':1200,'height':800}); pg,e4=page(c)
    ok(pg.evaluate("SF_DISQUE.on") is False,'passerelle lancée sans dossier de données : la page reste sur le navigateur seul')
    lab=pg.evaluate("(()=>{document.querySelector('#menus .mn').click();return [...document.querySelectorAll('#menuPop .mi')].map(x=>x.innerText).join('|')})()"); ok('Enregistrer le projet (.sfproj)' in lab and 'dossier de données' not in lab,'… et le menu ne parle pas du dossier de données (depuis la 4.78.0, Ctrl+S y enregistre un fichier .sfproj)',lab[:200])
    c.close(); g.terminate(); g.wait()
print('t160 :', 'RATÉ '+str(bad) if bad else 'tout passe'); sys.exit(1 if bad else 0)
