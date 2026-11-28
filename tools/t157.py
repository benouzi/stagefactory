# 4.70.0 — connecteur Claude avec DEUX fenêtres StageFactory ouvertes : la commande va à la fenêtre utilisée en dernier, plus au hasard.
import subprocess,time,os,json,sys,urllib.request
from playwright.sync_api import sync_playwright
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:420],flush=True)
    if not c: bad.append(m)
env=dict(os.environ,PORT='8796',ARTNET_PORT='16467',SACN_PORT='15581')
g=subprocess.Popen(['node','/home/claude/local/dist/StageFactory/serveur.js','--no-open'],env=env,stdout=open('/tmp/gw.log','w'),stderr=subprocess.STDOUT); time.sleep(2)
def call(name,args):
    r=urllib.request.Request('http://localhost:8796/api/mcp/call',data=json.dumps(dict(name=name,args=args)).encode(),headers={'Content-Type':'application/json'}); return json.load(urllib.request.urlopen(r,timeout=90))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); P=[]
    for i in range(2):
        pg=b.new_context(viewport={'width':1200,'height':800}).new_page(); pg.set_default_timeout(240000)
        pg.add_init_script("try{if(localStorage.getItem('onex.dv')===null){localStorage.setItem('onex.dv','false');localStorage.setItem('onex.dvMig','453')}}catch(e){}")
        pg.goto('http://localhost:8796/'); pg.wait_for_function("window.STAGE && window.AI && document.querySelector('#loader').style.display==='none'",timeout=240000); pg.evaluate("STAGE.loadShow({name:'F%d',objs:[],cues:[],lib:[],follow:false})"%i); P.append(pg)
    time.sleep(6); n=lambda: [pg.evaluate("STAGE.S.objs.length") for pg in P]
    seq=[]
    for k,w in enumerate([0,1,0,0,1,1,0,1]):
        P[w].mouse.click(600,20); time.sleep(1.8); before=n(); r=call('add_objects',{'items':[{'type':'spot'}]}); time.sleep(.6); after=n(); seq.append((w,[a-c for a,c in zip(after,before)],'error' in r))
    t0=time.time(); rs=[None,None]
    import threading
    P[0].mouse.click(600,20); time.sleep(1.8); b0=n(); th=[threading.Thread(target=lambda i=i: rs.__setitem__(i,call('add_objects',{'items':[{'type':'spot'}]}))) for i in range(2)]; [x.start() for x in th]
    for _ in range(140):
        P[0].wait_for_timeout(250)
        if all(rs): break
    a0=n(); par=[a-c for a,c in zip(a0,b0)]
    ok(all(d==([1,0] if w==0 else [0,1]) and not e for w,d,e in seq),'8 commandes, en alternant la fenêtre cliquée : chacune arrive dans la fenêtre utilisée en dernier, jamais dans l\'autre',seq)
    ok(par==[2,0],'deux commandes envoyées en même temps : les deux arrivent dans la même fenêtre',par)
    P[1].context.close(); time.sleep(6); before=[P[0].evaluate('STAGE.S.objs.length')]; t0=time.time(); r=call('add_objects',{'items':[{'type':'spot'}]}); dt=time.time()-t0; time.sleep(.6)
    ok(P[0].evaluate("STAGE.S.objs.length")==before[0]+1 and 'error' not in r and dt<5,'la fenêtre utilisée en dernier est fermée : la commande va tout de suite à celle qui reste',[round(dt,1),r])
    b.close()
finally:
    g.terminate()
print('\nt157 :', 'TOUT BON' if not bad else str(len(bad))+' échec(s) : '+' | '.join(bad))
