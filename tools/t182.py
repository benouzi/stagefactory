# 4.77.0 — version web : le site statique (local/dist-web) tourne seul, sans passerelle ni ressource extérieure ; première visite = démonstration + accueil ; bouton « obtenir l'alpha » ; modules.
# Lancer d'abord : SF_ALPHA_URL=https://exemple.test/alpha bash local/build-web.sh
import os, sys, re
from playwright.sync_api import sync_playwright
D='/home/claude/local/dist-web/stagefactory-web'; BASE='http://stagefactory.test/'
CT={'.html':'text/html','.js':'application/javascript','.mjs':'application/javascript','.json':'application/json','.wasm':'application/wasm','.png':'image/png','.css':'text/css'}
ok=True; ext=[]; miss=[]
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else ''); ok=ok and bool(c)
def route(r):
    u=r.request.url
    if not u.startswith(BASE): ext.append(u); return r.abort()
    f=os.path.join(D,u[len(BASE):].split('?')[0] or 'index.html')
    if not os.path.isfile(f): miss.append(u); return r.fulfill(status=404,body='')
    return r.fulfill(path=f,content_type=CT.get(os.path.splitext(f)[1],'application/octet-stream'))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1500,'height':900}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e))); pg.route('**/*',route); pg.set_default_timeout(240000)
    pg.add_init_script("try{if(localStorage.getItem('onex.depart')===null)localStorage.setItem('onex.depart','true')}catch(e){}")          # 4.79 : comme un vrai visiteur (dans un navigateur piloté, la carte de départ ne s'affiche pas d'elle-même)
    pg.goto(BASE); pg.wait_for_function("window.STAGE && document.querySelector('#loader').style.display==='none'"); ev=pg.evaluate
    chk('première visite : un projet vide, pas de redirection', '?demo' not in pg.url and ev("STAGE.S.objs.length")==0, [pg.url, ev("STAGE.S.objs.length")])
    pg.wait_for_selector('#depart', timeout=30000)          # 4.79 : la carte de départ fait l'accueil, avec son encart « version web »
    t=ev("document.querySelector('#depart').innerText"); chk('accueil : la carte de départ dit ce que la version installée apporte, avec le bouton pour devenir testeur', 'version web' in t.lower() and 'DMX' in t and 'testeur' in t.lower() and ev("document.querySelector('#depart .dpS a').href")=='https://exemple.test/alpha' and ev("document.querySelector('#modal').style.display")!='flex', t[:150])
    pg.click('#depart [data-dp="cmd"][data-c="demo"]'); pg.wait_for_function("STAGE.S.objs.length>20", timeout=60000); chk('« Ouvrir la démonstration » ferme l\'accueil et charge la démo', ev("!document.querySelector('#depart')") and ev("document.querySelector('#modal').style.display")!='flex')
    with pg.expect_download() as dl: pg.keyboard.press('Control+s')
    chk('Ctrl+S sur le web : un fichier .sfproj', dl.value.suggested_filename.endswith('.sfproj'), dl.value.suggested_filename)
    chk('rappel discret dans la barre du bas', ev("document.querySelector('#webPill').textContent")=="Version web · obtenir l'alpha"); pg.click('#webPill'); chk('il rouvre l\'accueil', ev("document.querySelector('#modal').style.display")!='none'); pg.click('#modal [data-web="close"]')
    ev("STAGE.setLive(true)"); pg.wait_for_timeout(4000); chk('le mode spectacle tourne', ev("APP.live")==True); ev("STAGE.setLive(false)")
    pg.wait_for_function('window.PLUGINS && PLUGINS.ready'); ev("PLUGINS.enable('led-garagecube')"); pg.wait_for_function('window.GCLED', timeout=30000); chk('le module d\'exemple se charge aussi sur le web', ev("!!document.querySelector('#doms [data-dom=\"led\"]')"))
    ev("STAGE.S.name='Essai web'; STAGE.touch()"); pg.wait_for_timeout(1500); pg.goto(BASE); pg.wait_for_function("window.STAGE && document.querySelector('#loader').style.display==='none'"); pg.wait_for_timeout(1500)
    mt=ev("document.querySelector('#modal').style.display==='none' ? '' : document.querySelector('#modal').innerText"); chk('seconde visite : pas de redirection, pas de fenêtre imposée, la carte de départ revient sur un projet vide', '?demo' not in pg.url and 'version web' not in mt.lower() and ev("!!document.querySelector('#depart')") and ev("STAGE.S.objs.length")==0, [pg.url, mt[:120]])
    pg.keyboard.press('Escape'); ok2=ev("fetch('version.json').then(r=>r.json())"); chk('version.json publié avec le site (lu par la version installée)', ok2.get('version')==ev("APP.version") and ok2.get('nom')=='Alpha 1', ok2)
    chk('aucune ressource extérieure demandée (le site se suffit)', not [u for u in ext if not u.startswith('data:') and not u.startswith('blob:')], ext[:4])
    chk('aucun appel à une passerelle, aucun fichier manquant', not miss, miss[:4]); chk('aucune erreur de page', not errs, errs[:3])
    h=open(D+'/index.html').read(); chk('page : titre, description, pas de référencement tant que l\'alpha n\'est pas annoncée', 'version web de l\'alpha</title>' in h and 'name="description"' in h and 'noindex' in h)
    b.close()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
