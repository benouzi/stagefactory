# capture d'écran d'un état de l'application servie par la passerelle (dist) : python3 /tmp/shot.py sortie.png "js à exécuter" [largeur hauteur] [attente ms]
import sys, os, time, subprocess, json
from playwright.sync_api import sync_playwright
out=sys.argv[1]; js=sys.argv[2]; js=open(js[1:],encoding="utf-8").read() if js.startswith("@") else js; W=int(sys.argv[3]) if len(sys.argv)>3 else 1600; H=int(sys.argv[4]) if len(sys.argv)>4 else 1000; wt=int(sys.argv[5]) if len(sys.argv)>5 else 1500
PORT=int(os.environ.get('SHOT_PORT','8899')); os.system('rm -rf /tmp/appdata-shot')
env=dict(os.environ,APPDATA='/tmp/appdata-shot',PORT=str(PORT),ARTNET_PORT='16599',SACN_PORT='15699')
g=subprocess.Popen(['node','/home/claude/local/dist/StageFactory/serveur.js','--no-open'],env=env,stdout=open('/tmp/shot.log','w'),stderr=subprocess.STDOUT); time.sleep(2.5)
try:
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':W,'height':H}); pg.set_default_timeout(120000); errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e))); pg.on('console',lambda m: errs.append('console: '+m.text) if m.type=='error' else None)
        pg.goto('http://localhost:%d/'%PORT); pg.wait_for_function("window.STAGE && window.AI && window.DESK && window.ENG && document.querySelector('#loader').style.display==='none'")
        r=pg.evaluate(js); pg.wait_for_timeout(wt); pg.screenshot(path=out); print('retour:',json.dumps(r,ensure_ascii=False)[:1500]); print('erreurs:',errs[:6]); b.close()
finally:
    g.terminate()
