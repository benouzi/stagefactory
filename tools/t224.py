# 4.107.0 — chantier GDTF, lot A : le socle. Benjamin, 6.12.2026 : « je veux que la norme GDTF soit complètement respectée […] quelle que soit la fiche », « on ne peut pas passer tous les GDTF en revue ».
# Contrôlé ici : 1. le lecteur selon la norme (app/gdtfnorm.js) hors de la page : fiche gardée en entier, arbre déplié, adresses réelles des canaux répétés (<Break>, « Overwrite », plusieurs plages), anomalies, hors norme ;
# 2. dans le logiciel : le nombre de canaux d'un mode est sa plus haute adresse réelle ; le rapport de conformité s'ouvre depuis la fiche (geste réel) ;
# 3. la passerelle contrôle toute la bibliothèque locale (fiches lisibles, illisibles, bilan, fichier CSV) et l'onglet GDTF Share le montre.
import sys,os,io,json,base64,zipfile,subprocess,time,urllib.request
sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_OLD']='1'
from h import *
SUN=os.environ.get('SF_SUN') or ('/home/claude/gd/sun/sunstrip.gdtf' if os.path.isfile('/home/claude/gd/sun/sunstrip.gdtf') else None)
MOD=os.path.join(APP,'gdtfnorm.js'); bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:420],flush=True)
    if not c: bad.append(m)
P='{1,0,0,%s}{0,1,0,0}{0,0,1,0}{0,0,0,1}'
CH=lambda off,att,geo,brk='1':'<DMXChannel DMXBreak="%s" Offset="%s" Geometry="%s"><LogicalChannel Attribute="%s"><ChannelFunction Attribute="%s" DMXFrom="0/1"/></LogicalChannel></DMXChannel>'%(brk,off,geo,att,att)
def barre():
    # une barre de 4 pixels RVB : le pixel est décrit UNE fois (géométrie de premier niveau « Pixel », canaux 1 à 3) et répété 4 fois avec un décalage DMX ; un canal de gradateur général ; un canal « Frost1 » que le logiciel ne pilote pas ;
    # un second mode où le pixel est en « Overwrite » sur la plage 2 ; un commentaire, une entité et un « > » dans un attribut pour le lecteur XML ; un attribut et un élément hors norme
    refs=lambda offs,brk:''.join('<GeometryReference Name="Px%d" Geometry="Pixel" Position="%s"><Break DMXBreak="%s" DMXOffset="%d"/></GeometryReference>'%(i+1,P%(-.3+.2*i),brk,o) for i,o in enumerate(offs))
    xml='''<?xml version="1.0" encoding="UTF-8" standalone="no"?><!-- fiche d'essai --><GDTF DataVersion="1.2"><FixtureType Name="Barre" LongName="Barre 4 pixels &amp; frost" Manufacturer="Essai" FixtureTypeID="BARRE-0224" Description="a > b" Inconnu="x">
<AttributeDefinitions><FeatureGroups><FeatureGroup Name="Dimmer"><Feature Name="Dimmer"/></FeatureGroup></FeatureGroups><Attributes><Attribute Name="Dimmer" Pretty="Dim" Feature="Dimmer.Dimmer"/><Attribute Name="Frost1" Pretty="Frost1"/></Attributes></AttributeDefinitions>
<PhysicalDescriptions><Emitters><Emitter Name="R" Color="0.7,0.3,1"/></Emitters><DMXProfiles><DMXProfile Name="Courbe"/></DMXProfiles></PhysicalDescriptions>
<Models><Model Name="Corps" Length="1" Width="0.08" Height="0.08" PrimitiveType="Cube"/></Models>
<Geometries><Geometry Name="Corps" Model="Corps" Position="'''+P%0+'''">'''+refs([2,5,8,11],'1')+'''</Geometry><Geometry Name="Corps B" Model="Corps" Position="'''+P%0+'''">'''+refs([1,4],'2')+'''</Geometry>
<Beam Name="Pixel" BeamType="Wash" BeamAngle="40" FieldAngle="60" BeamRadius="0.02" LuminousFlux="500" Position="'''+P%0+'''"/><Truc Name="hors norme"/></Geometries>
<DMXModes><DMXMode Name="14 canaux" Geometry="Corps"><DMXChannels>'''+CH('1','Dimmer','Corps')+CH('1','ColorAdd_R','Pixel')+CH('2','ColorAdd_G','Pixel')+CH('3','ColorAdd_B','Pixel')+CH('14','Frost1','Corps')+'''</DMXChannels></DMXMode>
<DMXMode Name="deux plages" Geometry="Corps B"><DMXChannels>'''+CH('1,2','Dimmer','Corps B')+CH('1','ColorAdd_R','Pixel','Overwrite')+CH('2','ColorAdd_G','Pixel','Overwrite')+CH('3','ColorAdd_B','Pixel','Overwrite')+CH('9','Zoom','Absente')+'''</DMXChannels></DMXMode></DMXModes></FixtureType></GDTF>'''
    bio=io.BytesIO()
    with zipfile.ZipFile(bio,'w',zipfile.ZIP_DEFLATED) as z: z.writestr('description.xml',xml)
    return bio.getvalue()
open('/tmp/t224-barre.gdtf','wb').write(barre())
# ── 1. le lecteur, hors de la page (c'est le même fichier que la passerelle charge)
JS="""const N=require(process.argv[1]),fs=require('fs');const M=N.read(N.xmlOfZip(fs.readFileSync(process.argv[2])));const m0=N.mode(M,0),m1=N.mode(M,1),R=N.report(M);
console.log(JSON.stringify({name:M.name,desc:M.ft.a.Description,inconnu:M.ft.a.Inconnu,nmodes:M.modes.length,emit:M.ft.c.find(c=>c.t==='PhysicalDescriptions').c[0].c[0].a.Color,
 m0:{total:m0.total,lamps:m0.lamps.length,insts:m0.insts.length,red:m0.chans.filter(c=>c.attr==='ColorAdd_R').map(c=>c.addrs[0]),blue:m0.chans.filter(c=>c.attr==='ColorAdd_B').map(c=>c.addrs[0]),issues:m0.issues},
 m1:{total:m1.total,foot:m1.foot,breaks:m1.breaks,lamps:m1.lamps.length,dim:m1.chans.find(c=>c.attr==='Dimmer').addrs,red:m1.chans.filter(c=>c.attr==='ColorAdd_R').map(c=>[c.brk,c.addrs[0]]),issues:m1.issues},
 R:{modes:R.modes.map(m=>[m.name,m.channels,m.lamps]),drawn:R.attrs.filter(a=>a.drawn).map(a=>a.attr),not:R.attrs.filter(a=>!a.drawn).map(a=>a.attr),notyet:R.notyet.map(q=>q.node),outside:R.outside.map(q=>q.k),feat:R.attrs.find(a=>a.attr==='Dimmer').feature},txt:N.reportText(R)}))"""
r=json.loads(subprocess.run(['node','-e',JS,MOD,'/tmp/t224-barre.gdtf'],capture_output=True,text=True,check=True).stdout)
ok(r['name']=='Barre 4 pixels & frost' and r['desc']=='a > b' and r['inconnu']=='x' and r['nmodes']==2 and r['emit']=='0.7,0.3,1','la fiche est gardée en entier : entité, « > » dans un attribut, attribut inconnu, émetteur — rien n\'est jeté',[r['name'],r['desc'],r['inconnu'],r['emit']])
ok(r['m0']['lamps']==4 and r['m0']['red']==[2,5,8,11] and r['m0']['blue']==[4,7,10,13] and r['m0']['total']==14 and not r['m0']['issues'],'mode « 14 canaux » : le pixel décrit une fois est déplié en 4 lampes, chacune à ses adresses (rouge 2, 5, 8, 11) ; 14 canaux',r['m0'])
ok(r['m1']['breaks']==[1,2] and r['m1']['foot']=={'1':9,'2':6} and r['m1']['total']==15 and r['m1']['red']==[[2,1],[2,4]] and r['m1']['dim']==[1,2] and r['m1']['lamps']==2,'mode « deux plages » : canaux « Overwrite » rangés dans la plage du <Break> (plage 2 : 6 canaux), gradateur 16 bits et zoom en plage 1 (9 canaux) ; 15 canaux en tout',r['m1'])
ok(len(r['m1']['issues'])==1 and 'Absente' in r['m1']['issues'][0],'un canal qui désigne une géométrie absente de l\'arbre du mode est signalé',r['m1']['issues'])
ok(r['R']['drawn']==['Dimmer','ColorAdd_R','ColorAdd_G','ColorAdd_B','Zoom'] and r['R']['not']==['Frost1'] and r['R']['feat']=='Dimmer.Dimmer','rapport : attributs pilotés et dessinés d\'un côté, « Frost1 » lu mais pas encore piloté de l\'autre ; famille de l\'attribut lue',r['R'])
ok(r['R']['notyet']==['Emitter','DMXProfile'] and '<Truc>' in r['R']['outside'] and 'FixtureType Inconnu' in r['R']['outside'],'rapport : parties de la norme pas encore prises en charge (émetteurs, courbes) et éléments hors norme nommés',[r['R']['notyet'],r['R']['outside']])
ok('14 canaux : 14 canaux, 4 lampes' in r['txt'] and 'LU, PAS ENCORE PILOTÉ (1)' in r['txt'] and 'plage 1 : 9, plage 2 : 6' in r['txt'],'le rapport en clair dit les canaux, les lampes et les plages',r['txt'][:200])
if SUN:
    s=json.loads(subprocess.run(['node','-e',"const N=require(process.argv[1]),fs=require('fs');const R=N.report(N.read(N.xmlOfZip(fs.readFileSync(process.argv[2]))));console.log(JSON.stringify({m:R.modes.map(m=>[m.name,m.channels,m.lamps]),i:R.issues.length}))",MOD,SUN],capture_output=True,text=True,check=True).stdout)
    ok(s['m']==[['1Ch Mode',1,10],['2Ch Mode',2,10],['5Ch Mode',5,10],['10Ch Mode',10,10],['14Ch Mode',14,10],['36Ch Mode',36,10]] and s['i']==0,'Photon Sunstrip : six modes, le nombre de canaux de chacun est celui de son nom, dix lampes partout, aucune anomalie',s['m'])
else: print('t224 : fichier GDTF d\'essai absent (SF_SUN) — la partie « Photon Sunstrip » est sautée',flush=True)
# ── 2. dans le logiciel
IMP="async ([b,n])=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));await STAGE.importFiles([new File([u],n)]);}"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1400,900,'basse'); ev=pg.evaluate
    ev(IMP,[base64.b64encode(barre()).decode(),'barre.gdtf']); pg.wait_for_timeout(700)
    t=ev("(()=>{const t=STAGE.S.lib.find(t=>/Barre 4/.test(t.name));return t?{id:t.id,modes:t.modes,chs:t.chs.map(a=>a.length),c0:t.chs[0].slice(0,4),lumens:t.lumens}:null})()"); print(t)
    ok(t and t['modes']==[['14 canaux',14],['deux plages',15]] and t['chs']==[14,15],'importée : le mode fait 14 canaux (avant : 3, le plus grand Offset écrit) ; le patch réserve la bonne place',t and t['modes'])
    ok(t['lumens']==2000,'… et les 4 lampes comptent toujours pour le flux (lot 1)',t['lumens'])
    # rapport depuis la bibliothèque : gestes réels
    ev("DRAWER.open('lib')"); pg.wait_for_selector('#drBody [data-lv=cat]'); pg.select_option('#drBody [data-lv=cat]','imp'); pg.wait_for_timeout(500); pg.click(f'#drawer [data-a=pick][data-id="{t["id"]}"]'); pg.wait_for_selector('#libFiche [data-a=gdtfrep]'); pg.click('#libFiche [data-a=gdtfrep]'); pg.wait_for_selector('#modal #gdtfRep')
    txt=ev("document.querySelector('#gdtfRep').value"); pg.screenshot(path=OUT+'/t224-a-rapport.png')
    ok('Essai — Barre 4 pixels & frost · GDTF 1.2' in txt and '14 canaux : 14 canaux, 4 lampes' in txt and 'PILOTÉ ET DESSINÉ (5)' in txt and 'Frost1' in txt and 'émetteurs' in txt and 'ANOMALIES DE LA FICHE (1)' in txt,'« Rapport de conformité GDTF » dans la fiche de la bibliothèque : modes, lampes, ce qui est piloté, ce qui ne l\'est pas encore, anomalies',txt[:160])
    pg.click('#modal [data-a=close]'); ok(not errs,'aucune erreur dans la console',errs[:3]); b.close()
# ── 3. contrôle de toute la bibliothèque locale : passerelle + onglet
PORT=8841; GW=os.environ.get('SF_GW','/home/claude/local/dist/StageFactory/serveur.js'); AD='/tmp/appdata224'; DATA='/tmp/sfdata224'; SH=DATA+'/gdtf-share'
os.system('rm -rf %s %s'%(AD,DATA)); os.makedirs(SH+'/Essai'); os.makedirs(SH+'/Autre')
open(SH+'/Essai/Barre 4 pixels [1].gdtf','wb').write(barre()); open(SH+'/Essai/Spot [2].gdtf','wb').write(gdtf_bytes()); open(SH+'/Autre/Cassee [3].gdtf','wb').write(b'PK pas un zip')
if SUN: os.makedirs(SH+'/Showtec'); open(SH+'/Showtec/Photon Sunstrip [4].gdtf','wb').write(open(SUN,'rb').read())
NF=4 if SUN else 3
E=lambda rid,m,f: dict(rid=rid,m=m,f=f,rev='v1',up='Manuf.',mod=1700000000,modes=[['Default',8]],id='U-%d'%rid,sz=5000,cr='')          # la forme que la passerelle garde dans index.json
have={}; lst=[]
for rid,m,f,rel in [(1,'Essai','Barre 4 pixels','Essai/Barre 4 pixels [1].gdtf'),(2,'Essai','Spot','Essai/Spot [2].gdtf'),(3,'Autre','Cassee','Autre/Cassee [3].gdtf')]+([(4,'Showtec','Photon Sunstrip','Showtec/Photon Sunstrip [4].gdtf')] if SUN else []):
    e=E(rid,m,f); lst.append(e); have['U-%d|M'%rid]=dict(rid=rid,file=rel,sz=os.path.getsize(SH+'/'+rel),mod=1700000000)
json.dump(dict(v=1,at=1700000000000,list=lst,have=have),open(SH+'/index.json','w'))
def japi(path,post=False):
    rq=urllib.request.Request('http://127.0.0.1:%d%s'%(PORT,path),data=b'{}' if post else None,method='POST' if post else 'GET',headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(rq,timeout=20) as r: return json.loads(r.read())
g=subprocess.Popen(['node',GW,'--no-open'],env=dict(os.environ,APPDATA=AD,SF_DATA=DATA,GDTF_BASE='http://127.0.0.1:9/',PORT=str(PORT),ARTNET_PORT='16524',SACN_PORT='15624'),stdout=open('/tmp/t224.log','w'),stderr=subprocess.STDOUT); time.sleep(2.5)
try:
    j=japi('/api/lib/gdtf/local/audit',True); t0=time.time()
    while time.time()-t0<30 and (j.get('state')=='run' or not j.get('res')): time.sleep(.3); j=japi('/api/lib/gdtf/local/audit')
    R=j.get('res') or {}; print(json.dumps(R)[:700])
    ok(R.get('n')==NF and R.get('badN')==1 and R['bad'][0]['file'].replace('\\','/')=='Autre/Cassee [3].gdtf' and R.get('multi')==(2 if SUN else 1) and R.get('anom')==1,'la passerelle contrôle toutes les fiches du dossier : lisibles, illisible nommée, fiches à plusieurs lampes, anomalies',[R.get('n'),R.get('badN'),R.get('multi'),R.get('anom')])
    ok(any(q['k']=='Frost1' for q in R.get('notDrawn',[])) and any('émetteurs' in q['k'] for q in R.get('notyet',[])),'… avec les attributs utilisés que le logiciel ne pilote pas encore et les parties de la norme rencontrées',[R.get('notDrawn'),R.get('notyet')])
    csv=open(SH+'/controle-gdtf.csv',encoding='utf-8-sig').read().strip().split('\n'); ok(len(csv)==NF+1 and csv[0].startswith('"Fabricant";"Appareil"') and any('"Barre 4 pixels & frost"' in l and ';"15";"4";' in l for l in csv) and any('ILLISIBLE' in l for l in csv),'controle-gdtf.csv : une ligne par fiche (canaux, lampes, attributs), la fiche illisible y est',csv[1][:200])
    ok(os.path.isfile(SH+'/index.json') and len(japi('/api/lib/gdtf/local').get('errs',[]))==0 and japi('/api/lib/gdtf/local').get('disk')==NF,'le fichier du contrôle ne dérange pas la bibliothèque locale (toujours %d fiches)'%NF,japi('/api/lib/gdtf/local').get('disk'))
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1400,'height':900}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e))); pg.set_default_timeout(240000)
        pg.goto('http://localhost:%d/'%PORT); pg.wait_for_function("window.STAGE && window.FLIB && document.querySelector('#loader').style.display==='none'",timeout=240000); ev=pg.evaluate; ev("document.querySelector('#modal').style.display='none'")
        pg.wait_for_function("!!document.querySelector('#dvRoot .dv-shell') || localStorage.getItem('onex.dv')==='false'"); pg.wait_for_timeout(1200); ev("FLIB.toggle(true)"); pg.wait_for_timeout(600); pg.click('[data-ltab=gdtf]'); pg.wait_for_function("!FLIB.L.busy && (!!document.querySelector('#libU') || !!FLIB.L.gdtf)"); pg.wait_for_timeout(400)
        if ev("!!document.querySelector('[data-la=gooff]')"): pg.click('[data-la=gooff]')
        pg.wait_for_selector('[data-la=locaudit]',timeout=60000); pg.click('[data-la=locaudit]'); pg.wait_for_function("(document.querySelector('#libAud')||{}).innerText && /contrôlée/.test(document.querySelector('#libAud').innerText)",timeout=60000)
        t=ev("document.querySelector('#libAud').innerText"); pg.screenshot(path=OUT+'/t224-b-controle.png')
        ok(('%d fiches contrôlées'%NF) in t and '1 illisible' in t and 'Frost1' in t and 'controle-gdtf.csv' in t,'onglet GDTF Share : « Contrôler les fiches (norme GDTF) » lance le contrôle et affiche le bilan',t[:260])
        ok(not errs,'aucune erreur de page',errs[:3]); b.close()
finally: g.terminate()
print('\nt224 :',('%d échec(s) : '%len(bad)+' | '.join(bad)) if bad else 'tout est bon'); sys.exit(1 if bad else 0)
