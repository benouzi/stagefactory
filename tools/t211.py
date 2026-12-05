# 4.92.0 — Benjamin, 5.12.2026, 0 h 05, capture du plan avec le panneau Calques : « toujours ce problème de sélection, le calque lumière est en haut et c'est pourtant la structure que je sélectionne en cliquant ».
# Deux causes, reproduites avant de corriger :
#  a. PLAN.hit prenait l'objet le plus PROCHE ; un praticable est à distance 0 sur toute sa surface, il passait devant le projecteur au-dessus de lui, et le pont (au-dessus du praticable) prenait le clic ;
#  b. pont ou structure déjà choisi : ses poignées du plan (flèches, anneau) prenaient le clic avant le projecteur placé dessous.
#  1. scène en praticables + gril + deux projecteurs accrochés à la travée du milieu : clic réel sur chacun, rien de choisi / pont choisi / structure choisie ;
#  2. projecteur sous la flèche et sur l'anneau des poignées ;  3. les poignées marchent toujours à côté ;  4. l'ordre des calques décide : lumière SOUS les ponts → c'est le pont ;
#  5. le praticable reste cliquable à côté du projecteur ; le pont reste cliquable entre deux projecteurs ;  6. projecteur posé au sol sur un praticable.
import sys, os, json; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'
from h import *
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, str(info)[:700] if not c else '', flush=True); ok=ok and bool(c)
SC="(o)=>{const r=PLAN.cv.getBoundingClientRect(),P=PLAN.P;return [r.left+P.ox+o[0]*P.s, r.top+P.oy+o[1]*P.s]}"
SEL="[STAGE.UI.sel.map(i=>STAGE.byId(i).name).sort(),PONTS.sel?PONTS.byId(PONTS.sel).name:null,!!PONTS.st]"
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900); ev=pg.evaluate; pg.wait_for_function('window.DOCK && window.PLAN && window.PONTS && window.AI && window.LAYERS')
    ev("AI.run('new_project',{name:'Sélection',plein_air:true})"); pg.wait_for_timeout(400)
    ev("AI.run('poser_scene',{largeur_m:8,profondeur_m:6,hauteur_m:1})"); pg.wait_for_timeout(600)
    ev("PONTS.aiStruct({type:'travees',longueur_m:8,profondeur_m:6,hauteur_m:4.9,travees:2,sens_travees:'jardin_cour',gamme:'prolyte-h30v',lointain_m:6})"); pg.wait_for_timeout(700)
    mid=ev("STAGE.S.sups.filter(s=>s.kind==='truss'&&/travée/.test(s.name)).map(s=>[s.id,s.name,s.a,s.b])")[0]; cx=(mid[2]['x']+mid[3]['x'])/2000; zz=-mid[2]['y']/1000
    ev("DOCK.view('plan')"); pg.wait_for_timeout(1200); ev("([cx,z])=>{const P=PLAN.P,r=PLAN.cv.getBoundingClientRect();P.s=95;P.ox=r.width/2-cx*95;P.oy=r.height/2-z*95;PLAN.draw()}",[cx,zz]); pg.wait_for_timeout(400)
    S=95.0; AR=40/S; RG=92/S          # sous la flèche rouge (40 px à droite du centre), sur l'anneau (92 px à gauche)
    ev("([n,xs,z])=>AI.run('add_objects',{items:xs.map((x,i)=>({type:'par-zoom',pont:n,x,z,name:'L'+(i+1)}))})",[mid[1],[cx-3.5,cx-RG,cx+AR],zz]); pg.wait_for_timeout(900)
    ev("AI.run('add_objects',{items:[{type:'par-zoom',x:%f,y:1,z:%f,on_floor:true,name:'Sol'}]})"%(cx+2.4,zz+1.6)); pg.wait_for_timeout(600)
    chk('(repère : une scène en praticables, un gril, trois projecteurs accrochés à la travée du milieu, un posé sur la scène ; lumière au-dessus des ponts)', ev("STAGE.S.objs.filter(o=>STAGE.typeOf(o).cat==='lum').length")==4 and ev("STAGE.S.objs.filter(o=>STAGE.typeOf(o).kind==='riser').length")>=20 and ev("LAYERS.rank('lum')>LAYERS.rank('ponts') && LAYERS.rank('ponts')>LAYERS.rank('str')"), ev("LAYERS.order()"))
    pos=lambda nm: ev("(n)=>{const o=STAGE.S.objs.find(q=>q.name===n);return [o.pos[0],o.pos[2]]}",nm)
    def pre(k):
        ev("STAGE.select([]);PONTS.select(null)")
        if k=='pont': ev("(id)=>PONTS.select(id)",mid[0])
        elif k=='structure': ev("(id)=>{PONTS.select(id);PONTS.selStruct(PONTS.byId(id))}",mid[0])
        pg.wait_for_timeout(350)
    def click(pt,dx=0,dy=0):
        xy=ev(SC,pt); pg.mouse.click(xy[0]+dx,xy[1]+dy); pg.wait_for_timeout(450); return ev(SEL)
    # ---- 1 et 2 : chaque projecteur, dans chaque état de départ
    for k,txt in (('rien','rien de choisi'),('pont','la travée déjà choisie (poignées affichées)'),('structure','la structure entière déjà choisie')):
        res={}
        for nm in ('L1','L2','L3'):
            pre(k); res[nm]=click(pos(nm))
        chk('%s : un clic sur chaque projecteur accroché le choisit, lui, et plus le pont (L2 est sur l\'anneau, L3 sous la flèche)'%txt, all(res[n]==[[n],None,False] for n in res), res)
    pre('pont'); r=click(pos('L1'),9,0); chk('un clic un peu à côté du centre du symbole (9 px) prend encore le projecteur', r==[['L1'],None,False], r)
    # ---- 3 : les poignées marchent toujours, à côté d'un projecteur
    pre('pont'); a0=ev("(id)=>PONTS.byId(id).a.y",mid[0]); xy=ev(SC,[cx,zz]); pg.mouse.move(xy[0],xy[1]-45); pg.mouse.down(); pg.mouse.move(xy[0],xy[1]-80,steps=4); pg.mouse.move(xy[0],xy[1]-140,steps=4); pg.mouse.up(); pg.wait_for_timeout(600)
    a1=ev("(id)=>PONTS.byId(id).a.y",mid[0]); chk('la flèche bleue (libre) déplace toujours la structure', abs((a1-a0)-1000)<=120, [a0,a1])
    pg.evaluate("document.activeElement&&document.activeElement.blur&&document.activeElement.blur()"); pg.keyboard.press('Control+z'); pg.wait_for_timeout(700); chk('(Ctrl+Z : la structure revient)', ev("(id)=>PONTS.byId(id).a.y",mid[0])==a0)
    pre('pont'); xy=ev(SC,[cx,zz]); x0=ev("(id)=>PONTS.byId(id).a.x",mid[0]); pg.mouse.move(xy[0]+62,xy[1]); pg.mouse.down(); pg.mouse.move(xy[0]+90,xy[1],steps=4); pg.mouse.move(xy[0]+157,xy[1],steps=4); pg.mouse.up(); pg.wait_for_timeout(600)
    x1=ev("(id)=>PONTS.byId(id).a.x",mid[0]); chk('la flèche rouge se prend encore à côté du projecteur qui est dessous (22 px plus loin)', abs((x1-x0)-1000)<=120, [x0,x1])
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(700)
    # ---- 5 : ce qui est dessous reste cliquable à côté
    pre('rien'); r=click([cx-2.3,zz]); chk('entre deux projecteurs, sur le pont : c\'est le pont', r[0]==[] and r[1]==mid[1], r)
    pre('rien'); r=click([cx-3.5,zz+1.2]); chk('sur un praticable, hors du pont : c\'est le praticable', len(r[0])==1 and r[0][0].startswith('Praticable') and r[1] is None, r)
    pre('rien'); p4=pos('Sol'); r=click(p4); chk('projecteur posé sur la scène : un clic sur son symbole le choisit (pas le praticable dessous)', r==[['Sol'],None,False], r)
    pre('rien'); r=click(p4,-40,0); chk('… et 40 px à côté, c\'est le praticable (la marge de confort du symbole ne mord pas sur ce qui est dessous)', len(r[0])==1 and r[0][0].startswith('Praticable'), r)
    ev("STAGE.select([])"); ev("AI.run('new_project',{name:'Seul',plein_air:true})"); pg.wait_for_timeout(300); ev("AI.run('add_objects',{items:[{type:'par-zoom',x:0,y:0,z:-2,on_floor:true,name:'Seul'}]})"); pg.wait_for_timeout(500)
    ev("(()=>{const P=PLAN.P,r=PLAN.cv.getBoundingClientRect();P.s=95;P.ox=r.width/2;P.oy=r.height/2+2*95;PLAN.draw()})()"); pg.wait_for_timeout(300); r=click([0,-2],36,0)
    chk('projecteur seul, rien dessous : sa marge de confort (36 px ≈ 38 cm) marche comme avant', r[0]==['Seul'], r)
    # ---- 4 : l'ordre des calques décide
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(300)
    ev("AI.run('new_project',{name:'Ordre',plein_air:true})"); pg.wait_for_timeout(300); ev("PONTS.aiStruct({type:'gril',longueur_m:8,profondeur_m:6,hauteur_m:5,gamme:'prolyte-h30v'})"); pg.wait_for_timeout(600)
    f=ev("STAGE.S.sups.filter(s=>s.kind==='truss'&&/face/.test(s.name)).map(s=>[s.id,s.name,s.a,s.b])")[0]; fz=-f[2]['y']/1000
    ev("([n,z])=>AI.run('add_objects',{items:[{type:'par-zoom',pont:n,x:1.5,z:z,name:'F'}]})",[f[1],fz]); pg.wait_for_timeout(700); ev("([z])=>{const P=PLAN.P,r=PLAN.cv.getBoundingClientRect();P.s=95;P.ox=r.width/2;P.oy=r.height/2-z*95;PLAN.draw()}",[fz]); pg.wait_for_timeout(300)
    ev("STAGE.select([]);PONTS.select(null)"); r=click([1.5,fz]); chk('lumière au-dessus des ponts (ordre d\'origine) : le projecteur', r[0]==['F'], r)
    ev("(()=>{while(LAYERS.rank('lum')>LAYERS.rank('ponts'))LAYERS.move('lum',-1)})()"); pg.wait_for_timeout(300); ev("STAGE.select([]);PONTS.select(null)"); r=click([1.5,fz])
    chk('calque Lumière descendu SOUS « Ponts et structures » : le même clic prend le pont', r[0]==[] and r[1]==f[1], [r,ev("LAYERS.order()")])
    chk('aucune erreur dans la page', not errs, errs[:3]); b.close()
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
