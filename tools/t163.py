# 4.72.4 — disposition d'origine : la liste des objets à droite, l'Inspecteur dessous jusqu'en bas ; les onglets du bas seulement sous la 3D et le plan.
import sys,os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_DV']='1'; os.environ['SF_NOLIVE']='1'
from h import *
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:330],flush=True)
    if not c: bad.append(m)
G="""()=>{const A=PANELS.api;const r=id=>{const p=A.getPanel(id);if(!p)return null;const b=p.group.element.getBoundingClientRect();return {x:Math.round(b.left),y:Math.round(b.top),r:Math.round(b.right),b:Math.round(b.bottom),w:Math.round(b.width),h:Math.round(b.height),flot:p.group.api.location.type!=='grid'}};const h=document.querySelector('#dvRoot').getBoundingClientRect();const lp=A.getPanel('lib')||A.getPanel('patch');return {host:{x:Math.round(h.left),y:Math.round(h.top),r:Math.round(h.right),b:Math.round(h.bottom)},plan:r('plan'),insp:r('insp'),objs:r('objs'),lib:r(lp?lp.id:'lib'),ongletsBas:lp?lp.group.panels.map(q=>q.title):[]}}"""
def check(g,quoi):
    H,I,O,L,P=g['host'],g['insp'],g['objs'],g['lib'],g['plan']
    ok(bool(I and O and L),quoi+' : les trois zones existent',g)
    if not (I and O and L): return
    ok(abs(O['r']-H['r'])<=3 and abs(I['r']-H['r'])<=3 and abs(O['x']-I['x'])<=3,quoi+' : liste des objets et Inspecteur dans la même colonne, au bord droit',[O,I])
    ok(O['b']<=I['y']+3 and abs(O['y']-H['y'])<=3,quoi+' : la liste est en haut, l\'Inspecteur dessous',[O['y'],O['b'],I['y']])
    ok(abs(I['b']-H['b'])<=3,quoi+' : l\'Inspecteur descend jusqu\'en bas de la fenêtre',[I['b'],H['b']])
    ok(L['r']<=I['x']+3 and L['b']>=H['b']-3,quoi+' : les onglets du bas s\'arrêtent à gauche de la colonne de droite',[L['r'],I['x']])
    ok('Liste des objets' not in ' '.join(g['ongletsBas']) and 'Patch' in ' '.join(g['ongletsBas']) and 'Bibliothèque' in ' '.join(g['ongletsBas']),quoi+' : onglets du bas sans la liste des objets',g['ongletsBas'])
    ok(O['h']>=180 and I['h']>=260,quoi+' : hauteurs utilisables',[O['h'],I['h']])
with sync_playwright() as p:
    for (W,Hh) in ((1920,1080),(1366,768)):
        b,pg,errs=open_app(p,W,Hh); ev=pg.evaluate; pg.set_default_timeout(60000); pg.wait_for_function("window.STAGE && window.PANELS && PANELS.ready && window.PLAN && window.OBJLIST",timeout=120000); pg.wait_for_timeout(2500)
        g=ev(G); check(g,'%d px, premier lancement'%W); pg.screenshot(path=OUT+'/t163-%d.png'%W)
        if W==1920:
            # on dérange tout, puis ▦ → Disposition d'origine, à la vraie souris
            ev("PANELS.place(['objs'],'bas')"); pg.wait_for_timeout(700); g1=ev(G); ok(g1['objs'] and g1['objs']['y']>g1['host']['y']+200,'la liste déplacée en bas (pour l\'essai)',g1['objs'])
            pg.locator('#dvBtn, #top [data-dv=menu], #top button[title*="anneaux"]').first.click(); pg.wait_for_timeout(400); it=pg.get_by_text('Disposition d’origine',exact=False).first
            if not it.count(): it=pg.get_by_text("Disposition d'origine",exact=False).first
            it.click(); pg.wait_for_timeout(1800); check(ev(G),'après « Disposition d\'origine »')
            # fermer puis rouvrir la liste (touche O) : elle revient au-dessus de l'Inspecteur
            pg.keyboard.press('Escape'); pg.mouse.click(500,400); pg.keyboard.press('o'); pg.wait_for_timeout(700); ok(ev(G)['objs'] is None or not ev("OBJLIST.winOn"),'touche O : la liste se ferme')
            g2=ev(G); ok(g2['insp'] and abs(g2['insp']['y']-g2['host']['y'])<=3,'… et l\'Inspecteur prend toute la colonne',g2['insp'])
            pg.keyboard.press('o'); pg.wait_for_timeout(900); check(ev(G),'liste rouverte')
        ok(not errs,'aucune erreur de console',errs[:3]); b.close()
print('t163 :', 'RATÉ '+str(bad) if bad else 'tout passe'); sys.exit(1 if bad else 0)
