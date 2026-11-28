# 4.70.0 — GDTF Share : session expirée au téléchargement → retour à la connexion avec le motif ; le filtre par déposant est gardé.
import subprocess,time,os,json,sys
from playwright.sync_api import sync_playwright
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:420],flush=True)
    if not c: bad.append(m)
E=lambda rid,m,f,rev,up,mod:dict(rid=rid,manufacturer=m,fixture=f,revision=rev,uploader=up,lastModified=mod,modes=[dict(name='Standard',dmxfootprint=38)])
LIST=[E(1,'Clay Paky','Arolla Aqua','Chris','User',100),E(2,'Clay Paky','Arolla Aqua','check in','User',200),E(3,'Clay Paky','Arolla Aqua','ClayPaky FW 2_1','Manuf.',150),E(4,'Clay Paky','Aleda B-EYE K10','Adjusted','User',50),E(5,'Clay Paky','Aleda B-EYE K10','Official','Manuf.',60),E(6,'Robe','Spiider','v1','Manuf.',10),E(7,'Robe','Pointe','perso','User',10)]
env=dict(os.environ,GDTF_BASE='http://127.0.0.1:8799/',PORT='8795',ARTNET_PORT='16466',SACN_PORT='15580')
g=subprocess.Popen(['node','/home/claude/local/dist/StageFactory/serveur.js','--no-open'],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT)
m=subprocess.Popen(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'mock-gdtf-share.js')],env=dict(os.environ,MOCK_LIST=json.dumps(LIST),MOCK_EXPIRE='1')); time.sleep(2.5)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1400,'height':900}); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e))); pg.on('console',lambda q: q.type=='error' and 'Failed to load resource' not in q.text and errs.append(q.text)); pg.set_default_timeout(240000)
    pg.add_init_script("try{if(localStorage.getItem('onex.dv')===null){localStorage.setItem('onex.dv','false');localStorage.setItem('onex.dvMig','453')}}catch(e){}")
    pg.goto('http://localhost:8795/'); pg.wait_for_function("window.STAGE && window.FLIB && document.querySelector('#loader').style.display==='none'",timeout=240000); ev=pg.evaluate
    ev("FLIB.toggle(true)"); pg.click('[data-ltab=gdtf]'); pg.wait_for_selector('#libU'); pg.fill('#libU','ben'); pg.fill('#libP','ok'); pg.click('[data-la=login]'); pg.wait_for_selector('#libRows .librow')
    rows="[...document.querySelectorAll('#libRows .librow')].map(r=>r.querySelector('span').innerText.replace(/\\s+/g,' ').trim())"; chips="[...document.querySelectorAll('#libRows [data-lup]')].map(b=>b.innerText.trim()+(b.classList.contains('on')?' *':''))"
    pg.click('#libRows [data-lup="Manuf."]'); pg.wait_for_timeout(300); ok(len(ev(rows))==3,'filtre « Fabricant » posé')
    pg.click('#libRows .librow [data-lg] >> nth=0'); pg.wait_for_selector('#libU'); pg.wait_for_timeout(400)
    txt=ev("document.querySelector('#libU').closest('.tb').innerText"); toast=ev("document.querySelector('#toast')?.innerText||''")
    ok('session GDTF Share a expiré' in txt and 'reconnecte-toi' in txt and '401' not in txt+toast,'téléchargement refusé par GDTF Share : le logiciel dit que la session a expiré et montre la connexion',[txt[:200],toast])
    ok(ev("document.querySelectorAll('#libRows .librow').length")==0 and ev("FLIB.L.gdtf")==None,'la liste périmée n\'est plus affichée')
    pg.fill('#libU','ben'); pg.fill('#libP','ok'); pg.click('[data-la=login]'); pg.wait_for_selector('#libRows .librow'); pg.wait_for_timeout(300); c=ev(chips)
    ok(len(ev(rows))==3 and c[1].endswith('*') and 'expiré' not in ev("document.querySelector('#libRows').closest('.tb').innerText"),'reconnexion : la liste revient, le filtre « Fabricant » est gardé, le message a disparu',c)
    pg.reload(); pg.wait_for_function("window.STAGE && window.FLIB && document.querySelector('#loader').style.display==='none'",timeout=240000); ev("FLIB.toggle(true)"); pg.click('[data-ltab=gdtf]'); pg.wait_for_selector('#libRows .librow'); c=ev(chips)
    ok(c[1].endswith('*') and len(ev(rows))==3,'après rechargement de la page : le filtre « Fabricant » est toujours là',c)
    pg.screenshot(path='/home/claude/shots/t155.png'); ok(not errs,'aucune erreur de console',errs[:3]); b.close()
finally:
    g.terminate(); m.terminate()
print('\nt155 :', 'TOUT BON' if not bad else str(len(bad))+' échec(s) : '+' | '.join(bad))
