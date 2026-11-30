# 4.73.5 — fenêtre « Rendu de la vue » : déplaçable, agrandissable, zoom dans l'image (demande de Benjamin du 30.11)
import sys,os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_NOLIVE']='1'; os.environ['SF_DV']='1'
from h import *
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:260],flush=True)
    if not c: bad.append(m)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1500,900); ev=pg.evaluate; pg.wait_for_timeout(2500)
    pg.get_by_text('Rendu…',exact=False).first.click(); pg.wait_for_selector('#rdWin .im img'); pg.wait_for_timeout(500)
    G="(()=>{const r=document.querySelector('#rdWin').getBoundingClientRect();return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]})()"
    g0=ev(G); pg.click('#rdWin [data-a=plain]'); pg.wait_for_timeout(1500)
    T="(()=>{const i=document.querySelector('#rdWin .im > img');const m=new DOMMatrix(getComputedStyle(i).transform);return [+m.a.toFixed(3),Math.round(m.e),Math.round(m.f),document.querySelector('#rdWin .zm span').textContent]})()"
    t0=ev(T); ok(t0[0]==1,'image entière au départ, pourcentage affiché',t0)
    bx=pg.locator('#rdWin .im').bounding_box(); cx,cy=bx['x']+bx['width']*.75,bx['y']+bx['height']*.3
    pg.mouse.move(cx,cy); [pg.mouse.wheel(0,-240) for _ in range(4)]; pg.wait_for_timeout(300); t1=ev(T); ok(t1[0]>2 and t1[1]<0,'molette : zoom vers le pointeur (l\'image glisse du côté opposé)',t1)
    pg.mouse.down(); pg.mouse.move(cx-120,cy+60,steps=4); pg.mouse.up(); t2=ev(T); ok(abs((t2[1]-t1[1])+120)<=2 and abs((t2[2]-t1[2])-60)<=2,'glisser : l\'image suit la souris',[t1,t2])
    pg.click('#rdWin [data-z="1"]'); t3=ev(T); ok(t3[3]=='100 %','bouton 1:1 : taille réelle',t3)
    pg.click('#rdWin [data-z="0"]'); t4=ev(T); ok(t4[0]==1 and t4[1]==0,'bouton Ajuster : image entière',t4)
    # déplacer par le bandeau
    hb=pg.locator('#rdWin .th b').bounding_box(); pg.mouse.move(hb['x']+5,hb['y']+5); pg.mouse.down(); pg.mouse.move(hb['x']+5-200,hb['y']+5+90,steps=5); pg.mouse.up(); g1=ev(G)
    ok(abs(g1[0]-(g0[0]-200))<=2 and abs(g1[1]-(g0[1]+90))<=2 and g1[2]==g0[2],'bandeau glissé : la fenêtre se déplace sans changer de taille',[g0,g1])
    # agrandir par le coin (poignée du navigateur) puis par le bouton
    pg.mouse.move(g1[0]+g1[2]-4,g1[1]+g1[3]-4); pg.mouse.down(); pg.mouse.move(g1[0]+g1[2]+150,g1[1]+g1[3]+60,steps=5); pg.mouse.up(); g2=ev(G); ok(g2[2]>g1[2]+100 and g2[3]>g1[3]+30 and g2[0]==g1[0],'coin tiré : la fenêtre grandit, son coin haut gauche ne bouge pas',[g1,g2])
    pg.click('#rdWin [data-a=max]'); pg.wait_for_timeout(200); g3=ev(G); ok(g3[2]>=1480 and g3[3]>=880,'bouton ⤢ : plein écran',g3); pg.screenshot(path='/home/claude/shots/t174.png')
    pg.click('#rdWin [data-a=max]'); pg.wait_for_timeout(200); g4=ev(G); ok(g4==g2,'second clic : taille précédente',[g2,g4])
    pg.click('#rdWin [data-a=close]'); pg.get_by_text('Rendu…',exact=False).first.click(); pg.wait_for_timeout(500); g5=ev(G); ok(g5==g2,'fermée puis rouverte : même place, même taille',[g2,g5])
    ok(not errs,'aucune erreur',errs[:2]); b.close()
print('ECHECS' if bad else 't174 : tout passe',bad if bad else '')
