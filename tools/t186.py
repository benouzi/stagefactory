# 4.79.0 (Alpha 1) — contrôle d'image. Les essais regardaient les données, pas l'image : le 1.12, les barres LED avaient disparu du plan sans qu'aucun essai ne tombe.
# Ici, onze vues clés (vue 3D, plan, coupe, face ; projet vide, scène montée, mode spectacle, module LED, démonstration) sont comparées à des images de
# référence gardées dans tools/ref/t186/. Écart toléré : petit (rendu logiciel, lissage). SF_REF=1 réécrit les références — à ne faire qu'après les avoir REGARDÉES
# (tools/ref/t186/planche.png, fabriquée à chaque passage, les montre toutes). Disposition panneaux, fenêtre 1400 × 860, qualité basse.
import sys, os, io, base64; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'; os.environ['SF_DV']='1'
from h import *
import numpy as np
from PIL import Image
ICI=os.path.dirname(os.path.abspath(__file__)); REF=os.path.join(ICI,'ref','t186'); os.makedirs(REF,exist_ok=True); ECRIRE=bool(os.environ.get('SF_REF')); VU=OUT+'/t186'
if os.environ.get('CI') and not os.environ.get('SF_REF_STRICT'): REF='/tmp/sf-ref-t186'; os.makedirs(REF,exist_ok=True); ECRIRE=True          # sur une autre machine (polices, rendu) les références d'ici ne valent pas : on y contrôle seulement que les vues ne sont pas vides et que le plan change avec les barres LED; os.makedirs(VU,exist_ok=True)
ok=True; faits=[]
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, info if not c else ''); ok=ok and bool(c)
def tab(b): return np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(np.int16)
def comparer(nom, png, moy=5.0, part=0.05):
    a=tab(png); open(f'{VU}/{nom}.png','wb').write(png); faits.append(nom); vivant=float(a.std())>5; rp=f'{REF}/{nom}.png'
    if ECRIRE or not os.path.exists(rp):
        open(rp,'wb').write(png); return chk(f'{nom} : référence écrite ({a.shape[1]} × {a.shape[0]}), image non unie', vivant, float(a.std()))
    r=tab(open(rp,'rb').read())
    if r.shape!=a.shape: return chk(f'{nom} : même taille que la référence', False, (r.shape,a.shape))
    d=np.abs(a-r).max(axis=2); m=float(d.mean()); f=float((d>48).mean())
    chk(f'{nom} : conforme (écart moyen {m:.1f} / {moy:g}, points changés {f*100:.1f} % / {part*100:g} %)', vivant and m<=moy and f<=part)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1400,860); ev=pg.evaluate; pg.wait_for_function('window.GCLED && window.PLUGINS && PLUGINS.ready && window.PLAN && window.PONTS')
    def cam(px,py,pz,tx,ty,tz): ev(f"(()=>{{APP.camera.position.set({px},{py},{pz}); APP.orbit.target.set({tx},{ty},{tz}); APP.orbit.update(); STAGE.render();}})()"); pg.wait_for_timeout(700)
    def vue3d(): ev("(()=>{APP.orbit.update(); STAGE.render();})()"); pg.wait_for_timeout(500); return base64.b64decode(ev("APP.snapshot()").split(',')[1])
    def plan(v): ev(f"(()=>{{PLAN.setView('{v}'); PLAN.fit(); PLAN.draw();}})()"); pg.wait_for_timeout(500); ev("PLAN.draw()"); return base64.b64decode(ev("PLAN.cv.toDataURL('image/png')").split(',')[1])
    cam(-7,7,15,0,.5,-2)
    comparer('01-3d-vide', vue3d()); comparer('02-plan-vide', plan('plan'))
    # une scène montée comme le ferait un testeur : praticables par la fenêtre de l'outil, un pont à la souris, six projecteurs, deux enceintes, un vidéoprojecteur
    ev("document.querySelector('[data-dom=\"sce\"]').click()"); pg.wait_for_timeout(200); pg.click('#rail [data-t="stage"]'); pg.wait_for_selector('#modal [data-a="sceneok"]'); pg.click('#modal [data-a="sceneok"]'); pg.wait_for_timeout(900)
    ev("document.querySelector('[data-dom=\"rig\"]').click()"); pg.wait_for_timeout(200); pg.click('#rail [data-t="truss"]'); pg.wait_for_timeout(300)
    c=ev("(()=>{const r=APP.renderer.domElement.getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()"); pg.mouse.click(c[0]+c[2]*.28,c[1]+c[3]*.7); pg.wait_for_timeout(400); pg.mouse.click(c[0]+c[2]*.74,c[1]+c[3]*.7); pg.wait_for_timeout(700); pg.keyboard.press('Escape'); pg.wait_for_timeout(200); pg.click('#rail [data-t="sel"]')
    chk('la scène et le pont sont posés', ev("STAGE.S.objs.length>=20 && (STAGE.S.sups||[]).some(q=>q.kind==='truss')"), ev("[STAGE.S.objs.length,(STAGE.S.sups||[]).length]"))
    ev("""(()=>{const L=STAGE.LIBALL(), put=(id,pos,x)=>{const o=Object.assign(STAGE.defaults(L.find(t=>t.id===id)),x||{}); o.pos=pos; STAGE.S.objs.push(o); STAGE.build(o); return o;};
      for(let i=0;i<6;i++) put('spot',[-2.5+i,5,3],{pan:180,tilt:35,dim:.9,uni:1,addr:1+i*20,color:['#ff5a36','#ffffff','#3b82f6'][i%3]});
      put('pt12',[-4.6,0,1.2]); put('pt12',[4.6,0,1.2]); put('vp12',[0,3,6],{pan:180,tilt:10}); STAGE.select([]); STAGE.render();})()"""); pg.wait_for_timeout(900)
    comparer('03-3d-scene', vue3d()); comparer('04-plan-scene', plan('plan')); comparer('05-coupe-scene', plan('coupe')); comparer('06-face-scene', plan('face')); ev("PLAN.setView('plan')")
    ev("STAGE.setLive(true)"); pg.wait_for_function("APP.live", timeout=120000); pg.wait_for_timeout(3500)
    comparer('07-3d-spectacle', vue3d(), moy=9, part=.12)                    # fumée et faisceaux : un peu de mouvement d'une image à l'autre
    a=tab(open(f'{VU}/07-3d-spectacle.png','rb').read()); s=tab(open(f'{VU}/03-3d-scene.png','rb').read()); chk('mode spectacle : la salle est nettement plus sombre que l\'atelier, et des faisceaux éclairent', a.mean()<s.mean()*.8 and (a.max(axis=2)>170).mean()>.002, (float(a.mean()),float(s.mean())))
    ev("STAGE.setLive(false)"); pg.wait_for_timeout(1200)
    # le module LED : ses barres doivent se voir sur le plan (le défaut du 1.12) et dans la vue 3D
    ev("DOCK.setDomain('led')"); pg.wait_for_timeout(400); ev("GCLED.example('ciel')"); pg.wait_for_timeout(1500); n=ev("(STAGE.S.ext.gc.bars||[]).length"); chk('module LED : des barres sont posées', n>=4, n)
    comparer('08-plan-led', plan('plan')); avant=tab(open(f'{VU}/04-plan-scene.png','rb').read()); apres=tab(open(f'{VU}/08-plan-led.png','rb').read())
    chk('les barres LED changent bien le dessin du plan', avant.shape!=apres.shape or float((np.abs(avant-apres).max(axis=2)>48).mean())>.002)
    comparer('09-3d-led', vue3d(), moy=9, part=.12)
    ev("DOCK.setDomain('lum')"); pg.wait_for_timeout(500)                    # on quitte l'onglet LED : son bandeau « clique une barre » doit quitter le plan
    # la démonstration
    ev("STAGE.runAct('demo')"); pg.wait_for_timeout(1500); pg.wait_for_function("document.querySelector('#loader').style.display==='none' && STAGE.S.objs.length>20", timeout=240000); pg.wait_for_timeout(2500); ev("document.querySelector('#modal').style.display='none'")
    comparer('10-3d-demo', vue3d(), moy=7, part=.08); comparer('11-plan-demo', plan('plan'))
    chk('aucune erreur', not errs, errs[:4]); b.close()
# planche de toutes les vues du passage, pour les regarder d'un coup
try:
    T=[Image.open(f'{VU}/{n}.png').convert('RGB') for n in faits]; w,h=300,280; cols=4; P=Image.new('RGB',(cols*w,((len(T)+cols-1)//cols)*h),(30,32,38))
    for i,t in enumerate(T): t.thumbnail((w-8,h-8)); P.paste(t,((i%cols)*w+4,(i//cols)*h+4))
    P.save(f'{VU}/planche.png'); 
    if ECRIRE: P.save(f'{REF}/planche.png')
except Exception as e: print('planche non fabriquée :', e)
print('TOUT BON' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
