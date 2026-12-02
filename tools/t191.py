# 4.80.0 — réception sACN refaite (retour de Benjamin, 1.12.2026 : « je reçois l'Art-Net mais pas le sACN » — MadMapper sur un poste en Wi-Fi, StageFactory sur un poste en câble).
# Sur la version installée, avec de vraies trames E1.31 :
#  1. la passerelle écoute les univers saisis, sur chaque carte réseau, et le dit dans la fenêtre DMX ; tant que rien n'arrive, elle explique pourquoi le sACN peut manquer ;
#  2. une trame envoyée directement au poste (unicast) arrive ; une trame en multicast arrive ; un univers que personne n'écoute n'arrive pas ;
#  3. un émetteur qui annonce ses univers (E1.31-2016) est nommé, et ses univers sont écoutés ;
#  4. les univers dont le projet a besoin sont écoutés tout seuls : des barres LED qui lisent le DMX reçu montrent ce qu'envoie le sACN ;
#  5. trames de synchronisation et trames illisibles sont comptées, sans rien casser ;
#  6. l'abonnement est refait régulièrement (avant : une seule fois, au lancement), et la réception continue ;
#  7. si le système refuse des abonnements (Linux : 20 par prise réseau), c'est dit ; l'Art-Net marche toujours à côté ;
#  8. le rapport de retour (Aide > Envoyer un retour) décrit le réseau tel que le logiciel le voyait.
import subprocess,time,os,json,shutil,sys
from playwright.sync_api import sync_playwright
shutil.rmtree('/tmp/appdata191',ignore_errors=True); PORT,SP,AP='8791','15591','16491'
env=dict(os.environ,APPDATA='/tmp/appdata191',PORT=PORT,SACN_PORT=SP,ARTNET_PORT=AP,SACN_REFAIRE_MS='2500'); D='/home/claude/local/dist/StageFactory'
g=subprocess.Popen(['node',D+'/serveur.js','--no-open'],env=env,stdout=open('/tmp/t191.log','w'),stderr=subprocess.STDOUT); time.sleep(2); bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:330] if not c else '',flush=True)
    if not c: bad.append(m)
def send(proto,uni,vals,to='127.0.0.1',itf='',nom=''):
    e=dict(os.environ,DMX_TO=to,DMX_PORT=AP if proto=='artnet' else SP)
    if itf: e['DMX_IF']=itf
    if nom: e['DMX_NOM']=nom
    subprocess.run(['node','/home/claude/stagefactory/tools/send_dmx.js',proto,str(uni),json.dumps(vals)],env=e,timeout=20)
GRP=lambda u:'239.255.%d.%d'%(u>>8,u&255)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1300,'height':820}); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e))); pg.set_default_timeout(180000); pg.add_init_script("try{if(localStorage.getItem('onex.plugins')===null)localStorage.setItem('onex.plugins','[\"led-garagecube\"]')}catch(e){}"); pg.goto('http://localhost:%s/'%PORT)
    pg.wait_for_function("window.STAGE && window.DMX && window.PLUGINS && PLUGINS.ready && window.GCLED && document.querySelector('#loader').style.display==='none'"); ev=pg.evaluate
    pg.wait_for_function("DMX.D.state==='ok' && DMX.D.info && DMX.D.info.sacn && DMX.D.info.sacn.ok"); S=lambda: ev("DMX.D.info.sacn"); U=lambda u,n=6: ev("([u,n])=>{const b=DMX.U.get(u);return b?[...b.subarray(0,n)]:null}",[u,n])
    def attends(f,t=8):
        t0=time.time()
        while time.time()-t0<t:
            if f(): return True
            time.sleep(.25)
        return False
    # ---- 1. au lancement
    s=S(); itf=ev("DMX.D.info.ifaces"); IF=itf[0] if itf else ''
    ok(s['uni']==[1,2,3,4] and s['cartes']==len(itf) and s['groupes']==4*max(1,len(itf)) and s['refus']==0 and s['rx']=={'data':0,'sync':0,'annonce':0,'autre':0},'1. au lancement : univers 1 à 4 écoutés sur chaque carte réseau, rien reçu',s)
    ev("DMX.open()"); pg.wait_for_timeout(700); t=ev("document.querySelector('#dmxStatus').innerText")
    ok('sACN écouté sur les univers 1–4' in t and 'reçu : 0 trame' in t and 'multicast' in t and 'unicast' in t and 'Wi-Fi' in t,'1. la fenêtre DMX le dit, et explique pourquoi le sACN peut manquer quand l\'Art-Net passe',t)
    # ---- 2. unicast, multicast, univers non écouté
    send('sacn',1,{'1':255,'2':64}); ok(attends(lambda: U(1) and U(1)[:2]==[255,64]),'2. sACN envoyé directement au poste (unicast) : reçu',U(1))
    ok(attends(lambda: S()['rx']['data']>=10),'2. les trames reçues sont comptées',S()['rx']); pg.wait_for_timeout(700); t=ev("document.querySelector('#dmxStatus').innerText"); ok('multicast' not in t and 'reçu : %d trames'%S()['rx']['data'] in t,'2. dès que le sACN arrive, l\'explication disparaît',t[:300])
    if IF:
        send('sacn',2,{'1':200,'3':17},to=GRP(2),itf=IF); ok(attends(lambda: U(2) and U(2)[:3]==[200,0,17]),'2. sACN en multicast (comme l\'envoient MadMapper et les consoles) : reçu',U(2))
        send('sacn',9,{'1':99},to=GRP(9),itf=IF); time.sleep(1); ok(U(9) is None,'2. un univers que personne n\'écoute n\'arrive pas',U(9))
        # ---- 3. un émetteur annonce ses univers
        send('annonce',0,[9,10],to=GRP(64214),itf=IF,nom='MadMapper essai'); ok(attends(lambda: S()['annonces']),'3. l\'annonce d\'un émetteur est entendue',S())
        s=S(); a=s['annonces'][0] if s['annonces'] else {}; ok(a.get('name')=='MadMapper essai' and a.get('unis')==[9,10] and a.get('ip')==IF and s['uni']==[1,2,3,4,9,10] and s['rx']['annonce']>=1,'3. il est nommé, et ses univers 9 et 10 sont écoutés',s)
        send('sacn',9,{'1':99},to=GRP(9),itf=IF); ok(attends(lambda: U(9) and U(9)[0]==99),'3. … et arrivent',U(9))
        pg.wait_for_timeout(700); t=ev("document.querySelector('#dmxStatus').innerText"); ok('Émetteurs sACN annoncés : MadMapper essai' in t and 'univers 9–10' in t and '1–4, 9–10' in t,'3. la fenêtre DMX nomme l\'émetteur et ses univers',t[:400])
    else: print('   (pas de carte réseau sur ce poste : multicast et annonces non essayés)')
    # ---- 4. les univers du projet : des barres LED qui lisent le DMX reçu
    ev("DOCK.setDomain('led')"); ev("GCLED.example('tunnel')"); ev("(()=>{const g=GCLED.gc();g.wire.uni0=21;g.img.mode='artnet';g.rev++})()")
    ok(attends(lambda: all(u in S()['uni'] for u in range(21,29)),10),'4. les univers des barres LED (21 à 28) sont écoutés tout seuls',S()['uni'])
    ok(S()['refus']==0,'4. aucun abonnement refusé',S())
    to,i4=(GRP(21),IF) if IF else ('127.0.0.1','')
    send('sacn',21,{'1':255,'2':128,'3':0,'4':0,'5':0,'6':255},to=to,itf=i4); ok(attends(lambda: U(21) and U(21)[:6]==[255,128,0,0,0,255]),'4. sACN de l\'univers 21 : reçu',U(21))
    pg.wait_for_timeout(600); r=ev("(()=>{GCLED.paint(true);const r=[...GCLED.RTB.values()].find(r=>r.uni===21&&r.addr===1);return r?[...r.buf.subarray(0,6)]:null})()")
    ok(r==[204,102,0,0,0,204],'4. la première barre du circuit montre ce qu\'envoie le sACN (à 80 % de luminosité)',r)
    t=ev("(()=>{GCLED.U.open=true;GCLED.U.tab='img';GCLED.panel();return document.querySelector('#gcPanel').innerText})()"); ok('DMX reçu' in t,'4. le panneau des barres dit que le DMX arrive',t[-300:])
    # ---- 5. synchronisation, trames illisibles
    send('sync',1,{}); subprocess.run(['node','-e',"const s=require('dgram').createSocket('udp4');s.send(Buffer.from('nimporte quoi'),%s,'127.0.0.1',()=>s.close())"%SP],timeout=10)
    ok(attends(lambda: S()['rx']['sync']>=1 and S()['rx']['autre']>=1),'5. trames de synchronisation et trames illisibles : comptées',S()['rx']); ok(U(1)[:2]==[255,64],'5. … sans toucher aux niveaux',U(1))
    # ---- 6. l'abonnement est refait régulièrement, la réception continue
    ok(attends(lambda: (S().get('refaits') or 0)>=2,12),'6. l\'abonnement est refait régulièrement',S().get('refaits'))
    if IF: send('sacn',2,{'1':33},to=GRP(2),itf=IF); ok(attends(lambda: U(2) and U(2)[0]==33),'6. après le réabonnement, le multicast arrive toujours',U(2))
    # ---- 7. trop d'univers pour le système ; l'Art-Net à côté
    mx=int(open('/proc/sys/net/ipv4/igmp_max_memberships').read()) if os.path.exists('/proc/sys/net/ipv4/igmp_max_memberships') else 0
    ev("(()=>{const e=document.querySelector('#dmxRoot [data-dk=sacn]');e.value='1-40';e.dispatchEvent(new Event('change',{bubbles:true}))})()")
    ok(attends(lambda: S()['uni']==list(range(1,41))),'7. 40 univers saisis (ceux du projet et de l\'émetteur en font partie) : la liste suit',S()['uni'])
    if IF and 0<mx<41:
        ok(attends(lambda: S()['refus']>0),'7. le système refuse des abonnements (%d au plus ici) : c\'est compté'%mx,S()); pg.wait_for_timeout(700); t=ev("document.querySelector('#dmxStatus').innerText"); ok('refusé' in t,'7. … et dit dans la fenêtre DMX',t[:300])
    ev("(()=>{const e=document.querySelector('#dmxRoot [data-dk=sacn]');e.value='1-4';e.dispatchEvent(new Event('change',{bubbles:true}))})()"); ok(attends(lambda: S()['refus']==0 and 40 not in S()['uni']),'7. retour à 1–4 : plus de refus',S())
    send('artnet',0,{'5':77}); ok(attends(lambda: U(1) and U(1)[4]==77),'7. l\'Art-Net arrive toujours (univers 0 de la console = univers 1)',U(1))
    # ---- 8. le rapport de retour dit de lui-même ce que le logiciel voyait du réseau
    t=ev("(async()=>RETOURS.texte(await RETOURS.donnees({message:'je ne reçois pas le sACN'})))()")
    ok('RÉSEAU ET SOURCES EN DIRECT' in t and 'passerelle connectée' in t and 'sACN : univers saisis « 1-4 »' in t and 'trame(s) de données' in t and 'univers reçus : 1, 2' in t and ('Émetteurs sACN annoncés : MadMapper essai' in t or not IF),'8. le rapport de retour décrit le réseau : passerelle, univers écoutés, trames reçues, émetteurs',t[t.find('RÉSEAU'):t.find('RÉSEAU')+700] if 'RÉSEAU' in t else t[:300])
    ok(not errs,'aucune erreur dans la page',errs[:3]); b.close()
finally:
    g.terminate()
print('TOUT BON' if not bad else '%d échec(s) : %s'%(len(bad),bad)); sys.exit(1 if bad else 0)
