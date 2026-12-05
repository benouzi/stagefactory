# 4.90.0 — Benjamin, 4.12.2026, 19 h 31 : « l'export MVR n'a pas l'air de marcher, ça me fait un zip avec un xml dedans ».
# Le fichier s'appelait « projet.mvr.zip ». Un MVR EST un zip qui contient GeneralSceneDescription.xml (et les fiches GDTF), mais son extension doit être .mvr (norme MVR 1.6, DIN SPEC 15801).
#  1. le nom du fichier ;  2. le contenu relu sur la norme (racine 1.6, champs obligatoires, pas de fiche citée absente de l'archive, Geometries dans SceneObject) ;
#  3. le logiciel dit ce qu'il a exporté ;  4. aller-retour : le fichier se rouvre ici, appareils à la même place, même numéro, même adresse.
# 4.91.0 — idées 2 et 3 acceptées par Benjamin (« fais 1 2 et 3 ») :
#  5. avant l'export, la fenêtre dit quels modèles partent sans fiche GDTF et propose de les chercher / attacher ; fiche attachée → le modèle quitte la liste ;
#  6. les volumes : chaque décor et chaque pont part avec son maillage .glb (Geometry3D), les ponts en Truss, matrice sans rotation.
import sys, os, re, zipfile, json, struct, base64; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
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
    # ---- 5. la fenêtre d'avant l'export
    ev("STAGE.runAct('xmvr')"); pg.wait_for_function("document.querySelector('#modal').style.display!=='none' && !!document.querySelector('#mvrMiss')")
    txt=ev("document.querySelector('#modal').innerText"); rows=ev("[...document.querySelectorAll('#mvrMiss > div')].map(d=>[d.innerText.replace(/\\s+/g,' ').trim(),d.querySelectorAll('button').length])")
    chk('avant l\'export : la fenêtre dit combien d\'appareils partent sans fiche GDTF, et pourquoi c\'est gênant', '3 appareils sur 3' in txt and 'sans fiche GDTF' in txt and 'sans type' in txt, txt[:300])
    chk('… le modèle générique est listé, sans bouton de recherche (il n\'a pas de fiche possible)', len(rows)==1 and '3 appareils' in rows[0][0] and 'modèle générique' in rows[0][0] and rows[0][1]==0, rows)
    with pg.expect_download() as dl: pg.click('#modal [data-a=xmvrgo]')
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
    # ---- 6. les volumes
    def glb(nm):
        d=z.read(nm); magic,ver,ln=struct.unpack('<4sII',d[:12]); jl,jt=struct.unpack('<I4s',d[12:20]); J=json.loads(d[20:20+jl]); acc=[J['accessors'][pr['attributes']['POSITION']] for me in J['meshes'] for pr in me['primitives']]
        mn=[min(a['min'][k] for a in acc) for k in range(3)]; mx=[max(a['max'][k] for a in acc) for k in range(3)]; return {'magic':magic,'ver':ver,'len':ln==len(d),'J':J,'min':mn,'max':mx,'tri':sum(a['count'] for a in acc)//3}
    g3=s.find('Geometries/Geometry3D'); gn=g3.get('fileName') if g3 is not None else None
    chk('le décor cite un fichier .glb qui est bien dans l\'archive, à la racine', bool(gn) and gn.endswith('.glb') and gn in names, [gn,names])
    G=glb(gn) if gn in names else None
    chk('… un vrai glTF 2.0 binaire, sans extension obligatoire (règle de la norme MVR)', G and G['magic']==b'glTF' and G['ver']==2 and G['len'] and not G['J'].get('extensionsRequired') and G['J']['asset']['version']=='2.0', G and [G['magic'],G['ver'],G['J'].get('extensionsRequired')])
    ext=[G['max'][k]-G['min'][k] for k in range(3)] if G else None
    chk('… aux cotes du praticable (2 × 1 m, dessus à 0,40 m), en mètres, Y vers le haut, posé sur son point de référence', G and abs(ext[0]-2)<.06 and abs(ext[2]-1)<.06 and .3<G['max'][1]<=.45 and abs(G['min'][1])<.02 and G['tri']>=12, [ext,G and G['min'],G and G['max']])
    ms=M(s); chk('… matrice sans rotation, à la place de l\'objet (x 1 m, lointain 5 m → y +5000, sol)', ms[:9]==[1,0,0,0,1,0,0,0,1] and abs(ms[9]-1000)<1 and abs(ms[10]-5000)<1 and abs(ms[11])<1, ms)
    chk('nom avec « & » : XML valide, nom intact', 'Contre & douche' in by and 'Contre &amp; douche' in xml)
    # ---- 3. le logiciel le dit
    chk('message : combien d\'appareils, que les génériques partent sans fiche GDTF, et combien de volumes', 'MVR exporté' in toast and '3 appareils' in toast and '3 sans fiche GDTF' in toast and '1 volume' in toast, toast)
    # ---- 4. aller-retour
    data=open(path,'rb').read(); import base64
    ev("AI.run('new_project',{name:'Retour',plein_air:true})"); pg.wait_for_timeout(400)
    ev("async ([b,n])=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));await STAGE.importFiles([new File([u],n)]);}",[base64.b64encode(data).decode(),name]); pg.wait_for_timeout(1500); after=ev(LUM)
    near=lambda a,c,t: all(abs(x-y)<=t for x,y in zip(a,c))
    chk('rouvert ici : trois appareils, mêmes noms, numéros, univers et adresses', [(q['n'],q['name'],q['uni'],q['addr']) for q in after]==[(q['n'],q['name'],q['uni'],q['addr']) for q in before], after)
    chk('… à la même place (au millimètre) et pointés pareil (au dixième de degré)', len(after)==3 and all(near(a['pos'],c['pos'],.0011) and abs(a['tilt']-c['tilt'])<.1 and abs(((a['pan']-c['pan']+180)%360)-180)<.1 for a,c in zip(after,before)), [[a['pos'],a['pan'],a['tilt'],c['pos'],c['pan'],c['tilt']] for a,c in zip(after,before)])
    # ---- 6 (suite). un gril, deux praticables identiques, un troisième tourné ; puis une fiche GDTF attachée à une référence du catalogue
    ev("AI.run('new_project',{name:'Volumes',plein_air:true})"); pg.wait_for_timeout(400); ev("document.querySelector('[data-dom=rig]').click()"); pg.wait_for_timeout(300)
    ev("PONTS.aiStruct({type:'gril',longueur_m:8,profondeur_m:6,hauteur_m:5,gamme:'prolyte-h30v'})"); pg.wait_for_timeout(900)
    ev("AI.run('add_objects',{items:[{type:'prat',x:-3,y:0,z:-2,name:'P1'},{type:'prat',x:3,y:0,z:-2,name:'P2'},{type:'prat',x:0,y:0,z:-4,yaw:90,name:'P3'}]})"); pg.wait_for_timeout(700)
    tid=ev("(()=>STAGE.LIBALL().find(t=>t.cat==='lum'&&/^c-/.test(t.id)&&t.mover&&!t.gatt))().id"); ev("(id)=>AI.run('add_objects',{items:[{type:id,x:0,y:5,z:-2,name:'Lyre'},{type:'par-zoom',x:1,y:5,z:-2,name:'Par'}]})",tid); pg.wait_for_timeout(1500)
    tr=ev("STAGE.S.sups.filter(s=>s.kind==='truss').map(s=>({name:s.name,L:PONTS.len(s),a:[s.a.x,s.a.y],z:s.zMm,sel:PONTS.sel===s.id}))")
    ev("STAGE.runAct('xmvr')"); pg.wait_for_function("!!document.querySelector('#mvrMiss')"); rows=ev("[...document.querySelectorAll('#mvrMiss > div')].map(d=>[d.innerText.replace(/\\s+/g,' ').trim(),[...d.querySelectorAll('button')].map(b=>b.dataset.a)])")
    cat=[r for r in rows if 'gdtffind' in r[1]]
    chk('fenêtre : la référence du catalogue a « Chercher sur GDTF Share » et « Fichier .gdtf… » ; le générique non', len(rows)==2 and len(cat)==1 and cat[0][1]==['gdtffind','gdtffile'] and [r for r in rows if r not in cat][0][1]==[], rows)
    ev("document.querySelector('#modal [data-a=close]').click()"); pg.wait_for_timeout(200)
    Gd=gdtf_bytes(); ev("async ([id,b])=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));return await STAGE.gdtfAttach(id,u,'Acme@TestSpot.gdtf')}",[tid,base64.b64encode(Gd).decode()]); pg.wait_for_timeout(900)
    ev("STAGE.runAct('xmvr')"); pg.wait_for_function("!!document.querySelector('#mvrMiss')"); rows=ev("[...document.querySelectorAll('#mvrMiss > div')].map(d=>d.innerText.replace(/\\s+/g,' ').trim())")
    chk('fiche attachée : ce modèle a quitté la liste, il ne reste que le générique', len(rows)==1 and 'générique' in rows[0] and '1 appareil sur 2' in ev("document.querySelector('#modal').innerText"), rows)
    with pg.expect_download() as dl: pg.click('#modal [data-a=xmvrgo]')
    pg.wait_for_timeout(500); toast=ev("document.querySelector('#toast')?.innerText||''"); z=zipfile.ZipFile(dl.value.path()); names=z.namelist(); root=ET.fromstring(z.read('GeneralSceneDescription.xml'))
    fx={e.get('name'):e for e in root.findall('.//Fixture')}
    chk('la lyre part avec sa fiche (dans l\'archive, citée) ; le générique sans', 'Acme@TestSpot.gdtf' in names and z.read('Acme@TestSpot.gdtf')==Gd and fx['Lyre'].findtext('GDTFSpec')=='Acme@TestSpot.gdtf' and fx['Par'].find('GDTFSpec') is None and '1 sans fiche GDTF' in toast, [names,toast])
    T=root.findall('.//Truss'); lay=[l.get('name') for l in root.findall('Scene/Layers/Layer') if l.find('ChildList/Truss') is not None]
    TJ=[t for t in T if t.get('name') not in {q['name'] for q in tr}]; T=[t for t in T if t.get('name') in {q['name'] for q in tr}]
    chk('les ponts du gril partent en Truss, dans le calque « Structures », chacun avec son .glb', len(T)==len(tr) and len(tr)>=4 and lay==['Structures'] and all(t.find('Geometries/Geometry3D') is not None and t.find('Geometries/Geometry3D').get('fileName') in names and t.find('FixtureIDNumeric') is not None for t in T), [len(T),len(tr),lay])
    bn={t.get('name'):t for t in T}; okL=[]
    for q in tr:
        t=bn.get(q['name']); G=glb(t.find('Geometries/Geometry3D').get('fileName')); ext=sorted(G['max'][k]-G['min'][k] for k in (0,2)); m=M(t)
        okL.append(0<=ext[1]-q['L']/1000<.9 and G['max'][1]-G['min'][1]>4 and m[:9]==[1,0,0,0,1,0,0,0,1] and abs(m[9]-q['a'][0])<1 and abs(m[10]-q['a'][1])<1 and abs(m[11]-q['z'])<1 and G['tri']>100 and not G['J'].get('extensionsRequired'))
    chk('… chaque volume a la longueur de son pont et descend jusqu\'au sol (tours comprises), repère à son bout, à sa hauteur', all(okL), [okL,tr[:2]])
    # 4.94 — Benjamin, 5.12.2026 : « tu sais pourquoi les angles des structures ne passent pas en MVR ? » (les pièces de jonction sont dessinées à part des ponts)
    nn=ev("PONTS.nodes().map(n=>[n.at.x,n.at.y,n.z,n.members.length,!!n.tower])"); jm=sorted([round(M(t)[9]),round(M(t)[10]),round(M(t)[11])] for t in TJ)
    chk('les pièces d\'angle partent aussi : un Truss par jonction (%d), nommé, à sa place (coin du gril, à la hauteur du pont)'%len(nn), len(TJ)==len(nn)>=4 and all('angle' in t.get('name') for t in TJ) and jm==sorted([round(n[0]),round(n[1]),round(n[2])] for n in nn), [[t.get('name') for t in TJ],jm,nn])
    okJ=[]
    for t in TJ:
        g3=t.find('Geometries/Geometry3D'); G=glb(g3.get('fileName')) if g3 is not None and g3.get('fileName') in names else None; e=[G['max'][k]-G['min'][k] for k in range(3)] if G else None
        okJ.append(bool(G) and G['tri']>50 and all(.2<v<2.2 for v in e) and M(t)[:9]==[1,0,0,0,1,0,0,0,1] and not G['J'].get('extensionsRequired'))
    chk('… chacune avec son volume .glb, de la taille d\'une pièce d\'angle (pas d\'un pont), matrice sans rotation', all(okJ) and len(okJ)>=4, okJ)
    T=T+TJ
    cols=set(); [cols.update(tuple(round(c,2) for c in m['pbrMetallicRoughness'].get('baseColorFactor',[1,1,1,1])[:3]) for m in glb(t.find('Geometries/Geometry3D').get('fileName'))['J']['materials']) for t in T]
    chk('… dans leur couleur d\'aluminium, pas dans l\'orange de la sélection', not any(c[0]>.8 and c[2]<.2 for c in cols), cols)
    so={e.get('name'):e for e in root.findall('.//SceneObject')}; fn=lambda n: so[n].find('Geometries/Geometry3D').get('fileName')
    chk('deux praticables identiques partagent un seul fichier ; le troisième, tourné de 90°, a le sien', fn('P1')==fn('P2') and fn('P3')!=fn('P1') and '3 volume' not in toast, [fn('P1'),fn('P2'),fn('P3')])
    e3=glb(fn('P3')); x3=[e3['max'][k]-e3['min'][k] for k in range(3)]
    chk('… et son volume est bien tourné (1 m en largeur, 2 m en profondeur)', abs(x3[0]-1)<.06 and abs(x3[2]-2)<.06, x3)
    chk('aucun fichier en trop : tout .glb de l\'archive est cité, tout fichier cité est là', sorted(n for n in names if n.endswith('.glb'))==sorted({e.get('fileName') for e in root.iter('Geometry3D')}), names)
    chk('aucune erreur dans la page', not errs, errs[:3]); b.close()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
