# 4.70.0 — pupitre : « GO ne fait rien » quand le programmeur tient encore des valeurs. Gestes réels : Tout, Full, Rouge, Store, Clear, GO.
import sys,os; sys.path.insert(0,'/home/claude/tools'); os.environ['SF_BLANK']='1'
from h import *
bad=[]
def ok(c,m,x=''):
    print(('OK  ' if c else '!!  ')+m,str(x)[:420],flush=True)
    if not c: bad.append(m)
with sync_playwright() as p:
    b,pg,errs=open_app(p,1600,1000); ev=pg.evaluate; pg.set_default_timeout(60000)
    pg.wait_for_function("window.STAGE && window.DOCK && window.DESK && window.ENG",timeout=60000); pg.wait_for_timeout(1500)
    ev("""()=>{STAGE.loadShow({name:'t',objs:[],cues:[],lib:[],follow:false});for(let i=0;i<6;i++){STAGE.place('spot',{point:new APP.THREE.Vector3(-3+i*1.2,0,0),object:{userData:{}}});const o=STAGE.S.objs.at(-1);o.pos[1]=5;o.hang='fixe'}STAGE.select([])}""")
    pg.click('#deskBtn',no_wait_after=True); pg.wait_for_timeout(2000); ev("window.T=(s=1)=>{for(let k=0;k<Math.round(s*30);k++){ENG.frame(1/30);STAGE.tick(1/30);}}"); TT=lambda: ev('T(6)')
    st=lambda: ev("({dim:STAGE.S.objs.map(o=>+(o.dim||0).toFixed(2)),col:STAGE.S.objs[0].color,cues:STAGE.S.cues.length,cur:ENG.cueOf(0),prog:ENG.progCount().v,sel:STAGE.UI.sel.length,clr:document.querySelector('[data-dk=clr]').innerText.trim(),toast:(document.querySelector('#toast')?.innerText||'')})")
    K=lambda k:(pg.click(f'[data-dk="{k}"]'),pg.wait_for_timeout(600))
    def T(t):
        pg.click('[data-dv="%s"]'%t) if t in ('1','.25') else pg.locator('[data-dpl]',has_text=t).first.click(); pg.wait_for_timeout(500)
    K('all'); T('1'); T('Rouge'); K('store'); s=st(); ok(s['cues']==1 and s['clr']=='Clear ×2','cue 1 enregistrée ; le bouton dit « Clear ×2 » (sélection + programmeur)',s)
    K('all') if not s['sel'] else None; T('.25'); T('Bleu'); K('store'); s=st(); ok(s['cues']==2,'cue 2 enregistrée',s)
    K('clr'); s=st(); ok(s['sel']==0 and s['prog']>0 and s['clr']=='Clear prog.' and 'encore un appui sur Clear' in s['toast'],'1er Clear : sélection effacée, message visible qu\'il reste le programmeur, bouton « Clear prog. »',s)
    K('go'); TT(); s=st(); ok(s['cur']==0 and s['dim'][0]==.25 and 'programmeur tient encore' in s['toast'].lower() and 'Clear' in s['toast'],'GO avec programmeur plein : la cue ne se voit pas ET le logiciel dit pourquoi',s)
    pg.screenshot(path=OUT+'/t154.png')
    K('clr'); TT(); s=st(); ok(s['prog']==0 and s['clr']=='Clear' and s['dim']==[1]*6 and s['col']=='#ff1e1e','2e Clear : programmeur vidé, la cue 1 apparaît (plein feu rouge)',s)
    K('go'); TT(); s=st(); ok(s['cur']==1 and s['dim']==[.25]*6 and s['col']=='#2a4dff','GO : cue 2 (25 %, bleu)',s)
    t0=s['toast']; K('back'); TT(); s=st(); ok(s['cur']==0 and s['dim']==[1]*6 and 'programmeur tient' not in s['toast'].lower().replace(t0.lower(),''),'Back : retour à la cue 1, plus d\'avertissement',s)
    ok(not errs,'aucune erreur de console',errs[:3]); b.close()
print('\nt154 :', 'TOUT BON' if not bad else str(len(bad))+' échec(s) : '+' | '.join(bad))
