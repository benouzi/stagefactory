# 4.72.12 — choix du moteur graphique de la fenêtre (moteur.json du profil), lu au démarrage.
# 4.71.0 — fenêtre StageFactory (Electron) : démarrage, reprise des réglages de l'ancienne fenêtre (Chrome), arrêt de la passerelle.
# Lancement : cd /home/claude && bash local/build.sh && xvfb-run -a python3 tools/t158.py
# Demande : pack/el-src (posé par pack/pack.sh ; binaire Linux d'Electron : cd pack/el-src && node node_modules/electron/install.js), /usr/bin/google-chrome, xvfb.
import os, sys, json, time, subprocess, shutil, signal, socket, urllib.request, stat
from playwright.sync_api import sync_playwright
ROOT='/home/claude/local/dist/StageFactory'; EL=os.environ.get('SF_ELECTRON','/home/claude/pack/el-src/node_modules/electron/dist/electron'); CHROME=os.environ.get('SF_CHROME','/usr/bin/google-chrome')
T='/tmp/t158'; shutil.rmtree(T,ignore_errors=True); os.makedirs(T+'/dl'); OUT='/home/claude/shots'; os.makedirs(OUT,exist_ok=True)
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']
res=[]
def ck(name, ok, info=''):
    res.append(ok); print(('OK   ' if ok else 'RATÉ ')+name+(' — '+str(info) if info!='' else '')); sys.stdout.flush()
def port_open(p=8765):
    s=socket.socket(); s.settimeout(.4)
    try: s.connect(('127.0.0.1',p)); s.close(); return True
    except Exception: return False
def wait(f, t=30, step=.25):
    t0=time.time()
    while time.time()-t0<t:
        try:
            v=f()
            if v: return v
        except Exception: pass
        time.sleep(step)
    return None
ENV=dict(os.environ, APPDATA=T+'/appdata', SF_ROOT=ROOT, SF_NODE=shutil.which('node'), SF_USERDATA=T+'/coque', SF_DATA=T+'/donnees', SF_NO_OPEN='1', SF_ARGS=' '.join(GL), ARTNET_PORT='16454', SACN_PORT='15568', SF_NORELANCE='1')
assert not port_open(), 'le port 8765 est déjà pris'
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:300],flush=True)
    if not c: bad.append(m)
with sync_playwright() as p:
    def launch(port):
        e=subprocess.Popen([EL,'--no-sandbox','--remote-debugging-port=%d'%port,ROOT+'/coque'],env=ENV,stdout=open(T+'/el.log','a'),stderr=subprocess.STDOUT)
        wait(lambda: [t for t in json.loads(urllib.request.urlopen('http://127.0.0.1:%d/json/list'%port,timeout=1).read()) if t['url'].startswith('http://localhost')],40)
        b=p.chromium.connect_over_cdp('http://127.0.0.1:%d'%port); pg=wait(lambda: [x for x in b.contexts[0].pages if x.url.startswith('http://localhost')][0],40); pg.goto('http://localhost:8765/')
        return e,b,pg
    e,b,pg=launch(9341); pg.wait_for_function("window.STAGE && window.SF_COQUE",timeout=120000)
    ok(pg.evaluate("SF_COQUE.moteur")=='' and pg.evaluate("typeof SF_COQUE.setMoteur")=='function','première ouverture : moteur automatique, réglage disponible')
    pg.evaluate("SF_COQUE.setMoteur('nimporte')"); time.sleep(.5); ok(not os.path.exists(T+'/coque/moteur.json'),'une valeur inconnue est refusée')
    pg.evaluate("SF_COQUE.setMoteur('gl')"); time.sleep(.8); ok(os.path.exists(T+'/coque/moteur.json') and json.load(open(T+'/coque/moteur.json'))=={'angle':'gl'},'choix « OpenGL » écrit dans le profil')
    b.close(); e.terminate(); e.wait(); wait(lambda: not port_open(),20)
    e,b,pg=launch(9342); pg.wait_for_function("window.STAGE && window.SF_COQUE && window.APP && APP.renderer",timeout=120000)
    ok(pg.evaluate("SF_COQUE.moteur")=='gl','à la réouverture, la fenêtre démarre avec le moteur choisi')
    r=pg.evaluate("(()=>{const gl=APP.renderer.getContext(),x=gl.getExtension('WEBGL_debug_renderer_info');return String(x?gl.getParameter(x.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER))})()"); ok(bool(r),'la 3D fonctionne ; carte annoncée',r)
    b.close(); e.terminate(); e.wait()
print('t168 : tout passe' if not bad else 'ECHECS '+str(bad))
