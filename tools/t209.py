# 4.91.0 — Benjamin, 4.12.2026, 21 h 07, capture d'un gril à travées : « en tirant pour agrandir la structure, la travée n'a pas suivi ».
# Le pont de côté tiré par sa flèche emmenait la face et le lointain (boulonnés à ses bouts), mais pas la travée intermédiaire, qui arrive en T au milieu de lui : elle restait à sa longueur, décrochée.
#  1. travées jardin-cour : on tire le pont de jardin vers l'extérieur ;  2. travées face-lointain : on tire la face ;  3. on repousse vers l'intérieur ;  4. annuler.
import sys, os, json; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, str(info)[:900] if not c else '', flush=True); ok=ok and bool(c)
T="STAGE.S.sups.filter(s=>s.kind==='truss').map(s=>({id:s.id,nm:s.name.split(' · ')[1]||s.name,a:[Math.round(s.a.x),Math.round(s.a.y)],b:[Math.round(s.b.x),Math.round(s.b.y)],L:Math.round(PONTS.len(s)),pc:PONTS.piecesOf(s).reduce((x,y)=>x+y,0),arms:PONTS.arms(s),sp:Math.round(PONTS.spanMm(s))}))"
INFO="[PONTS.structs().map(q=>q.m.length),PONTS.nodes().filter(n=>n.tee).length]"
# une travée intermédiaire touche-t-elle encore, par ses deux bouts, le corps d'un autre pont (à 6 cm près) ?
def tees(ts,mid):
    out=[]
    for e in (mid['a'],mid['b']):
        hit=False
        for q in ts:
            if q['id']==mid['id']: continue
            ax,ay=q['a']; bx,by=q['b']; L=((bx-ax)**2+(by-ay)**2)**.5 or 1; ux,uy=(bx-ax)/L,(by-ay)/L; al=(e[0]-ax)*ux+(e[1]-ay)*uy; d=abs((e[0]-ax)*uy-(e[1]-ay)*ux)
            if -60<=al<=L+60 and d<60: hit=True
        out.append(hit)
    return out
with sync_playwright() as p:
    b,pg,errs=open_app(p,1400,860); ev=pg.evaluate; pg.wait_for_function('window.DOCK && window.PLAN && window.PONTS && window.AI'); ev("try{PLAN.P.on&&PLAN.toggle(false)}catch(e){}")
    go=lambda ax,d:(ev("([ax,d])=>{const z=PONTS.gz;z.start(false,false);z.proxy.position[ax]+=d;z.apply(false);z.end()}",[ax,d]),pg.wait_for_timeout(1200))
    sel=lambda i:(ev("PONTS.select('%s')"%i),pg.wait_for_timeout(500),pg.click('.ptree [data-id="po|%s"]'%i,timeout=8000),pg.wait_for_timeout(800))
    for sens,cote,ax,sgn,txt in (('jardin_cour','jardin','x',-1,'ponts intermédiaires jardin-cour, pont de jardin tiré vers l\'extérieur'),('face_lointain','face','z',1,'ponts intermédiaires face-lointain, pont de face tiré vers le public')):
        ev("AI.run('new_project',{name:'Gril',plein_air:true})"); pg.wait_for_timeout(400); ev("document.querySelector('[data-dom=rig]').click()"); pg.wait_for_timeout(300)
        r=ev("(s)=>PONTS.aiStruct({type:'travees',longueur_m:10,profondeur_m:6,hauteur_m:4,travees:2,sens_travees:s,gamme:'prolyte-h30v'})",sens); pg.wait_for_timeout(700); pg.wait_for_function("!!PONTS.gz",timeout=30000)
        t0=ev(T); i0=ev(INFO); side=[q for q in t0 if q['nm'].startswith(cote)]; mids=[q for q in t0 if tees(t0,q)==[True,True] and not any(q['nm'].startswith(k) for k in ('face','lointain','jardin','cour'))]
        chk('(repère, %s : un gril de 2 travées, une travée intermédiaire en T des deux bouts)'%sens, len(side)==1 and len(mids)==1 and i0[0]==[len(t0)] and i0[1]>=2, [r,[(q['nm'],q['a'],q['b']) for q in t0],i0])
        if not(len(side)==1 and len(mids)==1): continue
        sid=side[0]['id']; mid0=mids[0]; sel(sid); go(ax,sgn*1.0); t1=ev(T); i1=ev(INFO); by={q['id']:q for q in t1}; mid1=by[mid0['id']]; s1=by[sid]
        k=0 if ax=='x' else 1; moved=(s1['a'][k]-side[0]['a'][k])*(1 if ax=='x' else -1)          # plan : y = −z
        chk('%s : le pont de côté a bien bougé d\'environ 1 m'%txt, 700<=abs(moved)<=1300, [side[0]['a'],s1['a'],moved])
        chk('… la travée intermédiaire a suivi : ses deux bouts touchent encore les ponts où elle arrive', tees(t1,mid1)==[True,True], [mid1,s1])
        chk('… elle s\'est allongée d\'autant que le pont a reculé', abs((mid1['L']-mid0['L'])-abs(moved))<=5, [mid0['L'],mid1['L'],moved])
        chk('… recomposée en pièces de la gamme, sans manque', abs(mid1['pc']-mid1['sp'])<=2 and mid1['pc']>mid0['pc'], [mid1['pc'],mid1['sp'],mid0['pc']])
        chk('… comme les travées boulonnées aux bouts du pont (même longueur gagnée)', all(abs((by[q['id']]['L']-q['L'])-abs(moved))<=5 for q in t0 if q['id'] not in (sid,mid0['id']) and abs(by[q['id']]['L']-q['L'])>5) and sum(1 for q in t0 if q['id'] not in (sid,mid0['id']) and abs(by[q['id']]['L']-q['L'])>5)==2, [(q['nm'],q['L'],by[q['id']]['L']) for q in t0])
        chk('… toujours une seule structure, autant de jonctions en T', i1==i0, [i0,i1])
        go(ax,-sgn*2.0); t2=ev(T); by2={q['id']:q for q in t2}; mid2=by2[mid0['id']]
        chk('… repoussé de 2 m vers l\'intérieur : la travée raccourcit et reste accrochée', tees(t2,mid2)==[True,True] and mid2['L']<mid1['L']-1500 and abs(mid2['pc']-mid2['sp'])<=2 and ev(INFO)==i0, [mid2,ev(INFO)])
        pg.evaluate("document.activeElement&&document.activeElement.blur&&document.activeElement.blur()"); pg.keyboard.press('Control+z'); pg.wait_for_timeout(700); pg.keyboard.press('Control+z'); pg.wait_for_timeout(900)
        t3=ev(T); chk('… Ctrl+Z deux fois : le gril d\'origine', [(q['a'],q['b'],q['pc']) for q in t3]==[(q['a'],q['b'],q['pc']) for q in t0], [(q['nm'],q['a'],q['b']) for q in t3])
    chk('aucune erreur dans la page', not errs, errs[:3]); b.close()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
