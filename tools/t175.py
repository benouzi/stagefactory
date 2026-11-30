# 4.74.0 — mur LED : dalles de fabricant, dalles retirées, câblage du signal et de l'alimentation, documents, pixel mapping des barres
import sys,os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'; os.environ['SF_NOLIVE']='1'; os.environ['SF_DV']='1'
from h import *
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:300],flush=True)
    if not c: bad.append(m)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1600,950); ev=pg.evaluate; pg.wait_for_function("window.STAGE && window.PLAN"); pg.wait_for_timeout(1500)
    ev("""()=>{const V=APP.THREE.Vector3;STAGE.place('mur-led',{point:new V(0,0,-3),object:{userData:{}}});const o=STAGE.S.objs.find(o=>o.type==='mur-led');window.__w=o.id;STAGE.select([o.id]);STAGE.runAct?0:0}""")
    L="STAGE.S.objs.find(o=>o.id===window.__w)"
    INFO="(()=>{const o=%s,r=STAGE.RT.get(o.id),I=r.led?null:null;return 0})()"%L
    ev("STAGE.runAct&&STAGE.runAct('ledcfg')"); pg.wait_for_timeout(400)
    if not ev("getComputedStyle(document.querySelector('#ledPanel')).display!=='none'"): ev("document.querySelector('[data-a=ledcfg]')?.click()"); pg.wait_for_timeout(400)
    pg.click('#ledPanel [data-la=cfg]'); pg.wait_for_selector('#ledCfg canvas'); pg.wait_for_timeout(300)
    pg.select_option('#ledCfg [data-k=model]','roe-bp2v2'); pg.wait_for_timeout(500)
    pg.fill('#ledCfg [data-k=cols]','16'); pg.keyboard.press('Tab'); pg.wait_for_timeout(300); pg.fill('#ledCfg [data-k=rows]','9'); pg.keyboard.press('Tab'); pg.wait_for_timeout(500)
    I=ev("(()=>{const o=%s;STAGE.touch();const r=STAGE.RT.get(o.id).led.I;return [r.n,r.px,r.py,r.kg,r.wmax,r.ports,+r.w.toFixed(2),+r.h.toFixed(2),r.S.name]})()"%L); print('   ',I)
    ok(I[0]==144 and I[1]==2816 and I[2]==1584 and I[4]==144*190 and I[6]==8 and I[7]==4.5,'ROE BP2V2 16 × 9 : 8 × 4,5 m, 2816 × 1584 px, 27,4 kW max',I)
    ok(I[5]==8,'8 sorties à 650 000 px (4,46 Mpx ; 20 dalles par sortie)',I[5])
    # dalle retirée
    hit=ev("(()=>{const U=STAGE.LEDX.config.U,c=document.querySelector('#ledCfg canvas').getBoundingClientRect(),h=U.hits.find(q=>q[4]===0);return [c.left+h[0]+h[2]/2,c.top+h[1]+h[3]/2]})()") if ev("!!STAGE.LEDX") else None
    if hit:
        pg.mouse.click(*hit); pg.wait_for_timeout(500); I2=ev("(()=>{const o=%s;const r=STAGE.RT.get(o.id).led.I;return [r.n,r.wmax,o.led.off]})()"%L); ok(I2[0]==143 and I2[2]==[0],'clic sur une dalle : retirée du compte et de la puissance',I2)
        ok(ev("(()=>{const o=%s,m=STAGE.RT.get(o.id).led.mat;return !!m.alphaMap&&m.alphaTest>0})()"%L),'la surface 3D a un trou à cet endroit')
    else: ok(False,'accès au configurateur (STAGE.LEDX)')
    # signal
    pg.click('#ledCfg [data-tab=wire]'); pg.wait_for_timeout(300); pg.check('#ledCfg [data-w=whole]'); pg.wait_for_timeout(400)
    w=ev("(()=>{const o=%s,X=STAGE.LEDX;const w=X.wire(o.led,X.spec(o.led),'data');return [w.chains.length,w.chains.map(c=>c.t.length),w.over,w.cap,w.cost]})()"%L); print('   ',w)
    ok(w[0]==8 and w[2]==0 and max(w[1])==18,'couper en bout de colonne : 8 sorties de 2 colonnes (18 dalles), aucune au-dessus de la capacité',w)
    pg.select_option('#ledCfg select[data-w=cap]','325000'); pg.wait_for_timeout(400); w2=ev("(()=>{const o=%s,X=STAGE.LEDX;const w=X.wire(o.led,X.spec(o.led),'data');return [w.chains.length,w.over,Math.max(...w.chains.map(c=>c.load))]})()"%L); ok(w2[0]==16 and w2[1]==0 and w2[2]<=325000,'10 bits (325 000 px) : 16 sorties',w2)
    # tracé à la main
    pg.check('#ledCfg [data-u=man]'); 
    for i in (143,142,141):
        h=ev("(i)=>{const U=STAGE.LEDX.config.U,c=document.querySelector('#ledCfg canvas').getBoundingClientRect(),h=U.hits.find(q=>q[4]===i);return [c.left+h[0]+h[2]/2,c.top+h[1]+h[3]/2]}",i); pg.mouse.click(*h); pg.wait_for_timeout(250)
    m=ev("(()=>{const o=%s,X=STAGE.LEDX;const w=X.wire(o.led,X.spec(o.led),'data');return [o.led.wire.man,w.chains[0].t,w.chains[0].man,w.n]})()"%L); ok(m[0]==[[143,142,141]] and m[1]==[143,142,141] and m[2] and m[3]==143,'tracé à la main : trois dalles cliquées forment la sortie 1, les autres suivent l\'automatique',m)
    pg.screenshot(path='/home/claude/shots/t175-signal.png')
    # alimentation
    pg.click('#ledCfg [data-tab=pwr]'); pg.wait_for_timeout(300); pg.check('#ledCfg [data-w=tri]'); pg.wait_for_timeout(300)
    pw=ev("(()=>{const o=%s,X=STAGE.LEDX;const w=X.wire(o.led,X.spec(o.led),'power');return [w.cap,w.chains.length,Math.max(...w.chains.map(c=>c.t.length)),w.over]})()"%L); ok(pw[0]==2944 and pw[2]==15 and pw[1]==10 and pw[3]==0,'16 A à 80 % = 2 944 W : 15 dalles de 190 W par ligne, 10 lignes',pw)
    pg.screenshot(path='/home/claude/shots/t175-alim.png')
    # documents
    pg.click('#ledCfg [data-tab=doc]'); pg.wait_for_timeout(300); d=ev("(()=>{const o=%s,X=STAGE.LEDX.config;const b=X.bom(o).rows,u=X.sheet(o,'wire');return [b.length,b[0],u.slice(0,22),u.length]})()"%L); ok(d[0]==14 and d[1][1]==143 and d[2]=='data:image/png;base64,' and d[3]>20000,'documents : liste de matériel (14 lignes, longueurs comprises) et plan du signal en image',[d[0],d[1],d[3]])
    with pg.expect_download() as dl: pg.click('#ledCfg [data-a=csv]')
    ok(dl.value.suggested_filename.endswith('-materiel.csv'),'export CSV',dl.value.suggested_filename)
    # dalle saisie
    pg.click('#ledCfg [data-tab=dal]'); pg.click('#ledCfg [data-a=new]'); 
    for k,v in [('b','Essai'),('n','X5'),('w','500'),('h','1000'),('px','100'),('py','200'),('kg','12'),('wm','300'),('wa','100')]: pg.fill('#ledCfg [data-e=%s]'%k,v)
    pg.click('#ledCfg [data-a=savep]'); pg.wait_for_timeout(500); c=ev("(()=>{const o=%s;const r=STAGE.RT.get(o.id).led.I;return [r.S.name,r.px,r.py,r.n,+r.h.toFixed(1),JSON.parse(localStorage.getItem('onex.ledPanels')).length,!!o.led.pdef]})()"%L); ok(c[0]=='Essai X5' and c[1]==1600 and c[2]==1800 and c[4]==9.0 and c[5]==1 and c[6],'dalle saisie à la main : gardée dans « mes dalles » et dans le projet',c)
    pg.click('#ledCfg [data-a=close]')
    # pixel mapping : deux barres pilotées par le mur (dégradé horizontal imposé)
    r=ev("""()=>{const V=APP.THREE.Vector3,w=STAGE.S.objs.find(o=>o.id===window.__w);w.led.content='couleur';w.led.color='#ff0000';const B=[];for(const x of [-3,3]){STAGE.place('barre',{point:new V(x,0,1),object:{userData:{}}});const o=STAGE.S.objs[STAGE.S.objs.length-1];o.pix={src:w.id};o.dim=1;o.color='#00ff00';B.push(o.id)}window.__b=B;STAGE.setLive(true);STAGE.touch()}""")
    pg.wait_for_timeout(2500)
    px=ev("(()=>{const r=STAGE.RT.get(window.__b[0]);return [!!r.pixTex,r.pixCv&&r.pixCv.width,r.light.color.getHexString(),r.pixCv&&[...r.pixCv.getContext('2d').getImageData(0,0,1,1).data].slice(0,3)]})()"); print('   ',px)
    ok(px[0] and px[1]==10 and px[3] and px[3][0]>200 and px[3][1]<40,'barre pilotée en vidéo : 10 pixels, rouges comme l\'image (sa propre couleur verte est ignorée)',px)
    ev("()=>{const w=STAGE.S.objs.find(o=>o.id===window.__w);w.led.content='degrade';w.led.color='#ff0000';w.led.color2='#0000ff';w.led.speed=0;STAGE.touch()}"); pg.wait_for_timeout(1500)
    ev("()=>{const o=STAGE.S.objs.find(o=>o.id===window.__b[0]);delete o.pix;STAGE.touch()}"); pg.wait_for_timeout(800); ok(not ev("!!STAGE.RT.get(window.__b[0]).pixTex"),'pilotage retiré : la barre reprend sa couleur')
    # 4.74.1 : barres garageCube, zone à la main, sortie Art-Net, longueurs
    g=ev("""()=>{const V=APP.THREE.Vector3,w=STAGE.S.objs.find(o=>o.id===window.__w);w.led.content='couleur';w.led.color='#0000ff';STAGE.place('gc-led-50',{point:new V(0,0,2),object:{userData:{}}});const o=STAGE.S.objs[STAGE.S.objs.length-1];o.pix={src:w.id};o.uni=2;o.addr=11;o.dim=1;window.__g=o.id;w.led.out={on:true,ip:'127.0.0.1'};STAGE.touch();return STAGE.typeOf(o).modes[0][1]}"""); pg.wait_for_timeout(2000)
    gx=ev("(()=>{const r=STAGE.RT.get(window.__g);const b=new APP.THREE.Box3().setFromObject(r.root).getSize(new APP.THREE.Vector3());return [r.pixCv&&r.pixCv.width,[...(r.pixRGB||[])].slice(0,6),+b.x.toFixed(2),+b.y.toFixed(2)]})()"); print('   ',g,gx)
    ok(g==30 and gx[0]==10 and gx[1]==[0,0,255,0,0,255] and .45<gx[2]<.6,'LED by garageCube 50 cm : 10 pixels, 30 canaux, 50 cm de long, bleue comme l\'image',[g,gx])
    L2=ev("(()=>{const X=STAGE.LEDX,o=%s,S=X.spec(o.led),w=X.wire(o.led,S,'data');return X.config.bom(o).rows.filter(r=>/longueur/.test(r[0])).map(r=>r[1])})()"%L); ok(len(L2)==4 and all(' m' in x for x in L2),'longueurs de câbles dans la liste de matériel',L2)
    pg.screenshot(path='/home/claude/shots/t175-pix.png'); ok(not errs,'aucune erreur',errs[:3]); b.close()
print('ECHECS' if bad else 't175 : tout passe',bad if bad else '')
