# 4.90.0 — Benjamin, 4.12.2026, 19 h 31 : « l'export MVR n'a pas l'air de marcher, ça me fait un zip avec un xml dedans ».
# Le fichier s'appelait « projet.mvr.zip ». Un MVR EST un zip qui contient GeneralSceneDescription.xml (et les fiches GDTF), mais son extension doit être .mvr (norme MVR 1.6, DIN SPEC 15801).
#  1. le nom du fichier ;  2. le contenu relu sur la norme (racine 1.6, champs obligatoires, pas de fiche citée absente de l'archive, Geometries dans SceneObject) ;
#  3. le logiciel dit ce qu'il a exporté ;  4. aller-retour : le fichier se rouvre ici, appareils à la même place, même numéro, même adresse.
import sys, os, re, zipfile; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
import xml.etree.ElementTree as ET
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, str(info)[:700] if not c else '', flush=True); ok=ok and bool(c)
LUM="STAGE.S.objs.filter(o=>STAGE.typeOf(o).cat==='lum').sort((a,b)=>a.n-b.n).map(o=>({n:o.n,name:o.name,pos:o.pos,uni:o.uni,addr:o.addr,pan:o.pan,tilt:o.tilt,type:o.type}))"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1200,760); ev=pg.evaluate; pg.wait_for_function('window.DOCK && window.AI && window.PONTS')
    ev("AI.run('new_project',{name:'Essai MVR été',plein_air:true})"); pg.wait_for_timeout(400)
    r=ev("AI.run('add_objects',{items:[{type:'par-zoom',x:-2,y:4,z:-3,name:'Face jardin'},{type:'par-zoom',x:2,y:4,z:-3,name:'Face cour'},{type:'par-zoom',x:0,y:5,z:-6,name:'Contre & douche'}]})"); pg.wait_for_timeout(400)
    ev("(()=>{const L=STAGE.S.objs.filter(o=>STAGE.typeOf(o).cat==='lum');L.forEach((o,i)=>{o.uni=i===2?2:1;o.addr=1+i*20;o.pan=30*i;o.tilt=20+10*i});STAGE.touch&&STAGE.touch()})()")
    cube=ev("AI.run('add_objects',{items:[{type:'prat',x:1,y:0,z:-5,name:'Décor'}]})"); pg.wait_for_timeout(500)
    before=ev(LUM); chk('(repère : trois appareils génériques patchés et un objet de décor)', len(before)==3 and before[2]['uni']==2 and ev("STAGE.S.objs.length")==4, [r,cube,before])
    with pg.expect_download() as dl: ev("STAGE.runAct('xmvr')")
    name=dl.value.suggested_filename; path=dl.value.path(); pg.wait_for_timeout(500); toast=ev("document.querySelector('#toast')?.innerText||''")
    # ---- 1. le nom
    chk('le fichier s\'appelle « ….mvr », pas « ….mvr.zip »', name=='Essai_MVR_ete.mvr', name)
    # ---- 2. le contenu
    z=zipfile.ZipFile(path); names=z.namelist(); chk('c\'est une archive zip lisible, avec GeneralSceneDescription.xml à la racine, sans dossier', 'GeneralSceneDescription.xml' in names and not any('/' in n for n in names) and z.testzip() is None, names)
    chk('compression permise par la norme (sans, ou deflate)', all(i.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED) for i in z.infolist()), [i.compress_type for i in z.infolist()])
    raw=z.read('GeneralSceneDescription.xml'); xml=raw.decode('utf-8'); root=ET.fromstring(raw)
    chk('racine : MVR 1.6, fournisseur et version du logiciel', root.tag=='GeneralSceneDescription' and root.get('verMajor')=='1' and root.get('verMinor')=='6' and root.get('provider')=='StageFactory' and root.get('providerVersion')==ev("APP.version") and re.match(r'^\d+\.\d+\.\d+$',root.get('providerVersion') or ''), root.attrib)
    chk('Scene > Layers > Layer (nom, uuid) > ChildList', root.find('Scene/Layers') is not None and all(l.get('uuid') and l.find('ChildList') is not None for l in root.findall('Scene/Layers/Layer')) and len(root.findall('Scene/Layers/Layer'))>=2, xml[:400])
    fx=root.findall('.//Fixture'); so=root.findall('.//SceneObject'); UU=re.compile(r'^[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}$')
    chk('trois Fixture et un SceneObject, chacun avec un uuid bien formé et unique', len(fx)==3 and len(so)==1 and all(UU.match(e.get('uuid') or '') for e in fx+so) and len({e.get('uuid') for e in root.iter() if e.get('uuid')})==len([e for e in root.iter() if e.get('uuid')]), [e.get('uuid') for e in fx+so])
    chk('Fixture : FixtureID, FixtureIDNumeric et UnitNumber présents (obligatoires), égaux au numéro de l\'appareil', sorted(int(e.findtext('FixtureIDNumeric')) for e in fx)==[q['n'] for q in before] and all(e.findtext('FixtureID')==e.findtext('FixtureIDNumeric')==e.findtext('UnitNumber') for e in fx), [[e.findtext('FixtureID'),e.findtext('FixtureIDNumeric'),e.findtext('UnitNumber')] for e in fx])
    chk('appareil générique : aucune fiche GDTF citée (rien n\'est cité qui ne soit pas dans l\'archive), aucun .gdtf inventé', all(e.find('GDTFSpec') is None for e in fx) and not any(n.lower().endswith('.gdtf') for n in names), names)
    by={e.get('name'):e for e in fx}; ad={k:(e.findtext('Addresses/Address'),e.find('Addresses/Address').get('break')) for k,e in by.items()}
    chk('adresses absolues : univers 1 adresse 1 → 1 ; univers 1 adresse 21 → 21 ; univers 2 adresse 41 → 553', ad=={'Face jardin':('1','0'),'Face cour':('21','0'),'Contre & douche':('553','0')}, ad)
    M=lambda e:[float(v) for v in re.findall(r'-?\d+(?:\.\d+)?(?:e-?\d+)?',e.findtext('Matrix'))]
    m=M(by['Face jardin']); chk('Matrix : quatre vecteurs, position en millimètres, Z vers le haut (4 m → 4000)', len(m)==12 and abs(m[11]-4000)<1 and abs(m[9]+2000)<1 and re.match(r'^(\{[^{}]+\}){4}$',by['Face jardin'].findtext('Matrix')) is not None, by['Face jardin'].findtext('Matrix'))
    u,v,w=m[0:3],m[3:6],m[6:9]; dot=lambda a,c:sum(x*y for x,y in zip(a,c)); cr=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
    chk('… rotation propre : trois axes unitaires, perpendiculaires, repère direct', all(abs(dot(a,a)-1)<1e-4 for a in (u,v,w)) and abs(dot(u,v))<1e-4 and abs(dot(u,w))<1e-4 and abs(dot(v,w))<1e-4 and abs(dot(cr,w)-1)<1e-4, [u,v,w])
    s=so[0]; chk('SceneObject : Geometries, FixtureID et FixtureIDNumeric présents (obligatoires)', s.find('Geometries') is not None and s.find('FixtureID') is not None and (s.findtext('FixtureIDNumeric') or '').isdigit() and s.find('Matrix') is not None, ET.tostring(s)[:300])
    chk('nom avec « & » : XML valide, nom intact', 'Contre & douche' in by and 'Contre &amp; douche' in xml)
    # ---- 3. le logiciel le dit
    chk('message : combien d\'appareils, et que les génériques partent sans fiche GDTF', 'MVR exporté' in toast and '3 appareils' in toast and '3 sans fiche GDTF' in toast, toast)
    # ---- 4. aller-retour
    data=open(path,'rb').read(); import base64
    ev("AI.run('new_project',{name:'Retour',plein_air:true})"); pg.wait_for_timeout(400)
    ev("async ([b,n])=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));await STAGE.importFiles([new File([u],n)]);}",[base64.b64encode(data).decode(),name]); pg.wait_for_timeout(1500); after=ev(LUM)
    near=lambda a,c,t: all(abs(x-y)<=t for x,y in zip(a,c))
    chk('rouvert ici : trois appareils, mêmes noms, numéros, univers et adresses', [(q['n'],q['name'],q['uni'],q['addr']) for q in after]==[(q['n'],q['name'],q['uni'],q['addr']) for q in before], after)
    chk('… à la même place (au millimètre) et pointés pareil (au dixième de degré)', len(after)==3 and all(near(a['pos'],c['pos'],.0011) and abs(a['tilt']-c['tilt'])<.1 and abs(((a['pan']-c['pan']+180)%360)-180)<.1 for a,c in zip(after,before)), [[a['pos'],a['pan'],a['tilt'],c['pos'],c['pan'],c['tilt']] for a,c in zip(after,before)])
    chk('aucune erreur dans la page', not errs, errs[:3]); b.close()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
