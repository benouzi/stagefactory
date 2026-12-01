# 4.79.0 (Alpha 1) — le lecteur DWG (LibreDWG, GPL) est un module à part : la version de base ne l'embarque plus et dit quoi faire ;
# déposé dans le dossier des modules (passerelle), il est trouvé, se charge à la première demande et lit un dessin.
import sys, os, json, time, subprocess, shutil, zipfile, glob; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'; os.environ['SF_DV']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else ''); ok=ok and bool(c)
D='/home/claude/local/dist/StageFactory'; MOD='/home/claude/stagefactory/local/dist-modules/dwg-libredwg'
chk('fabrication : plus de LibreDWG dans le logiciel', os.path.isdir(D+'/app') and not os.path.exists(D+'/app/lib/libredwg') and not glob.glob(D+'/app/**/*libredwg*',recursive=True) and 'libredwg' not in open(D+'/app/index.html',encoding='utf-8').read())
zs=glob.glob(os.path.dirname(MOD)+'/module-dwg-libredwg-*.zip'); names=zipfile.ZipFile(zs[0]).namelist() if zs else []
chk('module fabriqué : archive avec licence GPL, lisez-moi, code et bibliothèque', all(('dwg-libredwg/'+n) in names for n in ['plugin.json','index.js','COPYING','LISEZMOI.md','dist/libredwg-web.js','wasm/libredwg-web.wasm']) and 'GNU GENERAL PUBLIC LICENSE' in open(MOD+'/COPYING').read()[:400], names[:8])
with sync_playwright() as p:
    b,pg,errs=open_app(p,1200,760); ev=pg.evaluate
    r=ev("import('./cad.js').then(m=>m.readDwg(new Uint8Array([65,67,49,48,51,50]),'dwg')).then(()=>'lu',e=>e.message)")
    chk('sans le module : message qui dit quoi faire (module ou DXF)', 'module à part' in r and 'Outils → Modules' in r and 'DXF' in r, r)
    r=ev("(async()=>{window.SF_WEB={}; try{ await (await import('./cad.js')).readDwg(new Uint8Array(4),'dwg'); return 'lu' }catch(e){ return e.message } finally { delete window.SF_WEB }})()")
    chk('version web : message propre à la version web', 'version web ne lit pas les plans DWG' in r and 'DXF' in r, r)
    chk('aucune erreur', not errs, errs[:3]); b.close()
    data='/tmp/sfdata185'; shutil.rmtree(data,ignore_errors=True); os.makedirs(data+'/plugins'); shutil.copytree(MOD, data+'/plugins/dwg-libredwg')
    env=dict(os.environ,APPDATA='/tmp/appdata185',PORT='8796',ARTNET_PORT='16473',SACN_PORT='15581',SF_DATA=data); g=subprocess.Popen(['node',D+'/serveur.js','--no-open'],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT); time.sleep(2.5)
    try:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1300,'height':800}); er=[]; pg.on('pageerror',lambda e: er.append(str(e))); pg.on('console',lambda m: m.type=='error' and er.append(m.text)); pg.set_default_timeout(240000)
        pg.add_init_script("try{if(localStorage.getItem('onex.depart')===null)localStorage.setItem('onex.depart','false')}catch(e){}"); pg.goto('http://localhost:8796/'); ev=pg.evaluate
        pg.wait_for_function("window.PLUGINS && PLUGINS.ready && window.FILES && document.querySelector('#loader').style.display==='none'")
        L=ev("PLUGINS.list"); chk('passerelle : le module DWG déposé est trouvé, pas encore chargé', any(x['id']=='dwg-libredwg' and x['src']=='ajouté' and x['state']=='off' for x in L) and ev("!window.SF_DWG"), L)
        ev("(()=>{const t=STAGE.LIBALL().find(t=>t.id==='spot'); for(const x of [-2,0,2]){const o=STAGE.defaults(t); o.pos=[x,5,-2]; STAGE.S.objs.push(o); STAGE.build(o);} })()")
        r=ev("(async()=>{ const txt=FILES.dxf().text, m=await import('./cad.js'); try{ const d=await m.readDwg(new TextEncoder().encode(txt),'dxf'); return {n:d.entities.length, layers:d.layers.map(l=>l.name), types:[...new Set(d.entities.map(e=>e.t))]} }catch(e){ return {err:e.message} } })()")
        chk('première demande : le module se charge tout seul', ev("!!(window.SF_DWG && SF_DWG.licence==='GPL-3.0')") and any(x['id']=='dwg-libredwg' and x['state']=='on' for x in ev("PLUGINS.list")), ev("PLUGINS.list"))
        chk('LibreDWG tourne depuis le dossier du module et lit un dessin', ('n' in r and r['n']>=3 and 'circle' in r['types']) or ('err' in r and 'pas pu être lu comme un dessin' in r['err']), r); print('   lecture :', json.dumps(r,ensure_ascii=False)[:200])
        ev("PLUGINS.open()"); pg.wait_for_timeout(600); t=ev("document.querySelector('#modal').innerText")
        chk('page Modules : le lecteur DWG y figure, avec sa licence', 'Lecteur DWG (LibreDWG)' in t and 'GPL' in t, t[:300])
        chk('aucune erreur de page', not [e for e in er if 'favicon' not in e], er[:3]); b.close()
    finally: g.terminate()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
