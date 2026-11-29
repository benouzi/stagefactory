# 4.72.1 — le mode spectacle ne s'enclenche QUE par son bouton : ni en posant un appareil, ni en ouvrant le pupitre, ni en lançant une mémoire.
import sys,os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'; os.environ['SF_DV']='1'
from h import *
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:300],flush=True)
    if not c: bad.append(m)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900); ev=pg.evaluate; pg.set_default_timeout(60000); pg.wait_for_function("window.STAGE && window.DOCK && window.PLAN && window.DESK",timeout=60000); pg.wait_for_timeout(1500)
    live=lambda: ev("!!APP.live"); toast=lambda: ev("document.querySelector('#toast')?.innerText||''")
    ok(live() is False,'au démarrage : mode spectacle éteint')
    # poser un projecteur comme l'utilisateur : tuile de la bibliothèque, puis clic dans la vue 3D
    ev("(()=>{STAGE.UI.tab='lib';STAGE.UI.libCat='lum';STAGE.render()})()"); pg.wait_for_timeout(800)
    tile=pg.locator('button.th',has_text='Lyre spot').first; tile.click(); pg.wait_for_timeout(300)
    box=ev("(()=>{const c=document.querySelector('#c'),s=getComputedStyle(document.documentElement);const x=parseFloat(s.getPropertyValue('--vx'))||0,w=parseFloat(s.getPropertyValue('--vw'))||innerWidth;return [x+w/2, 380]})()")
    pg.mouse.click(box[0],box[1]); pg.wait_for_timeout(700); pg.mouse.click(box[0]+90,box[1]+30); pg.wait_for_timeout(700)
    n=ev("STAGE.S.objs.filter(o=>STAGE.typeOf(o).cat==='lum').length"); ok(n>=1,'projecteur(s) posé(s) à la souris depuis la bibliothèque',n)
    ok(live() is False,'poser un projecteur n\'enclenche pas le mode spectacle')
    ev("(()=>{const t=STAGE.LIBALL().find(t=>t.cat==='vid'&&/^vp/.test(t.id));STAGE.place(t.id,{point:new APP.THREE.Vector3(0,0,3),object:{userData:{}}});STAGE.select([])})()"); pg.wait_for_timeout(500)
    ok(live() is False,'poser un vidéoprojecteur non plus')
    pg.keyboard.press('Escape'); pg.locator('#deskBtn').click(); pg.wait_for_timeout(1200); ok(ev("DESK.isOpen()") and live() is False,'ouvrir le pupitre non plus')
    ev("(()=>{for(const o of STAGE.S.objs) if(STAGE.typeOf(o).cat==='lum') o.dim=1; STAGE.recCue(-1); STAGE.touch()})()"); pg.wait_for_timeout(400)
    ev("STAGE.goCue(0)"); pg.wait_for_timeout(600); t1=toast(); ok(live() is False,'lancer une mémoire non plus')
    ok('Mode spectacle éteint' in t1,'… et le logiciel le dit',t1)
    ev("document.querySelector('#toast').innerText=''"); ev("STAGE.goCue(0)"); pg.wait_for_timeout(500); ok('Mode spectacle éteint' not in toast(),'une seule fois par séance')
    ev("STAGE.runAct('auto')"); pg.wait_for_timeout(400); ok(live() is False,'l\'enchaînement automatique non plus'); ev("STAGE.runAct('auto')")
    pg.locator('#liveBtn').click(); pg.wait_for_timeout(600); ok(live() is True and 'on' in (pg.locator('#liveBtn').get_attribute('class') or ''),'le bouton « Mode spectacle » l\'enclenche')
    pg.screenshot(path=OUT+'/t161-live.png')
    ev("(()=>{const t=STAGE.LIBALL().find(t=>t.id==='spot')||STAGE.LIBALL().find(t=>t.cat==='lum');STAGE.place(t.id,{point:new APP.THREE.Vector3(2,0,0),object:{userData:{}}});STAGE.select([])})()"); pg.wait_for_timeout(400); ok(live() is True,'allumé, il le reste quand on pose un appareil')
    pg.locator('#liveBtn').click(); pg.wait_for_timeout(500); ok(live() is False,'le bouton l\'éteint')
    r=ev("(async()=>{const t=AI.TOOLS&&AI.TOOLS.find(t=>t.name==='set_show'); if(!t) return 'pas d\\'accès'; await t.execute({live:true}); return APP.live})()")
    ok(r is True or r=="pas d'accès",'demande explicite à l\'assistant (set_show live) : enclenché',r)
    ok(not errs,'aucune erreur de console',errs[:3]); b.close()
print('t161 :', 'RATÉ '+str(bad) if bad else 'tout passe'); sys.exit(1 if bad else 0)
