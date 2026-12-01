# 4.79.0 (Alpha 1) — journal des erreurs et des gestes ; « Signaler un problème » (fichier de retour) ; parcours d'essai ; carte de départ ; nouvelle version ;
# message sans 3D ; démarrage bloqué ; passerelle (hôte vérifié, /api/maj). Tourne dans la disposition panneaux, celle de l'utilisateur.
import sys, os, json, zipfile, io, time, subprocess, threading, urllib.request, urllib.error, http.server; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'; os.environ['SF_DV']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else ''); ok=ok and bool(c)
READY="window.STAGE && window.RETOURS && window.DEPART && window.FILES && document.querySelector('#loader').style.display==='none'"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1400,860); ev=pg.evaluate; pg.wait_for_function(READY)
    def recharger(): pg.reload(); pg.wait_for_function(READY,timeout=240000); pg.wait_for_timeout(400)
    # ---- A. journal
    chk('journal en place, 3D disponible', ev("!!(window.SFLOG && SFLOG.t0 && Array.isArray(SFLOG.errs) && SFLOG.glOk() && !SFLOG.nogl)"))
    chk('carte de départ absente (réglage des essais)', ev("!document.querySelector('#depart')"))
    n0=ev("SFLOG.errs.length")
    ev("setTimeout(()=>{throw new Error('boum-essai')},0)"); ev("void Promise.reject(new Error('rejet-essai'))"); ev("(()=>{for(let i=0;i<5;i++)console.error('meme-erreur')})()"); pg.wait_for_timeout(400)
    E=ev("SFLOG.errs.slice(%d)"%n0)
    chk('erreur de script notée', any(e['k']=='erreur' and 'boum-essai' in e['m'] for e in E), E)
    chk('promesse rejetée notée', any(e['k']=='promesse' and 'rejet-essai' in e['m'] for e in E), E)
    me=[e for e in E if e['m']=='meme-erreur']; chk('erreurs répétées comptées, pas empilées', len(me)==1 and me[0]['n']==5, E)
    errs.clear()                                                         # ces trois erreurs étaient voulues
    ev("WS.run('keys')"); pg.wait_for_timeout(150); ev("document.querySelector('#modal').style.display='none'")
    pg.click('#rail [data-t="sel"]'); ev("STAGE.toast('avis essai', true)")
    C=ev("SFLOG.crumbs.map(c=>c.x)"); chk('gestes notés : menu, outil, avis', 'menu : keys' in C and 'outil : sel' in C and 'avis ! avis essai' in C, C[-6:])
    # ---- B. signaler un problème
    ev("(()=>{const t=STAGE.LIBALL().find(t=>t.id==='spot'), o=STAGE.defaults(t); o.pos=[0,4,0]; o.name='Spot essai'; STAGE.S.objs.push(o); STAGE.build(o); STAGE.select([o.id]); STAGE.render();})()")
    chk('menu Aide : départ, parcours, signaler', ev("['start','tour','report'].every(k=>WS.C[k] && WS.C[k].l)") )
    ev("WS.run('report')"); pg.wait_for_selector('#rtMsg'); pg.click('#rtMsg'); pg.keyboard.type('Le pont ne se pose pas. hh')
    chk('écrire dans le rapport ne déclenche aucun raccourci', ev("STAGE.S.objs.length===1 && !STAGE.S.objs[0].hidden && document.querySelector('#rtMsg').value.endsWith('hh')"))
    pg.click('[data-rt="voir"]'); pg.wait_for_function("document.querySelector('#modal textarea[readonly]')"); t=ev("document.querySelector('#modal textarea').value")
    chk('« voir ce qu\'il contient » montre le rapport', 'RETOUR STAGEFACTORY' in t and 'Le pont ne se pose pas' in t and 'menu : report' in t and 'boum-essai' in t, t[:300])
    pg.click('[data-rt="retourDlg"]'); pg.wait_for_timeout(250); chk('« revenir » garde le message', ev("document.querySelector('#rtMsg').value").startswith('Le pont ne se pose pas'))
    with pg.expect_download() as dl: pg.click('[data-rt="faire"]')
    f=dl.value; path='/tmp/t184.zip'; f.save_as(path); z=zipfile.ZipFile(path); names=sorted(z.namelist())
    chk('fichier de retour : nom et contenu', f.suggested_filename.startswith('retour-stagefactory-') and f.suggested_filename.endswith('.zip') and names==['projet.sfproj','rapport.json','rapport.txt','vue.png'], (f.suggested_filename, names))
    J=json.loads(z.read('rapport.json')); T=z.read('rapport.txt').decode(); I=J['info']
    chk('rapport.json : version, édition, carte graphique, disposition', J['format']=='stagefactory-retour' and I['logiciel'].startswith('StageFactory 4.') and I['edition']=='Alpha 1' and len(I['carteGraphique'])>3 and I['disposition']=='panneaux', I)
    chk('rapport.json : erreurs, gestes, projet', any('boum-essai' in e['m'] for e in J['erreurs']) and any(c['x']=='menu : report' for c in J['gestes']) and J['projet']['objets']==1 and J['avecProjet'] is True, J['projet'])
    chk('rapport.txt lisible', 'CE QUE DIT LE TESTEUR' in T and 'Le pont ne se pose pas' in T and '1 objet (lumière 1)' in T and 'Le projet est joint' in T, T[:600])
    pz=zipfile.ZipFile(io.BytesIO(z.read('projet.sfproj'))); chk('le projet joint est un .sfproj complet', 'Spot essai' in pz.read('projet.json').decode() and json.loads(pz.read('manifest.json'))['format']=='stagefactory-project')
    chk('image de la vue jointe (PNG)', z.read('vue.png')[:8]==b'\x89PNG\r\n\x1a\n' and len(z.read('vue.png'))>2000)
    pg.wait_for_function("document.querySelector('#modal h1') && document.querySelector('#modal h1').textContent==='Fichier prêt'"); t=ev("document.querySelector('#modal').innerText"); chk('fenêtre « fichier prêt » : dit à qui l\'envoyer', 'personne qui t\'a invité' in t or '@' in t, t[:200])
    pg.click('#modal [data-rt="fermer"]')
    r=ev("RETOURS.fichier({message:'x', projet:false, image:false}).then(async f=>{const z=await STAGE.zipLib(); return Object.keys(z.unzipSync(f.bytes)).sort()})")
    chk('sans projet ni image : deux fichiers', r==['rapport.json','rapport.txt'], r)
    # ---- C. parcours d'essai
    ev("WS.run('tour')"); pg.wait_for_selector('#tour')
    chk('parcours : huit missions, 0 / 8', ev("document.querySelectorAll('#tour .trM').length")==8 and '0 / 8' in ev("document.querySelector('#tour .trH span').textContent"))
    ev("document.querySelector('[data-dom=\"sce\"]').click()"); pg.wait_for_timeout(200); pg.click('#rail [data-t="stage"]'); pg.wait_for_selector('#modal [data-a="sceneok"]'); pg.click('#modal [data-a="sceneok"]')
    pg.wait_for_selector('#tour .vu', timeout=20000); chk('mission 1 : la scène posée est vue par le logiciel', ev("RETOURS.tour.state().r.scene.d===true"))
    pg.click('#tour [data-rt="note"][data-v="ok"]'); pg.click('#trMot'); pg.keyboard.type('facile, hh')
    chk('note et mot gardés, aucun raccourci déclenché', ev("RETOURS.tour.state().r.scene.v==='ok' && RETOURS.tour.state().r.scene.c==='facile, hh' && STAGE.S.objs.every(o=>!o.hidden)") and '1 / 8' in ev("document.querySelector('#tour .trH span').textContent"))
    pg.click('#tour [data-rt="suite"]'); chk('mission suivante', 'Poser un pont' in ev("document.querySelector('#tour h4').textContent"))
    pg.click('#tour [data-rt="note"][data-v="ko"]')
    bx=pg.locator('#tour .trH').bounding_box(); pg.mouse.move(bx['x']+60,bx['y']+12); pg.mouse.down(); pg.mouse.move(bx['x']+260,bx['y']-148,steps=6); pg.mouse.up(); b2=pg.locator('#tour .trH').bounding_box()
    chk('le panneau se déplace', abs(b2['x']-bx['x']-200)<8 and abs(b2['y']-bx['y']+160)<8, (bx,b2))
    pg.click('#tour [data-rt="plier"]'); chk('le panneau se replie', ev("getComputedStyle(document.querySelector('#tour .trB')).display")=='none'); pg.click('#tour [data-rt="plier"]')
    t=ev("RETOURS.donnees({message:''}).then(d=>RETOURS.texte(d))")
    chk('le rapport reprend le parcours', '1. Monter la scène : RÉUSSI · fait (vu par le logiciel)' in t and 'facile, hh' in t and '2. Poser un pont de face : BLOQUÉ' in t, t[t.find('PARCOURS'):][:320])
    pg.click('#tour [data-rt="bilan"]'); chk('« mon retour » ouvre la fenêtre de retour', 'Préparer mon retour' in ev("document.querySelector('#modal h1').textContent") and '2 missions' in ev("document.querySelector('#modal').innerText")); pg.click('#modal [data-rt="fermer"]')
    recharger(); pg.wait_for_selector('#tour', timeout=10000); b3=pg.locator('#tour .trH').bounding_box()
    chk('après rechargement : parcours rouvert, réponses et position gardées', ev("RETOURS.tour.state().r.scene.v==='ok' && RETOURS.tour.state().r.pont.v==='ko' && RETOURS.tour.state().at==='pont'") and abs(b3['x']-b2['x'])<8 and abs(b3['y']-b2['y'])<8, (b2,b3))
    ev("RETOURS.tour.close()"); chk('le parcours se ferme', ev("!document.querySelector('#tour')"))
    # ---- D. carte de départ
    ev("WS.run('start')"); pg.wait_for_selector('#depart')
    chk('carte : trois colonnes, version et édition', ev("document.querySelectorAll('#depart .dpG > div').length")==3 and 'Alpha 1' in ev("document.querySelector('#depart .dpT span').textContent"))
    pg.keyboard.press('Escape'); chk('Échap ferme la carte', ev("!document.querySelector('#depart')"))
    ev("DEPART.show()"); pg.mouse.click(12,300); chk('un clic à côté ferme la carte', ev("!document.querySelector('#depart')"))
    ev("DEPART.show()"); pg.click('#depart [data-dp="cmd"][data-c="keys"]'); pg.wait_for_timeout(250)
    chk('un choix ferme la carte et lance la commande', ev("!document.querySelector('#depart')") and ev("document.querySelector('#modal').style.display")!='none'); ev("document.querySelector('#modal').style.display='none'")
    ev("FILES.record('Projet récent essai', STAGE.projFile().text, 'fichier')"); ev("DEPART.show()")
    chk('les projets récents sont proposés', 'Projet récent essai' in ev("document.querySelector('#depart').innerText")); pg.keyboard.press('Escape')
    ev("APP.store.set('depart', true)"); recharger(); pg.wait_for_selector('#depart', timeout=15000); chk('au démarrage : la carte s\'affiche seule, sur un projet vide', ev("STAGE.S.objs.length")==0)
    pg.uncheck('#dpAuto'); chk('« afficher au démarrage » se décoche', ev("APP.store.get('depart')") is False); pg.click('#depart [data-dp="x"]')
    recharger(); pg.wait_for_timeout(2200); chk('décochée : plus de carte au démarrage', ev("!document.querySelector('#depart')"))
    # ---- nouvelle version et réglages d'alpha.json
    pg.add_init_script("window.SF_MAJ_ESSAI=true")          # la vérification ne se fait que derrière la passerelle locale ; ici on la force
    pg.route('**/alpha.json', lambda r: r.fulfill(body=json.dumps({'nom':'Alpha 1','contact':'retours@exemple.test','testeur':'https://exemple.test/testeur','maj':'https://exemple.test/version.json'}), content_type='application/json'))
    VER={'v':'1.0.0'}; pg.route('**/api/maj', lambda r: r.fulfill(body=json.dumps({'version':VER['v'],'nom':'Alpha 2','url':'https://exemple.test/telecharger','notes':'Corrections.'}), content_type='application/json'))
    recharger(); pg.wait_for_timeout(4000); chk('version plus ancienne en ligne : rien n\'est annoncé', ev("!document.querySelector('#majPill') && !DEPART.maj"))
    VER['v']='99.0.0'; recharger(); pg.wait_for_selector('#majPill', timeout=15000); chk('nouvelle version annoncée dans la barre d\'état', '99.0.0' in ev("document.querySelector('#majPill').textContent"))
    pg.click('#majPill'); pg.wait_for_selector('#depart'); chk('… et dans la carte, avec le lien', 'Nouvelle version disponible : 99.0.0 (Alpha 2)' in ev("document.querySelector('#depart').innerText") and ev("document.querySelector('#depart .dpS a').href")=='https://exemple.test/telecharger'); pg.keyboard.press('Escape')
    ev("WS.run('report')"); pg.wait_for_selector('#rtMsg'); chk('le rapport nomme le destinataire d\'alpha.json', 'retours@exemple.test' in ev("document.querySelector('#modal').innerText")); pg.click('#modal [data-rt="fermer"]')
    chk('comparaison des versions', ev("DEPART.plus('4.80.0','4.79.9') && !DEPART.plus('4.79.0','4.79.0') && !DEPART.plus('4.9.0','4.10.0') && DEPART.plus('5.0.0','4.99.99')"))
    ev("WS.run('about')"); chk('À propos : édition, licences et marques', 'Alpha 1' in ev("document.querySelector('#modal h1').textContent") and 'NDI®' in ev("document.querySelector('#modal').textContent") and ev("!!document.querySelector('#modal a[href=\"licences.txt\"]')")); ev("document.querySelector('#modal').style.display='none'")
    chk('aucune erreur', not errs, errs[:4]); b.close()
    # ---- E. pas de 3D : un message, pas une page vide
    os.environ['SF_INIT']='window.SF_NOGL_TEST=true'; b,pg,errs=open_app(p,1100,700); del os.environ['SF_INIT']
    chk('sans WebGL 2 : message clair en plein écran', pg.evaluate("(()=>{const d=document.querySelector('#sfNoGl'); return !!d && d.getBoundingClientRect().width>=1000 && /ne peut pas afficher la 3D/.test(d.innerText) && /accélération graphique/.test(d.innerText) && SFLOG.nogl})()")); b.close()
    # ---- F. le logiciel ne démarre pas (un fichier abîmé) : on le dit
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1100,'height':700}); pg.route('**/*',route)
    pg.route('**/stage.js', lambda r: r.fulfill(body='ceci n est ( pas du javascript', content_type='application/javascript')); pg.goto(BASE+'index.html')
    try: pg.wait_for_selector('#sfLent', timeout=40000); t=pg.evaluate("document.querySelector('#sfLent').innerText"); chk('démarrage bloqué : bandeau avec l\'erreur et « Recharger »', 'ne démarre pas' in t and 'Recharger' in t and pg.evaluate("SFLOG.errs.length>0 && SFLOG.bloque"), t)
    except Exception as e: chk('démarrage bloqué : bandeau', False, str(e)[:200])
    b.close()
# ---- G. passerelle (version fabriquée) : hôte vérifié, /api/maj
D='/home/claude/local/dist/StageFactory'
if os.path.isfile(D+'/app/journal.js') and 'HOTE_OK' in open(D+'/serveur.js',encoding='utf-8').read():
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            d=json.dumps({'version':'99.1.0','nom':'Essai','url':'https://exemple.test/x','notes':'n'}).encode(); self.send_response(200); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(d)
        def log_message(self,*a): pass
    srv=http.server.HTTPServer(('127.0.0.1',8798),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
    aj=D+'/app/alpha.json'; old=open(aj,encoding='utf-8').read(); open(aj,'w',encoding='utf-8').write(json.dumps({'nom':'Alpha 1','maj':'http://127.0.0.1:8798/version.json'}))
    env=dict(os.environ,APPDATA='/tmp/appdata184',PORT='8797',ARTNET_PORT='16472',SACN_PORT='15580',SF_DATA='off'); g=subprocess.Popen(['node',D+'/serveur.js','--no-open'],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT); time.sleep(1.8)
    def get(path,host=None):
        rq=urllib.request.Request('http://127.0.0.1:8797'+path, headers={'Host':host} if host else {})
        try:
            r=urllib.request.urlopen(rq,timeout=10); return r.status, r.read().decode('utf-8','replace')
        except urllib.error.HTTPError as e: return e.code, e.read().decode('utf-8','replace')
        except Exception as e: return 0, str(e)
    try:
        chk('passerelle : répond à localhost et à 127.0.0.1', get('/__onex','localhost:8797')[0]==200 and get('/__onex')[0]==200, get('/__onex'))
        chk('passerelle : refuse un autre nom d\'hôte', get('/__onex','mechant.exemple:8797')[0]==403 and get('/index.html','192.168.1.5:8797')[0]==403)
        s,t=get('/api/maj'); chk('passerelle : /api/maj lit l\'adresse d\'alpha.json', s==200 and json.loads(t).get('version')=='99.1.0', (s,t[:200]))
        chk('passerelle : sert journal.js, alpha.json, licences.txt', get('/journal.js')[0]==200 and get('/licences.txt')[0]==200)
    finally:
        g.terminate(); open(aj,'w',encoding='utf-8').write(old); srv.shutdown()
else: print('(passerelle : version fabriquée absente ou ancienne — partie sautée, lancer local/build.sh)')
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
