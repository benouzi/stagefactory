# 4.83.0 — l'assistant de la version installée, après la capture de Benjamin du 2.12.2026 (« l'assistant IA est pas doué » : trois demandes, trois « C'est fait. », rien de posé).
# Le modèle est joué par un faux service (réponses écrites d'avance) ; la passerelle et la page sont les vraies (dist).
#  A. un festival en plein air : new_project plein_air, poser_scene, poser_structure, projecteurs accrochés sur un pont — tout est réellement posé ;
#  B. une réponse coupée par la limite de longueur : la commande incomplète n'est PAS exécutée, le modèle est prévenu et reprend en plus petit ;
#  C. toujours coupée : la réponse le dit, rien n'est annoncé comme fait ;   D. ni outil ni texte : « Je n'ai rien fait », jamais « C'est fait. » ;
#  E. un type inconnu, un pont inconnu : dits dans la réponse ;   F. la demande part avec 16 000 jetons de réponse, les règles de franchise, le lieu et les ponts.
import subprocess,time,os,json,sys,threading,shutil
from http.server import BaseHTTPRequestHandler, HTTPServer
from playwright.sync_api import sync_playwright
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:500] if not c else '',flush=True)
    if not c: bad.append(m)
PORT=8797; API=8799; SCRIPT=[]; SEEN=[]
T=lambda s: {'content':[{'type':'text','text':s}],'stop_reason':'end_turn'}
U=lambda name,inp,i='u1': {'content':[{'type':'tool_use','id':i+str(len(SEEN)),'name':name,'input':inp}],'stop_reason':'tool_use'}
CUT=lambda: {'content':[{'type':'text','text':'Je pose les projecteurs.'},{'type':'tool_use','id':'cut'+str(len(SEEN)),'name':'add_objects','input':{}}],'stop_reason':'max_tokens'}
class H(BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def do_POST(s):
        b=json.loads(s.rfile.read(int(s.headers.get('content-length',0))) or b'{}'); SEEN.append(b)
        r=SCRIPT.pop(0) if SCRIPT else T('(plus rien de prévu)'); r=r() if callable(r) else r
        d=json.dumps(dict(id='m',type='message',role='assistant',model='x',usage={},**r)).encode(); s.send_response(200); s.send_header('content-type','application/json'); s.send_header('content-length',str(len(d))); s.end_headers(); s.wfile.write(d)
srv=HTTPServer(('127.0.0.1',API),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
shutil.rmtree('/tmp/appdata197',ignore_errors=True)
env=dict(os.environ,APPDATA='/tmp/appdata197',AI_BASE='http://127.0.0.1:%d/'%API,PORT=str(PORT),ARTNET_PORT='16497',SACN_PORT='15597')
g=subprocess.Popen(['node','/home/claude/local/dist/StageFactory/serveur.js','--no-open'],env=env,stdout=open('/tmp/t197.log','w'),stderr=subprocess.STDOUT); time.sleep(2)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1300,'height':850}); pg.set_default_timeout(240000); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e))); pg.goto('http://localhost:%d/'%PORT); pg.wait_for_function("window.STAGE && window.AI && window.PONTS && document.querySelector('#loader').style.display==='none'"); ev=pg.evaluate
    ev("fetch('/api/ai/key',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({key:'sk-ant-essai-0123456789abcdef0123'})}).then(r=>r.json())"); ev("AI.toggle(true)"); pg.wait_for_function("AI.st.sample && AI.st.local && AI.st.local.hasKey")
    def dire(txt):
        ev("(t)=>{AI.send(t)}",txt); pg.wait_for_function("!AI.st.busy",timeout=120000); return ev("AI.st.log[AI.st.log.length-1].text")
    names=ev("AI.TOOLS.map(t=>t.name)"); ok(all(n in names for n in ['poser_structure','poser_scene','lire_structures']),'outils : poser_structure, poser_scene, lire_structures',names)
    # A. le festival de la capture
    ev("STAGE.loadShow({name:'Salle',objs:[],cues:[],lib:[],follow:false,salle:{type:'onex'}})"); time.sleep(.5)
    SCRIPT[:]=[lambda: U('new_project',{'name':'Festival rock','plein_air':True}), lambda: U('poser_scene',{'largeur_m':12,'profondeur_m':8,'hauteur_m':1.2}), lambda: U('poser_structure',{'type':'gril','longueur_m':12,'profondeur_m':8,'hauteur_m':7,'lointain_m':4,'gamme':'prolyte-h30v'}),
      lambda: U('add_objects',{'items':[{'type':'spot','pont':'Gril · face','x':-5+2*i,'z':0,'group':'Face'} for i in range(6)]+[{'type':'spot','pont':'Gril · lointain','x':-4+4*i,'z':-8,'group':'Contres'} for i in range(3)]}), T('Projet en plein air créé : une scène de 12 × 8 m, un gril sur quatre tours, 6 projecteurs de face et 3 contres accrochés aux ponts.')]
    r=dire('une scène extérieure pour un festival rock en plein air, scène de 8x12, pose les structures et les lumières'); time.sleep(.6)
    st=ev("({open:!!APP.venue.open,prat:STAGE.S.objs.filter(o=>STAGE.typeOf(o).kind==='riser'&&!o.dress).length,ponts:(STAGE.S.sups||[]).filter(s=>s.kind==='truss').map(s=>s.name),lum:STAGE.S.objs.filter(o=>STAGE.typeOf(o).cat==='lum').map(o=>[o.hang,(PONTS.byId(o.sid)||{}).name,Math.round(o.pos[1]*10)/10,o.grp])})")
    ok(st['open'],'A. le projet est en plein air (plus de salle à rideaux)',st)
    ok(st['prat']==48,'A. la scène de 12 × 8 m est posée : 48 praticables',st['prat'])
    ok(len(st['ponts'])==4 and 'Gril · face' in st['ponts'],'A. le gril est posé : quatre ponts',st['ponts'])
    ok(len(st['lum'])==9 and all(l[0]=='pont' for l in st['lum']) and [l[1] for l in st['lum']].count('Gril · face')==6 and all(6<l[2]<7.2 for l in st['lum']),'A. les 9 projecteurs sont accrochés sous les ponts, à leur hauteur',st['lum'])
    ok(r.startswith('Projet en plein air créé') and "C'est fait" not in r,'A. la réponse est celle du modèle',r)
    ok(SEEN[0].get('max_tokens')==16000,'F. la demande part avec 16 000 jetons de réponse (2 000 avant : la commande était coupée)',SEEN[0].get('max_tokens'))
    c0=SEEN[0]['messages'][-1]['content']; c4=SEEN[4]['messages'][0]['content'] if isinstance(SEEN[4]['messages'][0]['content'],str) else ''
    ok('Ne dis jamais qu\'une chose est faite' in c0 and 'QUESTION' in c0 and 'plein_air' in c0,'F. les règles de franchise et le plein air sont dans la demande',c0[:300])
    # B. réponse coupée, puis reprise
    n0=len(SEEN); nl=ev("STAGE.S.objs.length")
    SCRIPT[:]=[CUT, lambda: U('add_objects',{'items':[{'type':'spot','pont':'Gril · jardin','x':-6,'z':-3},{'type':'spot','pont':'Gril · cour','x':6,'z':-3}]}), T('')]
    r=dire('ajoute des latéraux'); time.sleep(.4)
    ctx=SEEN[n0]['messages'][-1]['content']; ok('PLEIN AIR' in ctx and 'PONTS POSÉS' in ctx and 'Gril · face : -6,0 à 6,0, ' in ctx,'F. le lieu et les ponts posés sont décrits au modèle',ctx[ctx.find('LIEU'):ctx.find('LIEU')+500])
    m2=SEEN[n0+1]['messages']; ok(m2[-1]['role']=='user' and 'coupée' in str(m2[-1]['content']) and 'PAS été exécutée' in str(m2[-1]['content']) and all(bk.get('type')!='tool_use' for bk in m2[-2]['content']),'B. réponse coupée : le modèle est prévenu, la commande incomplète est retirée',m2[-2:])
    ok(ev("STAGE.S.objs.length")==nl+2,'B. seule la commande complète est exécutée (2 objets)',ev("STAGE.S.objs.length")-nl)
    ok("C'est fait" not in r and 'objets posés : 2 objet(s) posé(s)' in r,'B. sans texte du modèle, la réponse est le relevé réel des outils',r)
    # C. toujours coupée
    nl=ev("STAGE.S.objs.length"); SCRIPT[:]=[CUT,CUT,CUT]; r=dire('pose cent projecteurs'); time.sleep(.3)
    ok(ev("STAGE.S.objs.length")==nl and 'coupée' in r and "C'est fait" not in r,'C. toujours coupée : rien n\'est posé, et la réponse le dit',r)
    # D. ni outil ni texte
    SCRIPT[:]=[T('')]; r=dire('hmm'); ok(r.startswith('Je n\'ai rien fait') and "C'est fait" not in r,'D. ni outil ni texte : « Je n\'ai rien fait »',r)
    # E. type et pont inconnus
    nl=ev("STAGE.S.objs.length"); SCRIPT[:]=[lambda: U('add_objects',{'items':[{'type':'laser-qui-nexiste-pas'},{'type':'spot','pont':'Pont fantôme','x':0,'z':-2}]}), T('')]; r=dire('pose un laser et un spot sur le pont fantôme'); time.sleep(.3)
    ok('laser-qui-nexiste-pas' in r and 'Pont fantôme' in r and '1 objet(s) posé(s)' in r,'E. type inconnu et pont inconnu dits dans la réponse',r)
    res=json.loads(SEEN[-1]['messages'][-1]['content'][0]['content']); ok(res.get('typesInconnus')==['laser-qui-nexiste-pas'] and 'Gril · face' in res.get('pontsDisponibles',[]),'E. l\'outil rend au modèle les types inconnus et les ponts qui existent',res)
    # une question : lire_structures répond
    SCRIPT[:]=[lambda: U('lire_structures',{}), T('Les projecteurs sont sous le gril : 6 sur le pont de face, 3 sur celui du lointain, 1 de chaque côté.')]; r=dire('les lumières sont où ?'); res=json.loads(SEEN[-1]['messages'][-1]['content'][0]['content'])
    ok(len(res['ponts'])==4 and [q['accroches'] for q in res['ponts'] if q['nom']=='Gril · face']==[6] and r.startswith('Les projecteurs sont sous le gril'),'une question : lire_structures rend les ponts et ce qui y est accroché, le modèle répond',res)
    # un cercle hors catalogue : rien n'est posé
    SCRIPT[:]=[lambda: U('poser_structure',{'type':'cercle_suspendu','diametre_m':5}), T('')]; nl=ev("STAGE.S.objs.length"); r=dire('un cercle de 5 m'); ok(ev("STAGE.S.objs.length")==nl and 'ÉCHEC' in r and 'catalogue' in r,'un cercle hors catalogue : rien n\'est posé, et c\'est dit',r)
    SCRIPT[:]=[lambda: U('poser_structure',{'type':'cercle_suspendu','diametre_m':6,'points':4,'hauteur_m':6}), T('')]; r=dire('un cercle de 6 m'); ok(ev("STAGE.S.objs.filter(o=>o.circ).length")==1 and 'Cercle Prolyte H30V Ø 6 m' in r,'un cercle du catalogue est posé',r)
    ev("AI.st.log.length&&document.querySelector('[data-ai=undo]')&&0"); ok(not errs,'aucune erreur dans la page',errs[:3]); b.close()
finally:
    g.terminate(); srv.shutdown()
print('TOUT BON' if not bad else '%d échec(s) : %s'%(len(bad),bad)); sys.exit(1 if bad else 0)
