# 4.91.0 — Benjamin, 4.12.2026, 20 h 01 : « possible d'exporter directement un fichier que Titan Avolites peut lire ? », puis « fais 1 2 et 3 ».
# Titan ne lit pas de fichier de patch : StageFactory patche la console par son API web (port 4430), relayée par la passerelle.
# ICI : une FAUSSE console, écrite d'après la documentation d'Avolites (api.avolites.com, wiki avosupport.de). Cet essai prouve que le logiciel envoie ce que la documentation décrit,
# dans l'ordre, et qu'il dit vrai sur ce qui s'est passé. Il ne prouve PAS qu'un vrai Titan accepte ces appels.
#  1. la passerelle ne relaie que vers une console (IP en chiffres, chemin /titan/) ;  2. la fenêtre : personnalité lue dans le .d4 (nom de mode EXACT), modèle sans personnalité « à désigner » ;
#  3. tester la connexion ;  4. désigner une personnalité dans la bibliothèque Titan ;  5. essayer sur un appareil, puis envoyer les autres (pas de doublon) ; vérification par comptage ;
#  6. appareil importé avant la 4.91 (sans noms de modes exacts) : relu dans le fichier .d4 ;  7. personnalité refusée : on s'arrête au premier ;  8. numéro refusé : dit ;  9. console éteinte : dit.
import sys, os, json, time, subprocess, threading, urllib.parse
sys.path.insert(0,'/home/claude/tools')
from http.server import BaseHTTPRequestHandler, HTTPServer
from playwright.sync_api import sync_playwright
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, str(info)[:900] if not c else '', flush=True); ok=ok and bool(c)
PORT=8811; TP=8812; GW=os.environ.get('SF_GW','/home/claude/local/dist/StageFactory/serveur.js'); LIBD='/tmp/titanlib210'
os.system('rm -rf %s /tmp/appdata210; mkdir -p %s'%(LIBD,LIBD))
D4=lambda co,nm,modes:'<?xml version="1.0" encoding="utf-8"?>\n<Fixture Name="%s" Company="%s"><Control><Attribute ID="Dimmer" Size="1"/><Attribute ID="Pan" Size="2"/><Attribute ID="Tilt" Size="2"/></Control>%s</Fixture>'%(nm,co,''.join('<Mode Name="%s" Channels="%d"><Include>%s</Include></Mode>'%(mn,ch,inc) for mn,ch,inc in modes))
open(LIBD+'/Acme_TestSpot.d4','w').write(D4('Acme','TestSpot',[('Standard, 6 DMX',6,'<Attribute ID="Pan" ChannelOffset="1,2"/><Attribute ID="Tilt" ChannelOffset="3,4"/><Attribute ID="Dimmer" ChannelOffset="5"/>'),('Extended, 8 DMX',8,'<Attribute ID="Pan" ChannelOffset="1,2"/><Attribute ID="Tilt" ChannelOffset="3,4"/><Attribute ID="Dimmer" ChannelOffset="5"/>')]))
open(LIBD+'/Generic_Dimmer.d4','w').write(D4('Generic','Dimmer',[('1 DMX',1,'<Attribute ID="Dimmer" ChannelOffset="1"/>')]))
open(LIBD+'/Generic_RGB Par.d4','w').write(D4('Generic','RGB Par',[('3 DMX',3,'<Attribute ID="Dimmer" ChannelOffset="1"/>'),('5 DMX',5,'<Attribute ID="Dimmer" ChannelOffset="1"/>')]))
KNOWN={('Acme','TestSpot','Standard, 6 DMX'),('Acme','TestSpot','Extended, 8 DMX'),('Generic','Dimmer','1 DMX'),('Generic','RGB Par','3 DMX'),('Generic','RGB Par','5 DMX')}
# la réponse EXACTE reçue par Benjamin le 5.12.2026 (Titan Go 19.2 pas lancé ou pas fini de démarrer) : le service web répond, le moteur Titan non
MOTEUR=json.dumps({'type':'https://api.avolites.com','title':'Titan is unavailable.','status':500,'detail':'We were unable to connect to the Titan engine at this time, please check that the lighting console has started and is running correctly.'})
TI={'fx':[],'addr':None,'un':None,'calls':[],'mode':'ok','next':2000}
class H(BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def out(s,code,body,ct='application/json'):
        d=body.encode() if isinstance(body,str) else body; s.send_response(code); s.send_header('content-type',ct); s.send_header('content-length',str(len(d))); s.end_headers(); s.wfile.write(d)
    def do_GET(s):
        u=urllib.parse.urlsplit(s.path); q=dict(urllib.parse.parse_qsl(u.query,keep_blank_values=True)); s.server.ti['calls'].append(['GET',u.path,q])
        if s.server.ti['mode']=='moteur': return s.out(500,MOTEUR)
        if u.path=='/titan/get/System/SoftwareVersion': return s.out(200,'"18.1.2"')
        if u.path=='/titan/handles/Fixtures': return s.out(200,json.dumps([{'titanId':f['id'],'type':'fixtureHandle','userNumber':f['un'],'legend':f['nm']} for f in s.server.ti['fx']]))
        if u.path=='/titan/script/2/Patch/SetCurrentDmxAssignment':
            a=q.get('address',''); 
            if not a or '.' not in a: return s.out(500,json.dumps({'error':'Cannot parse DmxAssignment'}))
            s.server.ti['addr']=a; return s.out(200,'')
        if u.path=='/titan/script/2/Fixtures/PatchFixturesToVacantHandles':
            k=(q.get('fixtureManufacturer'),q.get('fixtureName'),q.get('fixtureMode'))
            if q.get('group')!='Fixtures' or k not in KNOWN or s.server.ti['mode']=='refus': return s.out(500,json.dumps({'error':'Personality not found: %s / %s / %s'%k}))
            s.server.ti['next']+=1; s.server.ti['fx'].append({'id':s.server.ti['next'],'un':s.server.ti['un'],'addr':s.server.ti['addr'],'k':k,'nm':k[1],'qty':q.get('currentFixtureQuantity'),'sp':q.get('currentDmxSpacing')}); s.server.ti['un']=None; s.server.ti['addr']=None; return s.out(200,'')
        s.out(404,json.dumps({'error':'unknown'}))
    def do_POST(s):
        b=s.rfile.read(int(s.headers.get('content-length',0))).decode(); s.server.ti['calls'].append(['POST',s.path,b])
        if s.server.ti['mode']=='moteur': return s.out(500,MOTEUR)
        if s.path=='/titan/set/2/Patch/CurrentUserNumber':
            if s.server.ti['mode']=='nonum': return s.out(400,json.dumps({'error':'Cannot convert value to AcwUserNumber'}))
            s.server.ti['un']=b; return s.out(200,'')
        s.out(404,json.dumps({'error':'unknown'}))
srv=HTTPServer(('127.0.0.1',TP),H); srv.ti=TI; threading.Thread(target=srv.serve_forever,daemon=True).start()
TP2=8813; TI2={'fx':[],'addr':None,'un':None,'calls':[],'mode':'ok','next':5000}          # l'API propre de Titan Go (port 4431), lancée plus bas, quand on « l'active »
WD='/tmp/titanavo210'; PROCS='/tmp/titanprocs210.txt'; SVC=WD+'/WebAPI/19.2.104.5/WebAPIService.dll.config'; GOC=WD+'/Titan Go/Titan Go.dll.config'
os.system('rm -rf %s; mkdir -p "%s/WebAPI/19.2.104.5" "%s/Titan Go" "%s/Autre"'%(WD,WD,WD,WD)); open(PROCS,'w').write('explorer.exe,WebAPIService.exe')
CFG=lambda en,port,pre=None:'<?xml version="1.0" encoding="utf-8"?>\n<configuration><appSettings>\n<add key="webapi.enabled" value="%s" />\n<add key="webapi.port" value="%s" />\n%s</appSettings></configuration>'%(en,port,'<add key="webapi.pre19Compatibility" value="%s" />\n'%pre if pre else '')
open(SVC,'w').write(CFG('true','4430','false')); open(GOC,'w').write(CFG('false','4431')); open(WD+'/Autre/Sans rapport.dll.config','w').write('<configuration><appSettings><add key="autre" value="1" /></appSettings></configuration>')
env=dict(os.environ,TITAN_AVO_DIR=WD,TITAN_DIAG_PROCS='@'+PROCS,TITAN_PORT_4431=str(TP2),APPDATA='/tmp/appdata210',PORT=str(PORT),ARTNET_PORT='16510',SACN_PORT='15610',TITAN_LIB=LIBD,TITAN_PORT=str(TP))
g=subprocess.Popen(['node',GW,'--no-open'],env=env,stdout=open('/tmp/t210.log','w'),stderr=subprocess.STDOUT); time.sleep(2.5)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1400,'height':900}); pg.set_default_timeout(120000); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e))); pg.goto('http://localhost:%d/'%PORT); pg.wait_for_function("window.STAGE && window.AI && window.TITAN && document.querySelector('#loader').style.display==='none'"); ev=pg.evaluate
    CALL="(b)=>fetch('/api/titan/call',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}).then(r=>r.json())"
    # ---- 1. la passerelle
    j=ev(CALL,{'host':'exemple.test','calls':[{'path':'/titan/get/System/SoftwareVersion'}]}); chk('passerelle : un nom de machine est refusé (IP en chiffres ou localhost seulement), rien ne part', 'adresse IP' in (j.get('error') or '') and not TI['calls'], j)
    j=ev(CALL,{'host':'127.0.0.1','calls':[{'path':'/autre/chose'},{'path':'/titan/get/System/SoftwareVersion'}]}); chk('passerelle : un chemin hors /titan/ est refusé, le suivant passe', j['results'][0].get('err')=='chemin refusé' and j['results'][1]['status']==200 and '18.1.2' in j['results'][1]['body'] and len(TI['calls'])==1, j)
    j=ev(CALL,{'host':'10.239.208.284','calls':[{'path':'/titan/get/System/SoftwareVersion'}]}); chk('passerelle : « 10.239.208.284 » (la faute de frappe de Benjamin) → le nombre trop grand est nommé', '284' in (j.get('error') or '') and '0 à 255' in j['error'], j)
    TI['calls'].clear()
    # ---- le projet : 3 lyres importées de Titan (2 patchées en « Standard », 1 sans adresse), 1 projecteur générique patché
    ev("AI.run('new_project',{name:'Patch Titan',plein_air:true})"); pg.wait_for_timeout(400)
    r=ev("AI.run('titan_import',{files:['Acme_TestSpot.d4']})"); tid=ev("STAGE.S.lib.find(t=>t.d4==='Acme_TestSpot.d4').id"); chk('(repère : la personnalité importée de la bibliothèque Titan garde son identité exacte)', ev("(id)=>{const t=STAGE.S.lib.find(q=>q.id===id);return [t.tco,t.tnm,t.tmodes,t.modes.map(m=>m[0])]}",tid)==['Acme','TestSpot',['Standard, 6 DMX','Extended, 8 DMX'],['Standard','Extended']], r)
    ev("(id)=>AI.run('add_objects',{items:[{type:id,x:-2,y:5,z:-2,name:'Lyre A'},{type:id,x:0,y:5,z:-2,name:'Lyre B'},{type:id,x:2,y:5,z:-2,name:'Lyre C'},{type:'par-zoom',x:0,y:5,z:-4,name:'Face'}]})",tid); pg.wait_for_timeout(900)
    ev("(()=>{const L=STAGE.S.objs.filter(o=>STAGE.typeOf(o).cat==='lum').sort((a,b)=>a.n-b.n);L[0].uni=1;L[0].addr=1;L[1].uni=2;L[1].addr=101;L[1].mode=1;L[2].addr=0;L[3].uni=1;L[3].addr=50;STAGE.touch&&STAGE.touch()})()")
    NS=ev("STAGE.S.objs.filter(o=>STAGE.typeOf(o).cat==='lum').sort((a,b)=>a.n-b.n).map(o=>o.n)"); pch=ev("STAGE.modeCh(STAGE.S.objs.find(o=>o.name==='Face'))")
    # ---- 2. la fenêtre
    ev("STAGE.runAct&&0; APP.acts ? 0 : 0"); ev("TITAN.open()"); pg.wait_for_function("!!document.querySelector('#tiWin')"); pg.wait_for_timeout(400); txt=ev("document.querySelector('#modal').innerText")
    rowsM=ev("[...document.querySelectorAll('#tiWin table')[0].querySelectorAll('tr')].slice(1).map(r=>r.innerText.replace(/\\s+/g,' ').trim())")
    chk('fenêtre : dit qu\'elle n\'a jamais été essayée sur une vraie console, et conseille l\'essai sur un appareil', 'jamais essayé sur une vraie console' in txt and 'sauvegarde ton show' in txt.lower() and 'Essayer sur le premier appareil' in txt, txt[:400])
    chk('modèles : la lyre porte le nom de mode EXACT de Titan (« Standard, 6 DMX », pas « Standard »), lu dans le .d4', any('Acme / TestSpot / Standard, 6 DMX' in r for r in rowsM) and any('Acme / TestSpot / Extended, 8 DMX' in r for r in rowsM), rowsM)
    chk('… le projecteur générique est « à désigner » : rien n\'est deviné', any('à désigner' in r and 'Désigner…' in r for r in rowsM) and len(rowsM)==3, rowsM)
    tc=ev("document.querySelector('#modal').textContent"); chk('appareils : 2 prêts, 1 sans personnalité, 1 sans adresse', '2 prêts' in tc and '1 sans personnalité' in tc and '1 sans adresse' in tc and 'Envoyer 2 appareils' in tc, tc[-600:])
    chk('rien n\'est parti vers la console à l\'ouverture', TI['calls']==[], TI['calls'])
    # ---- 3. tester la connexion
    pg.fill('#tiHost','127.0.0.1'); pg.click('[data-ti=test]'); pg.wait_for_function("document.querySelector('#tiVer').textContent.length>3")
    chk('« Tester la connexion » : la version donnée par la console s\'affiche', 'Titan répond · version 18.1.2' in ev("document.querySelector('#tiVer').textContent") and TI['calls']==[['GET','/titan/get/System/SoftwareVersion',{}]], [ev("document.querySelector('#tiVer').textContent"),TI['calls']])
    # ---- 4. désigner la personnalité du projecteur générique
    pg.click('#tiWin [data-ti=pick].on'); pg.wait_for_function("!!document.querySelector('#tiQ') && !!document.querySelector('#tiList')"); pg.wait_for_timeout(500)
    pg.fill('#tiQ','generic'); pg.wait_for_timeout(300); L=ev("[...document.querySelectorAll('#tiList .tirow')].map(r=>r.innerText.replace(/\\s+/g,' ').trim())")
    chk('recherche dans la bibliothèque Titan de l\'ordinateur : les fichiers qui contiennent le mot', len(L)==2 and any('Dimmer' in x for x in L) and any('RGB Par' in x for x in L), L)
    pg.fill('#tiQ','generic rgb'); pg.wait_for_timeout(300); pg.click('#tiList [data-ti=pf]'); pg.wait_for_function("document.querySelectorAll('#modal [data-ti=pm]').length===2"); mm=ev("[...document.querySelectorAll('#modal .tirow')].map(r=>r.innerText.replace(/\\s+/g,' ').trim())")
    chk('le fichier choisi montre ses modes, avec leur nombre de canaux comparé à celui du projet (%s)'%pch, 'Generic — RGB Par' in ev("document.querySelector('#modal').innerText") and '3 DMX' in mm[0] and '5 DMX' in mm[1] and all(('même nombre' in x) or ('pas le même nombre' in x) for x in mm), mm)
    pg.click('#modal [data-ti=pm][data-i="1"]'); pg.wait_for_function("!!document.querySelector('#tiWin')"); rowsM=ev("[...document.querySelectorAll('#tiWin table')[0].querySelectorAll('tr')].slice(1).map(r=>r.innerText.replace(/\\s+/g,' ').trim())")
    chk('désigné : le modèle porte sa personnalité Titan ; si le nombre de canaux diffère, c\'est écrit', any('Generic / RGB Par / 5 DMX' in r for r in rowsM) and (pch==5 or any('Pas le même nombre de canaux' in r for r in rowsM)) and 'Envoyer 3 appareils' in ev("document.querySelector('#modal').innerText"), rowsM)
    chk('… et le choix est gardé sur ce poste', 'RGB Par' in ev("localStorage.getItem('onex.titanMap')||''"))
    # ---- 5. essai sur un appareil, puis les autres
    TI['calls'].clear(); pg.click('[data-ti=one]'); pg.wait_for_function("!!document.querySelector('#tiSum')"); sm=ev("document.querySelector('#tiSum').textContent")
    seq=[(c[0],c[1]) for c in TI['calls']]
    chk('essai sur le premier : comptage, adresse, numéro, patch, comptage — dans cet ordre, et rien d\'autre', seq==[('GET','/titan/handles/Fixtures'),('GET','/titan/script/2/Patch/SetCurrentDmxAssignment'),('POST','/titan/set/2/Patch/CurrentUserNumber'),('GET','/titan/script/2/Fixtures/PatchFixturesToVacantHandles'),('GET','/titan/handles/Fixtures')], seq)
    f0=TI['fx'][0] if TI['fx'] else {}
    chk('… la console a reçu la lyre A : ligne 1 canal 1, son numéro, fabricant / nom / mode exacts, quantité 1, espacement 6', len(TI['fx'])==1 and f0['addr']=='1.1' and f0['un']==str(NS[0]) and f0['k']==('Acme','TestSpot','Standard, 6 DMX') and f0['qty']=='1' and f0['sp']=='6', TI['fx'])
    chk('… bilan vérifié par comptage : « Titan compte bien 1 appareil de plus »', '1 appareil accepté' in sm and 'Vérifié : Titan compte bien 1 appareil de plus' in sm, sm)
    txt=ev("document.querySelector('#modal').textContent"); chk('… l\'appareil est marqué envoyé, le bouton propose « les 2 autres », le journal est là', '1 déjà envoyé' in txt and 'Envoyer les 2 autres' in txt and 'PatchFixturesToVacantHandles' in ev("document.querySelector('#tiLog').textContent") and ev("document.querySelector('[data-ti=one]').disabled"), ['1 déjà envoyé' in txt,'Envoyer les 2 autres' in txt,ev("document.querySelector('[data-ti=one]').disabled"),[l for l in txt.split('\n') if 'ppareils (' in l]])
    try: pg.screenshot(path='/tmp/rep/titan.png')
    except Exception: pass
    pg.click('[data-ti=all]'); pg.wait_for_function("document.querySelector('#tiSum') && document.querySelector('#tiSum').textContent.includes('2 appareils acceptés')"); sm=ev("document.querySelector('#tiSum').textContent")
    chk('envoyer les autres : pas de doublon, 3 appareils en tout dans la console', len(TI['fx'])==3 and [f['addr'] for f in TI['fx']]==['1.1','2.101','1.50'] and [f['un'] for f in TI['fx']]==[str(NS[0]),str(NS[1]),str(NS[3])], TI['fx'])
    chk('… la lyre B en mode « Extended, 8 DMX » (espacement 8), le générique en « Generic / RGB Par / 5 DMX »', TI['fx'][1]['k']==('Acme','TestSpot','Extended, 8 DMX') and TI['fx'][1]['sp']=='8' and TI['fx'][2]['k']==('Generic','RGB Par','5 DMX') and TI['fx'][2]['sp']=='5', TI['fx'][1:])
    chk('… bilan : 2 acceptés, vérifié par comptage ; la lyre sans adresse est restée ici', 'Vérifié : Titan compte bien 2 appareils de plus' in sm and len([f for f in TI['fx'] if f['un']==str(NS[2])])==0, sm)
    pg.click('#modal [data-a=close]'); pg.wait_for_timeout(200)
    # ---- 6. appareil importé avant la 4.91 : pas de noms de modes exacts dans le projet → relus dans le fichier .d4
    ev("(id)=>{const t=STAGE.S.lib.find(q=>q.id===id);delete t.tco;delete t.tnm;delete t.tmodes}",tid); TI['fx'].clear(); ev("TITAN.T.d4c={};TITAN.open()"); pg.wait_for_function("!!document.querySelector('#tiWin')"); pg.wait_for_function("document.querySelector('#modal').innerText.includes('Standard, 6 DMX')",timeout=20000)
    chk('projet d\'avant la 4.91 : l\'identité Titan est relue dans la bibliothèque (nom de mode exact retrouvé)', 'Acme / TestSpot / Standard, 6 DMX' in ev("document.querySelector('#modal').innerText"))
    # ---- 7. la console refuse la personnalité : on s'arrête au premier
    TI['mode']='refus'; TI['calls'].clear(); pg.click('[data-ti=all]'); pg.wait_for_function("!!document.querySelector('#tiSum')"); sm=ev("document.querySelector('#tiSum').textContent"); npatch=len([c for c in TI['calls'] if 'PatchFixturesToVacantHandles' in c[1]])
    chk('refus du premier appareil : arrêt, un seul essai de patch, rien d\'accepté, c\'est dit', npatch==1 and not TI['fx'] and 'Arrêté' in sm and '0 appareil accepté' in sm and '1 refusé' in sm, [npatch,sm])
    chk('… le motif donné par la console est dans le journal', 'Personality not found' in ev("document.querySelector('#tiLog').textContent"))
    # ---- 8. la console refuse le réglage du numéro : les appareils passent, et c'est dit
    TI['mode']='nonum'; TI['un']=None; pg.click('#modal [data-a=close]'); ev("TITAN.open()"); pg.wait_for_function("!!document.querySelector('#tiWin')"); pg.wait_for_timeout(300); pg.click('[data-ti=all]'); pg.wait_for_function("document.querySelector('#tiSum') && document.querySelector('#tiSum').textContent.includes('acceptés')"); sm=ev("document.querySelector('#tiSum').textContent")
    chk('numéro refusé par la console : les 3 appareils sont patchés quand même, et le bilan dit que Titan a numéroté lui-même', len(TI['fx'])==3 and all(f['un'] is None for f in TI['fx']) and 'numéros n\'ont pas été pris' in sm, sm)
    # ---- 8 bis. le service web d'Avolites répond, mais Titan n'est pas lancé (le cas réel de Benjamin)
    TI['mode']='moteur'; TI['fx'].clear(); pg.click('#modal [data-a=close]'); ev("TITAN.open()"); pg.wait_for_function("!!document.querySelector('#tiWin')"); pg.click('[data-ti=test]'); pg.wait_for_function("document.querySelector('#tiVer').textContent.length>3"); vt=ev("document.querySelector('#tiVer').textContent")
    chk('« Titan is unavailable » : le logiciel dit que le service répond mais que Titan n\'est pas joignable, et quoi faire (plus « pas de réponse »)', 'Titan lui-même n\'est pas joignable' in vt and 'Lance Titan Go' in vt and 'Pas de réponse' not in vt, vt)
    pg.wait_for_function("!!document.querySelector('#tiDiag')"); dg=ev("document.querySelector('#tiDiag').textContent")
    chk('… constat sur le poste : Titan pas lancé (aucun « Titan.exe »), service web 19.2.104.5 activé sur le port 4430', 'Titan n\'est pas lancé sur cet ordinateur' in dg and '19.2.104.5' in dg and '(port 4430) : activé' in dg, dg)
    chk('… et le réglage « webapi.pre19Compatibility = false » est signalé, avec le fichier à modifier et la marche à suivre (rien n\'est modifié par le logiciel)', 'webapi.pre19Compatibility' in dg and '« false »' in dg and 'WebAPIService.dll.config' in dg and 'administrateur' in dg and 'value="false"' in open(SVC).read(), dg)
    chk('… le constat est aussi dans le journal à copier', 'webapi.pre19Compatibility=false' in ev("document.querySelector('#tiLog').textContent") and 'Titan.exe : pas trouvé' in ev("document.querySelector('#tiLog').textContent"))
    TI['calls'].clear(); pg.click('[data-ti=all]'); pg.wait_for_function("!!document.querySelector('#tiSum')"); sm=ev("document.querySelector('#tiSum').textContent"); npatch=len([c for c in TI['calls'] if 'PatchFixturesToVacantHandles' in c[1]])
    chk('… envoi dans cet état : arrêt au premier appareil, même explication, rien d\'annoncé comme envoyé', npatch==1 and 'Lance Titan Go' in sm and '0 appareil accepté' in sm and not TI['fx'], [npatch,sm])
    # ---- 8 ter. le cas réel du 5.12 au matin : Titan tourne, pre19Compatibility = true, le service du 4430 répond toujours « unavailable » → l'API propre de Titan Go (port 4431)
    chk('constat : l\'API propre de Titan Go (port 4431) est vue, désactivée, avec le fichier et les étapes pour l\'activer ; le fichier sans rapport est ignoré', 'Titan Go a sa propre API, sur le port 4431, désactivée' in dg and 'Titan Go.dll.config' in dg and 'la voie à essayer' in dg and 'Sans rapport' not in dg, dg)
    chk('… le port 4431 a été essayé tout seul (en lecture) et, fermé, n\'est pas proposé', 'Essai du port 4431' in ev("document.querySelector('#tiLog').textContent") and not ev("!!document.querySelector('[data-ti=useport]')"))
    open(PROCS,'w').write('explorer.exe,Titan Go.exe,Titan.exe,WebAPIService.exe'); open(SVC,'w').write(CFG('true','4430','true')); pg.click('[data-ti=test]'); pg.wait_for_function("document.querySelector('#tiDiag') && document.querySelector('#tiDiag').textContent.includes('Titan tourne sur cet ordinateur')"); dg=ev("document.querySelector('#tiDiag').textContent")
    chk('Titan lancé et réglage à true, toujours « unavailable » : le logiciel dit que c\'est le service qui est en cause et renvoie vers l\'API de Titan Go (plus de demande de changer pre19Compatibility)', 'c\'est ce service-là qui est en cause' in dg and 'Réglage à changer' not in dg and 'la voie à essayer' in dg, dg)
    try: ev("document.querySelector('#tiDiag').scrollIntoView({block:'center'})"); pg.screenshot(path='/tmp/rep/titan2.png')
    except Exception: pass
    open(GOC,'w').write(CFG('true','4431')); pg.click('[data-ti=test]'); pg.wait_for_function("document.querySelector('#tiDiag') && document.querySelector('#tiDiag').textContent.includes('activée, sur le port 4431')"); dg=ev("document.querySelector('#tiDiag').textContent")
    chk('réglage activé mais Titan Go pas relancé (le port ne répond pas encore) : c\'est dit', 'relance Titan Go' in dg and not ev("!!document.querySelector('[data-ti=useport]')"), dg)
    srv2=HTTPServer(('127.0.0.1',TP2),H); srv2.ti=TI2; threading.Thread(target=srv2.serve_forever,daemon=True).start()
    pg.click('[data-ti=test]'); pg.wait_for_function("!!document.querySelector('[data-ti=useport]')"); dg=ev("document.querySelector('#tiDiag').textContent")
    chk('Titan Go relancé : « Le port 4431 répond », avec la version, et un bouton pour l\'utiliser (le port n\'est pas changé tout seul)', 'Le port 4431 répond' in dg and '18.1.2' in dg and ev("document.querySelector('#tiPort').value")=='4430' and TI2['calls']==[['GET','/titan/get/System/SoftwareVersion',{}]], [dg,TI2['calls']])
    pg.click('[data-ti=useport]'); pg.wait_for_function("document.querySelector('#tiPort').value==='4431'"); chk('« Utiliser le port 4431 » : le port est retenu (et gardé sur le poste), la version affichée', 'Titan répond · version 18.1.2' in ev("document.querySelector('#tiVer').textContent") and ev("localStorage.getItem('onex.titanPort')")=='4431')
    TI['calls'].clear(); TI['fx'].clear(); pg.click('[data-ti=all]'); pg.wait_for_function("document.querySelector('#tiSum') && document.querySelector('#tiSum').textContent.includes('acceptés')"); sm=ev("document.querySelector('#tiSum').textContent")
    chk('envoi par le port 4431 : les 3 appareils arrivent dans l\'API de Titan Go, rien ne part vers le service du 4430', len(TI2['fx'])==3 and not TI['fx'] and not TI['calls'] and 'Vérifié : Titan compte bien 3 appareils de plus' in sm and 'port 4431' in ev("document.querySelector('#tiLog').textContent"), [sm,TI2['fx'],TI['calls']])
    j=ev(CALL,{'host':'127.0.0.1','port':8080,'calls':[{'path':'/titan/get/System/SoftwareVersion'}]}); chk('passerelle : un port hors 4430–4439 est refusé', '4430 et 4439' in (j.get('error') or ''), j)
    srv2.shutdown(); srv2.server_close(); pg.fill('#tiPort','4430'); TI['mode']='ok'
    # ---- 9. console éteinte
    srv.shutdown(); srv.server_close(); pg.click('#modal [data-a=close]'); ev("TITAN.open()"); pg.wait_for_function("!!document.querySelector('#tiWin')"); pg.click('[data-ti=test]'); pg.wait_for_function("document.querySelector('#tiVer').textContent.length>3")
    chk('console éteinte : « Pas de réponse », avec le motif', 'Pas de réponse' in ev("document.querySelector('#tiVer').textContent") and 'refusée' in ev("document.querySelector('#tiVer').textContent"), ev("document.querySelector('#tiVer').textContent"))
    pg.click('[data-ti=all]'); pg.wait_for_function("!!document.querySelector('#tiSum')"); sm=ev("document.querySelector('#tiSum').textContent"); chk('… envoi : arrêté tout de suite, rien d\'annoncé comme envoyé', 'Arrêté' in sm and '0 appareil accepté' in sm and 'pas pu compter' in sm, sm)
    # ---- le menu
    pg.click('#modal [data-a=close]'); pg.wait_for_timeout(200); r=ev("(async()=>{const c=WS.C.xtitan;if(!c)return null;await c.run();await new Promise(r=>setTimeout(r,300));return [c.l,!!document.querySelector('#tiWin'),document.querySelector('#modal').style.display]})()")
    chk('le menu Fichier a l\'entrée « Avolites Titan : envoyer le patch… », qui ouvre la fenêtre', r and 'Avolites Titan' in r[0] and r[1] and r[2]=='flex' and ev("(()=>{const m=WS.menu?WS.menu('file'):null;return true})()"), r)
    chk('aucune erreur dans la page', not errs, errs[:3]); b.close()
finally:
    g.terminate()
    try: srv.shutdown()
    except Exception: pass
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
