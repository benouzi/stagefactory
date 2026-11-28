# 4.71.0 — la fiche GDTF ATTACHÉE à une référence du catalogue voyage avec le projet exporté (.json) et avec l'export MVR.
import sys,os,base64,json,zipfile,io; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'
from h import *
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:420],flush=True)
    if not c: bad.append(m)
G=gdtf_bytes(); B=base64.b64encode(G).decode()
REF="(()=>STAGE.LIBALL().find(t=>t.cat==='lum'&&/^c-/.test(t.id)&&t.mover&&!t.gatt))()"
ST="(id)=>{const t=STAGE.LIBALL().find(q=>q.id===id),o=STAGE.S.objs[0];return {objs:STAGE.S.objs.length,type:o&&o.type,gatt:!!(t&&t.gatt),raw:!!(t&&t.raw),rawN:t&&t.raw&&t.raw.length,modes:t&&t.modes&&t.modes.map(m=>m[0]),gdtf:t&&t.gdtf,noDmx:!!(t&&t.noDmx),nom:t&&t.brand+' '+t.name}}"
def boot(p):
    b,pg,errs=open_app(p,1300,850); pg.set_default_timeout(60000); pg.wait_for_function("window.STAGE && window.DOCK && window.PLAN",timeout=60000); pg.wait_for_timeout(1200); return b,pg,errs
with sync_playwright() as p:
    b,pg,errs=boot(p); ev=pg.evaluate
    tid=ev(REF+".id"); s00=ev(ST,tid); ok(bool(tid) and not s00['gatt'],'une référence lumière du catalogue, sans fiche',s00)
    r=ev("async ([id,b])=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));return await STAGE.gdtfAttach(id,u,'Acme@TestSpot.gdtf')}",[tid,B]); pg.wait_for_timeout(800)
    ev("(id)=>{STAGE.place(id,{point:new APP.THREE.Vector3(0,0,0),object:{userData:{}}});STAGE.select([])}",tid); pg.wait_for_timeout(2500); s0=ev(ST,tid)
    ok(r is True and s0['gatt'] and s0['raw'] and s0['modes']==['Basic','Extended'] and s0['objs']==1,'fiche attachée, un appareil posé',s0)
    with pg.expect_download() as dl: pg.keyboard.press('Control+e')
    path=dl.value.path(); d=json.load(open(path)); pg.wait_for_timeout(400); toast=ev("document.querySelector('#toast')?.innerText||''")
    ok(tid in d.get('gdtfAtt',{}) and base64.b64decode(d.get('gdtfFiles',{}).get(tid,''))==G,'Ctrl+E : le fichier contient la fiche attachée (octet pour octet) et ce que la référence en prend',[list(d.get('gdtfAtt',{}).keys()),list(d.get('gdtfAtt',{}).get(tid,{}).keys())])
    ok('1 fiche GDTF' in toast,'le logiciel le dit',toast)
    ok('gdtfAtt' not in ev("localStorage.getItem('onex.show')||''") and 'gdtfFiles' not in ev("localStorage.getItem('onex.show')||''"),'rien de plus dans la sauvegarde automatique')
    with pg.expect_download() as dl: ev("STAGE.runAct('xmvr')")
    z=zipfile.ZipFile(dl.value.path()); names=z.namelist(); xml=z.read([n for n in names if n.endswith('.xml')][0]).decode()
    ok('Acme@TestSpot.gdtf' in names and z.read('Acme@TestSpot.gdtf')==G and '<GDTFSpec>Acme@TestSpot.gdtf</GDTFSpec>' in xml,'export MVR : la fiche attachée est dans le fichier, et l\'appareil la désigne',names)
    data=open(path,'rb').read(); b.close()
    # ---- autre poste : rien d'attaché
    b,pg,errs2=boot(p); ev=pg.evaluate
    ok(not ev(ST,tid)['gatt'] and ev("localStorage.getItem('onex.gdtfAtt')") in (None,'{}'),'autre poste : la référence est générique')
    ev("async (b)=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));await STAGE.importFiles([new File([u],'projet.json')]);}",base64.b64encode(data).decode()); pg.wait_for_timeout(5000); s1=ev(ST,tid)
    ok(s1['objs']==1 and s1['type']==tid and s1['gatt'] and s1['rawN']==len(G) and s1['modes']==['Basic','Extended'] and not s1['noDmx'],'projet ouvert là-bas : la référence a retrouvé sa fiche (modes, canaux, fichier)',s1)
    ok(tid in json.loads(ev("localStorage.getItem('onex.gdtfAtt')||'{}'")),'l\'attache est gardée sur ce poste')
    pg.reload(); pg.wait_for_function("window.STAGE && window.DOCK && window.PLAN && document.querySelector('#loader').style.display==='none'",timeout=240000); pg.wait_for_timeout(5000); s2=ev(ST,tid)
    ok(s2['gatt'] and s2['raw'] and s2['modes']==['Basic','Extended'] and not s2['noDmx'],'après rechargement : toujours là (fichier relu dans la base du navigateur)',s2); b.close()
    # ---- poste qui a déjà UNE AUTRE fiche sur cette référence : on garde la sienne
    b,pg,errs3=boot(p); ev=pg.evaluate
    ev("async ([id,b])=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));return await STAGE.gdtfAttach(id,u,'Autre@Fiche.gdtf')}",[tid,B]); pg.wait_for_timeout(600)
    ev("async (b)=>{const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));await STAGE.importFiles([new File([u],'projet.json')]);}",base64.b64encode(data).decode()); pg.wait_for_timeout(3500); s3=ev(ST,tid); toast=ev("document.querySelector('#toast')?.innerText||''")
    ok(s3['gdtf']=='Autre@Fiche.gdtf' and s3['objs']==1,'poste qui a déjà une autre fiche : la sienne est gardée',[s3['gdtf'],toast])
    ok('déjà une autre fiche' in toast,'et le logiciel le dit',toast)
    d2=dict(d); d2.pop('gdtfFiles'); d2.pop('gdtfAtt'); ev("async (t)=>{await STAGE.importFiles([new File([t],'ancien.json')]);}",json.dumps(d2)); pg.wait_for_timeout(2500); ok(ev(ST,tid)['objs']==1,'un projet sans fiches s\'ouvre toujours')
    ok(not errs and not errs2 and not errs3,'aucune erreur de console',(errs+errs2+errs3)[:3]); b.close()
print('t159 :', 'RATÉ '+str(bad) if bad else 'tout passe'); sys.exit(1 if bad else 0)
