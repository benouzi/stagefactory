import os, re, sys, json, base64, zipfile, io
from playwright.sync_api import sync_playwright
BASE=os.environ.get('SF_BASE','http://app/'); APP=os.environ.get('SF_APP','/home/claude/app'); NM='/home/claude/npmx/node_modules'; OUT='/home/claude/shots'; os.makedirs(OUT, exist_ok=True)
CT={'.html':'text/html','.js':'application/javascript','.mjs':'application/javascript','.json':'application/json','.wasm':'application/wasm'}
def route(r):
    u=r.request.url
    m=re.match(r'https://cdn\.jsdelivr\.net/npm/((?:@[\w\-]+/)?[\w\-]+)@[^/]+/(.*)',u)
    if m: return r.fulfill(path=os.path.join(NM,m.group(1),m.group(2)),content_type='application/wasm' if u.endswith('.wasm') else 'application/javascript',headers={'Access-Control-Allow-Origin':'*'})
    if u.startswith('https://fonts.'): return r.fulfill(body='',content_type='text/css')
    m=re.match(re.escape(BASE)+r'plugins/dwg-libredwg/(dist|wasm)/([\w.\-]+)$',u.split('?')[0])          # 4.79 : la bibliothèque du module DWG n'est copiée dans son dossier qu'à la fabrication
    if m: return r.fulfill(path=os.path.join(NM,'@mlightcad/libredwg-web',m.group(1),m.group(2)),content_type='application/wasm' if u.endswith('.wasm') else 'application/javascript')
    if os.environ.get('SF_API') and u.startswith(BASE+'api/'):
        try: return r.fulfill(response=r.fetch(url=os.environ['SF_API']+u[len(BASE)-1:]))
        except Exception as e: return r.abort()
    if u.startswith(BASE):
        f=os.path.join(APP,u[len(BASE):].split('?')[0] or 'index.html')
        if not os.path.isfile(f): return r.fulfill(status=404,body='',content_type='text/plain')          # (4.72) une route de la passerelle appelée sans passerelle : 404, comme en vrai, au lieu de faire tomber l'essai
        return r.fulfill(path=f,content_type=CT.get(os.path.splitext(f)[1],'text/plain'))
    return r.abort()
def open_app(p, w=900, h=560, quality='basse'):
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']+os.environ.get('SF_ARGS','').split())
    pg=b.new_page(viewport={'width':w,'height':h}); errs=[]
    pg.on('console',lambda m: m.type in ('error',) and errs.append(m.text)); pg.on('pageerror',lambda e: errs.append('PAGEERROR '+str(e)))
    pg.route('**/*',route); pg.set_default_timeout(240000);
    # 4.79 : les essais tournent dans la disposition de l'utilisateur, les panneaux (Dockview). SF_OLD=1 : anciennes fenêtres, pour les essais qui portent sur elles (SF_DV=1 l'emporte).
    if os.environ.get('SF_OLD') and not os.environ.get('SF_DV'): pg.add_init_script("try{if(localStorage.getItem('onex.dv')===null){localStorage.setItem('onex.dv','false');localStorage.setItem('onex.dvMig','453')}}catch(e){}")
    if not os.environ.get('SF_NOPLUG'): pg.add_init_script("try{if(localStorage.getItem('onex.plugins')===null)localStorage.setItem('onex.plugins','[\"led-garagecube\"]')}catch(e){}")          # 4.76 : les essais de l'outil LED tournent avec son module chargé ; SF_NOPLUG=1 : aucun module, comme à l'installation
    if os.environ.get('SF_DEPART'): pg.add_init_script("try{if(localStorage.getItem('onex.depart')===null)localStorage.setItem('onex.depart','true')}catch(e){}")          # 4.79 : dans un navigateur piloté, la carte de départ ne s'affiche pas d'elle-même (elle couvrirait la vue) ; SF_DEPART=1 : comme au vrai premier lancement
    if os.environ.get('SF_INIT'): pg.add_init_script(os.environ['SF_INIT'])
    pg.goto(BASE+'index.html'+('' if os.environ.get('SF_BLANK') else '?demo'))
    pg.wait_for_function("window.STAGE && document.querySelector('#loader').style.display==='none'",timeout=240000)
    pg.evaluate(f"(()=>{{const e=document.querySelector('#qual');e.value='{quality}';e.dispatchEvent(new Event('change'))}})()")
    # 4.72.1 : poser un appareil n'enclenche plus le mode spectacle. Les essais écrits avant comptaient dessus (niveaux lus dans le noir) : STAGE.place l'enclenche ici, comme avant. SF_NOLIVE=1 : comportement réel du logiciel.
    if not os.environ.get('SF_NOLIVE'): pg.evaluate("(()=>{const P=STAGE.place;STAGE.place=function(){const o=P.apply(this,arguments);try{const t=o&&STAGE.typeOf(o);if(t&&(t.cat==='lum'||t.cat==='vid')&&!APP.live)STAGE.setLive(true)}catch(e){}return o}})()")
    # 4.89 : un projet vide n'a plus de sol (la grille n'est qu'un repère). Les essais écrits avant mesurent des taches de lumière sur ce sol : en projet vide (SF_BLANK), il est remis ici, comme avant,
    # y compris après un changement de projet. SF_NOSOL=1 : comportement réel du logiciel (pas de sol tant qu'on ne coche pas « Sol nu »).
    if os.environ.get('SF_BLANK') and not os.environ.get('SF_NOSOL'): pg.evaluate("(()=>{const sv=APP.setVenue;APP.setVenue=function(v,k){return sv.call(this,v&&v.open?{...v,ground:true}:v,k)};if(APP.venue&&APP.venue.open)APP.setVenue(APP.venue,true)})()")
    return b,pg,errs
def gdtf_bytes():
    xml='''<?xml version="1.0" encoding="UTF-8"?><GDTF DataVersion="1.2"><FixtureType Name="TestSpot" LongName="Test Spot 700" Manufacturer="Acme" FixtureTypeID="AAAA-1111">
<AttributeDefinitions/><PhysicalDescriptions><Properties><Weight Value="21.5"/><PowerConsumption Value="700"/></Properties></PhysicalDescriptions>
<Geometries><Geometry Name="Base"><Axis Name="Yoke"><Axis Name="Head"><Beam Name="Beam" BeamAngle="20" LuminousFlux="16000" PowerConsumption="700"/></Axis></Axis></Geometry></Geometries>
<DMXModes><DMXMode Name="Basic" Geometry="Base"><DMXChannels>
<DMXChannel Offset="1,2" Geometry="Yoke"><LogicalChannel Attribute="Pan"><ChannelFunction Attribute="Pan" PhysicalFrom="-270" PhysicalTo="270"/></LogicalChannel></DMXChannel>
<DMXChannel Offset="3,4" Geometry="Head"><LogicalChannel Attribute="Tilt"><ChannelFunction Attribute="Tilt" PhysicalFrom="-125" PhysicalTo="125"/></LogicalChannel></DMXChannel>
<DMXChannel Offset="5" Geometry="Beam"><LogicalChannel Attribute="Dimmer"><ChannelFunction Attribute="Dimmer"/></LogicalChannel></DMXChannel>
<DMXChannel Offset="6" Geometry="Beam"><LogicalChannel Attribute="Zoom"><ChannelFunction Attribute="Zoom" PhysicalFrom="6" PhysicalTo="48"/></LogicalChannel></DMXChannel>
<DMXChannel Offset="7" Geometry="Beam"><LogicalChannel Attribute="ColorSub_C"><ChannelFunction Attribute="ColorSub_C"/></LogicalChannel></DMXChannel>
<DMXChannel Offset="18" Geometry="Beam"><LogicalChannel Attribute="Gobo1"><ChannelFunction Attribute="Gobo1"/></LogicalChannel></DMXChannel>
</DMXChannels></DMXMode><DMXMode Name="Extended" Geometry="Base"><DMXChannels><DMXChannel Offset="30" Geometry="Beam"><LogicalChannel Attribute="Dimmer"><ChannelFunction Attribute="Dimmer"/></LogicalChannel></DMXChannel></DMXChannels></DMXMode></DMXModes></FixtureType></GDTF>'''
    bio=io.BytesIO()
    with zipfile.ZipFile(bio,'w',zipfile.ZIP_DEFLATED) as z: z.writestr('description.xml',xml)
    return bio.getvalue()
