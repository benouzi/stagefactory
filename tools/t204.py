# 4.89.0 — Benjamin, 4.12.2026, 14 h 54 :
#  A. « certaines fenêtres ne s'ancrent pas… du coup le bouton Ancrer ne sert à rien, exemple la bibliothèque GDTF » : les fenêtres d'outils n'ont pas de place d'origine ancrée ;
#     le bouton « ⇲ Ancrer » (qui ne faisait rien) n'y est plus, remplacé par « ⇲ Ancrer ▾ » qui propose en bas / à gauche / à droite — et qui ancre vraiment.
#  B. « la grille sur un projet vide est un sol alors que ça devrait être transparent, si on veut un sol on le crée » : dans un espace vide, plus de sol dessiné ; réglage « Sol nu » pour l'avoir.
import sys, os, json; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_DV']='1'; os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'; os.environ['SF_NOSOL']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else '', flush=True); ok=ok and bool(c)
HEAD="(id)=>{const g=PANELS.api.getPanel(id).group,a=[...g.element.querySelectorAll('.dvact [data-dva]')];return a.map(x=>[x.dataset.dva,x.textContent.trim(),x.title])}"
CLK="([id,k])=>{const g=PANELS.api.getPanel(id).group;g.element.querySelector('.dvact [data-dva=\"'+k+'\"]').click()}"
PM="()=>{const m=document.querySelector('#dvPlace');return m&&m.style.display==='flex'?[...m.querySelectorAll('button')].map(b=>[b.dataset.pw,b.textContent.trim()]):null}"
PIX="""([ch])=>new Promise(res=>requestAnimationFrame(()=>requestAnimationFrame(()=>{const c=document.createElement('canvas');c.width=APP.canvas.width;c.height=APP.canvas.height;const g=c.getContext('2d');g.drawImage(APP.canvas,0,0);const d=g.getImageData(0,0,c.width,c.height).data;let n=0;for(let i=0;i<d.length;i+=4){const o=[d[i],d[i+1],d[i+2]];if(o[ch]-Math.max(o[(ch+1)%3],o[(ch+2)%3])>25)n++}res(n)})))"""
VG="(()=>{const e=document.querySelector('#venueUI [data-vg]');return !!(e&&e.offsetParent)})()"          # la case « Sol nu » est-elle à l'écran ?
GH="()=>{const m=APP.floorMeshes.filter(x=>x.userData.gid==='salle');return {n:m.length,ghost:m.filter(x=>x.userData.ghost).length,matVis:m.map(x=>x.material.visible),cast:m.map(x=>x.castShadow),vis:m.map(x=>x.visible),gy:APP.ghostFloor(),ground:!!APP.venue.ground,open:!!APP.venue.open}}"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1600,950); ev=pg.evaluate
    pg.wait_for_function("window.PANELS && PANELS.ready && window.FLIB && window.DESK && window.AI",timeout=90000); pg.wait_for_timeout(1500)
    loc=lambda i: ev("(i)=>{const p=PANELS.api.getPanel(i);return p?p.group.api.location.type:null}",i)
    # ================================================= A. le bouton Ancrer
    ev("FLIB.toggle(true)"); pg.wait_for_timeout(700)
    chk('la fenêtre « Bibliothèques Titan / GDTF » s\'ouvre en fenêtre flottante', loc('flib')=='floating', loc('flib'))
    h=ev(HEAD,'flib'); chk('elle n\'a plus le bouton « ⇲ Ancrer » qui ne faisait rien : un seul bouton, « ⇲ Ancrer ▾ »', [x[0] for x in h]==['menu'] and h[0][1]=='⇲ Ancrer ▾' and 'en bas, à gauche ou à droite' in h[0][2], h)
    ev(CLK,['flib','menu']); pg.wait_for_timeout(200); m=ev(PM); chk('ce bouton propose en bas, à gauche, à droite — pas « à sa place d\'origine », qu\'elle n\'a pas', m is not None and [x[0] for x in m]==['bas','gauche','droite'], m)
    ev("document.querySelector('#dvPlace [data-pw=droite]').click()"); pg.wait_for_timeout(900)
    chk('« à droite » : la fenêtre est vraiment ancrée dans la grille, avec son contenu', loc('flib')=='grid' and ev("PANELS.holder('flib').textContent.length>20") and ev("PANELS.visible('flib')"), loc('flib'))
    h=ev(HEAD,'flib'); chk('ancrée, elle a les boutons habituels (⇱ Détacher, ▾)', [x[0] for x in h]==['float','menu'] and h[1][1]=='▾', h)
    ev(CLK,['flib','float']); pg.wait_for_timeout(700); chk('détachée de nouveau : flottante, et toujours sans faux bouton', loc('flib')=='floating' and [x[0] for x in ev(HEAD,'flib')]==['menu'])
    # double-clic sur l'onglet et clic droit
    tab=ev("()=>{const t=PANELS.api.getPanel('flib').group.element.querySelector('.dvtab');const r=t.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2,t.title]}")
    chk('l\'infobulle de son onglet ne promet plus d\'ancrage par double-clic', 'Double-clic' not in tab[2] and 'clic droit' in tab[2], tab[2])
    pg.mouse.dblclick(tab[0],tab[1]); pg.wait_for_timeout(600); chk('double-clic sur l\'onglet : la fenêtre ne bouge pas (avant : elle se fermait et se rouvrait au même endroit)', loc('flib')=='floating' and ev("FLIB.isOpen()"))
    pg.mouse.click(tab[0],tab[1],button='right'); pg.wait_for_timeout(250); cx=ev("[...document.querySelectorAll('#dvCtx button')].map(b=>b.dataset.cx)")
    chk('clic droit sur l\'onglet : en bas / à gauche / à droite / fermer, sans « Ancrer à sa place »', cx[:3]==['bas','gauche','droite'] and 'swap' not in cx and 'close' in cx, cx)
    ev("document.querySelector('#dvCtx [data-cx=bas]').click()"); pg.wait_for_timeout(900); chk('« placer en bas » par le clic droit : ancrée', loc('flib')=='grid')
    ev("FLIB.toggle(false)"); pg.wait_for_timeout(500)
    # les autres fenêtres d'outils
    for wid,opn,nom in (('ai',"AI.toggle(true)",'Assistant'),('aud',"AUDIO.toggle(true)",'Musique')):
        ev("try{delete (APP.store.get('dvExt',null)||{})['%s']}catch(e){}"%wid); ev(opn); pg.wait_for_timeout(700)
        if loc(wid)=='floating': chk('« %s » flottante : même règle, un seul bouton « ⇲ Ancrer ▾ »'%nom, [x[1] for x in ev(HEAD,wid)]==['⇲ Ancrer ▾'], ev(HEAD,wid))
        else: chk('« %s » : déjà ancrée sur ce poste, boutons habituels'%nom, [x[0] for x in ev(HEAD,wid)]==['float','menu'])
        ev(opn.replace('true','false')); pg.wait_for_timeout(300)
    # un panneau qui A une place d'origine garde son bouton Ancrer, et il marche
    chk('la liste des objets est ancrée au départ', loc('objs')=='grid', loc('objs')); g0=ev("PANELS.api.getPanel('objs').group.panels.map(p=>p.id)")
    ev("(()=>{const p=PANELS.api.getPanel('objs');p.api.setActive()})()"); ev(CLK,['objs','float']); pg.wait_for_timeout(700)
    h=ev(HEAD,'objs'); chk('détachée : elle a le vrai bouton « ⇲ Ancrer » et le menu ▾ complet', loc('objs')=='floating' and [x[0] for x in h]==['dock','menu'] and h[0][1]=='⇲ Ancrer' and h[1][1]=='▾', h)
    ev(CLK,['objs','menu']); pg.wait_for_timeout(200); m=ev(PM); chk('son menu garde « à sa place d\'origine »', m is not None and [x[0] for x in m]==['bas','gauche','droite','home'], m); pg.keyboard.press('Escape'); pg.mouse.click(5,5)
    ev(CLK,['objs','dock']); pg.wait_for_timeout(900); chk('« ⇲ Ancrer » la remet à sa place', loc('objs')=='grid' and ev("PANELS.api.getPanel('objs').group.panels.map(p=>p.id)")==g0)
    # le pupitre : place d'origine en bas → bouton Ancrer
    ev("DESK.toggle(true)"); pg.wait_for_timeout(700)
    if loc('desk')=='grid': ev("PANELS.api.getPanel('desk').api.setActive()"); ev(CLK,['desk','float']); pg.wait_for_timeout(700)
    chk('le pupitre détaché garde « ⇲ Ancrer » (sa place d\'origine est en bas)', loc('desk')=='floating' and 'dock' in [x[0] for x in ev(HEAD,'desk')], ev(HEAD,'desk'))
    ev(CLK,['desk','dock']); pg.wait_for_timeout(900); chk('… et il y retourne', loc('desk')=='grid'); ev("DESK.toggle(false)"); pg.wait_for_timeout(300)
    # ================================================= B. le sol d'un projet vide
    g=ev(GH); chk('projet vide : le sol nu n\'est plus dessiné (ni rendu, ni ombre), mais sa forme reste pour poser les objets', g['open'] and not g['ground'] and g['n']==1 and g['ghost']==1 and g['matVis']==[False] and g['cast']==[False] and g['vis']==[True] and g['gy']==0, g)
    chk('la grille de repère est affichée', ev("APP.scene.children.some(o=>o.userData.viewGrid&&o.visible)"))
    chk('on pose toujours au niveau 0 : le sol invisible porte les objets', abs(ev("APP.floorAt(2,1,-2)"))<.001)
    # un vrai clic dans la vue 3D pose toujours un objet sur ce sol invisible
    ev("(()=>{APP.camera.position.set(0,9,11);APP.orbit.target.set(0,0,1);APP.orbit.update()})()"); pg.wait_for_timeout(500); ev("STAGE.UI.placing='prim-cube'"); n_=ev("STAGE.S.objs.length")
    xy=ev("(()=>{const v=new APP.THREE.Vector3(2,0,2).project(APP.camera),r=APP.renderer.domElement.getBoundingClientRect();return [r.left+(v.x+1)/2*r.width,r.top+(1-v.y)/2*r.height]})()"); pg.mouse.click(*xy); pg.wait_for_timeout(500)
    o=ev("STAGE.S.objs.map(o=>[o.type,o.pos])"); chk('un clic dans la vue 3D pose l\'objet là où on clique, au niveau 0', len(o)==n_+1 and o[-1][0]=='prim-cube' and abs(o[-1][1][0]-2)<.15 and abs(o[-1][1][2]-2)<.15 and abs(o[-1][1][1])<.01, o[-1:])
    ev("AI.run('add_objects',{items:[{type:'spot',x:0,z:-2,dim:1,pan:90,tilt:72,zoom:30,color:'#ff0000'},{type:'cube',x:3,z:-2}]})"); pg.wait_for_timeout(300)
    ty=ev("STAGE.S.objs.map(o=>[STAGE.typeOf(o).cat,o.pos[1]])"); ev("AI.run('set_show',{live:true})"); ev("STAGE.select([])")
    ev("(()=>{APP.persp.position.set(0,9,6);APP.orbit.target.set(0,0,-2);APP.orbit.update()})()"); pg.wait_for_timeout(3500)
    lum=ev("STAGE.S.objs.find(o=>STAGE.typeOf(o).cat==='lum').id"); ev("STAGE.S.haze=0"); pg.wait_for_timeout(800)
    n0=ev(PIX,[0]); r=ev("(id)=>{const r=STAGE.RT.get(id);return {occD:r.occD,L:r.beam.scale.y}}",lum)
    chk('un projecteur posé au niveau 0, pointé en biais vers le bas : aucune tache de lumière sous la grille (pas de sol)', n0<60, n0)
    # le réglage « Sol nu »
    ev("AI.run('set_show',{live:false})"); ev("APP.toggleSide&&APP.toggleSide(true)"); pg.wait_for_timeout(400)
    cb=ev("(()=>{const e=document.querySelector('#venueUI [data-vg]');return e?[e.checked,e.closest('label').textContent.trim()]:null})()"); chk('panneau Environnement : case « Sol nu », décochée au départ', cb is not None and cb[0] is False and cb[1].startswith('Sol nu'), cb)
    chk('… et la note dit que la grille n\'est qu\'un repère', 'ni sol' in ev("document.querySelector('#side .note').textContent") and 'repère' in ev("document.querySelector('#side .note').textContent"))
    ev("(()=>{const e=document.querySelector('#venueUI [data-vg]');e.checked=true;e.dispatchEvent(new Event('change',{bubbles:true}))})()"); pg.wait_for_timeout(600)
    g=ev(GH); chk('case cochée : un vrai sol, dessiné, qui reçoit lumière et ombres', g['ground'] and g['ghost']==0 and g['matVis']==[True] and g['cast']==[True] and g['gy'] is None, g)
    ev("AI.run('set_show',{live:true})"); ev("STAGE.select([])"); ev("STAGE.S.haze=0"); pg.wait_for_timeout(3500); n1=ev(PIX,[0]); r=ev("(id)=>{const r=STAGE.RT.get(id);return {occD:r.occD}}",lum)
    chk('la tache de lumière apparaît sur ce sol', n1>n0+1500, (n0,n1))
    d=json.loads(ev("STAGE.serialize()")); chk('le réglage est enregistré avec le projet', d['salle'].get('ground') is True and d['salle'].get('open') is True, d['salle'])
    ev("AI.run('set_show',{live:false})"); ev("STAGE.undo()"); pg.wait_for_timeout(600); chk('annuler : le sol redevient invisible', ev(GH)['ghost']==1 and not ev(GH)['ground'])
    ev("(d)=>STAGE.loadShow(d)",d); pg.wait_for_timeout(700); chk('projet rouvert avec son sol', ev(GH)['ground'] and ev(GH)['ghost']==0)
    d['salle'].pop('ground'); ev("(d)=>STAGE.loadShow(d)",d); pg.wait_for_timeout(700); chk('projet d\'espace vide d\'avant la 4.89 (sans réglage) : plus de sol dessiné', ev(GH)['ghost']==1)
    # l'assistant et le nouveau projet
    ev("AI.run('new_project',{name:'Festival',plein_air:true})"); pg.wait_for_timeout(500); chk('assistant, plein air : pas de sol par défaut', ev(GH)['ghost']==1 and not ev(GH)['ground'])
    r=ev("AI.run('new_project',{name:'Festival',plein_air:true,sol:true})"); pg.wait_for_timeout(500); chk('assistant, plein air avec sol: true : un sol', ev(GH)['ground'] and ev(GH)['ghost']==0 and 'sol nu' in json.dumps(r,ensure_ascii=False), r)
    # la salle de démonstration et une salle sur mesure ne changent pas
    ev("AI.run('new_project',{name:'Démo'})"); pg.wait_for_timeout(900); chk('salle de démonstration : inchangée (un vrai sol, pas de case « Sol nu »)', ev("APP.ghostFloor()") is None and not ev(VG))
    ev("AI.run('new_project',{name:'Salle',room:{w:14,d:16,h:7}})"); pg.wait_for_timeout(900); g=ev(GH); chk('salle sur mesure : son sol est dessiné, pas de case « Sol nu »', g['ghost']==0 and all(g['matVis']) and g['gy'] is None and not ev(VG), g)
    errs=[e for e in errs if 'favicon' not in e]; chk('aucune erreur dans la page', not errs, errs[:3])
    print('TOUT BON' if ok else 'ÉCHECS'); b.close(); sys.exit(0 if ok else 1)
