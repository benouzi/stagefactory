# 4.80.0 — mur LED et module LED refaits (retours de Benjamin, 1.12.2026 : « l'entrée NDI sur un mur LED ne marche pas, ça marche sur un vidéoprojecteur ») :
#  A. le mur LED prend les mêmes sources en direct que le vidéoprojecteur, avec le même code : NDI reçu directement (ici une fausse passerelle NDI), caméra (fausse caméra du navigateur), écran ;
#     l'état du signal s'affiche et se met à jour tout seul ; sans source, le mur montre « Pas de signal » (avant : le plasma, comme si de rien n'était) ;
#  B. la source se retrouve à la réouverture du projet ; les lecteurs de l'ancien projet s'arrêtent ; supprimer un mur coupe sa caméra ;
#  C. projets d'avant : « capture » devient « cam » ;
#  D. une source invisible a un panneau réduit à ce qui la concerne, un format d'image exact, et se crée invisible d'un coup ;
#  E. module LED, onglet Image : la source, son contenu et son état au même endroit ; source créée toute seule quand il n'y en a pas ; bouton pour la supprimer ;
#     le panneau ne se réécrit plus quand rien n'a changé (un clic pouvait se perdre).
import sys, os, json, time; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'; os.environ['SF_BASE']='https://app/'; os.environ['SF_ARGS']='--use-fake-device-for-media-stream --use-fake-ui-for-media-stream'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else '', flush=True); ok=ok and bool(c)
# ---- une fausse réception NDI : deux sources, l'une rouge, l'autre verte ; on peut couper le signal
NDI={'signal':True,'seq':0,'vues':[]}
COUL={'ESSAI (Rouge)':(255,0,0),'ESSAI (Vert)':(0,255,0)}
def ndi(route):
    u=route.request.url; q=dict(x.split('=',1) for x in u.split('?',1)[1].split('&')) if '?' in u else {}
    if '/api/ndi/status' in u: return route.fulfill(status=200,content_type='application/json',body='{"ok":true}')
    if '/api/ndi/sources' in u: return route.fulfill(status=200,content_type='application/json',body=json.dumps({'ok':True,'sources':list(COUL)}))
    if '/api/ndi/frame' in u:
        import urllib.parse; src=urllib.parse.unquote(q.get('src','')); NDI['vues'].append((src,q.get('w'),q.get('bw'))); time.sleep(.04)
        if not NDI['signal'] or src not in COUL: return route.fulfill(status=503,content_type='application/json',body=json.dumps({'err':'source introuvable'}))
        NDI['seq']+=1; W,H=64,36; r,g,b=COUL[src]; return route.fulfill(status=200,content_type='application/octet-stream',body=bytes([r,g,b,255])*(W*H),headers={'X-W':str(W),'X-H':str(H),'X-Seq':str(NDI['seq']),'X-Src-W':'1920','X-Src-H':'1080','X-Fps':'30','Access-Control-Expose-Headers':'*'})
    return route.fulfill(status=404,body='')
# couleur au centre de l'image d'un mur (sa toile), et état lu dans son panneau
PIX="(id)=>{const d=STAGE.LEDX.reg.get(id).led,c=d.cv;const p=c.getContext('2d').getImageData(c.width>>1,c.height>>1,1,1).data;return [p[0],p[1],p[2]]}"
COIN="(id)=>{const d=STAGE.LEDX.reg.get(id).led,c=d.cv;const p=c.getContext('2d').getImageData(Math.round(c.width*.04),Math.round(c.height*.08),1,1).data;return [p[0],p[1],p[2]]}"          # un coin de l'image : le fond d'une carte « Pas de signal », loin de son texte
ETAT="()=>{const e=document.querySelector('#ledSt');return e?[e.textContent,e.classList.contains('warn')]:null}"
MESH="(id)=>{let n=0,v=0;const R=new Set();APP.scene.traverse(m=>{if(!m.isMesh||m.userData.oid!==id)return;n++;let s=true,top=m;for(let p=m;p&&p!==APP.scene;p=p.parent){if(!p.visible)s=false;top=p}if(s)v++;R.add(top.uuid)});return [n,v,R.size]}"
proche=lambda a,b,t=40: all(abs(x-y)<=t for x,y in zip(a,b))
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900); ev=pg.evaluate; pg.route('**/api/ndi/**',ndi)
    pg.wait_for_function('window.DOCK && window.GCLED && window.PLAN && window.VIDEO && window.OBJLIST && window.PLUGINS && PLUGINS.ready && STAGE.LEDX'); ev("try{PLAN.P.on&&PLAN.toggle(false)}catch(e){}"); pg.wait_for_timeout(400)
    modal=lambda: ev("(()=>{const m=document.querySelector('#modal');return m.style.display==='none'?'':m.innerText})()")
    # ---- A. un mur LED, ses sources en direct
    ev("STAGE.LEDX.addWall()"); pg.wait_for_timeout(400); ev("STAGE.LEDX.toggle(true)"); pg.wait_for_timeout(500); w=ev("STAGE.LEDX.walls()[0].id")
    opts=ev("[...document.querySelectorAll('#ledPanel [data-lk=content] option')].map(o=>o.value)")
    chk('A. contenus du mur : NDI direct, caméra, écran (plus de « capture »)', all(k in opts for k in ['ndi','cam','ecran','image','video','plasma']) and 'capture' not in opts, opts)
    pg.select_option('#ledPanel [data-lk=content]','ndi'); pg.wait_for_selector('#modal [data-vndi="ESSAI (Vert)"]',timeout=20000); t=modal()
    chk('A. choisir « NDI (réseau) » ouvre la liste des sources NDI vues sur le réseau', 'Source NDI' in t and 'ESSAI (Rouge)' in t and 'ESSAI (Vert)' in t, t[:300])
    chk('A. tant que rien n\'est choisi : « aucune source », en alerte, et le mur montre « Pas de signal »', (ev(ETAT) or ['',0])[0].startswith('aucune source') and ev(ETAT)[1] and proche(ev(COIN,w),[10,26,58],6), [ev(ETAT),ev(COIN,w)])
    pg.click('#modal [data-vndi="ESSAI (Rouge)"]'); pg.wait_for_function("(()=>{const e=document.querySelector('#ledSt');return e&&/1920 × 1080/.test(e.textContent)})()",timeout=20000)
    e=ev(ETAT); chk('A. source choisie : son nom, sa définition et sa cadence s\'affichent tout seuls', e[0].startswith('ESSAI (Rouge)') and '1920 × 1080' in e[0] and '30 i/s' in e[0] and not e[1], e)
    pg.wait_for_timeout(400); chk('A. le mur montre l\'image NDI', proche(ev(PIX,w),[255,0,0]), ev(PIX,w))
    chk('A. rangée comme une source de vidéoprojecteur (ST.MEDIA, nom gardé pour la réouverture)', ev("(id)=>{const m=STAGE.MEDIA.get(id);return m&&m.live==='ndi'&&m.label==='ESSAI (Rouge)'&&STAGE.byId(id).srcLabel==='ESSAI (Rouge)'&&STAGE.LEDX.media===STAGE.MEDIA}",w))
    chk('A. définition demandée : 1280 par défaut', NDI['vues'][-1][1:]==('1280','high'), NDI['vues'][-1]); pg.select_option('#ledPanel [data-la=ndiw]','640'); pg.wait_for_timeout(900)
    chk('A. « Aperçu NDI » : le flux léger est demandé', NDI['vues'][-1][1:]==('640','low') and ev("(id)=>STAGE.byId(id).ndiW",w)==640, NDI['vues'][-1])
    NDI['signal']=False; pg.wait_for_function("(()=>{const e=document.querySelector('#ledSt');return e&&/pas de signal/.test(e.textContent)})()",timeout=20000); e=ev(ETAT)
    chk('A. signal perdu : l\'état le dit, avec la raison, sans qu\'on touche à rien', 'pas de signal' in e[0] and 'source introuvable' in e[0] and e[1], e)
    pg.wait_for_timeout(500); chk('A. … et le mur montre la carte « Pas de signal » du lecteur', proche(ev(COIN,w),[10,26,58],6), ev(COIN,w))
    NDI['signal']=True; pg.wait_for_function("(()=>{const e=document.querySelector('#ledSt');return e&&/1920 × 1080/.test(e.textContent)})()",timeout=20000); pg.wait_for_timeout(300); chk('A. signal revenu : l\'image revient', proche(ev(PIX,w),[255,0,0]), ev(PIX,w))
    pg.click('#ledPanel [data-la=choose]'); pg.wait_for_selector('#modal [data-vndi="ESSAI (Vert)"]',timeout=20000); pg.click('#modal [data-vndi="ESSAI (Vert)"]'); pg.wait_for_function("(()=>{const e=document.querySelector('#ledSt');return e&&/^ESSAI \\(Vert\\).*1920/.test(e.textContent)})()",timeout=20000); pg.wait_for_timeout(300)
    chk('A. « Changer… » : une autre source, son image', proche(ev(PIX,w),[0,255,0]), ev(PIX,w))
    pg.click('#ledPanel [data-la=stop]'); pg.wait_for_timeout(600); e=ev(ETAT)
    chk('A. « couper » : plus de source, plus de nom gardé, carte « Pas de signal »', e[0]=='aucune source' and ev("(id)=>!STAGE.MEDIA.get(id)&&!STAGE.byId(id).srcLabel",w) and proche(ev(COIN,w),[10,26,58],6), [e,ev(COIN,w)])
    # caméra (fausse caméra du navigateur)
    pg.select_option('#ledPanel [data-lk=content]','cam'); pg.wait_for_function("document.querySelector('#modal').style.display!=='none' && !!document.querySelector('#modal [data-vcam]')",timeout=20000); t=modal()
    chk('A. choisir « caméra » ouvre la liste des caméras et cartes d\'acquisition', 'Source en direct' in t and 'fake_device_0' in t, t[:200])
    pg.click('#modal [data-vcam]:not([data-vcam=""])'); pg.wait_for_function("(()=>{const e=document.querySelector('#ledSt');return e&&/fake_device_0/.test(e.textContent)&&/×/.test(e.textContent)})()",timeout=20000); e=ev(ETAT)
    chk('A. caméra branchée : nom et définition', e[0].startswith('fake_device_0') and not e[1], e); pg.wait_for_timeout(500)
    px=ev(PIX,w); chk('A. le mur montre l\'image de la caméra (ni carte, ni noir)', not proche(px,[10,26,58],12) and sum(px)>30, px)
    piste=ev("(id)=>{window.__tr=STAGE.MEDIA.get(id).stream.getVideoTracks()[0];return __tr.readyState}",w)
    pg.select_option('#ledPanel [data-lk=content]','plasma'); pg.wait_for_timeout(500)
    chk('A. repasser à un contenu généré coupe la caméra', piste=='live' and ev("__tr.readyState")=='ended' and ev("(id)=>!STAGE.MEDIA.get(id)",w) and ev(ETAT) is None, [piste,ev("__tr.readyState")])
    # fichier à rechoisir : une carte, pas le plasma
    ev("(id)=>{const o=STAGE.byId(id);STAGE.LEDX.setContent(o,'image',false);STAGE.LEDX.cfg(o).file='affiche.png';STAGE.LEDX.panel()}",w); pg.wait_for_timeout(500); e=ev(ETAT)
    chk('A. image sans fichier (projet rouvert) : « à rechoisir », et une carte sur le mur', 'affiche.png' in e[0] and 'rechoisir' in e[0] and e[1] and proche(ev(COIN,w),[10,26,58],6), [e,ev(COIN,w)])
    # ---- B. réouverture du projet, autre projet, suppression
    ev("(id)=>{const o=STAGE.byId(id);STAGE.LEDX.setContent(o,'ndi',false);VIDEO.ndiOpen(o,'ESSAI (Rouge)')}",w); pg.wait_for_timeout(1200); st0=ev("(id)=>{window.__st=STAGE.MEDIA.get(id).st;return __st.sig}",w)
    proj=ev("STAGE.serialize()"); ev("(d)=>STAGE.loadShow(JSON.parse(d))",proj); pg.wait_for_timeout(300)
    chk('B. projet rouvert : le nom de la source est dans le fichier', '"srcLabel":"ESSAI (Rouge)"' in proj and '"content":"ndi"' in proj)
    pg.wait_for_function("(id)=>{const m=STAGE.MEDIA.get(id);return !!(m&&m.live==='ndi'&&m.st&&m.st.sig)}",arg=w,timeout=30000); pg.wait_for_timeout(300)
    chk('B. … et la source NDI se rebranche toute seule', proche(ev(PIX,w),[255,0,0]), ev(PIX,w))
    ev("STAGE.loadShow(JSON.parse(STAGE.blankShow ? JSON.stringify({name:'Autre',objs:[]}) : '{}'))"); pg.wait_for_timeout(900); n0=len(NDI['vues']); pg.wait_for_timeout(1500)
    chk('B. autre projet ouvert : le lecteur NDI de l\'ancien s\'arrête (plus aucune demande d\'image)', st0 and ev("STAGE.MEDIA.size")==0 and len(NDI['vues'])-n0<=1, [ev("STAGE.MEDIA.size"),len(NDI['vues'])-n0])
    ev("STAGE.LEDX.addWall()"); pg.wait_for_timeout(300); w=ev("STAGE.LEDX.walls()[0].id"); ev("STAGE.LEDX.toggle(true)"); pg.select_option('#ledPanel [data-lk=content]','cam'); pg.wait_for_function("!!document.querySelector('#modal [data-vcam]')",timeout=20000); pg.click('#modal [data-vcam]:not([data-vcam=""])')
    pg.wait_for_function("(id)=>!!(STAGE.MEDIA.get(id)&&STAGE.MEDIA.get(id).stream)",arg=w,timeout=20000); ev("(id)=>{window.__tr=STAGE.MEDIA.get(id).stream.getVideoTracks()[0];STAGE.select([id]);STAGE.removeSel()}",w); pg.wait_for_timeout(300)
    chk('B. supprimer un mur coupe sa caméra', ev("__tr.readyState")=='ended' and ev("STAGE.MEDIA.size")==0, ev("__tr.readyState"))
    # ---- C. projet d'avant la 4.80
    ev("STAGE.loadShow({name:'Ancien',objs:[{id:'vieux1',type:'mur-led',name:'Mur ancien',pos:[0,1,-6],yaw:0,n:901,led:{content:'capture',dev:'abcdef',cols:8,rows:4}}]})"); pg.wait_for_timeout(500)
    L=ev("STAGE.LEDX.cfg(STAGE.byId('vieux1'))"); chk('C. ancien projet : « capture » devient « cam », l\'identifiant de périphérique n\'est pas gardé', L['content']=='cam' and 'dev' not in L and L['cols']==8, L)
    chk('C. … et le mur attend sa source (carte « Pas de signal »)', proche(ev(COIN,'vieux1'),[10,26,58],6), ev(COIN,'vieux1'))
    # ---- D. source invisible : créée d'un coup, panneau réduit
    ev("STAGE.loadShow({name:'Source',objs:[]})"); pg.wait_for_timeout(400); s1=ev("STAGE.LEDX.addSource('Source d\\'essai').id"); pg.wait_for_timeout(400); o=ev("(id)=>{const o=STAGE.byId(id);return [o.name,o.led.virtual,o.led.cols,o.led.rows,o.w,STAGE.weightOf(o),STAGE.UI.sel.length]}",s1)
    chk('D. source invisible créée : 16:9, sans poids, pas sélectionnée', o==['Source d\'essai',True,16,9,0,0,0], o); m=ev(MESH,s1); chk('D. … invisible dès sa construction, un seul rendu', m[0]>0 and m[1]==0 and m[2]==1, m)
    chk('D. une deuxième porte un autre nom', ev("STAGE.LEDX.addSource('Source d\\'essai').name")=='Source d\'essai 2')
    ev("(id)=>STAGE.LEDX.toggle(true,id)",s1); pg.wait_for_timeout(400); t=ev("document.querySelector('#ledPanel').innerText")
    chk('D. son panneau : « Source d\'image », format, contenu — ni dalles, ni position, ni accroche, ni « éclaire la scène »', ev("document.querySelector('#ledPanel .ah b').textContent")=='Source d\'image' and 'FORMAT DE L\'IMAGE' in t.upper() and 'Contenu' in t and not any(x in t for x in ['Dalle','Accroche','Hauteur du bas','Rotation','Éclaire la scène','kW']), t)          # (dans les panneaux, le titre du panneau est porté par son onglet : on le lit dans la page, pas dans le texte affiché)
    chk('D. le format 16:9 est allumé', ev("[...document.querySelectorAll('#ledPanel [data-lp].on')].map(b=>b.dataset.lp)")==['16,9'])
    pg.click('#ledPanel [data-lp="4,3"]'); pg.wait_for_timeout(500); c=ev("(id)=>{const o=STAGE.byId(id),d=STAGE.LEDX.reg.get(id).led;return [o.led.cols,o.led.rows,d.cv.width,d.cv.height]}",s1)
    chk('D. format 4:3 : exact, et la toile de la source suit', c[0]==16 and c[1]==12 and abs(c[2]/c[3]-4/3)<.01, c); m=ev(MESH,s1); chk('D. … toujours invisible, un seul rendu', m[1]==0 and m[2]==1, m)
    # ---- E. module LED, onglet Image
    ev("STAGE.loadShow({name:'Barres',objs:[]})"); pg.wait_for_timeout(400); ev("GCLED.api({action:'forme',forme:'cadre',largeur:2,hauteur:1,centre:[0,2.5,-2]})"); pg.wait_for_timeout(400)
    ev("(()=>{DOCK.setDomain('led');GCLED.U.open=true;GCLED.U.tab='img';GCLED.panel()})()"); pg.wait_for_timeout(400)
    pg.select_option('#gcPanel [data-gi=mode]','video'); pg.wait_for_timeout(800); src=ev("GCLED.gc().img.src"); o=ev("(id)=>{const o=STAGE.byId(id);return o&&[o.name,o.led.virtual]}",src)
    chk('E. « image, vidéo ou direct » sans aucune source : une source invisible est créée et choisie', o==['Source LED garageCube',True], o)
    pg.wait_for_function("GCLED.U.live==='ok'",timeout=20000); chk('E. les barres ont une image tout de suite (le plasma de la source)', True)
    chk('E. l\'onglet montre le contenu de la source et ses boutons', ev("!!document.querySelector('#gcPanel [data-gsc]') && document.querySelector('#gcPanel [data-gsc]').value")=='plasma' and ev("['newsrc','cfgsrc','delsrc'].every(a=>!!document.querySelector('#gcPanel [data-ga='+a+']'))"))
    pg.select_option('#gcPanel [data-gsc]','ndi'); pg.wait_for_selector('#modal [data-vndi="ESSAI (Vert)"]',timeout=20000); chk('E. choisir « NDI » dans l\'onglet ouvre la liste des sources', 'ESSAI (Vert)' in modal(), modal()[:200])
    pg.click('#modal [data-vndi="ESSAI (Vert)"]'); pg.wait_for_function("(()=>{const e=document.querySelector('#gcSrcSt');return e&&/ESSAI \\(Vert\\).*1920/.test(e.textContent)})()",timeout=20000)
    chk('E. l\'état de la source s\'affiche dans l\'onglet, tout seul', True); pg.wait_for_timeout(1200)
    col=ev("(()=>{const r=[...GCLED.RTB.values()][0];return [r.buf[0],r.buf[1],r.buf[2]]})()"); chk('E. les barres montrent l\'image NDI (vert)', col[1]>120 and col[0]<40 and col[2]<40, col)
    # le panneau ne se réécrit pas quand rien ne change
    ev("document.querySelector('#gcPanel .tabs').__marque=1"); pg.wait_for_timeout(3200); chk('E. rien ne change : le panneau n\'est pas réécrit (les clics ne se perdent plus)', ev("document.querySelector('#gcPanel .tabs').__marque")==1)
    NDI['signal']=False; pg.wait_for_function("(()=>{const e=document.querySelector('#gcSrcSt');return e&&/pas de signal/.test(e.textContent)})()",timeout=20000); chk('E. signal perdu : l\'onglet le dit de lui-même', True); NDI['signal']=True
    pg.click('#gcPanel [data-ga=delsrc]'); pg.wait_for_timeout(600)
    chk('E. « Supprimer la source » : la source disparaît, les barres n\'ont plus d\'image, le lecteur NDI s\'arrête', ev("(id)=>!STAGE.byId(id)",src) and ev("GCLED.gc().img.src")=='' and ev("STAGE.MEDIA.size")==0 and ev("!document.querySelector('#gcPanel [data-gsc]')"))
    ev("STAGE.undo()"); pg.wait_for_timeout(700); chk('E. Ctrl+Z : la source revient, rebranchée aux barres, invisible', ev("(id)=>!!STAGE.byId(id)",src) and ev("GCLED.gc().img.src")==src and ev(MESH,src)[1]==0, [ev("GCLED.gc().img.src"),ev(MESH,src)])
    # un seul mur dans le projet : il est pris comme source
    ev("STAGE.loadShow({name:'Un mur',objs:[]})"); pg.wait_for_timeout(300); ev("GCLED.api({action:'forme',forme:'cadre',largeur:2,hauteur:1,centre:[0,2.5,-2]})"); ev("STAGE.LEDX.addWall()"); pg.wait_for_timeout(300); mur=ev("STAGE.LEDX.walls()[0].id")
    ev("(()=>{STAGE.LEDX.toggle(false);STAGE.select([]);DOCK.setDomain('led');GCLED.U.open=true;GCLED.U.tab='img';GCLED.panel()})()"); pg.wait_for_timeout(300); pg.select_option('#gcPanel [data-gi=mode]','video'); pg.wait_for_timeout(500)
    chk('E. un seul mur LED dans le projet : il est pris comme source, rien n\'est créé', ev("GCLED.gc().img.src")==mur and ev("STAGE.LEDX.walls().length")==1 and ev("!document.querySelector('#gcPanel [data-ga=delsrc]')"))
    errs=[e for e in errs if '503' not in e]          # les 503 sont ceux de la fausse passerelle NDI quand on lui coupe le signal
    chk('aucune erreur de page', not errs, errs[:4]); b.close()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
