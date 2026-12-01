# 4.79.0 (Alpha 1) — fenêtre installée : un projet .sfproj donné au lancement (double-clic sous Windows) s'ouvre ; donné à un second lancement, il s'ouvre
# dans la fenêtre déjà là. La barre du bas dit si le projet est modifié ou enregistré.
# Lancement : xvfb-run -a python3 tools/t187.py   (demande la version fabriquée — local/build.sh — et Electron pour Linux, comme t158)
import os, sys, json, time, shutil, socket, subprocess, urllib.request, base64
from playwright.sync_api import sync_playwright
ROOT=os.environ.get('SF_DIST','/home/claude/local/dist/StageFactory'); EL=os.environ.get('SF_ELECTRON','/home/claude/pack/el-src/node_modules/electron/dist/electron')
T='/tmp/t187'; shutil.rmtree(T,ignore_errors=True); os.makedirs(T); GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']; PORT=8765; CDP=9337
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else '', flush=True); ok=ok and bool(c)
def port_open(p=PORT):
    s=socket.socket(); s.settimeout(.4)
    try: s.connect(('127.0.0.1',p)); s.close(); return True
    except Exception: return False
def wait(f,t=40,step=.25):
    t0=time.time()
    while time.time()-t0<t:
        try:
            v=f()
            if v: return v
        except Exception: pass
        time.sleep(step)
    return None
ENV=dict(os.environ, APPDATA=T+'/appdata', SF_ROOT=ROOT, SF_NODE=shutil.which('node'), SF_USERDATA=T+'/coque', SF_DATA=T+'/donnees', SF_NO_OPEN='1', SF_ARGS=' '.join(GL), ARTNET_PORT='16464', SACN_PORT='15578')
assert not port_open(), 'le port 8765 est déjà pris'
os.makedirs(T+'/appdata/OnexPreviz'); json.dump({'coque':{'migr':'essai'}},open(T+'/appdata/OnexPreviz/config.json','w'))          # pas de page de reprise des anciens réglages : elle a son essai (t158)
READY="window.STAGE && window.FILES && window.WS && document.querySelector('#loader').style.display==='none'"
with sync_playwright() as p:
    def lancer(*fichiers):
        e=subprocess.Popen([EL,'--no-sandbox','--remote-debugging-port=%d'%CDP,ROOT+'/coque',*fichiers],env=ENV,stdout=open(T+'/el.log','a'),stderr=subprocess.STDOUT)
        wait(lambda: [t for t in json.loads(urllib.request.urlopen('http://127.0.0.1:%d/json/list'%CDP,timeout=1).read()) if t['url'].startswith('http://localhost')],60)
        b=p.chromium.connect_over_cdp('http://127.0.0.1:%d'%CDP); pg=wait(lambda: [x for x in b.contexts[0].pages if x.url.startswith('http://localhost')][0],30); pg.set_default_timeout(240000); pg.wait_for_function(READY); return e,b,pg
    def fermer(e,b):
        try: b.close()
        except Exception: pass
        e.terminate()
        try: e.wait(15)
        except Exception: e.kill()
        wait(lambda: not port_open(),20)
    # 1. premier lancement, sans fichier : on y fabrique deux projets .sfproj
    e,b,pg=lancer(); ev=pg.evaluate
    chk('la fenêtre démarre ; elle sait recevoir un projet (onOuvrir)', ev("!!(window.SF_COQUE && typeof SF_COQUE.onOuvrir==='function')"))
    pg.wait_for_timeout(1500); chk('premier lancement : projet vide (fenêtre pilotée par l\'essai : pas de carte de départ devant)', ev("!document.querySelector('#depart') && STAGE.S.objs.length===0 && SF_COQUE.essai===true"))
    def fabriquer(nom,n,path):
        b64=ev("""async ([nom,n])=>{ STAGE.newProject ? 0 : 0; STAGE.S.objs.slice().forEach(o=>STAGE.unbuild&&0); STAGE.S.name=nom; const t=STAGE.LIBALL().find(t=>t.id==='spot'); STAGE.S.objs.length=0;
            for(let i=0;i<n;i++){const o=STAGE.defaults(t); o.pos=[i-2,5,0]; STAGE.S.objs.push(o);} const p=await FILES.pack(); let s=''; for(let i=0;i<p.bytes.length;i+=8192) s+=String.fromCharCode.apply(null,p.bytes.subarray(i,i+8192)); return btoa(s); }""",[nom,n]); open(path,'wb').write(base64.b64decode(b64))
    fabriquer('Projet A',2,T+'/a.sfproj'); fabriquer('Projet B',5,T+'/b.sfproj'); chk('deux fichiers .sfproj fabriqués', os.path.getsize(T+'/a.sfproj')>300 and os.path.getsize(T+'/b.sfproj')>300)
    fermer(e,b)
    # 2. lancement avec un fichier en argument (c'est ce que fait un double-clic sous Windows)
    e,b,pg=lancer(T+'/a.sfproj'); ev=pg.evaluate
    r=wait(lambda: ev("STAGE.S.name==='Projet A' && STAGE.S.objs.length===2"),40)
    chk('lancé avec a.sfproj : le projet A est ouvert (2 objets), sans carte de départ devant', bool(r) and ev("!document.querySelector('#depart')"), ev("[STAGE.S.name,STAGE.S.objs.length]"))
    chk('barre du bas : rien à enregistrer juste après l\'ouverture', ev("document.querySelector('#stSave').textContent") in ('Sauvegarde locale auto','Enregistré') or 'Enregistré' in ev("document.querySelector('#stSave').textContent"), ev("document.querySelector('#stSave').textContent"))
    ev("(()=>{STAGE.pushUndo('essai'); const t=STAGE.LIBALL().find(t=>t.id==='spot'), o=STAGE.defaults(t); o.pos=[4,5,0]; STAGE.S.objs.push(o); STAGE.build(o); STAGE.touch(); WS.status();})()"); pg.wait_for_timeout(600)
    chk('après un changement : « Pas encore enregistré »', 'Pas encore enregistré' in ev("document.querySelector('#stSave').textContent"), ev("document.querySelector('#stSave').textContent"))
    ev("STAGE.cloudSave()"); st=wait(lambda: 'Enregistré à' in ev("document.querySelector('#stSave').textContent"),20); chk('Ctrl+S (dossier de données) : « Enregistré à … »', bool(st), ev("document.querySelector('#stSave').textContent"))
    ev("(()=>{STAGE.pushUndo('essai 2'); STAGE.S.objs[0].pos[0]+=1; STAGE.touch(); WS.status();})()"); pg.wait_for_timeout(500); chk('nouveau changement : « Modifié depuis … »', 'Modifié depuis' in ev("document.querySelector('#stSave').textContent"), ev("document.querySelector('#stSave').textContent"))
    # 3. second lancement avec un autre fichier : il est remis à la fenêtre déjà ouverte
    e2=subprocess.Popen([EL,'--no-sandbox',ROOT+'/coque',T+'/b.sfproj'],env=ENV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    r=wait(lambda: ev("STAGE.S.name==='Projet B' && STAGE.S.objs.length===5"),40); chk('second lancement avec b.sfproj : la fenêtre ouverte passe au projet B (5 objets)', bool(r), ev("[STAGE.S.name,STAGE.S.objs.length]"))
    try: e2.wait(15)
    except Exception: e2.kill()
    chk('le second lancement s\'est refermé tout seul (une seule fenêtre)', e2.poll() is not None)
    fermer(e,b)
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
