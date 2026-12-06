# 4.103.0 — « un seul show » (Benjamin, 5.12.2026, 23 h 05 : « créer un show dans SF, connecter gm3 et avoir le même show et les mêmes paramètres »). app/ma3.js : showCmds, sendShow, pbPlan.
# ICI : une FAUSSE console, qui lit l'OSC et EXÉCUTE les commandes comme le manuel de grandMA3 les décrit (sélection, programmeur, At Preset, Store Group / Preset / Cue, Label, CueFade, Goto, Off,
# FaderMaster). On compare ce que cette console a retenu au show de StageFactory. Cela prouve que la suite de commandes est cohérente et complète ; cela ne prouve PAS que grandMA3 accepte chacune :
# c'est le banc d'essai de la fenêtre (cinq dernières lignes), à faire sur la vraie console.
import sys, os, json, time, subprocess, socket, threading, re
sys.path.insert(0,'/home/claude/tools')
from playwright.sync_api import sync_playwright
ok=True
def chk(n,c,info=''):
    global ok; print(('ok  ' if c else 'ÉCHEC ')+n, str(info)[:1500] if not c else '', flush=True); ok=ok and bool(c)
PORT=8829; OP=18029; GW=os.environ.get('SF_GW','/home/claude/local/dist/StageFactory/serveur.js'); os.system('rm -rf /tmp/appdata219')
RX=[]; BAD=[]; TS=[]
def osc(d):
    try:
        if len(d)%4: return None
        def s(o):
            e=d.index(b'\0',o); return d[o:e].decode(), (e+4)//4*4
        a,o=s(0); t,o=s(o); v,o=s(o); return (a,t,v) if o==len(d) else None
    except Exception: return None
u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); u.setsockopt(socket.SOL_SOCKET,socket.SO_RCVBUF,1<<22); u.bind(('127.0.0.1',OP))
def listen():
    while True:
        d,_=u.recvfrom(65536); m=osc(d); (RX if m else BAD).append(m or d); TS.append(time.time())
threading.Thread(target=listen,daemon=True).start()
env=dict(os.environ,APPDATA='/tmp/appdata219',PORT=str(PORT),ARTNET_PORT='16519',SACN_PORT='15619')
g=subprocess.Popen(['node',GW,'--no-open'],env=env,stdout=open('/tmp/t219.log','w'),stderr=subprocess.STDOUT); time.sleep(2.5)
def wait(f,t=8):
    t0=time.time()
    while time.time()-t0<t:
        if f(): return True
        time.sleep(.1)
    return bool(f())
cmds=lambda: [c for a,t,c in RX]
def calme(t=1.2):
    n=-1
    while n!=len(RX): n=len(RX); time.sleep(t)
class Console:          # ce qu'une console retient de la suite de commandes
    def __init__(s): s.sel=[]; s.prog={}; s.groups={}; s.presets={}; s.seqs={}; s.selseq=None; s.inc=[]; s.play={}; s.master={}
    def fixtures(s,txt):
        out=[]
        for part in txt.split(' + '):
            r=[int(x) for x in part.split(' Thru ')]; out+=list(range(r[0],r[-1]+1))
        return out
    def run(s,c):
        m=re.match
        if c=='ClearAll': s.sel=[]; s.prog={}; return
        if c=='ClearSelection': s.sel=[]; return
        q=m(r'^Fixture (.+)$',c)
        if q: s.sel+=[n for n in s.fixtures(q.group(1)) if n not in s.sel]; return
        q=m(r'^At (-?[\d.]+)$',c)
        if q:
            for n in s.sel: s.prog.setdefault(n,{})['Dimmer']=float(q.group(1))
            return
        q=m(r'^Attribute "(\w+)" At (?:Absolute Physical )?(-?[\d.]+)$',c)
        if q:
            for n in s.sel: s.prog.setdefault(n,{})[q.group(1)]=float(q.group(2))
            return
        q=m(r'^At Preset (\d+\.\d+)$',c)
        if q:
            p=s.presets.get(q.group(1))
            if p is None: s.inc.append('preset inconnu : '+c); return
            for n in s.sel:
                for a in p['vals'].get(n,{}): s.prog.setdefault(n,{})[a]='preset '+q.group(1)
            return
        q=m(r'^Store Group (\d+) /Overwrite$',c)
        if q: s.groups[int(q.group(1))]={'ids':list(s.sel),'name':''}; return
        q=m(r'^Label Group (\d+) "(.*)"$',c)
        if q: s.groups[int(q.group(1))]['name']=q.group(2); return
        q=m(r'^Store Preset (\d+\.\d+) /Overwrite$',c)
        if q: s.presets[q.group(1)]={'vals':json.loads(json.dumps(s.prog),object_hook=lambda d:{(int(k) if k.isdigit() else k):v for k,v in d.items()}),'name':''}; return
        q=m(r'^Label Preset (\d+\.\d+) "(.*)"$',c)
        if q: s.presets[q.group(1)]['name']=q.group(2); return
        q=m(r'^Store Sequence (\d+) Cue (\d+) /Overwrite$',c)
        if q: s.seqs.setdefault(int(q.group(1)),{'name':'','cues':{}})['cues'][int(q.group(2))]={'s':{n:dict(v) for n,v in s.prog.items()},'name':'','fade':None,'delay':None}; return
        q=m(r'^Select Sequence (\d+)$',c)
        if q:
            if int(q.group(1)) not in s.seqs: s.inc.append('séquence inconnue : '+c)
            s.selseq=int(q.group(1)); return
        q=m(r'^Label Sequence (\d+) "(.*)"$',c)
        if q: s.seqs[int(q.group(1))]['name']=q.group(2); return
        q=m(r'^Label Cue (\d+) "(.*)"$',c)
        if q: s.seqs[s.selseq]['cues'][int(q.group(1))]['name']=q.group(2); return
        q=m(r'^Cue (\d+) Cue(Fade|Delay) ([\d.]+)$',c)
        if q: s.seqs[s.selseq]['cues'][int(q.group(1))][q.group(2).lower()]=float(q.group(3)); return
        q=m(r'^Goto Sequence (\d+) Cue (\d+)$',c)
        if q: s.play[int(q.group(1))]=int(q.group(2)); return
        q=m(r'^Off Sequence (\d+)$',c)
        if q: s.play[int(q.group(1))]=0; return
        q=m(r'^FaderMaster Sequence (\d+) At (\d+)$',c)
        if q: s.master[int(q.group(1))]=int(q.group(2)); return
        s.inc.append('commande inconnue : '+c)
try:
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); pg=b.new_page(viewport={'width':1500,'height':1000}); pg.set_default_timeout(120000); errs=[]
        pg.on('pageerror',lambda e: errs.append(str(e))); pg.goto('http://localhost:%d/'%PORT); pg.wait_for_function("window.STAGE && window.AI && window.MVRX && window.MA3 && window.DESK && window.ENG && window.PHASER && document.querySelector('#loader').style.display==='none'"); ev=pg.evaluate
        ev("AI.run('new_project',{name:'Show',plein_air:true})"); pg.wait_for_timeout(400)
        ev("AI.run('add_objects',{items:[{type:'wash',x:-2,y:5,z:-2,name:'L1'},{type:'wash',x:0,y:5,z:-2,name:'L2'},{type:'wash',x:2,y:5,z:-2,name:'L3'},{type:'par-zoom',x:4,y:5,z:-2,name:'P4'},{type:'par-zoom',x:5,y:5,z:-2,name:'SANS'}]})"); pg.wait_for_timeout(900)
        ev("(()=>{const o=n=>STAGE.S.objs.find(q=>q.name===n);['L1','L2','L3','P4'].forEach((n,i)=>{o(n).n=i+1;o(n).hang='pont';delete o(n).grp});o('L1').grp='Faces';o('L2').grp='Faces';o('SANS').n=0;for(const q of STAGE.S.objs){q.dim=0;q.pan=0;q.tilt=0;q.color='#ffffff'}STAGE.select([]);STAGE.touch&&STAGE.touch()})()"); pg.wait_for_timeout(500); ev("ENG.dropProg()"); pg.wait_for_timeout(300)
        cmd=lambda c: ev("DESK.command(%s)"%json.dumps(c))
        # le show : un groupe principal, un groupe libre ordonné, deux mémoires (l'une par un preset), une seconde séquence
        for c in ['fixture 3 + 1','store group 5 "Croisés"','clearall','fixture 1 thru 2','preset 4.3','at 80','store cue 1','label cue 1 "Rouge face"','clearall','fixture 3','at 50','attribute "pan" at 20','attribute "tilt" at 45','store cue 2','cue 2 cuefade 3','cue 2 cuedelay 1','clearall',
                  'store sequence "Spé"','fixture 4 at 100','zoom 30','store','clearall','select executor 1','off','off executor 2']: cmd(c); pg.wait_for_timeout(120)
        st=ev("({cues:STAGE.S.cues.map(c=>[c.name,c.fade,c.delay||0,Object.keys(c.s).length,!!c.r]),x:STAGE.S.xseq.map(q=>[q.name,q.cues.length]),g:DESK.K.groups().map(g=>[g.n,g.name,g.ids.length])})")
        chk('le show de départ est bien celui voulu (2 mémoires dont une liée à un preset, 2 séquences, 2 groupes)', st=={'cues':[['Rouge face',2,0,2,True],['Cue 2',3,1,1,False]],'x':[['Spé',1]],'g':[[1,'Faces',2],[5,'Croisés',2]]}, st)
        # ---- la fenêtre
        ev("MA3.open()"); pg.wait_for_function("!!document.querySelector('#m3Host')"); pg.fill('#m3Port',str(OP)); pg.dispatch_event('#m3Port','change'); pg.wait_for_timeout(300); t=ev("document.querySelector('#modal').innerText")
        chk('fenêtre : section « Un seul show », mise en garde (ce qui porte ces numéros est écrasé), bouton avec le nombre de commandes', 'UN SEUL SHOW' in t.upper() and 'est écrasé' in t and re.search(r'Envoyer le show à grandMA3 \(\d+ commandes\)',t) and 'Restitution en miroir' in t, t[:1200])
        nb=int(re.search(r'Envoyer le show à grandMA3 \((\d+) commandes\)',t).group(1)); bn=ev("MA3.bench(1).map(b=>b[0])")
        chk('banc d\'essai : cinq lignes pour les commandes du show (groupe, preset, mémoire, restitution, couper), sur des numéros 999', bn[-5:]==['Groupe','Preset','Mémoire','Restitution','Couper'] and all('999' in ' '.join(x[1]) for x in ev("MA3.bench(1).slice(-5)")), bn)
        # ---- l'envoi
        pg.fill('#m3_gap','10'); pg.dispatch_event('#m3_gap','change'); pg.wait_for_timeout(200); t0=time.time(); pg.click('[data-m3=show]'); pg.wait_for_selector('#m3Done',timeout=120000); calme(.8); dur=TS[-1]-TS[0]; L=cmds()
        chk('« Envoyer le show » : toutes les commandes annoncées arrivent, une par message, à /cmd, dans l\'ordre, espacées', len(L)==nb and all(a=='/cmd' and t==',s' for a,t,c in RX) and not BAD and dur>=(nb-1)*.010*.6, [len(L),nb,round(dur,2),BAD[:2]])
        C=Console()
        for c in L: C.run(c)
        chk('… la console les comprend toutes, et aucune ne se réfère à un objet pas encore créé', C.inc==[], C.inc[:6])
        chk('groupes : 1 « Faces » (1, 2) et 5 « Croisés » dans l\'ORDRE de la sélection (3 puis 1)', C.groups=={1:{'ids':[1,2],'name':'Faces'},5:{'ids':[3,1],'name':'Croisés'}}, C.groups)
        P=C.presets
        chk('presets : les 12 couleurs (pool 4), les 8 positions (pool 2), les 3 zooms (pool 6), aux mêmes numéros, avec leurs noms', sorted(k for k in P if k.startswith('4.'))==sorted('4.%d'%i for i in range(1,13)) and sum(k.startswith('2.') for k in P)==8 and sum(k.startswith('6.') for k in P)==3 and P['4.3']['name']=='Rouge' and P['6.3']['name']=='Large', sorted(P))
        chk('… 4.3 « Rouge » : rouge 100, vert et bleu 11,8, pour les quatre appareils numérotés ; rien pour l\'appareil sans numéro', P['4.3']['vals']=={n:{'ColorRGB_R':100,'ColorRGB_G':11.8,'ColorRGB_B':11.8} for n in (1,2,3,4)}, P['4.3'])
        chk('… une position ne concerne que les lyres (1 à 3), en pan et tilt', set(P['2.1']['vals'])=={1,2,3} and set(P['2.1']['vals'][1])=={'Pan','Tilt'}, P['2.1'])
        S1=C.seqs.get(1,{}); S2=C.seqs.get(2,{})
        chk('séquence 1 : deux mémoires, avec noms, fondus et délai', S1.get('name')=='Séquence 1' and [(c['name'],c['fade'],c['delay']) for i,c in sorted(S1['cues'].items())]==[('Rouge face',2,None),('Cue 2',3,1)], S1)
        chk('… mémoire 1 : appareils 1 et 2 à 80 %, la couleur comme RÉFÉRENCE au preset 4.3 (pas de valeur brute)', S1['cues'][1]['s']=={1:{'Dimmer':80,'ColorRGB_R':'preset 4.3','ColorRGB_G':'preset 4.3','ColorRGB_B':'preset 4.3'},2:{'Dimmer':80,'ColorRGB_R':'preset 4.3','ColorRGB_G':'preset 4.3','ColorRGB_B':'preset 4.3'}}, S1['cues'][1])
        chk('… mémoire 2 : seulement ce qu\'elle contient (appareil 3 : 50 %, pan 20, tilt −45) : le suivi reste le suivi', S1['cues'][2]['s']=={3:{'Dimmer':50,'Pan':20,'Tilt':-45}}, S1['cues'][2])
        chk('séquence 2 « Spé » : une mémoire (appareil 4 à 100 %, zoom 30)', S2.get('name')=='Spé' and S2['cues'][1]['s']=={4:{'Dimmer':100,'Zoom':30}}, S2)
        chk('à la fin : programmeur et sélection de la console vides, séquence 1 sélectionnée', C.prog=={} and C.sel==[] and C.selseq==1, [C.prog,C.sel,C.selseq])
        t=ev("document.querySelector('#m3Done').innerText")
        chk('la fenêtre résume l\'envoi (2 groupes, 23 presets, 2 séquences, 3 mémoires) et rappelle que l\'OSC ne renvoie rien', '2 groupes' in t and '23 presets' in t and '2 séquences' in t and '3 mémoires' in t and 'ne renvoie rien' in t, t)
        # ---- cases décochées
        RX.clear(); pg.uncheck('#m3_sp'); pg.uncheck('#m3_ss'); pg.wait_for_timeout(300); n2=len(ev("MA3.showCmds().cmds")); pg.check('#m3_sp'); pg.check('#m3_ss'); pg.wait_for_timeout(200)
        chk('« Presets » et « Séquences » décochés : seuls les groupes partiraient', n2==2+2*4, n2)
        chk('sans les presets, une mémoire envoie la valeur brute au lieu de la référence', ev("(()=>{MA3.C.sp=false;const c=MA3.showCmds().cmds;MA3.C.sp=true;return c.includes('Attribute \"ColorRGB_R\" At 100')&&!c.some(x=>/At Preset/.test(x))})()"))
        # ---- restitution en miroir
        RX.clear(); pg.click('[data-m3=mir]'); pg.wait_for_selector('#m3Mir'); pg.wait_for_timeout(700)
        chk('miroir mis en marche, rien ne joue ici : rien ne part', RX==[], RX)
        cmd('goto cue 2'); wait(lambda: len(cmds())>=1); cmd('go+ sequence 2'); wait(lambda: len(cmds())>=2); cmd('fadermaster sequence 1 at 40'); wait(lambda: len(cmds())>=3); cmd('off sequence 2'); wait(lambda: len(cmds())>=4); calme(.6); C2=Console(); C2.seqs={1:{},2:{}}
        for c in cmds(): C2.run(c)
        chk('Goto, Go+, master, Off d\'ici → mêmes ordres vers les séquences de même numéro', cmds()==['Goto Sequence 1 Cue 2','Goto Sequence 2 Cue 1','FaderMaster Sequence 1 At 40','Off Sequence 2'] and C2.play=={1:2,2:0} and C2.master=={1:40}, cmds())
        RX.clear(); cmd('cue 2 trig follow'); cmd('cue 1 cuefade 0.3'); cmd('goto cue 1'); wait(lambda: len(cmds())>=2,6); calme(.6)
        chk('un enchaînement Follow d\'ici part aussi (la mémoire 2 suit la 1)', cmds()==['Goto Sequence 1 Cue 1','Goto Sequence 1 Cue 2'], cmds())
        RX.clear(); pg.click('[data-m3=mir]'); pg.wait_for_timeout(400); cmd('goto cue 1'); pg.wait_for_timeout(900)
        chk('miroir arrêté : plus rien ne part', RX==[], RX)
        # ---- arrêt en cours d'envoi
        pg.fill('#m3_gap','120'); pg.dispatch_event('#m3_gap','change'); pg.wait_for_timeout(200); RX.clear(); pg.click('[data-m3=show]'); pg.wait_for_selector('#m3Show'); pg.wait_for_timeout(1500); pg.click('[data-m3=showStop]'); pg.wait_for_function("!document.querySelector('#m3Show')",timeout=20000); calme(.6); lg=ev("MA3.L.log.slice(-1)[0]")
        chk('« Arrêter l\'envoi » : l\'envoi s\'arrête, le journal dit après combien de commandes', 0<len(cmds())<nb and 'Envoi arrêté après' in lg, [len(cmds()),lg])
        chk('aucune erreur de page', not errs, errs[:3])
        b.close()
finally:
    g.terminate()
print('\nRÉSULTAT :', 'TOUT PASSE' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
