# 4.79.0 (Alpha 1) — le lecteur DWG est un module livré avec le logiciel (app/plugins/dwg-libredwg, sous sa propre licence GPL) : le cœur ne contient plus
# de code propre à LibreDWG ; le module se charge tout seul au premier plan DWG (en développement, dans la version fabriquée par la passerelle, dans la
# version web) ; s'il manque, un message dit quoi faire.
import sys, os, json, time, subprocess, glob; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else ''); ok=ok and bool(c)
D='/home/claude/local/dist/StageFactory'; M=D+'/app/plugins/dwg-libredwg'; W='/home/claude/local/dist-web/stagefactory-web/plugins/dwg-libredwg'
chk('fabrication : le module est livré dans son dossier, avec sa licence et sa bibliothèque', all(os.path.isfile(M+'/'+n) for n in ['plugin.json','index.js','COPYING','LISEZMOI.md','dist/libredwg-web.js','wasm/libredwg-web.wasm']) and 'GNU GENERAL PUBLIC LICENSE' in open(M+'/COPYING').read()[:400])
chk('fabrication : aucun code LibreDWG dans le cœur', not os.path.exists(D+'/app/lib/libredwg') and 'libredwg' not in open(D+'/app/index.html',encoding='utf-8').read() and 'dwg_read_data' not in open(D+'/app/cad.js',encoding='utf-8').read() and 'dwg_read_data' in open(M+'/index.js',encoding='utf-8').read())
if os.path.isdir(os.path.dirname(W)): chk('version web : le module y est aussi', os.path.isfile(W+'/wasm/libredwg-web.wasm') and os.path.isfile(W+'/COPYING'))
LIRE="(async()=>{ const txt=FILES.dxf().text, m=await import('./cad.js'); try{ const d=await m.readDwg(new TextEncoder().encode(txt),'dxf'); return {n:d.entities.length, types:[...new Set(d.entities.map(e=>e.t))]} }catch(e){ return {err:e.message} } })()"
POSER="(()=>{const t=STAGE.LIBALL().find(t=>t.id==='spot'); for(const x of [-2,0,2]){const o=STAGE.defaults(t); o.pos=[x,5,-2]; STAGE.S.objs.push(o); STAGE.build(o);} })()"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1200,760); ev=pg.evaluate; pg.wait_for_function('window.PLUGINS && PLUGINS.ready && window.FILES')
    L=ev("PLUGINS.list"); chk('le module DWG est connu comme module livré, pas encore chargé', any(x['id']=='dwg-libredwg' and x['src']=='livré' and x['state']=='off' for x in L) and ev("!window.SF_DWG"), L)
    ev(POSER); r=ev(LIRE)
    chk('premier dessin : le module se charge tout seul et LibreDWG lit le dessin', ev("!!(window.SF_DWG && SF_DWG.licence==='GPL-3.0')") and 'n' in r and r['n']>=3 and 'circle' in r['types'], r)
    chk('chargé à la demande, sans s\'inscrire dans les modules demandés par l\'utilisateur', any(x['id']=='dwg-libredwg' and x['state']=='on' for x in ev("PLUGINS.list")) and 'dwg-libredwg' not in ev("APP.store.get('plugins',[])"))
    ev("PLUGINS.open()"); pg.wait_for_timeout(500); t=ev("document.querySelector('#modal').innerText"); chk('page Modules : le lecteur DWG y figure, avec sa licence', 'Lecteur DWG (LibreDWG)' in t and 'GPL' in t, t[:200])
    chk('aucune erreur', not errs, errs[:3]); b.close()
    # le dossier du module a été retiré : message clair, pas d'erreur muette
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1100,'height':700}); pg.route('**/*',route); pg.route('**/plugins/dwg-libredwg/**', lambda r: r.fulfill(status=404,body=''))
    pg.add_init_script("try{localStorage.setItem('onex.depart','false')}catch(e){}"); pg.set_default_timeout(240000); pg.goto(BASE+'index.html'); pg.wait_for_function("window.PLUGINS && PLUGINS.ready && window.FILES && document.querySelector('#loader').style.display==='none'")
    r=pg.evaluate(LIRE); chk('module absent : message qui dit quoi faire', 'err' in r and "n'a pas pu être chargé" in r['err'] and 'DXF' in r['err'], r); b.close()
    # la version fabriquée, servie par la passerelle
    env=dict(os.environ,APPDATA='/tmp/appdata185',PORT='8796',ARTNET_PORT='16473',SACN_PORT='15581',SF_DATA='off'); g=subprocess.Popen(['node',D+'/serveur.js','--no-open'],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT); time.sleep(2.5)
    try:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1300,'height':800}); er=[]; pg.on('pageerror',lambda e: er.append(str(e))); pg.on('console',lambda m: m.type=='error' and er.append(m.text)); pg.set_default_timeout(240000)
        pg.add_init_script("try{localStorage.setItem('onex.depart','false')}catch(e){}"); pg.goto('http://localhost:8796/'); ev=pg.evaluate
        pg.wait_for_function("window.PLUGINS && PLUGINS.ready && window.FILES && document.querySelector('#loader').style.display==='none'"); ev(POSER); r=ev(LIRE)
        chk('version fabriquée : le dessin est lu par le module livré', 'n' in r and r['n']>=3 and ev("PLUGINS.list").count and any(x['id']=='dwg-libredwg' and x['state']=='on' for x in ev("PLUGINS.list")), r)
        chk('version fabriquée : aucune erreur de page', not [e for e in er if 'favicon' not in e], er[:3]); b.close()
    finally: g.terminate()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
