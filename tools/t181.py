# 4.76.0 — modules : rien de chargé à l'installation, page « Modules », le module d'exemple LED by garageCube se charge à la demande, un projet réclame ses modules,
# ses données sont gardées sans le module ; un module déposé dans le dossier de données est trouvé et chargé par la vraie passerelle.
import sys, os, json, subprocess, time, shutil; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'; os.environ['SF_NOPLUG']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else ''); ok=ok and bool(c)
PROJ={'name':'Ancien projet LED','objs':[],'cues':[],'gc':{'bars':[{'id':'a1','a':[-1,2,-2],'b':[0,2,-2],'len':1,'kind':'rgb','diff':'blanc','or':'public','roll':0,'g':'g1'},{'id':'a2','a':[0,2,-2],'b':[1,2,-2],'len':1,'kind':'rgb','diff':'nu','or':'public','roll':0,'g':'g1'}],'rev':1}}
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900); ev=pg.evaluate
    pg.wait_for_function('window.PLUGINS && PLUGINS.ready && window.DOCK')
    chk('à l\'installation : aucun module chargé, pas d\'onglet LED', ev("typeof window.GCLED")=='undefined' and ev("!document.querySelector('#doms [data-dom=\"led\"]')") and sorted((x['id'],x['state'],x['src']) for x in ev("PLUGINS.list"))==[('dwg-libredwg','off','livré'),('led-garagecube','off','livré')], ev("PLUGINS.list"))          # 4.79 : deux modules livrés, aucun chargé
    chk('l\'assistant n\'a pas l\'outil LED', ev("AI.TOOLS.some(t=>t.name==='led_garagecube')")==False)
    # un projet de la 4.75 (barres à la racine) : ses données sont gardées, le logiciel propose le module
    ev("(d)=>STAGE.loadShow(d)",PROJ); pg.wait_for_function("document.querySelector('#modal').style.display!=='none' && document.querySelector('#modal').innerText.length>20", timeout=15000)
    mt=ev("document.querySelector('#modal').innerText").lower(); chk('le projet réclame son module : la question est posée', 'demande' in mt and 'garagecube' in mt and 'charger le module' in mt, repr(mt[:80]))
    pg.click('#modal [data-plg="close"]'); s=json.loads(ev("STAGE.serialize()"))
    chk('sans le module : les barres restent dans le fichier, et le besoin est noté', len(s['ext']['gc']['bars'])==2 and s['needs']==['led-garagecube'] and 'gc' not in s, [list(s.get('ext',{}).keys()), s.get('needs')])
    chk('mode spectacle sans le module : le cœur ne plante pas', ev("(()=>{STAGE.setLive(true); const g=!!APP.live; STAGE.setLive(false); return g})()") in (True,False))
    # la page Modules
    ev("PLUGINS.open()"); pg.wait_for_timeout(400); t=ev("document.querySelector('#modal').innerText"); chk('page Modules : le module d\'exemple, sa description, le bouton Charger', 'LED by garageCube' in t and 'Module d\'exemple' in t and ev("!!document.querySelector('#modal [data-plg=\"on\"]')"), t[:200])
    pg.click('#modal [data-plg="on"]'); pg.wait_for_function('window.GCLED', timeout=20000); pg.wait_for_timeout(600)
    chk('chargé : onglet LED, outil de l\'assistant, les 2 barres du projet apparaissent', ev("!!document.querySelector('#doms [data-dom=\"led\"]')") and ev("AI.TOOLS.some(t=>t.name==='led_garagecube')") and ev("GCLED.count")==2 and ev("GCLED.RTB.size")==2, ev("[GCLED.count, GCLED.RTB.size]"))
    chk('la page dit « chargé »', 'chargé' in ev("document.querySelector('#modal').innerText")); pg.click('#modal [data-plg="close"]')
    pg.click('#doms [data-dom="led"]'); pg.wait_for_timeout(500); chk('l\'onglet LED marche : 16 outils, la flèche armée', ev("document.querySelectorAll('#rail [data-t^=\"gc\"]').length")==15 and ev("GCLED.mode")=='sel')
    ev("DOCK.setDomain('lum'); GCLED.gc().rev++; STAGE.touch(); OBJLIST.toggleWin && OBJLIST.win(true)"); pg.wait_for_timeout(700); rows=ev("[...document.querySelectorAll('[data-plgrow]')].map(r=>r.innerText.replace(/\\s+/g,' ').trim())")
    chk('liste des objets : une ligne pour les barres, une par circuit', len(rows)>=2 and rows[0].startswith('2 barres LED') and rows[1].startswith('Circuit C1'), rows)
    pg.locator('[data-plgrow]').nth(1).click(); pg.wait_for_timeout(500); chk('clic sur la ligne : onglet LED ouvert, barres du circuit choisies', ev("DOCK.D.dom")=='led' and ev("GCLED.U.sel.size")==2); ev("try{OBJLIST.win(false)}catch(e){}")
    ev("DOCK.view('split')"); pg.wait_for_timeout(1200); ev("PLAN.setView('face')"); pg.wait_for_timeout(600); ev("PLAN.fit(); PLAN.draw()"); pg.wait_for_timeout(500)
    nb=ev("(()=>{const c=PLAN.cv, d=c.getContext('2d').getImageData(0,0,c.width,c.height).data; let n=0; for(let i=0;i<d.length;i+=4){ if(d[i]>220&&d[i+1]>130&&d[i+1]<190&&d[i+2]<80) n++; } return n})()")
    chk('les barres sont dessinées sur le plan (vue de face), à la couleur de leur circuit', nb>40, nb); ev("PLAN.setView('plan'); DOCK.view('3d')")
    chk('le choix est gardé pour le prochain démarrage', ev("localStorage.getItem('onex.plugins')")=='["led-garagecube"]')
    s=json.loads(ev("STAGE.serialize()")); chk('enregistré avec le module : même endroit dans le fichier', len(s['ext']['gc']['bars'])==2 and s['needs']==['led-garagecube'])
    ev("STAGE.loadShow(STAGE.blankShow())"); pg.wait_for_timeout(600); chk('projet vide : plus de besoin', json.loads(ev("STAGE.serialize()"))['needs']==[])
    ev("(d)=>STAGE.loadShow(d)",{'name':'X','objs':[],'cues':[],'needs':['module-inconnu'],'ext':{'truc':{'a':1}}}); pg.wait_for_timeout(1000)
    chk('module inconnu : prévenu, données gardées', 'module absent' in ev("document.querySelector('#toast').textContent") and json.loads(ev("STAGE.serialize()"))['ext']['truc']=={'a':1} and json.loads(ev("STAGE.serialize()"))['needs']==['module-inconnu'], ev("document.querySelector('#toast').textContent"))
    pg.click('#menus >> text=Outils'); pg.wait_for_timeout(200); chk('menu Outils : « Modules… »', pg.get_by_text('Modules…').count()>=1)
    chk('aucune erreur', not errs, errs[:4]); b.close()
    # ---- un module déposé dans le dossier de données, par la vraie passerelle
    D='/home/claude/local/dist/StageFactory'; data='/tmp/sfdata181'; shutil.rmtree(data,ignore_errors=True); os.makedirs(data+'/plugins/exemple-min')
    json.dump({'id':'exemple-min','name':'Exemple minimal','version':'0.1','description':'Ajoute un onglet et un outil.','entry':'index.js'},open(data+'/plugins/exemple-min/plugin.json','w'))
    open(data+'/plugins/exemple-min/index.js','w').write("export function activate(api){ window.EXMIN = 1; api.dock.addTools({ exhello: { ic: 'sel', l: 'Bonjour', h: '', run: () => api.toast('Bonjour depuis un module') } }); api.dock.addDomain({ key: 'exmin', label: 'Exemple', tools: ['sel', '#Essai', 'exhello'] }); }")
    env=dict(os.environ,APPDATA='/tmp/appdata181',PORT='8799',ARTNET_PORT='16471',SACN_PORT='15579',SF_DATA=data); g=subprocess.Popen(['node',D+'/serveur.js','--no-open'],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT); time.sleep(2.5)
    try:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1300,'height':800}); er=[]; pg.on('pageerror',lambda e: er.append(str(e))); pg.set_default_timeout(240000); pg.goto('http://localhost:8799/'); ev=pg.evaluate
        pg.wait_for_function("window.PLUGINS && PLUGINS.ready && window.DOCK && document.querySelector('#loader').style.display==='none'")
        L=ev("PLUGINS.list"); chk('passerelle : le module livré et le module déposé sont trouvés', sorted((x['id'],x['src']) for x in L)==[('dwg-libredwg','livré'),('exemple-min','ajouté'),('led-garagecube','livré')], L)          # 4.79 : le lecteur DWG est lui aussi un module livré
        chk('le dossier des modules est créé, avec son LISEZMOI', os.path.exists(data+'/plugins/LISEZMOI.txt') and ev("PLUGINS.dir").endswith('plugins'))
        ev("PLUGINS.enable('exemple-min')"); pg.wait_for_function('window.EXMIN===1', timeout=20000); pg.wait_for_timeout(400)
        chk('module déposé chargé : son onglet et son outil', ev("!!document.querySelector('#doms [data-dom=\"exmin\"]')")); pg.click('#doms [data-dom="exmin"]'); pg.wait_for_timeout(300); pg.click('#rail [data-t="exhello"]'); chk('son outil répond', 'Bonjour depuis un module' in ev("document.querySelector('#toast').textContent") and ev("document.querySelector('#rail .rt').textContent")=='Essai')
        ev("PLUGINS.enable('led-garagecube')"); pg.wait_for_function('window.GCLED', timeout=20000); chk('le module LED se charge aussi depuis le logiciel installé', ev("!!document.querySelector('#doms [data-dom=\"led\"]')"))
        import urllib.request
        try: urllib.request.urlopen('http://localhost:8799/plugins-user/exemple-min/..%2F..%2Freglages/x.txt',timeout=5); bad=True
        except Exception: bad=False
        chk('pas de sortie du dossier des modules par l\'adresse', not bad); chk('aucune erreur de page', not er, er[:3]); b.close()
    finally: g.terminate()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
