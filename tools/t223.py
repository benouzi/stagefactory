# 4.106.0 — chantier GDTF, lot 1. Benjamin, 6.12.2026 : « quand j'ouvre un GDTF, il doit agir comme si je l'ouvrais depuis grandMA3 ».
# Sa Photon Sunstrip (dix lampes) n'éclairait que par un bout, à la puissance d'une seule lampe, en découpe au lieu de wash, la barre dessinée deux fois, et c'est le faisceau qui penchait, pas la barre.
# Contrôlé ici sur une fiche fabriquée (toujours) et sur sa vraie fiche si elle est là (SF_SUN ou /home/claude/gd/sun/sunstrip.gdtf) :
# toutes les lampes allumées, flux × nombre de lampes, BeamType et FieldAngle lus, un seul arbre de géométrie (celui du mode), axe manuel (la barre s'incline avec la lumière), relecture d'une fiche importée avant.
import sys,os,io,json,base64,zipfile
sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'
from h import *
SUN=os.environ.get('SF_SUN') or ('/home/claude/gd/sun/sunstrip.gdtf' if os.path.isfile('/home/claude/gd/sun/sunstrip.gdtf') else None)
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:420],flush=True)
    if not c: bad.append(m)
ID='{1,0,0,%s}{0,1,0,0}{0,0,1,%s}{0,0,0,1}'
def tree(name,ax,xs):
    return '<Geometry Name="%s" Model="Yoke" Position="%s"><Axis Name="%s" Model="Body" Position="%s">%s</Axis></Geometry>'%(name,ID%(0,0),ax,ID%(0,-.09),''.join('<Geometry Name="%s L%d" Position="%s"><GeometryReference Name="%s P%d" Geometry="Lampe" Position="%s"/></Geometry>'%(ax,i,ID%(x,-.1),ax,i,ID%(0,0)) for i,x in enumerate(xs)))
def rampe():
    xml='''<?xml version="1.0" encoding="UTF-8"?><GDTF DataVersion="1.2"><FixtureType Name="Rampe" LongName="Rampe quatre lampes" Manufacturer="Essai" FixtureTypeID="RAMPE-0223">
<AttributeDefinitions/><Models><Model Name="Yoke" Length="0.8" Width="0.14" Height="0.1" PrimitiveType="Cube"/><Model Name="Body" Length="1" Width="0.085" Height="0.14" PrimitiveType="Cube"/></Models>
<Geometries>'''+tree('Rampe','Body',[-.3,-.1,.1,.3])+tree('Rampe x2','Body x2',[-.2,.2])+'''<Beam Name="Lampe" BeamType="Wash" BeamAngle="30" FieldAngle="50" BeamRadius="0.02" LuminousFlux="1000" PowerConsumption="20" ColorTemperature="3200" Position="'''+ID%(0,0)+'''"/></Geometries>
<DMXModes><DMXMode Name="1 canal" Geometry="Rampe"><DMXChannels><DMXChannel Offset="1" Geometry="Body"><LogicalChannel Attribute="Dimmer"><ChannelFunction Attribute="Dimmer"/></LogicalChannel></DMXChannel></DMXChannels></DMXMode>
<DMXMode Name="2 canaux" Geometry="Rampe x2"><DMXChannels><DMXChannel Offset="1" Geometry="Body x2 L0"><LogicalChannel Attribute="Dimmer"><ChannelFunction Attribute="Dimmer"/></LogicalChannel></DMXChannel><DMXChannel Offset="2" Geometry="Body x2 L1"><LogicalChannel Attribute="Dimmer"><ChannelFunction Attribute="Dimmer"/></LogicalChannel></DMXChannel></DMXChannels></DMXMode></DMXModes></FixtureType></GDTF>'''
    bio=io.BytesIO()
    with zipfile.ZipFile(bio,'w',zipfile.ZIP_DEFLATED) as z: z.writestr('description.xml',xml)
    return bio.getvalue()
IMP="async ([b,n])=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));await STAGE.importFiles([new File([u],n)]);}"
TYPE="(re)=>{const t=[...STAGE.S.lib,...STAGE.LIB].find(t=>new RegExp(re,'i').test(t.name));return t?{id:t.id,kind:t.kind,lumens:t.lumens,p:t.p,zoom:t.zoom,fk:t.fk,ggeo:t.ggeo,mover:!!t.mover,fxv:t.fxv}:null}"
PLACE="([id,tilt,mode])=>{STAGE.place(id,{point:new APP.THREE.Vector3(0,0,0),object:{userData:{}}});const o=STAGE.S.objs.at(-1);o.pos=[0,3,0];o.hang='fixe';o.dim=1;o.pan=0;o.tilt=tilt;o.mode=mode;STAGE.S.haze=0;STAGE.loadShow(JSON.parse(STAGE.serialize()));STAGE.setLive(true)}"
STATE="""(()=>{const o=STAGE.S.objs.at(-1),r=STAGE.RT.get(o.id),T=APP.THREE,V=()=>new T.Vector3(),f=v=>v.toArray().map(x=>+x.toFixed(3));if(!r||!r.gdtf)return null;let lamps=0,discs=0,meshes=0,tilts=0;const lx=[];
  r.gdtf.traverse(n=>{if(n.name==='sf-beam'){lamps++;lx.push(+n.getWorldPosition(V()).x.toFixed(2))}if(n.name==='sf-tilt')tilts++;if(n.isMesh){if(n.material===r.lensMat||(r.lampMats&&r.lampMats.includes(n.material)))discs++;else meshes++}});
  const body=r.gTilt?V().set(0,0,-1).transformDirection(r.gTilt.matrixWorld):null;
  return {lamps,discs,meshes,tilts,lx,beamDir:f(V().set(0,0,-1).transformDirection(r.gBeam.matrixWorld)),body:body&&f(body),lightPos:f(r.light.position),lightDir:f(r.light.target.position.clone().sub(r.light.position).normalize()),ang:+(r.light.angle*180/Math.PI).toFixed(1),pen:+r.light.penumbra.toFixed(2),on:r.light.visible&&r.light.intensity>0,mode:o.mode||0}})()"""
def near(a,b,e=.03): return all(abs(x-y)<=e for x,y in zip(a,b))
with sync_playwright() as p:
    b,pg,errs=open_app(p,1400,800,'basse'); ev=pg.evaluate
    # ── fiche fabriquée : deux arbres (4 lampes / 2 lampes), un axe « Body » sans canal, un <Beam> Wash 30° / champ 50°, 1000 lm et 20 W par lampe
    ev(IMP,[base64.b64encode(rampe()).decode(),'rampe.gdtf']); pg.wait_for_timeout(600); t=ev(TYPE,'Rampe quatre'); print(t)
    ok(t and t['lumens']==4000 and t['p']==80,'flux et puissance : ceux d\'une lampe × le nombre de lampes de l\'arbre du mode (4 × 1000 lm, 4 × 20 W)',[t['lumens'],t['p']])
    ok(t['kind']=='par' and not t['mover'],'type de faisceau lu dans la fiche : « Wash » → faisceau large à bord doux (avant : découpe, deviné d\'après l\'angle)',t['kind'])
    ok(t['fk'] and abs(t['fk']-1.667)<.01 and t['zoom']==[30,30],'angle de champ lu (50° pour un faisceau de 30°)',[t['zoom'],t['fk']])
    ev(PLACE,[t['id'],0,0]); pg.wait_for_timeout(5000); s=ev(STATE); print(s)
    ok(s and s['lamps']==4 and s['discs']==4,'les quatre lampes ont leur disque allumé (avant : une seule, au bout)',[s['lamps'],s['discs'],s['lx']])
    ok(s['tilts']==1 and s['meshes']==2 and s['lx']==[-.3,-.1,.1,.3],'un seul arbre de géométrie construit : celui du mode (une lyre et un corps, pas deux barres superposées)',[s['tilts'],s['meshes']])
    ok(s['on'] and abs(s['lightPos'][0])<.02,'la lumière part du milieu des lampes (avant : du bout de la barre)',s['lightPos'])
    ok(24<=s['ang']<=27 and s['pen']>.5,'le cône va jusqu\'au champ (25° de demi-angle) et son bord est doux',[s['ang'],s['pen']])
    ok(near(s['beamDir'],[0,-1,0]) and near(s['lightDir'],[0,-1,0]),'au repos : lampes et lumière vers le bas',[s['beamDir'],s['lightDir']])
    # inclinaison : par l'inspecteur (geste réel), la barre suit
    ev("STAGE.select([STAGE.S.objs.at(-1).id])"); pg.wait_for_selector('[data-k=tilt]'); ev("(()=>{const e=document.querySelector('[data-k=tilt]');e.value='30';e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))})()"); pg.wait_for_timeout(2500); s=ev(STATE); print(s)
    ok(near(s['lightDir'],[0,-.866,.5]) and near(s['beamDir'],s['lightDir']) and near(s['body'],s['lightDir']),'tilt 30 : c\'est la barre qui s\'incline dans sa lyre, les lampes pointent là où va la lumière (avant : barre immobile, faisceau penché)',[s['body'],s['lightDir']])
    ev("DOCK.view('3d');STAGE.select([]);(()=>{APP.camera.position.set(1.6,2.9,2.2);APP.orbit.target.set(0,2.7,0);APP.orbit.update()})()"); pg.wait_for_timeout(2500); pg.screenshot(path=OUT+'/t223-a-rampe.png')
    # changement de mode par l'inspecteur : l'arbre du mode « 2 canaux » n'a que deux lampes
    ev("STAGE.select([STAGE.S.objs.at(-1).id])"); pg.wait_for_selector('[data-k=mode]'); pg.select_option('[data-k=mode]','1'); pg.wait_for_timeout(4000); s=ev(STATE); print(s)
    ok(s and s['mode']==1 and s['lamps']==2 and s['discs']==2 and s['lx']==[-.2,.2] and s['meshes']==2,'changer de mode dans l\'inspecteur : la barre devient celle de l\'arbre du nouveau mode (deux lampes)',[s['lamps'],s['lx']])
    # une lyre ordinaire (Pan et Tilt pilotés) n'est pas touchée : type deviné comme avant, axes pilotés
    ev(IMP,[base64.b64encode(gdtf_bytes()).decode(),'spot.gdtf']); pg.wait_for_timeout(600); t2=ev(TYPE,'Test Spot'); ok(t2 and t2['mover'] and t2['kind']=='spot' and t2['lumens']==16000 and not t2['fk'],'une lyre sans BeamType ni FieldAngle : rien ne change (spot, 16 000 lm)',t2)
    # ── fiche importée AVANT cette version (enregistrée dans un projet) : relue à l'ouverture
    js=json.loads(ev("STAGE.serialize()")); old=[q for q in js['lib'] if q['id']==t['id']][0]; old.update(kind='prof',lumens=1000,p=20,fxv=1); old.pop('fk',None); old.pop('ggeo',None)
    pg.reload(); pg.wait_for_function("window.STAGE && document.querySelector('#loader').style.display==='none'",timeout=240000); ev("j=>{STAGE.loadShow(j);STAGE.setLive(true)}",js); pg.wait_for_timeout(6000); t3=ev(TYPE,'Rampe quatre'); s=ev(STATE); print(t3,s)
    ok(t3 and t3['kind']=='par' and t3['lumens']==4000 and t3['p']==80 and t3['fk'] and t3['fxv']==4,'un projet enregistré avant : la fiche est relue à l\'ouverture (wash, 4000 lm, champ)',t3)
    ok(s and s['lamps']==2 and s['discs']==2 and s['pen']>.5,'… et l\'appareil déjà posé est reconstruit avec ses lampes et son bord doux',s)
    # ── sa vraie fiche
    if not SUN: print('t223 : fichier GDTF d\'essai absent (SF_SUN) — la partie « Photon Sunstrip » est sautée',flush=True)
    else:
        ev("STAGE.loadShow({name:'t',objs:[],cues:[]})"); ev(IMP,[base64.b64encode(open(SUN,'rb').read()).decode(),'sunstrip.gdtf']); pg.wait_for_timeout(800); t=ev(TYPE,'Sunstrip'); print(t)
        ok(t and t['kind']=='par' and t['lumens']==52030 and t['p']==200 and abs(t['fk']-46/33)<.01,'Photon Sunstrip : wash, 10 × 5203 lm, 10 × 20 W, champ 46° pour 33°',t)
        ev(PLACE,[t['id'],30,0]); pg.wait_for_timeout(7000); s=ev(STATE); print(s)
        ok(s and s['lamps']==10 and s['discs']==10 and s['tilts']==1 and abs(s['lightPos'][0])<.02,'dix lampes allumées, une seule barre dessinée, lumière au milieu',[s['lamps'],s['discs'],s['tilts'],s['lightPos']])
        ok(near(s['beamDir'],[0,-.866,.5]) and near(s['lightDir'],s['beamDir']) and 22<=s['ang']<=25 and s['pen']>.5,'tilt 30 : la barre s\'incline, les lampes et la lumière vont au même endroit ; cône de 23° à bord doux',[s['beamDir'],s['ang'],s['pen']])
        m0=s['meshes']; ev("DOCK.view('3d');STAGE.select([]);(()=>{APP.camera.position.set(1.7,2.9,2.4);APP.orbit.target.set(0,2.6,0);APP.orbit.update()})()"); pg.wait_for_timeout(2500); pg.screenshot(path=OUT+'/t223-b-sunstrip.png')
        ev("STAGE.select([STAGE.S.objs.at(-1).id])"); pg.wait_for_selector('[data-k=mode]'); pg.select_option('[data-k=mode]','1'); pg.wait_for_timeout(5000); s=ev(STATE)
        ok(s and s['mode']==1 and s['lamps']==10 and s['meshes']==m0,'mode « 2Ch » (arbre « Yoke x2 ») : toujours une seule barre, dix lampes',[s['lamps'],s['meshes']])
    ok(not errs,'aucune erreur dans la console',errs[:3]); b.close()
print('\nt223 :',('%d échec(s) : '%len(bad)+' | '.join(bad)) if bad else 'tout est bon'); sys.exit(1 if bad else 0)
