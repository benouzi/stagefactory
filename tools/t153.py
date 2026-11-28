# 4.69.0 — groupes lumière depuis le clic droit (liste des objets et vue) : gestes réels.
import sys,os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'
from h import *
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:420],flush=True)
    if not c: bad.append(m)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,950); ev=pg.evaluate; pg.set_default_timeout(20000)
    pg.wait_for_function("window.STAGE && window.DOCK && window.PLAN",timeout=60000); pg.wait_for_timeout(1500)
    ev("""()=>{STAGE.loadShow({name:'t',objs:[],cues:[],lib:[],follow:false});for(let i=0;i<6;i++){STAGE.place('spot',{point:new APP.THREE.Vector3(-3+i*1.2,0,0),object:{userData:{}}});}STAGE.place('enceinte',{point:new APP.THREE.Vector3(0,0,3),object:{userData:{}}});if(STAGE.S.objs.length<7)STAGE.place(STAGE.LIB.find(t=>t.cat==='son').id,{point:new APP.THREE.Vector3(0,0,3),object:{userData:{}}});STAGE.select([])}""")
    pg.wait_for_timeout(800); ids=ev("STAGE.S.objs.map(o=>[o.id,STAGE.typeOf(o).cat])"); lum=[i for i,c in ids if c=='lum']; son=[i for i,c in ids if c!='lum']
    ok(len(lum)==6 and len(son)>=1,'6 projecteurs et 1 objet non lumière posés',ids)
    ev("OBJLIST.win&&OBJLIST.win(true)"); pg.wait_for_timeout(800)
    row=lambda i: pg.locator(f'tr[data-olr="o:{i}"]').first
    if row(lum[0]).count()==0: print('lignes introuvables', ev("document.querySelector('#olWin, #objlist, .ol')?.outerHTML.slice(0,600)")); 
    row(lum[0]).click(); row(lum[2]).click(modifiers=['Shift']); pg.wait_for_timeout(300)
    ok(ev("STAGE.UI.sel.length")==3,'clic puis Maj+clic dans la liste : 3 projecteurs sélectionnés',ev("STAGE.UI.sel.length"))
    row(lum[1]).click(button='right'); pg.wait_for_timeout(400); menu=ev("[...document.querySelectorAll('.mi[data-c]')].map(e=>e.innerText.trim().split('\\n')[0]+(/off|dis/.test(e.className)?' (gris)':''))")
    print('menu',menu)
    ok(any('Mettre dans un groupe' in x and 'gris' not in x for x in menu),'clic droit : « Mettre dans un groupe… » est proposé',menu)
    pg.get_by_text('Mettre dans un groupe…',exact=True).first.click(); pg.wait_for_selector('#modal #grpName'); ok(ev("document.activeElement.id")=='grpName','la fenêtre s\'ouvre, curseur dans le nom')
    pg.keyboard.type('Face',delay=30); pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
    g=ev("STAGE.S.objs.map(o=>o.grp||'')"); ok(g[:3]==['Face']*3 and not any(g[3:]) and ev("document.querySelector('#modal').style.display")=='none','nom tapé + Entrée : les 3 projecteurs sont dans « Face », les autres non',g)
    pg.screenshot(path=OUT+'/t153-a.png')
    row(lum[3]).click(); row(lum[5]).click(modifiers=['Shift']); row(son[0]).click(modifiers=['Control']); pg.wait_for_timeout(300); n=ev("STAGE.UI.sel.length")
    row(lum[4]).click(button='right'); pg.wait_for_timeout(300); pg.get_by_text('Mettre dans un groupe…',exact=True).first.click(); pg.wait_for_selector('#modal #grpName'); chips=ev("[...document.querySelectorAll('#modal [data-a=grpPick]')].map(b=>b.innerText.trim())")
    ok(chips==['Face · 3'],'le groupe existant est proposé en bouton avec son effectif',chips); pg.screenshot(path=OUT+'/t153-b.png')
    pg.fill('#grpName','Contres'); pg.click('#modal [data-a=grpOk]'); pg.wait_for_timeout(500); g=ev("STAGE.S.objs.map(o=>o.grp||'')")
    ok(n==4 and g[:6]==['Face']*3+['Contres']*3 and not any(g[6:]),'sélection mêlée (3 projecteurs + 1 enceinte) : seuls les projecteurs entrent dans « Contres »',[n,g])
    row(lum[5]).click(); row(lum[5]).click(button='right'); pg.wait_for_timeout(300); pg.get_by_text('Mettre dans un groupe…',exact=True).first.click(); pg.wait_for_selector('#modal [data-a=grpPick]'); pg.click('#modal [data-a=grpPick] >> text=Face'); pg.wait_for_timeout(400)
    ok(ev("STAGE.S.objs.map(o=>o.grp||'')")[:6]==['Face']*3+['Contres']*2+['Face'],'clic sur le bouton « Face » : le projecteur change de groupe')
    row(lum[0]).click(); row(lum[0]).click(button='right'); pg.wait_for_timeout(300); pg.get_by_text('Sélectionner tout le groupe',exact=True).first.click(); pg.wait_for_timeout(300); ok(ev("STAGE.UI.sel.length")==4,'« Sélectionner tout le groupe » : les 4 projecteurs de « Face »',ev("STAGE.UI.sel.length"))
    row(lum[0]).click(button='right'); pg.wait_for_timeout(300); pg.get_by_text('Retirer du groupe',exact=True).first.click(); pg.wait_for_timeout(400); g=ev("STAGE.S.objs.map(o=>o.grp||'')"); ok(g[:6]==['','','','Contres','Contres',''],'« Retirer du groupe » : les 4 n\'ont plus de groupe',g)
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(500); ok(ev("STAGE.S.objs.map(o=>o.grp||'')")[:6]==['Face']*3+['Contres']*2+['Face'],'Ctrl+Z rend le groupe')
    row(son[0]).click(); row(son[0]).click(button='right'); pg.wait_for_timeout(300); cls=ev("(()=>{const e=[...document.querySelectorAll('[data-c=grpSet]')].pop();return e?e.className+' '+(e.getAttribute('aria-disabled')||''):'absent'})()"); ok('off' in cls or 'dis' in cls or cls=='absent','sur une enceinte seule, « Mettre dans un groupe… » est grisé',cls); pg.keyboard.press('Escape')
    ok(not errs,'aucune erreur de console',errs[:3]); b.close()
print('\nt153 :', 'TOUT BON' if not bad else str(len(bad))+' échec(s) : '+' | '.join(bad))
