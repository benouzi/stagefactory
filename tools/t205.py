# 4.89.0 — Benjamin, 4.12.2026, 15 h 37, fenêtre « Améliorer l'environnement » :
#   « messages.9.content.0: Invalid `signature` in `thinking` block. The block is bound to a different conversation. … Content before this block differs from when it was created »
# Les modèles récents lient chaque bloc de réflexion à ce qui le précède. Le créateur d'environnement allège les anciens messages (vieilles images retirées) : l'API refusait alors tout l'échange.
# La passerelle demande maintenant à l'API d'écarter elle-même les blocs qui ne correspondent plus (« drop_block » + en-tête bêta), avec deux replis.
# Ici : une fausse API qui applique la MÊME règle que la vraie (signature = empreinte de tout ce qui précède le bloc), et la vraie passerelle. Sans navigateur.
import sys, os, json, time, hashlib, subprocess, threading, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, str(info)[:600] if not c else '', flush=True); ok=ok and bool(c)
PORT=8805; API=8806; GW=os.environ.get('SF_GW','/home/claude/local/dist/StageFactory/serveur.js')
MODE={'m':'normal'}; SEEN=[]          # SEEN : ce que la fausse API a reçu (en-têtes, corps, verdict)
H_=lambda ms: hashlib.sha1(json.dumps(ms,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
BOUND="messages.%d.content.%d: Invalid `signature` in `thinking` block. The block is bound to a different conversation. Remove the block, or set `thinking.block_binding.prefix_mismatch_behavior` to \"drop_block\". That setting requires the `thinking-binding-controls-2026-08-01` value in the `anthropic-beta` header. Content before this block differs from when it was created, first at `messages.%d.content.0`."
class H(BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def out(s,code,obj):
        d=json.dumps(obj).encode(); s.send_response(code); s.send_header('content-type','application/json'); s.send_header('content-length',str(len(d))); s.end_headers(); s.wfile.write(d)
    def do_POST(s):
        b=json.loads(s.rfile.read(int(s.headers.get('content-length',0))) or b'{}'); beta=s.headers.get('anthropic-beta',''); th=b.get('thinking'); ms=b.get('messages',[])
        drop=bool(th and th.get('type')=='adaptive' and (th.get('block_binding') or {}).get('prefix_mismatch_behavior')=='drop_block' and 'thinking-binding-controls-2026-08-01' in beta)
        rec={'beta':beta,'thinking':th,'n':len(ms),'nthink':sum(1 for m in ms if isinstance(m.get('content'),list) for x in m['content'] if x.get('type')=='thinking'),'dropped':0,'verdict':None,'ms':ms}; SEEN.append(rec)
        if MODE['m']=='autre': rec['verdict']='400 autre'; return s.out(400,{'type':'error','error':{'type':'invalid_request_error','message':'max_tokens: 99999 > 64000, which is the maximum allowed number of output tokens'}})
        if MODE['m'] in ('vieux','vieux_strict') and th is not None: rec['verdict']='400 champ'; return s.out(400,{'type':'error','error':{'type':'invalid_request_error','message':'thinking.block_binding: Extra inputs are not permitted'}})
        # la règle de l'API : un bloc de réflexion n'est valable que si tout ce qui le précède est identique à sa création
        for k,m in enumerate(ms):
            if m.get('role')!='assistant' or not isinstance(m.get('content'),list): continue
            for i,x in enumerate(m['content']):
                if x.get('type')=='thinking' and (x.get('signature')!=H_(ms[:k]) or MODE['m']=='toujours'):
                    if drop and MODE['m']!='toujours': rec['dropped']+=1
                    else: rec['verdict']='400 lié'; return s.out(400,{'type':'error','error':{'type':'invalid_request_error','message':BOUND%(k,i,max(0,k-1))}})
        rec['verdict']='200'; n=len(SEEN)
        s.out(200,{'id':'m','type':'message','role':'assistant','model':'x','stop_reason':'tool_use','usage':{'input_tokens':10,'output_tokens':5},
                   'content':[{'type':'thinking','thinking':'je regarde le plan','signature':H_(ms)},{'type':'tool_use','id':'tu%d'%n,'name':'voir_document','input':{'page':n}}]})
srv=HTTPServer(('127.0.0.1',API),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
env=dict(os.environ,APPDATA='/tmp/appdata205',AI_BASE='http://127.0.0.1:%d/'%API,PORT=str(PORT),ARTNET_PORT='16505',SACN_PORT='15605')
g=subprocess.Popen(['node',GW,'--no-open'],env=env,stdout=open('/tmp/t205.log','w'),stderr=subprocess.STDOUT); time.sleep(2.5)
def post(path,obj):
    r=urllib.request.Request('http://127.0.0.1:%d%s'%(PORT,path),data=json.dumps(obj).encode(),headers={'Content-Type':'application/json'}); return json.loads(urllib.request.urlopen(r,timeout=60).read())
IMG={'type':'image','source':{'type':'base64','media_type':'image/png','data':'iVBORw0KGgo='}}
def image_count(ms): return sum(1 for m in ms if m['role']=='user' and isinstance(m['content'],list) for b in m['content'] if b.get('type')=='tool_result' and isinstance(b.get('content'),list) for c in b['content'] if c.get('type')=='image')
def lighten(ms,mx=12,keep=4):          # la même règle que app/venue.js : au-delà de 12 images, on ne garde que les 4 dernières
    if image_count(ms)<=mx: return False
    kept=0
    for m in reversed(ms):
        if m['role']!='user' or not isinstance(m['content'],list): continue
        for b in m['content']:
            if b.get('type')=='tool_result' and isinstance(b.get('content'),list):
                new=[]
                for c in reversed(b['content']):
                    if c.get('type')=='image':
                        kept+=1; new.append(c if kept<=keep else {'type':'text','text':'(image déjà regardée, retirée pour alléger : redemande-la si besoin)'})
                    else: new.append(c)
                b['content']=list(reversed(new))
    return True
def tour(ms):
    j=post('/api/ai/chat',{'system':'s','messages':ms,'tools':[],'max_tokens':8000})
    if j.get('error'): return j
    ms.append({'role':'assistant','content':j['content']}); tu=[b for b in j['content'] if b['type']=='tool_use'][0]
    ms.append({'role':'user','content':[{'type':'tool_result','tool_use_id':tu['id'],'content':[{'type':'text','text':'page'},dict(IMG)]}]}); return j
try:
    chk('la passerelle répond', post('/api/ai/key',{'key':'sk-ant-essai-0123456789abcdef0123'}).get('ok') is not False)
    # ---- 1. le cas de Benjamin : une longue lecture de plans, avec allègement des anciennes images
    ms=[{'role':'user','content':[{'type':'text','text':'Voici le dossier de la salle.'}]}]; errs=[]; allege=0
    for i in range(20):
        j=tour(ms)
        if j.get('error'): errs.append((i,j['error'][:120])); break
        if lighten(ms): allege+=1
    chk('vingt échanges de suite, avec des images de plans : aucune erreur (avant : « bound to a different conversation » au premier allègement)', not errs, errs)
    chk('les anciennes images ont bien été allégées en route (le cas qui cassait)', allege>=1 and image_count(ms)<=12, (allege,image_count(ms)))
    chk('chaque demande porte le réglage « drop_block » et l\'en-tête bêta', len(SEEN)==20 and all(r['beta']=='thinking-binding-controls-2026-08-01' and r['thinking']=={'type':'adaptive','block_binding':{'prefix_mismatch_behavior':'drop_block'}} for r in SEEN), [(r['beta'],r['thinking']) for r in SEEN[:1]])
    chk('la fausse API a bien eu des blocs à écarter, et l\'a fait sans refuser', sum(r['dropped'] for r in SEEN)>=1 and all(r['verdict']=='200' for r in SEEN), [(r['dropped'],r['verdict']) for r in SEEN])
    chk('la passerelle n\'a rien retiré elle-même : les réflexions sont renvoyées telles quelles', SEEN[-1]['nthink']==19, SEEN[-1]['nthink'])
    # ---- 2. un modèle plus ancien, qui refuse le réglage lui-même : la passerelle recommence sans
    SEEN.clear(); MODE['m']='vieux'; j=post('/api/ai/chat',{'system':'s','messages':[{'role':'user','content':'bonjour'}],'tools':[]})
    chk('réglage refusé par l\'API (« Extra inputs are not permitted ») : deuxième essai sans réglage ni en-tête, et ça passe', not j.get('error') and j.get('essai')==2 and [r['verdict'] for r in SEEN]==['400 champ','200'] and SEEN[1]['thinking'] is None and SEEN[1]['beta']=='', (j,[(r['verdict'],r['beta']) for r in SEEN]))
    # ---- 3. réglage refusé ET blocs qui ne correspondent plus : troisième essai, sans aucun bloc de réflexion
    SEEN.clear(); MODE['m']='vieux_strict'; j=post('/api/ai/chat',{'system':'s','messages':ms,'tools':[]})
    v=[r['verdict'] for r in SEEN]; last=SEEN[-1]['ms'] if SEEN else []
    chk('trois essais : réglage refusé, puis bloc « lié à un autre échange », puis sans les blocs de réflexion → réponse', not j.get('error') and j.get('essai')==3 and v==['400 champ','400 lié','200'], (j.get('error'),v))
    chk('au troisième essai : plus aucune réflexion, mais tous les appels d\'outils et leurs résultats, dans l\'ordre', SEEN[-1]['nthink']==0 and len(last)==len(ms) and [m['role'] for m in last]==[m['role'] for m in ms] and sum(1 for m in last if m['role']=='assistant' for x in m['content'] if x['type']=='tool_use')==20, (SEEN[-1]['nthink'],len(last),len(ms)))
    # ---- 4. une autre erreur 400 : pas de nouvel essai, l'erreur est rendue telle quelle
    SEEN.clear(); MODE['m']='autre'; j=post('/api/ai/chat',{'system':'s','messages':[{'role':'user','content':'bonjour'}],'tools':[]})
    chk('autre erreur de l\'API : un seul appel, message rendu à la page', len(SEEN)==1 and 'max_tokens' in (j.get('error') or '') and j.get('code')=='api', (len(SEEN),j))
    # ---- 5. l'API refuse quoi qu'on fasse : trois essais au plus, puis l'erreur (pas de boucle)
    SEEN.clear(); MODE['m']='toujours'; j=post('/api/ai/chat',{'system':'s','messages':ms,'tools':[]})
    chk('refus persistant : la passerelle s\'arrête, sans boucler (2 appels : avec le réglage, puis sans les réflexions)', len(SEEN)==2 and SEEN[-1]['nthink']==0 and SEEN[-1]['verdict']=='200' or (len(SEEN)<=3 and bool(j.get('error'))), (len(SEEN),[r['verdict'] for r in SEEN],j.get('error')))
finally:
    g.terminate(); srv.shutdown()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
