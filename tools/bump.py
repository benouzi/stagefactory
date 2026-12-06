# python3 /tmp/bump.py ANCIENNE NOUVELLE "titre des notes" "texte des notes (markdown)"
import sys,re,datetime
old,new,title,body=sys.argv[1:5]
for p,a,b in [('app/app.js',"A.version = '%s'"%old,"A.version = '%s'"%new),('local/coque/package.json','"version": "%s"'%old,'"version": "%s"'%new),('pack/pack.sh','VER=%s;'%old,'VER=%s;'%new)]:
    s=open(p,encoding='utf-8').read(); assert s.count(a)==1,(p,a); open(p,'w',encoding='utf-8').write(s.replace(a,b))
p='docs/alpha-1.md'; s=open(p,encoding='utf-8').read()
s=re.sub(r'^# StageFactory — Alpha 1 \(version [\d.]+, [^)]*\)','# StageFactory — Alpha 1 (version %s, 6 décembre 2026)'%new,s,count=1,flags=re.M)
i=s.index('## %s '%old); s=s[:i]+'## %s (6 décembre) : %s\n\n%s\n\n'%(new,title,body.strip())+s[i:]
open(p,'w',encoding='utf-8').write(s); print('version',new)
