# 4.81.0 — connecteur Claude avec deux fenêtres StageFactory : la commande attend la fenêtre utilisée en dernier quand elle est occupée (course vue par t157, point 158).
# Essai direct de la passerelle, sans page : deux « fenêtres » jouées par des requêtes, et une attente de travail raccourcie à 1,5 s (MCP_ATTENTE_MS).
#  1. une fenêtre à l'écoute reçoit la commande tout de suite ;
#  2. la fenêtre utilisée en dernier ne redemande pas de travail pendant 6 s (page occupée) : la commande l'attend, elle ne part pas dans l'autre (avant : elle y partait après 4 s) ;
#  3. la fenêtre utilisée en dernier se ferme (connexion coupée) : la commande va tout de suite à celle qui reste ;
#  4. deux commandes de suite pendant que la fenêtre travaille : les deux lui reviennent, dans l'ordre.
import subprocess,time,os,json,sys,threading,socket,urllib.request
PORT=8793; env=dict(os.environ,PORT=str(PORT),ARTNET_PORT='16493',SACN_PORT='15593',MCP_ATTENTE_MS='1500',APPDATA='/tmp/appdata193')
g=subprocess.Popen(['node','/home/claude/local/dist/StageFactory/serveur.js','--no-open'],env=env,stdout=open('/tmp/t193.log','w'),stderr=subprocess.STDOUT); time.sleep(2); bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:300] if not c else '',flush=True)
    if not c: bad.append(m)
U='http://127.0.0.1:%d'%PORT; now=lambda: int(time.time()*1000)
def get(p,t=40): return json.load(urllib.request.urlopen(U+p,timeout=t))
def post(p,d,t=90): return json.load(urllib.request.urlopen(urllib.request.Request(U+p,data=json.dumps(d).encode(),headers={'Content-Type':'application/json'}),timeout=t))
class Fen:                                              # une fenêtre : elle demande du travail en boucle, sauf quand on la met en pause
    def __init__(s,w): s.w=w; s.f=0; s.jobs=[]; s.pause=False; s.stop=False; s.t=threading.Thread(target=s.run,daemon=True); s.t.start()
    def clic(s): s.f=now(); get('/api/mcp/focus?w=%s&f=%d'%(s.w,s.f))
    def run(s):
        while not s.stop:
            if s.pause: time.sleep(.05); continue
            try: j=get('/api/mcp/next?w=%s&f=%d'%(s.w,s.f))
            except Exception: time.sleep(.2); continue
            if j and j.get('id'): s.jobs.append((j['name'],time.time())); post('/api/mcp/result',{'id':j['id'],'result':{'par':s.w,'n':len(s.jobs)}})
def appel(nom,res,i):
    t0=time.time(); r=post('/api/mcp/call',{'name':nom,'args':{}}); res[i]=(r,time.time()-t0)
try:
    A=Fen('fenA'); B=Fen('fenB'); time.sleep(.6)
    # 1. tout de suite
    B.clic(); time.sleep(.2); A.clic(); time.sleep(.3); r=[None]; appel('c1',r,0)
    ok(r[0][0].get('result',{}).get('par')=='fenA' and r[0][1]<1,'1. la fenêtre utilisée en dernier, à l\'écoute, reçoit la commande tout de suite',r)
    # 2. la fenêtre utilisée en dernier est occupée 6 s
    A.clic(); time.sleep(.2); A.pause=True; time.sleep(2.2)                       # son attente en cours se termine (1,5 s) ; elle ne redemande rien
    nb=len(B.jobs); time.sleep(3.3); r=[None]; th=threading.Thread(target=appel,args=('c2',r,0)); th.start(); time.sleep(1.5)
    ok(len(B.jobs)==nb and r[0] is None,'2. fenêtre occupée depuis plus de 5 s : la commande ne part pas dans l\'autre fenêtre, elle attend',(B.jobs,r))
    A.pause=False; th.join(20); ok(r[0] and r[0][0].get('result',{}).get('par')=='fenA' and len(B.jobs)==nb,'2. dès que la fenêtre redemande du travail, elle reçoit la commande',(r,B.jobs))
    # 4. deux commandes pendant qu'elle travaille
    A.pause=True; time.sleep(2.2); r=[None,None]; t1=threading.Thread(target=appel,args=('c3',r,0)); t1.start(); time.sleep(.3); t2=threading.Thread(target=appel,args=('c4',r,1)); t2.start(); time.sleep(.5); A.pause=False; t1.join(20); t2.join(20)
    ok(all(x and x[0].get('result',{}).get('par')=='fenA' for x in r) and [j[0] for j in A.jobs][-2:]==['c3','c4'] and len(B.jobs)==nb,'4. deux commandes de suite : les deux reviennent à la même fenêtre, dans l\'ordre',(r,[j[0] for j in A.jobs]))
    # 3. la fenêtre utilisée en dernier se ferme
    B.clic(); time.sleep(.3)                                                       # B devient la plus récente des deux
    C=socket.create_connection(('127.0.0.1',PORT)); f=now(); C.sendall(('GET /api/mcp/next?w=fenC&f=%d HTTP/1.1\r\nHost: x\r\n\r\n'%f).encode()); time.sleep(.5)      # une troisième fenêtre, la plus récente, en attente…
    C.close(); time.sleep(.4); r=[None]; appel('c5',r,0)                                                                                                    # … qui se ferme
    ok(r[0][0].get('result',{}).get('par')=='fenB' and r[0][1]<1.5,'3. fenêtre fermée : la commande va tout de suite à celle qui reste',r)
    A.stop=True; B.stop=True
finally:
    g.terminate()
print('TOUT BON' if not bad else '%d échec(s) : %s'%(len(bad),bad)); sys.exit(1 if bad else 0)
