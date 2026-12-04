# 4.87.0 — Benjamin, 4.12.2026, 7 h 38, sur la fenêtre « Gril à plusieurs travées » : « choix de travée horizontal ou vertical ».
# Le gril à travées laisse choisir le sens de ses ponts intermédiaires : de la face au lointain (départ, verticaux sur le plan) ou de jardin à cour (horizontaux sur le plan).
#  1. le calcul ;  2. la fenêtre (le choix, l'aperçu, poser) ;  3. « Modifier la structure » rouvre avec le sens gardé et sait le changer ;  4. l'assistant ;  5. un projet d'avant.
import sys, os, json, subprocess; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else '', flush=True); ok=ok and bool(c)
JS=r"""
import * as C from '%s/sceno-core.js'; const R={}, D=C.DEFAULT_SPEC;
const br=p=>({n:p.supports.length,t:p.towers.length,notes:p.notes,s:p.supports.map(s=>({nm:s.name,L:Math.round(Math.hypot(s.b.x-s.a.x,s.b.y-s.a.y)),a:s.a,b:s.b,legs:s.points.filter(q=>q.leg).length,mot:s.points.filter(q=>!q.leg&&q.kind==='hoist').map(q=>q.alongMm)}))});
R.opts=C.STRUCT_OPTS; R.note=C.STRUCTURES.find(s=>s.key==='travees').note;
R.fl=br(C.planStructure({...D,type:'travees',bays:3,mode:'tours'})); R.jc=br(C.planStructure({...D,type:'travees',bays:3,mode:'tours',bayDir:'jc'})); R.jcM=br(C.planStructure({...D,type:'travees',bays:4,mode:'moteurs',bayDir:'jc'}));
R.bad=br(C.planStructure({...D,type:'travees',bays:3,bayDir:'nimporte'})); R.rot=br(C.planStructure({...D,type:'travees',bays:2,bayDir:'jc',rotDeg:90}));
R.autre=br(C.planStructure({...D,type:'u',bayDir:'jc'})).n;
console.log(JSON.stringify(R));
""" % APP
r=subprocess.run(['node','--input-type=module','-e',JS],capture_output=True,text=True)
if r.returncode: print(r.stderr[-1500:])
R=json.loads(r.stdout) if r.returncode==0 else {}
chk('le calcul se charge hors de la page', bool(R))
if R:
    # DEFAULT_SPEC : 8 m de jardin à cour, 6 m de profondeur, centre x = 0, y = 3000
    chk('seul le gril à travées propose le sens', [k for k,v in R['opts'].items() if v.get('bayDir')]==['travees'], R['opts'])
    chk('la description du gril annonce les deux sens', 'de jardin à cour' in R['note'] and 'de la face au lointain' in R['note'], R['note'])
    f=R['fl']['s'][4:]; chk('départ inchangé : intermédiaires de la face au lointain (6 m, à x = ∓1,333 m)', R['fl']['n']==6 and all(s['a']['x']==s['b']['x'] and s['L']==6000 for s in f) and [s['a']['x'] for s in f]==[-1333,1333], f)
    j=R['jc']['s'][4:]; chk('de jardin à cour : 2 intermédiaires de 8 m, à 2 m et 4 m de la face, sans appui inventé', R['jc']['n']==6 and R['jc']['t']==4 and all(s['a']['y']==s['b']['y'] and s['L']==8000 and s['legs']==0 and s['mot']==[] for s in j) and [s['a']['y'] for s in j]==[2000,4000] and all(s['a']['x']==-4000 and s['b']['x']==4000 for s in j), j)
    chk('… numérotés de la face au lointain', [s['nm'] for s in j]==['Gril · travée 1','Gril · travée 2'], [s['nm'] for s in j])
    chk('… le cadre ne change pas', [(s['nm'],s['L']) for s in R['jc']['s'][:4]]==[(s['nm'],s['L']) for s in R['fl']['s'][:4]])
    chk('la note dit sur quels ponts ils s\'appuient', any('de jardin et de cour' in n for n in R['jc']['notes']) and any('de face et du lointain' in n for n in R['fl']['notes']) and not any('de jardin et de cour' in n for n in R['fl']['notes']), R['jc']['notes'])
    m=R['jcM']; chk('suspendu, 4 travées de jardin à cour : 7 ponts, 3 intermédiaires de 8 m avec deux moteurs chacun', m['n']==7 and m['t']==0 and all(s['L']==8000 and len(s['mot'])==2 and 0<s['mot'][0]<s['mot'][1]<8000 for s in m['s'][4:]), m['s'][4:])
    chk('une valeur inconnue = le sens de départ', [s['a'] for s in R['bad']['s']]==[s['a'] for s in R['fl']['s']])
    t=R['rot']['s'][4]; chk('la rotation s\'applique aussi (90° : l\'intermédiaire « jardin-cour » devient face-lointain)', t['a']['x']==t['b']['x'] and t['L']==8000, t)
    chk('les autres structures ignorent le réglage', R['autre']==3, R['autre'])
TR="(STAGE.S.sups||[]).filter(s=>s.kind==='truss')"
INFO="()=>%s.map(s=>({id:s.id,nm:s.name,L:Math.round(PONTS.len(s)),h:s.a.y===s.b.y,v:s.a.x===s.b.x,y:s.a.y,x:s.a.x,dir:s.spec&&s.spec.bayDir||null}))" % TR
SETM="([k,v])=>{const e=document.querySelector('#modal [data-sp=\"'+k+'\"]');if(!e)return false;e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}));return true}"
PA="(a)=>{const b=document.querySelector('#modal [data-pa=\"'+a+'\"]')||document.querySelector('[data-pa=\"'+a+'\"]');if(b){b.click();return 1}const t=document.createElement('button');t.dataset.pa=a;document.body.appendChild(t);t.click();t.remove();return 2}"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,950); ev=pg.evaluate; pg.wait_for_function('window.DOCK && window.PLAN && window.PONTS && STAGE.CERC')
    new=lambda: (ev("STAGE.loadShow({name:'Travées',objs:[]})"), pg.wait_for_timeout(250))
    new()
    # ---- 2. la fenêtre
    ev("PONTS.structOpen()"); pg.wait_for_timeout(200)
    chk('portique : pas de choix de sens', ev("!document.querySelector('#modal [data-sp=bayDir]')"))
    ev("document.querySelector('#modal [data-pa=stype][data-id=travees]').click()"); pg.wait_for_timeout(150)
    o=ev("[...document.querySelectorAll('#modal [data-sp=bayDir] option')].map(o=>[o.value,o.textContent,o.selected])")
    chk('gril à travées : le choix « Ponts intermédiaires », deux sens, « de la face au lointain » au départ', len(o)==2 and o[0][0]=='fl' and o[0][2] and o[1][0]=='jc' and o[1][1]=='Jardin-cour (horizontaux)' and o[0][1]=='Face-lointain (verticaux)', o)
    for k,v in [('lengthMm',8),('depthMm',6),('heightMm',5),('x',0),('y',4),('rotDeg',0),('series','prolyte-h30v'),('bays',3)]: ev(SETM,[k,v])
    pg.wait_for_timeout(150); n0=ev("document.querySelector('#stNotes')?document.querySelector('#stNotes').textContent:document.querySelector('#modal').textContent")
    ev(SETM,['bayDir','jc']); pg.wait_for_timeout(200); n1=ev("document.querySelector('#modal').textContent"); t=ev("document.querySelector('#stSum').textContent")
    chk('le choix se garde dans la fenêtre, l\'aperçu suit (6 ponts, note « de jardin et de cour »)', ev("document.querySelector('#modal [data-sp=bayDir]').value")=='jc' and '6 pont(s)' in t and 'de jardin et de cour' in n1 and 'de jardin et de cour' not in n0, t)
    chk('8 m se monte en H30V dans les deux sens : pas d\'alerte de longueur', 'ne tombe pas' not in n1, n1[-300:])
    ev(PA,'sok'); pg.wait_for_timeout(500); I=ev(INFO); mid=[x for x in I if 'travée' in x['nm']]
    chk('posé : 6 ponts, les 2 intermédiaires vont de jardin à cour (8 m), à 3 m et 5 m du nez de scène', len(I)==6 and len(mid)==2 and all(x['h'] and x['L']==8000 for x in mid) and sorted(x['y'] for x in mid)==[3000,5000], mid)
    chk('une seule structure, le sens est gardé avec elle', ev("PONTS.structs().length")==1 and all(x['dir']=='jc' for x in I), [x['dir'] for x in I])
    nd=ev("PONTS.nodes().map(n=>n.ways+(n.tower?'T':'')+(n.tee?'t':''))"); chk('4 angles sur tour et 4 tés, sur les ponts de jardin et de cour', sorted(nd)==['3T']*4+['3t']*4, nd)
    # ---- 3. modifier
    ev("(id)=>{PONTS.selStruct(PONTS.byId(id))}",I[0]['id']); ev(PA,'stEdit'); pg.wait_for_timeout(250)
    chk('« Modifier la structure » rouvre avec le sens « de jardin à cour »', ev("document.querySelector('#modal h1').textContent")=='Modifier la structure' and ev("document.querySelector('#modal [data-sp=bayDir]').value")=='jc')
    ev(SETM,['bayDir','fl']); pg.wait_for_timeout(150); ev(PA,'sok'); pg.wait_for_timeout(500); J=ev(INFO); mid=[x for x in J if 'travée' in x['nm']]
    chk('changé en « de la face au lointain » : mêmes 6 ponts, les 2 intermédiaires font 6 m, verticaux sur le plan', len(J)==6 and set(x['id'] for x in J)==set(x['id'] for x in I) and len(mid)==2 and all(x['v'] and x['L']==6000 for x in mid) and all(x['dir'] is None for x in J) and ev("PONTS.structs().length")==1, mid)
    ev("STAGE.undo()"); pg.wait_for_timeout(400); K=ev(INFO); mid=[x for x in K if 'travée' in x['nm']]; chk('annuler : retour au sens « de jardin à cour »', len(mid)==2 and all(x['h'] and x['L']==8000 and x['dir']=='jc' for x in mid), mid)
    d=json.loads(ev("STAGE.serialize()")); ev("(d)=>STAGE.loadShow(d)",d); pg.wait_for_timeout(500); K2=ev(INFO)
    chk('enregistré puis rouvert : le sens est toujours là', len(K2)==6 and all(x['dir']=='jc' for x in K2), [x['dir'] for x in K2])
    # ---- 4. l'assistant
    new(); r=ev("PONTS.aiStruct({type:'travees',longueur_m:8,profondeur_m:6,hauteur_m:5,travees:3,sens_travees:'jardin_cour',gamme:'prolyte-h30v',lointain_m:4})"); pg.wait_for_timeout(300); I=ev(INFO); mid=[x for x in I if 'travée' in x['nm']]
    chk('assistant : sens_travees « jardin_cour » pose les intermédiaires de jardin à cour', len(I)==6 and len(mid)==2 and all(x['h'] and x['L']==8000 for x in mid), (r,mid))
    new(); ev("PONTS.aiStruct({type:'travees',longueur_m:8,profondeur_m:6,hauteur_m:5,travees:3,gamme:'prolyte-h30v',lointain_m:4})"); pg.wait_for_timeout(300); mid=[x for x in ev(INFO) if 'travée' in x['nm']]
    chk('assistant sans le sens : de la face au lointain, comme avant', len(mid)==2 and all(x['v'] and x['L']==6000 for x in mid), mid)
    sch=ev("(AI.TOOLS||AI.tools||[]).find(t=>t.name==='poser_structure')");
    if sch: chk('la commande de l\'assistant décrit le réglage', sch['inputSchema']['properties'].get('sens_travees',{}).get('enum')==['face_lointain','jardin_cour'], list(sch['inputSchema']['properties']))
    # ---- 5. la structure ouverte ensuite garde le dernier réglage ? non : un nouveau gril repart du sens de départ seulement si on n'a rien choisi — on vérifie surtout qu'un projet d'avant (sans bayDir) se rouvre et se modifie
    ev("(()=>{for(const s of STAGE.S.sups)if(s.spec)delete s.spec.bayDir})()"); I=ev(INFO); ev("(id)=>{PONTS.selStruct(PONTS.byId(id))}",I[0]['id']); ev(PA,'stEdit'); pg.wait_for_timeout(250)
    chk('un gril d\'avant la 4.87 se rouvre en « de la face au lointain »', ev("document.querySelector('#modal [data-sp=bayDir]').value")=='fl')
    ev(PA,'sok'); pg.wait_for_timeout(400); mid=[x for x in ev(INFO) if 'travée' in x['nm']]; chk('… et « Appliquer » sans rien changer ne le déplace pas', len(mid)==2 and all(x['v'] and x['L']==6000 for x in mid), mid)
    errs=[e for e in errs if 'favicon' not in e]; chk('aucune erreur dans la page', not errs, errs[:3])
    print('TOUT BON' if ok else 'ÉCHECS'); b.close(); sys.exit(0 if ok else 1)
