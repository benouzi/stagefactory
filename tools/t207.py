# 4.90.0 — Benjamin, 4.12.2026, 16 h 09 : « et pourquoi je ne peux pas choisir le modèle pour l'assistant IA ? »
# Le modèle se réglait dans un champ de texte derrière ⚙, et ⚙ était dans l'en-tête que les fenêtres ancrables masquent : inatteignable. C'est maintenant une liste, dans la fenêtre même : les modèles que la clé peut utiliser, demandés à Anthropic (GET /v1/models) par la passerelle.
#  1. la passerelle : /api/ai/models (sans clé, avec clé, erreur de l'API) ;  2. la fenêtre ⚙ : liste, modèle courant choisi, changement enregistré et utilisé à la demande suivante ;
#  3. « Autre : saisir l'identifiant… » ;  4. liste indisponible : le champ libre reste, avec le motif.
import sys, os, json, time, subprocess, threading
sys.path.insert(0,'/home/claude/tools')
from http.server import BaseHTTPRequestHandler, HTTPServer
from playwright.sync_api import sync_playwright
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, str(info)[:600] if not c else '', flush=True); ok=ok and bool(c)
PORT=8807; API=8808; GW=os.environ.get('SF_GW','/home/claude/local/dist/StageFactory/serveur.js'); MODE={'m':'ok'}; SEEN=[]; GETS=[]
MODELS=[{'type':'model','id':'claude-essai-grand-9','display_name':'Claude Essai Grand 9','created_at':'2026-11-01T00:00:00Z','lifecycle':'active','line':'opus','capabilities':{'image_input':{'supported':True}}},
        {'type':'model','id':'claude-sonnet-5-5','display_name':'Claude Sonnet 5.5','created_at':'2026-09-01T00:00:00Z','lifecycle':'active','line':'sonnet','capabilities':{'image_input':{'supported':True}}},
        {'type':'model','id':'claude-essai-texte-1','display_name':'Claude Essai Texte 1','created_at':'2026-05-01T00:00:00Z','lifecycle':'deprecated','line':None,'capabilities':{'image_input':{'supported':False}}},
        {'type':'model','id':'claude-essai-retire-0','display_name':'Claude Essai Retiré','created_at':'2025-01-01T00:00:00Z','lifecycle':'retired','line':None,'capabilities':None}]
class H(BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def out(s,code,obj):
        d=json.dumps(obj).encode(); s.send_response(code); s.send_header('content-type','application/json'); s.send_header('content-length',str(len(d))); s.end_headers(); s.wfile.write(d)
    def do_GET(s):
        GETS.append({'path':s.path,'key':s.headers.get('x-api-key'),'ver':s.headers.get('anthropic-version')})
        if MODE['m']=='panne': return s.out(500,{'type':'error','error':{'type':'api_error','message':'Service momentanément indisponible'}})
        if not s.path.startswith('/models'): return s.out(404,{'type':'error','error':{'message':'inconnu'}})
        s.out(200,{'data':MODELS,'first_id':MODELS[0]['id'],'has_more':False,'last_id':MODELS[-1]['id']})
    def do_POST(s):
        b=json.loads(s.rfile.read(int(s.headers.get('content-length',0))) or b'{}'); SEEN.append(b)
        s.out(200,{'id':'m','type':'message','role':'assistant','model':b.get('model'),'usage':{},'content':[{'type':'text','text':'Bonjour.'}],'stop_reason':'end_turn'})
srv=HTTPServer(('127.0.0.1',API),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
os.system('rm -rf /tmp/appdata207')
env=dict(os.environ,APPDATA='/tmp/appdata207',AI_BASE='http://127.0.0.1:%d/'%API,PORT=str(PORT),ARTNET_PORT='16507',SACN_PORT='15607')
g=subprocess.Popen(['node',GW,'--no-open'],env=env,stdout=open('/tmp/t207.log','w'),stderr=subprocess.STDOUT); time.sleep(2.5)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1300,'height':850}); pg.set_default_timeout(240000); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e))); pg.goto('http://localhost:%d/'%PORT); pg.wait_for_function("window.STAGE && window.AI && document.querySelector('#loader').style.display==='none'"); ev=pg.evaluate
    F="(u)=>fetch(u).then(r=>r.json())"
    # ---- 1. la passerelle
    j=ev(F,'/api/ai/models'); chk('sans clé : pas de liste, et c\'est dit', j.get('code')=='no_key' and not GETS, j)
    ev("fetch('/api/ai/key',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({key:'sk-ant-essai-0123456789abcdef0123'})}).then(r=>r.json())")
    j=ev(F,'/api/ai/models'); ids=[m['id'] for m in j.get('models',[])]
    chk('avec la clé : la liste vient de l\'API (GET …/models, clé et version en en-tête)', len(GETS)==1 and GETS[0]['path'].startswith('/models') and 'limit=100' in GETS[0]['path'] and GETS[0]['key']=='sk-ant-essai-0123456789abcdef0123' and GETS[0]['ver']=='2023-06-01', GETS)
    chk('les modèles retirés n\'y sont pas ; les autres gardent leur nom, leur état et s\'ils lisent les images', ids==['claude-essai-grand-9','claude-sonnet-5-5','claude-essai-texte-1'] and j['models'][0]['name']=='Claude Essai Grand 9' and j['models'][2]['lifecycle']=='deprecated' and j['models'][2]['images'] is False and j['models'][0]['images'] is True and j['current']=='claude-sonnet-5-5', j)
    # ---- 2. dans la fenêtre de l'assistant : le modèle se choisit sous la zone de saisie (l'en-tête et son ⚙ sont masqués dans les fenêtres ancrables)
    ev("AI.toggle(true)"); pg.wait_for_function("AI.st.sample && AI.st.local && AI.st.local.hasKey && AI.st.local.models && !!document.querySelector('#aiQuick')")
    vis=ev("(()=>{const r=document.querySelector('#aiQuick').getBoundingClientRect(),c=document.querySelector('#aiPanel .am [data-ai=cfg]').getBoundingClientRect(),h=document.querySelector('#aiPanel .ah [data-ai=cfg]').getBoundingClientRect();return [r.width,r.height,c.width,h.width,document.body.classList.contains('dv')]})()")
    chk('la liste « Modèle » et « ⚙ Clé » sont visibles dans la fenêtre (interface à fenêtres, où le ⚙ d\'en-tête est masqué)', vis[0]>80 and vis[1]>15 and vis[2]>10 and vis[4] and vis[3]==0, vis)
    op=ev("[...document.querySelectorAll('#aiQuick option')].map(o=>[o.value,o.textContent,o.selected])")
    chk('… les modèles de la clé, celui en service choisi, puis « Autre… »', [o[0] for o in op]==['claude-essai-grand-9','claude-sonnet-5-5','claude-essai-texte-1','__other'] and [o[2] for o in op]==[False,True,False,False] and op[1][1]=='Claude Sonnet 5.5' and 'bientôt retiré' in op[2][1] and 'sans images' in op[2][1], op)
    pg.fill('#aiTxt','ma demande en cours'); pg.select_option('#aiQuick','claude-essai-grand-9'); pg.wait_for_function("AI.st.local.model==='claude-essai-grand-9'")
    chk('choisir un modèle l\'enregistre aussitôt ; la clé n\'a pas bougé, le texte en cours de saisie non plus', ev(F,'/api/ai/status')['model']=='claude-essai-grand-9' and ev(F,'/api/ai/status')['hasKey'] is True and ev("document.querySelector('#aiTxt').value")=='ma demande en cours' and ev("document.querySelector('#aiQuick').value")=='claude-essai-grand-9')
    pg.fill('#aiTxt',''); ev("(t)=>{AI.send(t)}",'bonjour'); pg.wait_for_function("!AI.st.busy && AI.st.log.length>0",timeout=120000)
    chk('la demande suivante part avec ce modèle', SEEN and SEEN[-1].get('model')=='claude-essai-grand-9', SEEN[-1].get('model') if SEEN else None)
    # ---- 3. les réglages (⚙ Clé) : la même liste, avec l'identifiant ; « Autre » pour saisir à la main
    pg.click('#aiPanel .am [data-ai=cfg]'); pg.wait_for_function("!!document.querySelector('#aiModelSel')")
    op=ev("[...document.querySelectorAll('#aiModelSel option')].map(o=>[o.value,o.textContent,o.selected])")
    chk('⚙ : la liste avec les identifiants, le modèle en service choisi', [o[0] for o in op]==['claude-essai-grand-9','claude-sonnet-5-5','claude-essai-texte-1','__other'] and [o[2] for o in op]==[True,False,False,False] and 'Claude Sonnet 5.5 — claude-sonnet-5-5' in op[1][1] and 'ne lit pas les images' in op[2][1], op)
    chk('… pas de champ libre tant qu\'on ne choisit pas « Autre »', ev("!document.querySelector('#aiModel')") and 'donnée par Anthropic' in ev("document.querySelector('#aiPanel').textContent"))
    pg.fill('#aiKey','sk-ant-autre-cle-0123456789abcdef'); pg.select_option('#aiModelSel','__other'); pg.wait_for_function("!!document.querySelector('#aiModel')")
    chk('« Autre » : le champ libre apparaît, et la clé en cours de saisie n\'est pas effacée', ev("document.querySelector('#aiKey').value")=='sk-ant-autre-cle-0123456789abcdef' and ev("document.querySelector('#aiModelSel').value")=='__other')
    pg.fill('#aiKey',''); pg.fill('#aiModel','claude-mon-modele-a-moi'); pg.click('#aiPanel [data-ai=savekey]'); pg.wait_for_function("AI.st.local.model==='claude-mon-modele-a-moi' && !AI.st.cfg")
    chk('identifiant saisi à la main : enregistré, et affiché dans la liste de la fenêtre', ev(F,'/api/ai/status')['model']=='claude-mon-modele-a-moi' and ev("document.querySelector('#aiQuick').value")=='claude-mon-modele-a-moi' and ev("document.querySelectorAll('#aiQuick option').length")==5)
    pg.select_option('#aiQuick','__other'); pg.wait_for_function("!!document.querySelector('#aiModel')")
    chk('« Autre… » depuis la fenêtre ouvre les réglages sur le champ libre', ev("document.querySelector('#aiModelSel').value")=='__other' and ev(F,'/api/ai/status')['model']=='claude-mon-modele-a-moi')
    pg.click('#aiPanel [data-ai=cfgback]'); pg.wait_for_function("!!document.querySelector('#aiQuick')")
    # ---- 4. liste indisponible
    MODE['m']='panne'; j=ev(F,'/api/ai/models'); chk('API en panne : la passerelle rend le motif, sans liste', 'indisponible' in (j.get('error') or '') and 'models' not in j, j)
    pg.click('#aiPanel .am [data-ai=cfg]'); pg.wait_for_function("document.querySelector('#aiPanel').textContent.includes('Liste des modèles indisponible')")
    chk('⚙ sans liste : le champ libre reste, avec le motif', ev("!!document.querySelector('#aiModel') && !document.querySelector('#aiModelSel')") and ev("document.querySelector('#aiModel').value")=='claude-mon-modele-a-moi')
    pg.click('#aiPanel [data-ai=cfgback]'); pg.wait_for_function("!!document.querySelector('#aiQuick')")
    chk('… et la fenêtre garde le modèle en service, avec « Autre… »', ev("[...document.querySelectorAll('#aiQuick option')].map(o=>o.value)")==['claude-mon-modele-a-moi','__other'])
    chk('aucune erreur dans la page', not errs, errs[:3]); b.close()
finally:
    g.terminate(); srv.shutdown()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
