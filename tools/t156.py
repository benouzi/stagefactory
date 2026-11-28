# 4.70.0 — la fiche GDTF voyage avec le projet exporté : ouvert dans un navigateur vierge, le projet retrouve la 3D et les axes de la fiche.
import sys,os,base64,json; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'
from h import *
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:420],flush=True)
    if not c: bad.append(m)
F='/home/claude/gd/blender-dmx/assets/profiles/BlenderDMX@BeskydBeam@version10.gdtf'
if not os.path.exists(F): print('t156 : fichier GDTF d\'essai absent'); sys.exit(0)
ST="(()=>{const o=STAGE.S.objs[0],r=o&&STAGE.RT.get(o.id),t=STAGE.S.lib[0];return {objs:STAGE.S.objs.length,lib:STAGE.S.lib.length,raw:!!(t&&t.raw),g3d:t&&t.g3d,beam:!!(r&&r.gBeam),tilt:!!(r&&r.gTilt)}})()"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1300,850); ev=pg.evaluate; pg.set_default_timeout(60000)
    pg.wait_for_function("window.STAGE && window.DOCK && window.PLAN",timeout=60000); pg.wait_for_timeout(1200)
    B=base64.b64encode(open(F,'rb').read()).decode()
    ev("async ([b,n])=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));await STAGE.importFiles([new File([u],n)]);}",[B,'BlenderDMX@BeskydBeam.gdtf']); pg.wait_for_timeout(1200)
    ev("()=>{const t=STAGE.S.lib.find(t=>t.gdtf);for(const x of [-1,1]){STAGE.place(t.id,{point:new APP.THREE.Vector3(x,0,0),object:{userData:{}}})}STAGE.select([])}"); pg.wait_for_timeout(3000); s0=ev(ST)
    ok(s0['objs']==2 and s0['raw'] and s0['beam'],'départ : 2 lyres GDTF posées, 3D de la fiche',s0)
    with pg.expect_download() as dl: pg.keyboard.press('Control+e')
    path=dl.value.path(); d=json.load(open(path)); sz=os.path.getsize(path); toast=ev("document.querySelector('#toast')?.innerText||''")
    ok('gdtfFiles' in d and len(d['gdtfFiles'])==1 and base64.b64decode(list(d['gdtfFiles'].values())[0])==open(F,'rb').read(),'Ctrl+E : le fichier exporté contient la fiche, octet pour octet',[sz,list(d.get('gdtfFiles',{}).keys())])
    ok('1 fiche GDTF' in toast,'le logiciel le dit à l\'export',toast)
    auto=ev("(localStorage.getItem('onex.show')||'').length"); ok(auto<200000 and 'gdtfFiles' not in (ev("localStorage.getItem('onex.show')||''")),'la sauvegarde automatique du navigateur ne grossit pas (pas de fiche dedans)',auto)
    data=open(path,'rb').read(); b.close()
    b,pg,errs2=open_app(p,1300,850); ev=pg.evaluate; pg.set_default_timeout(60000)
    pg.wait_for_function("window.STAGE && window.DOCK && window.PLAN",timeout=60000); pg.wait_for_timeout(1200)
    ok(ev("(async()=>{const d=await new Promise(ok=>{const q=indexedDB.open('stagefactory-gdtf');q.onsuccess=()=>ok(q.result);q.onupgradeneeded=()=>q.result.createObjectStore('f')});return await new Promise(ok=>{const q=d.transaction('f').objectStore('f').getAllKeys();q.onsuccess=()=>ok(q.result.length)})})()")==0,'autre navigateur : aucune fiche en mémoire')
    ev("async (b)=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));await STAGE.importFiles([new File([u],'projet.json')]);}",base64.b64encode(data).decode()); pg.wait_for_timeout(6000); s1=ev(ST)
    ok(s1['objs']==2 and s1['raw'] and s1['beam'] and s1['tilt'] and s1['g3d']==True,'projet ouvert là-bas : la fiche est revenue (3D, sortie de faisceau, axe de tilt)',s1)
    d2=dict(d); d2.pop('gdtfFiles'); ev("async (t)=>{await STAGE.importFiles([new File([t],'ancien.json')]);}",json.dumps(d2)); pg.wait_for_timeout(2500); ok(ev(ST)['objs']==2,'un projet exporté par une ancienne version (sans fiches) s\'ouvre toujours',ev(ST))
    ok(not errs and not errs2,'aucune erreur de console',(errs+errs2)[:3]); b.close()
print('\nt156 :', 'TOUT BON' if not bad else str(len(bad))+' échec(s) : '+' | '.join(bad))
