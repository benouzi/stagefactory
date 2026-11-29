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
ENV=dict(os.environ, APPDATA=T+'/appdata', SF_ROOT=ROOT, SF_NODE=shutil.which('node'), SF_USERDATA=T+'/coque', SF_DATA=T+'/donnees', SF_NO_OPEN='1', SF_TEST_DL=T+'/dl', SF_OLD_BROWSER=T+'/vieux.sh', SF_ARGS=' '.join(GL), ARTNET_PORT='16454', SACN_PORT='15568')
open(T+'/vieux.sh','w').write('#!/bin/sh\nexec %s --no-sandbox --no-first-run --user-data-dir=%s/ancien %s "$@"\n'%(CHROME,T,' '.join(GL))); os.chmod(T+'/vieux.sh',0o755)
assert not port_open(), 'le port 8765 est déjà pris'

with sync_playwright() as p:
    # ---- 1. l'ancienne fenêtre : un profil Chrome qui a servi (passerelle seule, comme avant la 4.71)
    g=subprocess.Popen([ENV['SF_NODE'],'serveur.js','--no-open'],cwd=ROOT,env=ENV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); wait(port_open)
    c=p.chromium.launch_persistent_context(T+'/ancien',executable_path=CHROME,headless=True,args=['--no-sandbox']+GL)
    pg=c.new_page(); pg.goto('http://localhost:8765/api/migr/page?out=1'); time.sleep(.5)          # même origine que le logiciel ; rien n'est encore là
    pg.evaluate("""async()=>{ localStorage.clear(); localStorage.setItem('onex.essai', JSON.stringify({a:1,t:'élève'})); localStorage.setItem('onex.dvMig','453'); localStorage.setItem('autre.cle','x');
      const put=(n,s,k,v)=>new Promise((ok,ko)=>{const r=indexedDB.open(n,1); r.onupgradeneeded=()=>r.result.createObjectStore(s); r.onsuccess=()=>{const t=r.result.transaction(s,'readwrite'); t.objectStore(s).put(v,k); t.oncomplete=()=>{r.result.close(); ok()}; t.onerror=()=>ko(t.error)}; r.onerror=()=>ko(r.error)});
      const u=new Uint8Array(70000); for(let i=0;i<u.length;i++) u[i]=(i*7+3)&255;
      await put('stagefactory-gdtf','f','AAAA-1111',u.buffer); await put('stagefactory-gdtf','f','vue',new Uint8Array([1,2,3,250]));
      await put('stagefactory','plans','p1',{k:'dxf',nom:'Salle été',pts:[[0,1.5],[2,-3]],img:new Blob([new Uint8Array([9,8,7])],{type:'image/png'}),d:new Date(86400000)}); }""")
    c.close(); g.terminate(); g.wait(); wait(lambda: not port_open())
    st=json.load(open(T+'/appdata/OnexPreviz/config.json')) if os.path.exists(T+'/appdata/OnexPreviz/config.json') else {}
    ck('ancien profil préparé, aucune reprise notée', 'coque' not in st)

    # ---- 2. premier lancement de la fenêtre StageFactory
    def launch(port=9333):
        e=subprocess.Popen([EL,'--no-sandbox','--remote-debugging-port=%d'%port,ROOT+'/coque'],env=ENV,stdout=open(T+'/el.log','a'),stderr=subprocess.STDOUT)
        ok=wait(lambda: [t for t in json.loads(urllib.request.urlopen('http://127.0.0.1:%d/json/list'%port,timeout=1).read()) if t['url'].startswith('http://localhost')],40)   # se brancher une fois la page ouverte
        b=p.chromium.connect_over_cdp('http://127.0.0.1:%d'%port); pg=wait(lambda: [x for x in b.contexts[0].pages if x.url.startswith('http://localhost')][0],30)
        return e,b,pg
    e,b,pg=launch()
    ck('la fenêtre démarre et lance la passerelle', bool(pg) and port_open(), pg.url if pg else '')
    ck('premier lancement : page de reprise', '/api/migr/page' in pg.url and pg.locator('#bGo').is_visible())
    pg.screenshot(path=OUT+'/t158-reprise.png')
    ck('passerelle lancée en mode coque', json.loads(urllib.request.urlopen('http://localhost:8765/api/migr/status').read())['need'] is True)
    pg.locator('#bGo').click()
    done=wait(lambda: pg.evaluate("location.pathname") in ('/','/index.html'),90)
    if not done: pg.screenshot(path=OUT+'/t158-rate.png'); print(pg.evaluate('location.href'))
    ck('reprise faite, le logiciel s\'ouvre', bool(done), pg.url)
    pg.wait_for_function("window.STAGE && document.querySelector('#loader') && document.querySelector('#loader').style.display==='none'",timeout=240000)
    r=pg.evaluate("""async()=>{ const get=(n,s,k)=>new Promise((ok,ko)=>{const q=indexedDB.open(n,1); q.onupgradeneeded=()=>q.result.createObjectStore(s); q.onsuccess=()=>{const g=q.result.transaction(s).objectStore(s).get(k); g.onsuccess=()=>ok(g.result); g.onerror=()=>ko(g.error)}});
      const a=await get('stagefactory-gdtf','f','AAAA-1111'), v=await get('stagefactory-gdtf','f','vue'), pl=await get('stagefactory','plans','p1'); let bad=0; const u=new Uint8Array(a||0); for(let i=0;i<u.length;i++) if(u[i]!==((i*7+3)&255)) bad++;
      return { ls: localStorage.getItem('onex.essai'), autre: localStorage.getItem('autre.cle'), ab: a instanceof ArrayBuffer, n: u.length, bad, vue: v instanceof Uint8Array && Array.from(v).join(), nom: pl&&pl.nom, pts: pl&&JSON.stringify(pl.pts), blob: pl&&pl.img instanceof Blob&&pl.img.type+':'+Array.from(new Uint8Array(await pl.img.arrayBuffer())).join(), d: pl&&pl.d instanceof Date&&pl.d.getTime(), coque: window.SF_COQUE&&window.SF_COQUE.fenetre, chromium: window.SF_COQUE&&window.SF_COQUE.chromium, ua: navigator.userAgent } }""")
    ck('réglage repris (texte accentué)', r['ls']==json.dumps({'a':1,'t':'élève'},ensure_ascii=False,separators=(',',':')), r['ls'])
    ck('seules les clés du logiciel sont reprises', r['autre'] is None)
    ck('fiche GDTF reprise octet pour octet', r['ab'] and r['n']==70000 and r['bad']==0, (r['n'],r['bad']))
    ck('tableau typé repris', r['vue']=='1,2,3,250', r['vue'])
    ck('plan repris (objet, image, date)', r['nom']=='Salle été' and r['pts']=='[[0,1.5],[2,-3]]' and r['blob']=='image/png:9,8,7' and r['d']==86400000, (r['nom'],r['pts'],r['blob'],r['d']))
    ck('la page sait qu\'elle est dans la fenêtre StageFactory', r['coque']=='StageFactory' and 'Electron' in r['ua'], r['chromium'])
    cfg=json.load(open(T+'/appdata/OnexPreviz/config.json')); ck('reprise notée dans les réglages', cfg.get('coque',{}).get('migr')=='faite', cfg.get('coque'))
    ck('l\'ancienne fenêtre s\'est refermée', wait(lambda: subprocess.run(['pgrep','-f',T+'/ancien'],capture_output=True).returncode!=0,10) is not None)
    subprocess.run(['pkill','-f',T+'/ancien'])
    time.sleep(2); pg.screenshot(path=OUT+'/t158-logiciel.png')
    # ---- 2 bis. (4.72) ce qui vient d'être repris part dans le dossier de données ; puis la reprise relancée depuis le menu
    DD=T+'/donnees'
    ck('repris → dossier de données : réglage', wait(lambda: json.loads(open(DD+'/reglages/onex.essai.txt',encoding='utf8').read())=={'a':1,'t':'élève'},20) is not None)
    ck('repris → dossier de données : fiche GDTF', wait(lambda: os.path.getsize(DD+'/fiches-gdtf/AAAA-1111.gdtf')==70000,25) is not None)
    ck('repris → dossier de données : plan', wait(lambda: 'Salle' in open(DD+'/plans/p1.json',encoding='utf8').read(),10) is not None)
    pg.evaluate("APP.store.set('essai',{a:9,t:'remplacé ici'})"); time.sleep(1.5)
    pg.locator('#menus .mn',has_text='Fichier').click(); time.sleep(.3)
    ck('menu Fichier : « Reprendre les réglages de l\'ancienne fenêtre… »', pg.locator('#menuPop .mi',has_text='ancienne fenêtre').count()==1)
    pg.locator('#menuPop .mi',has_text='ancienne fenêtre').click(); time.sleep(.5); pg.screenshot(path=OUT+'/t158-reprise-demande.png')
    pg.locator('#modal button',has_text='Continuer').click()
    ck('la page de reprise s\'ouvre, en mode « à la demande »', wait(lambda: '/api/migr/page' in pg.evaluate("location.href") and 'Cela remplace' in pg.locator('#pIn').inner_text(),20) is not None)
    time.sleep(.4); pg.screenshot(path=OUT+'/t158-reprise-encore.png'); pg.locator('#bGo').click()
    ck('reprise refaite, retour au logiciel', wait(lambda: pg.evaluate("location.pathname") in ('/','/index.html'),90) is not None)
    pg.wait_for_function("window.STAGE && document.querySelector('#loader') && document.querySelector('#loader').style.display==='none'",timeout=240000)
    ck('les réglages de l\'ancienne fenêtre ont remplacé ceux d\'ici', pg.evaluate("APP.store.get('essai',null)")=={'a':1,'t':'élève'})
    ck('… dans le dossier de données aussi', wait(lambda: json.loads(open(DD+'/reglages/onex.essai.txt',encoding='utf8').read())=={'a':1,'t':'élève'},20) is not None)
    subprocess.run(['pkill','-f',T+'/ancien'])
    # ---- 3. dans la fenêtre : À propos, export (Enregistrer), seconde fenêtre
    about=pg.evaluate("(()=>{ const m=document.querySelector('#menubar,[data-menu]'); return !!window.SF_COQUE })()")
    n0=len(b.contexts[0].pages)
    pg.evaluate("(()=>{ const w=window.open('', 'stagefactory3d', 'popup,width=640,height=360'); window.__w=w; if(w){ w.document.write('<title>StageFactory — vue 3D</title><body style=\"background:#000\">'); w.document.close(); } return !!w })()")
    ck('fenêtre « vue 3D sur un autre écran » permise', pg.evaluate("!!window.__w && !window.__w.closed"))
    pg.evaluate("window.__w && window.__w.close()")
    ext=pg.evaluate("(()=>{ const w=window.open('https://example.com/','_blank'); return !!w })()")
    ck('lien vers l\'extérieur : pas de fenêtre dans le logiciel', ext is False)
    errs=[]
    # ---- 4. fermeture normale : la passerelle s'arrête
    b.close(); e.send_signal(signal.SIGTERM); e.wait(timeout=20)
    ck('fenêtre fermée : passerelle arrêtée', wait(lambda: not port_open(),10) is not None)
    # ---- 5. second lancement : plus de page de reprise ; fenêtre tuée net : la passerelle s'arrête quand même
    e,b,pg=launch(9334)
    ck('second lancement : directement le logiciel', bool(pg) and '/api/migr' not in pg.url, pg.url if pg else '')
    pg.wait_for_function("window.STAGE && document.querySelector('#loader') && document.querySelector('#loader').style.display==='none'",timeout=240000)
    ck('les réglages sont toujours là', pg.evaluate("localStorage.getItem('onex.essai')") is not None)
    st=json.load(open(T+'/coque/fenetre.json')) if os.path.exists(T+'/coque/fenetre.json') else None
    ck('place de la fenêtre gardée', bool(st) and st.get('w',0)>=900, st)
    # deuxième exemplaire lancé pendant que le premier tourne : il se retire
    e2=subprocess.Popen([EL,'--no-sandbox',ROOT+'/coque'],env=ENV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try: e2.wait(timeout=20); one=True
    except Exception: one=False; e2.kill()
    ck('un seul exemplaire à la fois', one)
    b.close(); os.kill(e.pid,signal.SIGKILL); e.wait()
    ck('fenêtre tuée net : passerelle arrêtée', wait(lambda: not port_open(),10) is not None)
    subprocess.run(['pkill','-f',ROOT+'/coque']);
    # ---- 6. export : sans Playwright (branché, il détourne les téléchargements et le logiciel ne les voit plus)
    e=subprocess.Popen([EL,'--no-sandbox','--remote-debugging-port=9335',ROOT+'/coque'],env=ENV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    wait(lambda: [t for t in json.loads(urllib.request.urlopen('http://127.0.0.1:9335/json/list',timeout=1).read()) if t['url'].startswith('http://localhost')],40); time.sleep(3)
    js="(()=>{ const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob(['essai t158'],{type:'text/plain'})); a.download='essai-t158.txt'; document.body.appendChild(a); a.click(); a.remove(); return true })()"
    subprocess.run(['node','/home/claude/tools/cdp-eval.js','9335',js],capture_output=True)
    ck('un export est enregistré sur le disque', wait(lambda: os.path.exists(T+'/dl/essai-t158.txt') and open(T+'/dl/essai-t158.txt').read()=='essai t158',15) is not None)
    e.send_signal(signal.SIGTERM); e.wait(timeout=20); ck('passerelle arrêtée après l\'export', wait(lambda: not port_open(),10) is not None)
print('%d / %d'%(sum(res),len(res))); sys.exit(0 if all(res) else 1)
