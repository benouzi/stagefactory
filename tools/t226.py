# 4.109.0 — fiches GDTF : un faisceau par sortie dans la fumée. Benjamin, 6.12.2026, 20 h 57, sur une capture de sa Sunstrip (dix disques allumés, UN cône étroit au milieu) : « toujours pas le faisceau correct »,
# puis « ce qui marche pour un sunstrip ne marchera pas forcément pour les b-eyes ». Validé sur captures (Sunstrip, B-EYE K10, B-EYE 12) ; sa capture grandMA3 du B-EYE 12 montre que la console suit la fiche à la lettre,
# lentilles écrites à l'envers comprises. Contrôlé ici sur des fiches fabriquées : une rampe sans zoom (champ), une tête à lentilles avec zoom, pan, tilt et une lentille retournée, une barre de 60 sorties (au-delà de la limite).
import sys,os,io,json,base64,zipfile
sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'
from h import *
SUN=os.environ.get('SF_SUN') or ('/home/claude/gd/sun/sunstrip.gdtf' if os.path.isfile('/home/claude/gd/sun/sunstrip.gdtf') else None)
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:460],flush=True)
    if not c: bad.append(m)
P='{1,0,0,%s}{0,1,0,0}{0,0,1,%s}{0,0,0,1}'; FLIP='{-1,0,0,%s}{0,1,0,0}{0,0,-1,%s}{0,0,0,1}'
CH=lambda off,att,geo,fn='':'<DMXChannel DMXBreak="1" Offset="%s" Geometry="%s"><LogicalChannel Attribute="%s">%s</LogicalChannel></DMXChannel>'%(off,geo,att,fn or '<ChannelFunction Name="%s" Attribute="%s" DMXFrom="0/1" PhysicalFrom="0" PhysicalTo="1"/>'%(att,att))
def pack(xml):
    bio=io.BytesIO()
    with zipfile.ZipFile(bio,'w',zipfile.ZIP_DEFLATED) as z: z.writestr('description.xml',xml)
    return bio.getvalue()
def rampe(n=4,name='Rampe C',fid='RAMPE-0226'):
    xs=[-.3+.6*i/(n-1) for i in range(n)]; half=n//2
    grp=lambda g,ii:'<Geometry Name="G%d" Position="%s">%s</Geometry>'%(g,P%(0,0),''.join('<GeometryReference Name="L%d" Geometry="Lampe" Position="%s"/>'%(i+1,P%(xs[i],-.1)) for i in ii))
    return pack('''<?xml version="1.0" encoding="UTF-8"?><GDTF DataVersion="1.2"><FixtureType Name="R" LongName="%s" Manufacturer="Essai" FixtureTypeID="%s"><AttributeDefinitions/>
<Models><Model Name="Corps" Length="1" Width="0.085" Height="0.14" PrimitiveType="Cube"/></Models><Geometries><Geometry Name="Yoke" Model="Corps" Position="%s"><Axis Name="Body" Position="%s">%s%s</Axis></Geometry>
<Beam Name="Lampe" BeamType="Wash" BeamAngle="30" FieldAngle="50" BeamRadius="0.02" LuminousFlux="1000" Position="%s"/></Geometries>
<DMXModes><DMXMode Name="1 canal" Geometry="Yoke"><DMXChannels>%s</DMXChannels></DMXMode><DMXMode Name="groupes" Geometry="Yoke"><DMXChannels>%s%s</DMXChannels></DMXMode></DMXModes></FixtureType></GDTF>'''%(name,fid,P%(0,0),P%(0,-.09),grp(1,range(half)),grp(2,range(half,n)),P%(0,0),CH('1','Dimmer','Body'),CH('1','Dimmer','G1'),CH('2','Dimmer','G2')))
def tete():
    # une lyre : trois lentilles (une sortie décrite une fois, répétée), la troisième écrite retournée ; BeamAngle 4 et FieldAngle 60 = les deux bouts du zoom, comme sur un B-EYE K10
    rf=lambda i,m,x:'<GeometryReference Name="P%d" Geometry="Pixel" Position="%s"/>'%(i,m%(x,-.2))
    return pack('''<?xml version="1.0" encoding="UTF-8"?><GDTF DataVersion="1.2"><FixtureType Name="T" LongName="Tete trois lentilles" Manufacturer="Essai" FixtureTypeID="TETE-0226"><AttributeDefinitions/>
<Models><Model Name="Base" Length="0.3" Width="0.3" Height="0.1" PrimitiveType="Cube"/><Model Name="Yoke" Length="0.34" Width="0.1" Height="0.3" PrimitiveType="Cube"/><Model Name="Head" Length="0.24" Width="0.24" Height="0.3" PrimitiveType="Cylinder"/></Models>
<Geometries><Geometry Name="Base" Model="Base" Position="%s"><Axis Name="Yoke" Model="Yoke" Position="%s"><Axis Name="Head" Model="Head" Position="%s">%s%s%s</Axis></Axis></Geometry>
<Beam Name="Pixel" BeamType="Wash" BeamAngle="4" FieldAngle="60" BeamRadius="0.03" LuminousFlux="3000" Position="%s"/></Geometries>
<DMXModes><DMXMode Name="Standard" Geometry="Base"><DMXChannels>%s%s%s%s</DMXChannels></DMXMode></DMXModes></FixtureType></GDTF>'''%(P%(0,0),P%(0,-.1),P%(0,-.22),rf(1,P,-.08),rf(2,P,0),rf(3,FLIP,.08),P%(0,0),
        CH('1','Pan','Yoke','<ChannelFunction Name="Pan" Attribute="Pan" DMXFrom="0/1" PhysicalFrom="-270" PhysicalTo="270"/>'),CH('2','Tilt','Head','<ChannelFunction Name="Tilt" Attribute="Tilt" DMXFrom="0/1" PhysicalFrom="-125" PhysicalTo="125"/>'),CH('3','Dimmer','Head'),CH('4','Zoom','Head','<ChannelFunction Name="Zoom" Attribute="Zoom" DMXFrom="0/1" PhysicalFrom="4" PhysicalTo="60"/>')))
IMP="async ([b,n])=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));await STAGE.importFiles([new File([u],n)]);}"
TYPE="(re)=>{const t=STAGE.S.lib.find(t=>new RegExp(re,'i').test(t.name));return t?{id:t.id,fk:t.fk||null,zoom:t.zoom,lumens:t.lumens,kind:t.kind}:null}"
PLACE="([id,mode,haze])=>{STAGE.place(id,{point:new APP.THREE.Vector3(0,0,0),object:{userData:{}}});const o=STAGE.S.objs.at(-1);o.pos=[0,5,0];o.hang='fixe';o.dim=1;o.pan=0;o.tilt=0;o.mode=mode;STAGE.S.haze=haze;STAGE.loadShow(JSON.parse(STAGE.serialize()));STAGE.setLive(true);STAGE.select([]);DOCK.view('3d');APP.camera.position.set(.3,3.6,6);APP.orbit.target.set(0,2.8,0);APP.orbit.update()}"
ST="""(()=>{const o=STAGE.S.objs.at(-1),r=STAGE.RT.get(o.id),T=APP.THREE,f=v=>v.toArray().map(x=>+x.toFixed(2));if(!r)return null;const L=r.lbeams||[];
  return {n:L.length,vis:L.filter(m=>m.visible).length,main:r.beam.visible,pos:L.map(m=>f(m.position)),dir:L.map(m=>f(new T.Vector3(0,-1,0).applyQuaternion(m.quaternion))),R:L.length?+L[0].scale.x.toFixed(2):+r.beam.scale.x.toFixed(2),Len:L.length?+L[0].scale.y.toFixed(2):+r.beam.scale.y.toFixed(2),
    amt:L.map(m=>+m.material.uniforms.amount.value.toFixed(4)),A0:+r.bm.uniforms.amount.value.toFixed(4),light:f(r.light.target.position.clone().sub(r.light.position).normalize()),zoom:o.zoom}})()"""
near=lambda a,b,e=.03: all(abs(x-y)<=e for x,y in zip(a,b))
with sync_playwright() as p:
    b,pg,errs=open_app(p,1300,850,'basse'); ev=pg.evaluate; pg.wait_for_function("window.DMX && window.DESK",timeout=120000)
    # ── rampe sans zoom : quatre sorties, champ 50° pour un faisceau de 30°
    ev(IMP,[base64.b64encode(rampe()).decode(),'rampe.gdtf']); pg.wait_for_timeout(700); t=ev(TYPE,'Rampe C'); print(t)
    ev(PLACE,[t['id'],0,.9]); pg.wait_for_timeout(6000); s=ev(ST); print(s)
    ok(s and s['n']==4 and s['vis']==4 and not s['main'],'une rampe à quatre sorties : quatre faisceaux dans la fumée, plus de cône unique au milieu',[s['n'],s['vis'],s['main']])
    ok([q[0] for q in s['pos']]==[-.3,-.1,.1,.3] and all(near(d,[0,-1,0]) for d in s['dir']),'chaque faisceau part de SA lampe (x = −0,3 · −0,1 · 0,1 · 0,3), vers le bas',s['pos'])
    import math
    ok(abs(s['R']-(.02+math.tan(math.radians(25))*s['Len']))<.08,'appareil sans zoom : le cône va jusqu\'à l\'angle de champ (25° de demi-angle)',[s['R'],s['Len']])
    ok(len(set(s['amt']))==1 and 0<s['amt'][0]<s['A0']*1.01,'chaque faisceau porte la part de flux de sa lampe, tous égaux',[s['amt'],s['A0']])
    pg.screenshot(path=OUT+'/t226-a-rampe.png')
    ev("(()=>{const o=STAGE.S.objs.at(-1);o.tilt=30})()"); pg.wait_for_timeout(2500); s2=ev(ST)
    ok(all(near(d,[0,-.866,.5]) for d in s2['dir']) and near(s2['light'],[0,-.866,.5]),'tilt 30 : les faisceaux suivent l\'axe qui porte les lampes, comme la lumière',s2['dir'][0])
    ev("(()=>{STAGE.S.haze=0})()"); pg.wait_for_timeout(1500); ok(ev(ST)['vis']==0,'sans fumée : aucun faisceau')
    ev("(()=>{STAGE.S.haze=.9;STAGE.setLive(false)})()"); pg.wait_for_timeout(1500); ok(ev(ST)['vis']==0,'hors mode spectacle : aucun faisceau'); ev("STAGE.setLive(true)")
    # groupes : un groupe éteint → ses deux faisceaux disparaissent, les autres gardent leur niveau
    ev("(()=>{const o=STAGE.S.objs.at(-1);o.tilt=0;o.mode=1;o.cells=[1,0];STAGE.loadShow(JSON.parse(STAGE.serialize()));STAGE.setLive(true)})()"); pg.wait_for_timeout(6000); s3=ev(ST); print(s3)
    ok(s3['n']==4 and s3['vis']==2 and s3['amt'][0]>0 and abs(s3['amt'][0]-s['amt'][0])<s['amt'][0]*.06,'mode « groupes », second groupe à zéro : deux faisceaux seulement, à leur niveau plein',[s3['vis'],s3['amt'][:2],s['amt'][0]])
    # ── tête à lentilles avec zoom : pas de « champ », lentille retournée, pan et tilt
    ev("STAGE.loadShow({name:'t',objs:[],cues:[]})"); ev(IMP,[base64.b64encode(tete()).decode(),'tete.gdtf']); pg.wait_for_timeout(700); t=ev(TYPE,'Tete trois'); print(t)
    ok(t and t['fk'] is None and t['zoom']==[4,60],'appareil à zoom : BeamAngle 4 et FieldAngle 60 ne font PAS un champ quinze fois plus large (erreur de la 4.106 sur le B-EYE K10) — l\'angle est celui du canal Zoom',t)
    ev(PLACE,[t['id'],0,.9]); pg.wait_for_timeout(6000); ev("(()=>{const o=STAGE.S.objs.at(-1);o.zoom=4})()"); pg.wait_for_timeout(2500); s=ev(ST); print(s)
    ok(s['n']==3 and s['vis']==3 and near(s['dir'][0],[0,-1,0]) and near(s['dir'][1],[0,-1,0]) and near(s['dir'][2],[0,1,0]),'trois lentilles : deux faisceaux vers le bas, celui de la lentille écrite retournée part vers le haut — la fiche à la lettre, comme grandMA3',s['dir'])
    Rn=s['R']; ok(abs(Rn-(.03+math.tan(math.radians(2))*s['Len']))<.05,'zoom serré (4°) : des pinceaux parallèles, espacés comme les lentilles',[Rn,[q[0] for q in s['pos']]])
    pg.screenshot(path=OUT+'/t226-b-tete-serre.png')
    ev("(()=>{const o=STAGE.S.objs.at(-1);o.zoom=60})()"); pg.wait_for_timeout(2500); s=ev(ST); ok(abs(s['R']-(.03+math.tan(math.radians(30))*s['Len']))<.15,'zoom large (60°) : chaque faisceau s\'ouvre à 30° de demi-angle, ils se recouvrent',[s['R'],s['Len']]); pg.screenshot(path=OUT+'/t226-c-tete-large.png')
    ev("(()=>{const o=STAGE.S.objs.at(-1);o.pan=90;o.tilt=45;o.zoom=10})()"); pg.wait_for_timeout(8000); s=ev(ST); print(s)
    ok(near(s['dir'][0],s['light'],.05) and near(s['dir'][1],s['light'],.05) and near(s['dir'][2],[-x for x in s['light']],.05) and abs(s['light'][1]+.707)<.03,'pan 90, tilt 45 : les faisceaux tournent avec la tête, dans l\'axe de la lumière',[s['dir'],s['light']])
    # ── au-delà de la limite : 60 sorties → un seul faisceau, comme avant
    ev("STAGE.loadShow({name:'t',objs:[],cues:[]})"); ev(IMP,[base64.b64encode(rampe(60,'Rampe soixante','RAMPE-60')).decode(),'r60.gdtf']); pg.wait_for_timeout(900); t=ev(TYPE,'Rampe soixante'); ev(PLACE,[t['id'],0,.9]); pg.wait_for_timeout(8000); s=ev(ST)
    ok(s['n']==0 and s['main'],'60 sorties (plus que la limite de 48) : un seul faisceau d\'ensemble, pour ne pas ralentir la 3D',[s['n'],s['main']])
    # ── coût, pour information : 20 têtes à 3 lentilles
    ev("STAGE.loadShow({name:'t',objs:[],cues:[]})"); t=ev(TYPE,'Tete trois')
    if not t: ev(IMP,[base64.b64encode(tete()).decode(),'tete.gdtf']); pg.wait_for_timeout(700); t=ev(TYPE,'Tete trois')
    # ── sa Sunstrip
    if not SUN: print('t226 : fichier GDTF d\'essai absent (SF_SUN) — la partie « Photon Sunstrip » est sautée',flush=True)
    else:
        ev("STAGE.loadShow({name:'t',objs:[],cues:[]})"); ev(IMP,[base64.b64encode(open(SUN,'rb').read()).decode(),'sunstrip.gdtf']); pg.wait_for_timeout(900); t=ev(TYPE,'Sunstrip'); ev(PLACE,[t['id'],0,.9]); pg.wait_for_timeout(8000); s=ev(ST); print(s)
        ok(s['n']==10 and s['vis']==10 and not s['main'] and [q[0] for q in s['pos']]==[-.45,-.35,-.25,-.15,-.05,.05,.15,.25,.35,.45] and abs(s['R']-(.0205+math.tan(math.radians(23))*s['Len']))<.1,'Photon Sunstrip : dix faisceaux, un par lampe tous les 10 cm, ouverts jusqu\'au champ (23° de demi-angle)',[s['vis'],s['R'],s['Len']])
        pg.screenshot(path=OUT+'/t226-d-sunstrip.png')
    ok(not errs,'aucune erreur dans la console',errs[:3]); b.close()
print('\nt226 :',('%d échec(s) : '%len(bad)+' | '.join(bad)) if bad else 'tout est bon'); sys.exit(1 if bad else 0)
