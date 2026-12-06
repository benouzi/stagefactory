# 4.108.0 — chantier GDTF, lot B : le moteur de canaux. Benjamin, 6.12.2026, 19 h 27 : « fais le lot b ».
# Contrôlé ici : 1. le moteur (app/gdtfnorm.js) hors de la page : fonctions soumises à un autre canal (ModeMaster), valeurs par défaut, courbe DMX, 16 bits, cellules (lampes et groupes), gradateurs qui se multiplient ;
# 2. dans le logiciel : plus aucun canal perdu (chaque canal à chacune de ses adresses, avec son nom), intensité par groupe et par lampe en DMX reçu, à l'inspecteur, à la ligne de commande du pupitre (« Fixture 1.2 At 30 »),
#    dans le programmeur et une mémoire, à l'export grandMA3 (sous-appareils) ; zoom par défaut de la fiche ; fonction qui dépend d'un autre canal ; 3. sa Photon Sunstrip (5 groupes, 10 lampes) si elle est là.
import sys,os,io,json,base64,zipfile,subprocess
sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'
from h import *
SUN=os.environ.get('SF_SUN') or ('/home/claude/gd/sun/sunstrip.gdtf' if os.path.isfile('/home/claude/gd/sun/sunstrip.gdtf') else None)
MOD=os.path.join(APP,'gdtfnorm.js'); bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:460],flush=True)
    if not c: bad.append(m)
P='{1,0,0,%s}{0,1,0,0}{0,0,1,%s}{0,0,0,1}'
def CH(off,att,geo,fns=None,brk='1',extra=''):
    return '<DMXChannel DMXBreak="%s" Offset="%s" Geometry="%s"%s><LogicalChannel Attribute="%s">%s</LogicalChannel></DMXChannel>'%(brk,off,geo,extra,att,fns or '<ChannelFunction Name="%s" Attribute="%s" DMXFrom="0/1" PhysicalFrom="0" PhysicalTo="1"/>'%(att,att))
def rampe():
    # un corps, deux groupes de deux lampes ; la lampe est décrite une fois (« Lampe ») et répétée 4 fois, décalages DMX 2, 3, 4, 5
    lamp=lambda i,x:'<GeometryReference Name="L%d" Geometry="Lampe" Position="%s"><Break DMXBreak="1" DMXOffset="%d"/></GeometryReference>'%(i,P%(x,-.1),i+1)
    geo='<Geometry Name="Corps" Model="Corps" Position="%s"><Geometry Name="G1" Position="%s">%s%s</Geometry><Geometry Name="G2" Position="%s">%s%s</Geometry></Geometry>'%(P%(0,0),P%(0,0),lamp(1,-.3),lamp(2,-.1),P%(0,0),lamp(3,.1),lamp(4,.3))
    zoom2='<ChannelFunction Name="Serré" Attribute="Zoom" DMXFrom="0/1" PhysicalFrom="10" PhysicalTo="20" ModeMaster="Corps_Function" ModeFrom="0/1" ModeTo="127/1"/><ChannelFunction Name="Large" Attribute="Zoom" DMXFrom="0/1" PhysicalFrom="30" PhysicalTo="50" ModeMaster="Corps_Function" ModeFrom="128/1" ModeTo="255/1"/>'
    xml='''<?xml version="1.0" encoding="UTF-8"?><GDTF DataVersion="1.2"><FixtureType Name="RampeB" LongName="Rampe B deux groupes" Manufacturer="Essai" FixtureTypeID="RAMPE-0225">
<AttributeDefinitions/><PhysicalDescriptions><DMXProfiles><DMXProfile Name="Carre"><Point DMXPercentage="0" CFC0="0" CFC1="0" CFC2="0.01" CFC3="0"/></DMXProfile></DMXProfiles></PhysicalDescriptions>
<Models><Model Name="Corps" Length="1" Width="0.085" Height="0.14" PrimitiveType="Cube"/></Models>
<Geometries>'''+geo+'''<Beam Name="Lampe" BeamType="Wash" BeamAngle="30" FieldAngle="50" BeamRadius="0.02" LuminousFlux="1000" Position="'''+P%(0,0)+'''"/></Geometries>
<DMXModes><DMXMode Name="1 canal" Geometry="Corps"><DMXChannels>'''+CH('1','Dimmer','Corps')+'''</DMXChannels></DMXMode>
<DMXMode Name="groupes" Geometry="Corps"><DMXChannels>'''+CH('1','Dimmer','G1')+CH('2','Dimmer','G2')+CH('3','Frost1','Corps')+CH('4,5','Zoom','Corps','<ChannelFunction Name="Zoom" Attribute="Zoom" DMXFrom="0/1" Default="128/1" PhysicalFrom="10" PhysicalTo="50"/>')+'''</DMXChannels></DMXMode>
<DMXMode Name="lampes" Geometry="Corps"><DMXChannels>'''+CH('1','Dimmer','Corps','<ChannelFunction Name="Dimmer" Attribute="Dimmer" DMXFrom="0/1" DMXProfile="Carre"/>')+CH('1','Dimmer','Lampe')+CH('6','Zoom','Corps',zoom2)+CH('7','Function','Corps')+'''</DMXChannels></DMXMode></DMXModes></FixtureType></GDTF>'''
    bio=io.BytesIO()
    with zipfile.ZipFile(bio,'w',zipfile.ZIP_DEFLATED) as z: z.writestr('description.xml',xml)
    return bio.getvalue()
open('/tmp/t225-rampe.gdtf','wb').write(rampe())
# ── 1. le moteur, hors de la page
JS="""const N=require(process.argv[1]),fs=require('fs');const M=N.read(N.xmlOfZip(fs.readFileSync(process.argv[2])));const E1=N.engine(M,1),E2=N.engine(M,2),c1=N.cells(E1),c2=N.cells(E2),c0=N.cells(N.engine(M,0));
const dec=(E,b)=>Object.fromEntries(N.decode(E,p=>b[p]||0).map(v=>[v.chan.geometry+(v.chan.inst&&v.chan.inst.refs.length?'/'+v.chan.inst.parent.name:'')+'.'+v.attr,[v.fn,+v.phys.toFixed(3)]]));
const d1=N.defaults(E1);console.log(JSON.stringify({c0:c0,c1:c1&&{n:c1.n,m:c1.master,c:c1.cells,of:c1.cellOf,nm:c1.names},c2:c2&&{n:c2.n,m:c2.master,c:c2.cells,of:c2.cellOf,d:c2.dims.map(L=>L.map(q=>q.pos[0]))},
 def1:[...d1],z1:dec(E1,d1)['Corps.Zoom'],z16:dec(E1,[0,0,0,255,255])['Corps.Zoom'],
 serre:dec(E2,[0,0,0,0,0,255,10])['Corps.Zoom'],large:dec(E2,[0,0,0,0,0,255,200])['Corps.Zoom'],prof:dec(E2,[128])['Corps.Dimmer'],l3:dec(E2,[0,0,0,255])['Lampe/L3.Dimmer'],
 v:[N.dmxVal('255/1',2),N.dmxVal('128/1',2),N.dmxVal('128/1s',2),N.dmxVal('65535/2',1),N.dmxVal('7/1',1)]}))"""
r=json.loads(subprocess.run(['node','-e',JS,MOD,'/tmp/t225-rampe.gdtf'],capture_output=True,text=True,check=True).stdout); print(r)
ok(r['c0'] is None and r['c1']=={'n':4,'m':False,'c':2,'of':[0,0,1,1],'nm':['G1','G2']},'cellules : un seul gradateur sur le corps = aucune ; un gradateur par groupe = 2 cellules de 2 lampes, dans l\'ordre de l\'arbre',r['c1'])
ok(r['c2'] and r['c2']['m'] is True and r['c2']['c']==4 and r['c2']['of']==[0,1,2,3] and r['c2']['d']==[[0,1],[0,2],[0,3],[0,4]],'gradateur général + un par lampe : 4 cellules, chaque lampe commandée par le général (adresse 1) et le sien (2 à 5), qui se multiplient',r['c2'])
ok(r['def1']==[0,0,0,128,128] and r['z1'][0]=='Zoom' and abs(r['z1'][1]-30.08)<.05 and r['z16']==['Zoom',50],'valeurs par défaut : la trame au repos porte le défaut de la fiche (zoom 128/1 sur 16 bits = 30°) ; canal 16 bits lu en entier',[r['def1'],r['z1'],r['z16']])
ok(r['serre']==['Serré',20] and r['large']==['Large',50],'fonction qui dépend d\'un autre canal : le même zoom à 255 vaut 20° quand le canal « Function » est bas, 50° quand il est haut',[r['serre'],r['large']])
ok(r['prof'][0]=='Dimmer' and abs(r['prof'][1]-.252)<.01 and r['l3']==['Dimmer',1],'courbe DMX de la fiche : gradateur à 128 → 25 % (courbe carrée) ; la lampe 3 a bien son canal à l\'adresse 4',[r['prof'],r['l3']])
ok(r['v']==[65535,32896,32768,255,7],'valeurs DMX « v/n » ramenées au nombre d\'octets du canal (255/1 sur 16 bits = 65535)',r['v'])
# ── 2. dans le logiciel
IMP="async ([b,n])=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));await STAGE.importFiles([new File([u],n)]);}"
LAMPS="(()=>{const o=STAGE.S.objs.at(-1),r=STAGE.RT.get(o.id);return {mats:r.lampMats?r.lampMats.map(m=>+m.opacity.toFixed(2)):null,red:r.lampMats?r.lampMats.map(m=>+m.color.r.toFixed(2)):null,I:+r.light.intensity.toFixed(2),cells:o.cells||null,zoom:o.zoom,ang:+(r.light.angle*180/Math.PI).toFixed(1)}})()"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900,'basse'); ev=pg.evaluate; pg.wait_for_function("window.DESK && window.ENG && window.DMX && window.MA3",timeout=120000)
    ev(IMP,[base64.b64encode(rampe()).decode(),'rampeb.gdtf']); pg.wait_for_timeout(700)
    t=ev("(()=>{const t=STAGE.S.lib.find(t=>/Rampe B/.test(t.name));return t?{id:t.id,modes:t.modes,chs:t.chs,lmp:t.lmp.map(l=>l&&[l.n,l.m,l.c]),zdef:t.zdef,dpf:t.dpf.map(d=>!!d),cond:t.cfn[2][5].map(e=>e[6]),fxv:t.fxv}:null})()"); print(t)
    ok(t and t['chs'][1]==['dim','dim','@Frost1','zoom','~'] and t['chs'][2]==['dim','dim','dim','dim','dim','zoom','@Function'],'plus aucun canal perdu : chaque canal est à chacune de ses adresses, avec son nom (« @Frost1 », octet fin « ~ », le gradateur de lampe répété 4 fois)',t and t['chs'])
    ok(t['lmp']==[None,[4,0,2],[4,1,4]] and t['dpf']==[False,False,True] and t['cond']==[[6,0,127],[6,128,255]],'le type garde, mode par mode, les cellules, la courbe du gradateur et la condition des fonctions',[t['lmp'],t['dpf'],t['cond']])
    ev("(id)=>{STAGE.place(id,{point:new APP.THREE.Vector3(0,0,0),object:{userData:{}}});const o=STAGE.S.objs.at(-1);o.pos=[0,3,0];o.hang='fixe';o.dim=1;o.pan=0;o.tilt=0;o.mode=1;o.n=1;o.uni=1;o.addr=1;STAGE.S.haze=0;STAGE.loadShow(JSON.parse(STAGE.serialize()));STAGE.setLive(true)}",t['id']); pg.wait_for_timeout(5000); s0=ev(LAMPS); print(s0)
    ok(s0['mats']==[1,1,1,1] and abs(s0['zoom']-30.1)<.2,'posé en mode « groupes » : les 4 lampes ont chacune leur disque, allumées ; le zoom au repos est celui que la fiche donne par défaut (30°)',s0)
    # inspecteur : geste réel sur le curseur « Lampe 2 » (le second groupe)
    ev("STAGE.select([STAGE.S.objs.at(-1).id])"); pg.wait_for_selector('[data-k=cell1]'); ev("(()=>{const e=document.querySelector('[data-k=cell1]');e.value='0';e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))})()"); pg.wait_for_timeout(2500); s1=ev(LAMPS); print(s1)
    ok(s1['cells']==[1,0] and s1['mats']==[1,1,0,0] and abs(s1['I']/s0['I']-.5)<.06,'inspecteur, « Lampe 2 » à 0 : les deux lampes du second groupe s\'éteignent, la lumière émise est divisée par deux',[s1['mats'],s1['I'],s0['I']])
    pg.screenshot(path=OUT+'/t225-a-groupes.png')
    # ligne de commande du pupitre : sous-appareils
    m1=ev("(()=>{DESK.command('Fixture 1.2 At 100');return DESK.D.msg})()"); m2=ev("(()=>{DESK.command('Fixture 1.1 At 25');return DESK.D.msg})()"); pg.wait_for_timeout(2500); s2=ev(LAMPS); pr=ev("(()=>{const o=STAGE.S.objs.at(-1);return (ENG.prog()[o.id]||{}).cells||null})()"); print(m1,m2,s2,pr)
    ok(s2['cells']==[.25,1] and pr==[.25,1] and s2['red'][2]>3*s2['red'][0]>0 and 'lampe' in m2,'pupitre : « Fixture 1.2 At 100 » puis « Fixture 1.1 At 25 » règlent les groupes ; les valeurs sont dans le programmeur',[m2,s2['cells'],pr])
    m3=ev("(()=>{DESK.command('Fixture 1.5 At 50');return DESK.D.msg})()"); ok('2 lampes ou groupes' in m3 and ev(LAMPS)['cells']==[.25,1],'… une lampe qui n\'existe pas est refusée avec le nombre de lampes du mode',m3)
    m4=ev("(()=>{DESK.command('Fixture 1.1 Thru 1.2 At 20 Thru 60');return DESK.D.msg})()"); pg.wait_for_timeout(600); ok(ev(LAMPS)['cells']==[.2,.6],'… « Fixture 1.1 Thru 1.2 At 20 Thru 60 » répartit sur la suite de lampes',[m4,ev(LAMPS)['cells']])
    # export grandMA3 : sous-appareils (pas de gradateur général dans ce mode : niveau × intensité)
    ev("(()=>{const o=STAGE.S.objs.at(-1);o.dim=.5;o.cells=[.2,.6]})()"); pg.wait_for_timeout(800); cm=ev("(()=>{DESK.command('Store Cue 1');const r=MA3.showCmds?MA3.showCmds():null;return r?r.cmds:null})()"); print(cm)
    ok(cm and 'At 50' in cm and 'Fixture 1.1 At 10' in cm and 'Fixture 1.2 At 30' in cm and cm.index('Fixture 1.1 At 10')>cm.index('At 50'),'export grandMA3 d\'une mémoire : « At 50 » sur l\'appareil, puis ses sous-appareils « Fixture 1.1 At 10 », « Fixture 1.2 At 30 »',[c for c in (cm or []) if 'At' in c][:8])
    # DMX reçu : groupes
    ev("(()=>{DESK.command('Clear');DESK.command('Clear');const o=STAGE.S.objs.at(-1);delete o.cells;o.dim=1;DMX.inject(1,[255,0,0,128,128]);DMX.force(true)})()"); pg.wait_for_timeout(2500); s3=ev(LAMPS); ev("DMX.inject(1,[255,0,0,255,255])"); pg.wait_for_timeout(2000); s3b=ev(LAMPS); print(s3,s3b)
    ok(s3['mats']==[1,1,0,0] and abs(s3['I']/s0['I']-.5)<.08 and s3b['ang']>s3['ang']+8,'DMX reçu, mode « groupes » : canal 1 plein, canal 2 à zéro → premier groupe seul allumé, moitié de la lumière ; zoom 16 bits plein = 50°',s3)
    # mode « lampes » : général (courbe carrée) × lampe ; zoom soumis au canal Function
    ev("(()=>{const o=STAGE.S.objs.at(-1);o.mode=2;STAGE.loadShow(JSON.parse(STAGE.serialize()));STAGE.setLive(true);DMX.inject(1,[255,255,128,0,255,255,10]);DMX.force(true)})()"); pg.wait_for_timeout(5000); s4=ev(LAMPS); a4=s4['ang']
    ev("DMX.inject(1,[255,255,128,0,255,255,200])"); pg.wait_for_timeout(2000); s5=ev(LAMPS); ev("DMX.inject(1,[128,255,255,255,255,255,200])"); pg.wait_for_timeout(2000); s6=ev(LAMPS); print(s4,s5,s6)
    ok(s4['mats'][0]==1 and s4['mats'][2]==0 and s4['mats'][3]==1 and 0<s4['red'][1]<s4['red'][0],'DMX reçu, mode « lampes » : chaque lampe suit son canal (pleine, à moitié, éteinte, pleine)',[s4['mats'],s4['red']])
    ok(s5['ang']>a4+10,'… le zoom à 255 donne 20° quand le canal « Function » est bas et 50° quand il est haut',[a4,s5['ang']])
    ok(abs(s6['I']/s5['I']-.25*4/2.5)<.08,'… le gradateur général à 128 suit la courbe de la fiche (25 %) et multiplie les lampes',[s6['I'],s5['I']])
    ev("DMX.force(false)")
    # une lyre ordinaire n'a ni cellules ni courbe : rien ne change pour elle
    ev(IMP,[base64.b64encode(gdtf_bytes()).decode(),'spot.gdtf']); pg.wait_for_timeout(600); t2=ev("(()=>{const t=STAGE.S.lib.find(t=>/Test Spot/.test(t.name));return {chs:t.chs[0].slice(0,7),lmp:t.lmp||null,dpf:t.dpf||null,n:t.modes[0][1]}})()")
    ok(t2['chs']==['pan','panF','tilt','tiltF','dim','zoom','c'] and t2['lmp'] is None and t2['dpf'] is None and t2['n']==18,'une lyre ordinaire : mêmes canaux qu\'avant, ni cellules ni courbe',t2)
    # ── 3. sa Photon Sunstrip
    if not SUN: print('t225 : fichier GDTF d\'essai absent (SF_SUN) — la partie « Photon Sunstrip » est sautée',flush=True)
    else:
        ev("STAGE.loadShow({name:'t',objs:[],cues:[]})"); ev(IMP,[base64.b64encode(open(SUN,'rb').read()).decode(),'sunstrip.gdtf']); pg.wait_for_timeout(800)
        ts=ev("(()=>{const t=STAGE.S.lib.find(t=>/Sunstrip/.test(t.name));return {id:t.id,lmp:t.lmp.map(l=>l&&[l.n,l.m,l.c])}})()"); ok(ts['lmp'][:5]==[None,[10,0,2],[10,0,5],[10,0,10],[10,1,10]],'Photon Sunstrip : 1 canal = tout ensemble ; 2, 5 et 10 canaux = 2, 5 et 10 cellules ; 14 canaux = un général + 10 lampes',ts['lmp'])
        ev("(id)=>{STAGE.place(id,{point:new APP.THREE.Vector3(0,0,0),object:{userData:{}}});const o=STAGE.S.objs.at(-1);o.pos=[0,3,0];o.hang='fixe';o.dim=1;o.pan=0;o.tilt=0;o.mode=2;o.n=1;o.uni=1;o.addr=1;STAGE.S.haze=0;STAGE.loadShow(JSON.parse(STAGE.serialize()));STAGE.setLive(true);DMX.inject(1,[255,0,255,0,255]);DMX.force(true)}",ts['id']); pg.wait_for_timeout(7000); s=ev(LAMPS); print(s)
        ok(s['mats']==[1,1,0,0,1,1,0,0,1,1],'mode 5 canaux, DMX 255 / 0 / 255 / 0 / 255 : les groupes 1, 3 et 5 allumés, deux lampes chacun',s['mats'])
        ev("DOCK.view('3d');STAGE.select([]);(()=>{APP.camera.position.set(.9,2.2,1.6);APP.orbit.target.set(0,2.85,0);APP.orbit.update()})()"); pg.wait_for_timeout(2500); pg.screenshot(path=OUT+'/t225-b-sunstrip.png'); ev("DMX.force(false)")
    ok(not errs,'aucune erreur dans la console',errs[:3]); b.close()
print('\nt225 :',('%d échec(s) : '%len(bad)+' | '.join(bad)) if bad else 'tout est bon'); sys.exit(1 if bad else 0)
