# 4.78.0 — projet vide au démarrage ; format .sfproj (enregistrer, rouvrir, refus d'un faux fichier) ; projets récents ; exports Vectorworks (DXF du plan, données Spotlight)
import sys, os, json, zipfile, io; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else ''); ok=ok and bool(c)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900); ev=pg.evaluate; pg.wait_for_function('window.FILES && window.DOCK && window.GCLED && window.PLUGINS && PLUGINS.ready')
    chk('démarrage : projet vide', ev("STAGE.S.objs.length")==0 and ev("STAGE.S.name")=='Sans titre')
    # un projet : 3 projecteurs patchés, un pont, une forme, des barres LED
    ev("(()=>{const t=STAGE.LIBALL().find(t=>t.id==='spot'); let i=0; for(const x of [-2,0,2]){const o=STAGE.defaults(t); o.pos=[x,5,-2]; o.n=++i; o.uni=1; o.addr=1+(i-1)*STAGE.modeCh(o); o.name='Spot '+i; o.grp='Contres'; STAGE.S.objs.push(o); STAGE.build(o);} STAGE.S.name='Essai fichiers'; STAGE.S.sups.push({id:'tr1',kind:'truss',name:'Pont face',a:{x:-3000,y:1000},b:{x:3000,y:1000},zMm:5000,sectionMm:290,points:[]}); STAGE.S.shapes.push({id:'sh1',k:'poly',p:[[-1,1],[1,1],[1,2],[-1,2]],closed:true,h:0,y:0}); GCLED.api({action:'ligne',points:[[-1,2,-3],[1,2,-3]]}); STAGE.touch()})()"); pg.wait_for_timeout(500)
    with pg.expect_download() as dl: ev("FILES.saveProj()")
    f=dl.value; path='/tmp/t183.sfproj'; f.save_as(path); chk('fichier enregistré : Essai_fichiers.sfproj', f.suggested_filename=='Essai_fichiers.sfproj', f.suggested_filename)
    z=zipfile.ZipFile(path); man=json.loads(z.read('manifest.json')); pr=json.loads(z.read('projet.json'))
    chk('contenu : manifeste (format, nom, modules réclamés) et projet complet', man['format']=='stagefactory-project' and man['nom']=='Essai fichiers' and man['modules']==['led-garagecube'] and man['contenu']['objets']==3 and len(pr['objs'])==3 and len(pr['ext']['gc']['bars'])==2, man)
    chk('la version du logiciel est notée', man['logiciel'].startswith('StageFactory 4.'), man['logiciel'])
    ev("STAGE.loadShow(STAGE.blankShow())"); pg.wait_for_timeout(400); chk('projet vidé', ev("STAGE.S.objs.length")==0 and ev("GCLED.count")==0)
    pg.set_input_files('input[type=file]', path) if pg.locator('input[type=file]').count() else None
    data=list(open(path,'rb').read()); ev("(d)=>STAGE.importFiles([new File([new Uint8Array(d)],'Essai_fichiers.sfproj')])",data); pg.wait_for_timeout(1500)
    chk('rouvert depuis le .sfproj : projecteurs, pont, forme, barres LED, nom', ev("[STAGE.S.objs.length, STAGE.S.sups.length, STAGE.S.shapes.length, GCLED.count, STAGE.S.name]")==[3,1,1,2,'Essai fichiers'], ev("[STAGE.S.objs.length, STAGE.S.sups.length, STAGE.S.shapes.length, GCLED.count, STAGE.S.name]"))
    bad=io.BytesIO(); zipfile.ZipFile(bad,'w').writestr('autre.txt','x'); r=ev("(d)=>FILES.unpack(new Uint8Array(d)).then(()=>'ok',e=>e.message)",list(bad.getvalue())); chk('un autre fichier est refusé avec un message clair', 'pas un projet StageFactory' in r, r)
    r=ev("(async()=>{const z=await STAGE.zipLib(), e=s=>new TextEncoder().encode(s); return FILES.unpack(z.zipSync({'manifest.json':e(JSON.stringify({format:'stagefactory-project',formatVersion:99})),'projet.json':e('{}')})).then(()=>'ok',x=>x.message)})()"); chk('un projet d\'une version future : on demande de mettre à jour', 'plus récente' in r, r)
    # récents
    R=ev("FILES.recents().map(r=>r.name)"); chk('projets récents : le projet y est', R==['Essai fichiers'], R)
    ev("(()=>{STAGE.S.name='Second projet'; STAGE.touch()})()"); 
    with pg.expect_download(): pg.keyboard.press('Control+Shift+S')
    pg.wait_for_timeout(400); chk('Ctrl+Maj+S enregistre aussi ; deux récents, le dernier en tête', ev("FILES.recents().map(r=>r.name)")==['Second projet','Essai fichiers'])
    pg.click('#menus >> text=Fichier'); pg.wait_for_timeout(300); mt=ev("[...document.querySelectorAll('.mi')].map(e=>e.innerText.replace(/\\s+/g,' ').trim())")
    chk('menu Fichier : les récents, « Enregistrer une copie… », les exports Vectorworks', any(x.startswith('Récent : Second projet') for x in mt) and any('.sfproj' in x for x in mt) and any('plan en DXF' in x for x in mt) and any('Spotlight' in x for x in mt), mt)
    ev("STAGE.loadShow(STAGE.blankShow())"); pg.locator('.mi', has_text='Récent : Essai fichiers').click(); pg.wait_for_function("STAGE.S.name==='Essai fichiers' && STAGE.S.objs.length===3", timeout=20000); chk('clic sur un récent : le projet se rouvre', True)
    # Vectorworks
    d=ev("FILES.dxf()"); t=d['text']; chk('DXF : en-tête, millimètres, calques par métier', t.startswith('0\nSECTION\n2\nHEADER') and '$INSUNITS\n70\n4' in t and all(l in d['layers'] for l in ['SF-LUMIERE','SF-STRUCTURES','SF-DESSIN','SF-LED']) and t.rstrip().endswith('EOF'), d['layers'])
    chk('DXF : un cercle par projecteur à sa place (x en mm, profondeur vers le haut)', t.count('CIRCLE')==3 and '10\n-2000\n20\n2000' in t, t.count('CIRCLE'))
    chk('DXF : le pont (4 traits), la forme (4), les 2 barres LED, les textes sans accent', 'SF-LED\n10\n-1000\n20\n3000' in t and 'Pont face' in t and 'Spot 1' in t)
    c=ev("FILES.spot()"); rows=[r.split('\t') for r in c['text'].strip().split('\r\n')]
    chk('Spotlight : 3 appareils, colonnes attendues, positions en mm', c['n']==3 and rows[0][:6]==['Inst Type','Position','Unit Number','Purpose','Channel','Universe'] and rows[1][10:13]==['-2000','2000','5000'] and rows[1][6]=='1/1' and rows[1][3]=='Contres', rows[:2])
    with pg.expect_download() as dl: ev("FILES.saveDxf()")
    chk('le DXF se télécharge', dl.value.suggested_filename=='Essai_fichiers-plan.dxf', dl.value.suggested_filename)
    chk('aucune erreur', not errs, errs[:4]); b.close()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
