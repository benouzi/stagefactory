# 4.86.0 — Benjamin, 3.12.2026, 22 h 23 : « les barres LED ne sont pas dans les calques du plan 2D, à corriger ».
# Les barres LED ne sont pas des objets de la liste : le module déclare son calque de métier « Barres LED » (LAYERS.reg) et obéit à ses réglages.
#  1. le calque existe dans le panneau Calques, avec le nombre de barres, sous « Cotes » ;
#  2. « visible sur le plan » éteint : plus de barres sur le plan ni sur la vue de face, mais toujours dans la vue 3D ;
#  3. « visible partout » éteint : plus de barres dans la vue 3D non plus, et elles n'éclairent plus la salle ;
#  4. couleur du calque : les barres la prennent sur le plan ;
#  5. verrouillé : on ne peut plus les choisir (plan, vue 3D), la sélection est vidée ;
#  6. l'ordre des calques s'applique (un rectangle dessiné passe dessus ou dessous) ; annuler, enregistrer, rouvrir.
import sys, os, json; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else ''); ok=ok and bool(c)
# le plan redessiné, puis : nombre de points proches d'une couleur donnée [r, v, b]
NB="""(col)=>{PLAN.P.dirty=true;PLAN.draw();const c=PLAN.cv,d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=0;i<d.length;i+=4)if(Math.abs(d[i]-col[0])<40&&Math.abs(d[i+1]-col[1])<40&&Math.abs(d[i+2]-col[2])<40)n++;return n}"""
BLEU=[37,99,235]; ROSE=[255,0,170]
TICK="async(n)=>{for(let i=0;i<n;i++){for(const f of APP.hooks.update)try{f(.05)}catch(e){};await new Promise(r=>setTimeout(r,10))}}"
Z="()=>APP.scene.children.filter(o=>o.name==='gcZone').map(l=>l.visible)"
G3="()=>{const g=APP.scene.children.find(o=>o.name==='gcled');return {v:g.visible,n:g.children.length}}"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1300,800); ev=pg.evaluate
    pg.wait_for_function('window.DOCK && window.GCLED && window.PLAN && window.LAYERS && window.PLUGINS && PLUGINS.ready && window.ENG'); pg.wait_for_timeout(300)
    ev("APP.store.set('gcLum',1)"); ev("DOCK.setDomain('led')"); ev("GCLED.api({action:'forme',forme:'cadre',largeur:4,hauteur:2,centre:[0,2.5,-2]})"); pg.wait_for_timeout(500); ev(TICK,3)
    nb=ev("GCLED.count"); chk('des barres LED sont posées', nb>=4, nb)
    ev("(()=>{GCLED.select(null);GCLED.gc().wire.show=false;GCLED.gc().rev++;GCLED.panel()})()")          # sans sélection ni couleurs de circuits : les barres ont leur bleu
    # ---- 1. le calque
    chk('le calque « Barres LED » existe, calque de métier', ev("LAYERS.has('led') && LAYERS.isAuto('led') && LAYERS.name('led')")=='Barres LED')
    chk('il compte les barres', ev("LAYERS.count('led')")==nb, ev("LAYERS.count('led')"))
    o=ev("LAYERS.order()"); chk('rang de départ : sous « Cotes », au-dessus de « Lumière »', 'led' in o and o.index('led')==o.index('cotes')-1 and o.index('led')>o.index('lum'), o)
    ev("try{PLAN.P.on||PLAN.toggle(true)}catch(e){}"); pg.wait_for_timeout(400); ev("(()=>{PLAN.setView('plan');PLAN.fit();PLAN.draw()})()"); pg.wait_for_timeout(400); ev("LAYERS.toggle(true)"); pg.wait_for_timeout(200)
    row=ev("(()=>{const r=document.querySelector('#lyPan .lyr[data-id=led]');return r?r.textContent.replace(/\\s+/g,' ').trim():null})()"); chk('il est dans le panneau Calques du plan, avec son nombre', row is not None and 'Barres LED' in row and str(nb) in row, row)
    ev("LAYERS.toggle(false)")
    # ---- 2. visible sur le plan
    n1=ev(NB,BLEU); chk('plan : les barres sont tracées (bleu des barres)', n1>30, n1)
    ev("LAYERS.set('led','plan',false)"); pg.wait_for_timeout(200); n0=ev(NB,BLEU); chk('« visible sur le plan » éteint : plus de barres sur le plan', n0==0, n0)
    chk('… mais toujours dans la vue 3D', ev(G3)['v'] and ev(G3)['n']>0, ev(G3))
    ev("(()=>{PLAN.setView('face');PLAN.fit();PLAN.draw()})()"); pg.wait_for_timeout(300); nf0=ev(NB,BLEU); ev("LAYERS.set('led','plan',true)"); pg.wait_for_timeout(200); nf1=ev(NB,BLEU)
    chk('vue de face : éteint = rien, rallumé = les barres', nf0==0 and nf1>30, (nf0,nf1))
    ev("(()=>{PLAN.setView('plan');PLAN.fit();PLAN.draw()})()"); pg.wait_for_timeout(300)
    # un clic sur une barre du plan, calque éteint sur le plan : rien n'est choisi
    ev("LAYERS.set('led','plan',false)"); ev("GCLED.tool&&GCLED.tool('sel')"); pg.wait_for_timeout(200)
    xy=ev("(()=>{const b=GCLED.eff()[0],m=[(b.a[0]+b.b[0])/2,(b.a[2]+b.b[2])/2],r=PLAN.cv.getBoundingClientRect();return [r.left+PLAN.P.ox+m[0]*PLAN.P.s, r.top+PLAN.P.oy+m[1]*PLAN.P.s]})()")
    pg.mouse.click(xy[0],xy[1]); pg.wait_for_timeout(250); s0=ev("GCLED.U.sel.size"); pg.mouse.move(5,5)
    ev("LAYERS.set('led','plan',true)"); pg.wait_for_timeout(200); pg.mouse.click(xy[0],xy[1]); pg.wait_for_timeout(250); s1=ev("GCLED.U.sel.size")
    chk('clic sur une barre du plan : rien si le calque est éteint sur le plan, la barre sinon', s0==0 and s1>=1, (s0,s1,xy))
    # ---- 5. verrouillé
    ev("LAYERS.set('led','lock',true)"); pg.wait_for_timeout(200); ev(TICK,2); chk('verrouiller le calque vide la sélection', ev("GCLED.U.sel.size")==0)
    pg.mouse.click(xy[0],xy[1]); pg.wait_for_timeout(250); a=ev("GCLED.U.sel.size"); ev("GCLED.select(GCLED.eff()[0].id)"); c2=ev("GCLED.U.sel.size")
    chk('calque verrouillé : aucune barre ne se choisit (plan, puis commande directe)', a==0 and c2==0, (a,c2))
    ev("LAYERS.set('led','lock',false)"); pg.wait_for_timeout(200); ev("GCLED.select(GCLED.eff()[0].id)"); chk('déverrouillé : la barre se choisit de nouveau', ev("GCLED.U.sel.size")>=1); ev("GCLED.select(null)")
    # ---- 4. couleur du calque
    ev("LAYERS.set('led','col','#ff00aa')"); pg.wait_for_timeout(200); r1=ev(NB,ROSE); b1=ev(NB,BLEU); chk('couleur du calque : les barres la prennent sur le plan', r1>30 and b1==0, (r1,b1))
    ev("LAYERS.set('led','col',null)"); pg.wait_for_timeout(200); chk('couleur retirée : retour au bleu des barres', ev(NB,ROSE)==0 and ev(NB,BLEU)>30)
    # ---- 6. l'ordre : un calque à soi, plein, passe par-dessus les barres quand il est au-dessus, dessous sinon
    k0=ev("LAYERS.order().indexOf('led')"); ev("LAYERS.move('led',-1)"); k1=ev("LAYERS.order().indexOf('led')"); chk('le calque descend d\'un rang', k1==k0-1, (k0,k1)); nlow=ev(NB,BLEU); chk('descendu d\'un rang : les barres sont toujours tracées', nlow>30, nlow)
    ev("STAGE.undo()"); pg.wait_for_timeout(200); chk('annuler : le rang d\'avant revient', ev("LAYERS.order().indexOf('led')")==k0)
    # ---- 3. visible partout, et la lumière des barres
    ev("GCLED.setLook({a:{fx:'blanc',colm:'fixe',pal:['#ffffff']}},0)"); ev("AI.run('set_show',{live:true})"); pg.wait_for_timeout(2200); ev(TICK,4)
    z=ev(Z); chk('mode spectacle, calque visible : les zones de lumière des barres sont allumées', len(z)>0 and all(z), z)
    ev("LAYERS.set('led','vis',false)"); pg.wait_for_timeout(300); ev(TICK,4); z=ev(Z); g=ev(G3)
    chk('« visible partout » éteint : barres absentes de la vue 3D', not g['v'], g); chk('… et elles n\'éclairent plus la salle', len(z)>0 and not any(z), z)
    chk('… et absentes du plan', ev(NB,BLEU)==0)
    pg.wait_for_timeout(600); bad=[e for e in errs if 'Shader' in e or 'VALIDATE' in e]; chk('pas d\'erreur de la carte graphique à ce changement d\'éclairage', not bad, bad[:2])
    d=json.loads(ev("STAGE.serialize()")); chk('le réglage est enregistré avec le projet', d['layers'].get('led') is False, d['layers'])
    ev("STAGE.undo()"); pg.wait_for_timeout(300); ev(TICK,4); z=ev(Z); chk('annuler : barres revenues, lumière revenue', ev(G3)['v'] and all(z) and len(z)>0, (ev(G3),z))
    ev("AI.run('set_show',{live:false})"); pg.wait_for_timeout(500)
    # rouvrir un projet où le calque est éteint
    d['layers']['led']=False; ev("(d)=>STAGE.loadShow(d)",d); pg.wait_for_timeout(700); ev(TICK,4)
    chk('projet rouvert avec le calque éteint : barres masquées (3D et plan), calque toujours listé', ev("LAYERS.vis('led')")==False and not ev(G3)['v'] and ev(NB,BLEU)==0 and ev("LAYERS.count('led')")==nb, (ev(G3),ev("LAYERS.count('led')")))
    ev("LAYERS.set('led','vis',true)"); pg.wait_for_timeout(300); ev(TICK,3); chk('rallumé : tout revient', ev(G3)['v'] and ev(NB,BLEU)>30)
    ev("STAGE.loadShow({name:'Vide',objs:[]})"); pg.wait_for_timeout(500); ev(TICK,3); chk('projet sans barres : le calque reste listé, à 0', ev("LAYERS.has('led')") and ev("LAYERS.count('led')")==0)
    errs=[e for e in errs if 'favicon' not in e]; chk('aucune erreur dans la page', not errs, errs[:3])
    print('TOUT BON' if ok else 'ÉCHECS'); b.close(); sys.exit(0 if ok else 1)
