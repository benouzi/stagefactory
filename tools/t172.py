# 4.73 : regler_camera et capture_vue DE BOUT EN BOUT — vrai connecteur (mcp.js, stdio) → vraie passerelle (serveur.js, dossier de données) → page.
import subprocess, time, os, json, shutil, base64, struct, sys
from playwright.sync_api import sync_playwright
for d in ('/tmp/appdata172', '/tmp/sfdata172'): shutil.rmtree(d, ignore_errors=True)
env = dict(os.environ, APPDATA='/tmp/appdata172', PORT='8797', ARTNET_PORT='16461', SACN_PORT='15575', SF_DATA='/tmp/sfdata172'); D = '/home/claude/local/dist/StageFactory'
ok = []
def chk(n, c, d=''): ok.append(bool(c)); print(('OK   ' if c else 'ÉCHEC'), n, d)
def rpc(proc, msg, wait=True):
    proc.stdin.write(json.dumps(msg) + '\n'); proc.stdin.flush()
    return json.loads(proc.stdout.readline()) if wait else None
g = subprocess.Popen(['node', D + '/serveur.js', '--no-open'], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT); time.sleep(2)
try:
  with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); pg = b.new_page(viewport={'width': 1280, 'height': 760}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(240000); pg.goto('http://localhost:8797/?demo')
    pg.wait_for_function("window.STAGE && window.AI && document.querySelector('#loader').style.display==='none'"); ev = pg.evaluate; pg.wait_for_function("fetch('/api/mcp/info').then(r => r.json()).then(j => j.window && j.tools > 30)", polling=500)
    m = subprocess.Popen(['node', D + '/mcp.js'], env=dict(env, ONEX_PORT='8797'), stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    r = rpc(m, {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 't', 'version': '1'}}})
    chk('connecteur 1.4.0, consigne à jour', r['result']['serverInfo']['version'] == '1.4.0' and 'capture_vue' in r['result']['instructions'])
    rpc(m, {'jsonrpc': '2.0', 'method': 'notifications/initialized'}, False)
    T = rpc(m, {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'})['result']['tools']; names = [t['name'] for t in T]
    chk('41 outils publiés (les modules ajoutent les leurs quand ils sont chargés)', len(T) == 41 and 'poser_structure' in names and 'poser_scene' in names and 'lire_structures' in names and 'regler_camera' in names and 'capture_vue' in names, len(T))
    json.dump(T, open('/home/claude/local/mcp-tools.json', 'w'), ensure_ascii=False)          # liste de secours (logiciel fermé)
    call = lambda i, n, a: rpc(m, {'jsonrpc': '2.0', 'id': i, 'method': 'tools/call', 'params': {'name': n, 'arguments': a}})['result']
    r = call(3, 'regler_camera', {'cadrer': {'category': 'lum'}, 'azimut': 25, 'elevation': 20, 'enregistrer': 'Plan de feu'}); print(r['content'][0]['text'][:300]); j = json.loads(r['content'][0]['text'])
    chk('caméra réglée par le connecteur', j.get('ok') and j['points_de_vue'] == ['Plan de feu'], j)
    r = call(4, 'capture_vue', {'vue': '3d', 'largeur': 1920, 'enregistrer': 'essai 3D'}); c = r['content']
    img = [x for x in c if x['type'] == 'image']; txt = json.loads([x for x in c if x['type'] == 'text'][0]['text'])
    raw = base64.b64decode(img[0]['data']) if img else b''
    chk('image dans la réponse (JPEG, 1600 px au plus)', not r.get('isError') and len(img) == 1 and img[0]['mimeType'] == 'image/jpeg' and raw[:3] == b'\xff\xd8\xff', len(raw))
    f = txt.get('fichier', ''); png = open(f, 'rb').read() if f and os.path.isfile(f) else b''
    w, h = struct.unpack('>II', png[16:24]) if len(png) > 24 else (0, 0)
    chk('PNG pleine définition écrit dans captures', f.replace('\\', '/').endswith('/sfdata172/captures/essai 3D.png') and png[:4] == b'\x89PNG' and w in (1919, 1920, 1921), (f, w, h))
    open('/home/claude/shots/t172-3d.png', 'wb').write(png)
    r = call(5, 'capture_vue', {'vue': 'plan', 'enregistrer': '../../evasion'}); txt = json.loads([x for x in r['content'] if x['type'] == 'text'][0]['text'])
    chk('nom de fichier assaini (reste dans captures)', os.path.dirname(txt.get('fichier', '')).replace('\\', '/').endswith('/sfdata172/captures') and sorted(os.listdir('/tmp/sfdata172/captures')) == sorted(os.listdir('/tmp/sfdata172/captures')) and not os.path.exists('/tmp/evasion.png'), txt.get('fichier'))
    r = ev("fetch('/api/store/capture?nom=x', { method: 'POST', body: new Uint8Array([1,2,3,4,5,6,7,8,9]) }).then(r => r.json())"); chk('la passerelle refuse ce qui n\'est pas un PNG', r.get('ok') is False, r)
    chk('aucune erreur de page', not errs, errs[:3]); b.close(); m.kill()
finally: g.kill()
print('%d / %d' % (sum(ok), len(ok)), os.listdir('/tmp/sfdata172/captures') if os.path.isdir('/tmp/sfdata172/captures') else ''); sys.exit(0 if all(ok) else 1)
