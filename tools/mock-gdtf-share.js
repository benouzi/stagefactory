// faux GDTF Share pour l'essai t146 : identifiants acceptés seulement en formulaire (comme le client libre BlenderDMX), liste, téléchargement
const http=require('http'),fs=require('fs');const M=process.env.MOCK_M||'Acme',F=process.env.MOCK_F||'Spot',FILE=process.env.MOCK_FILE;
let list=[{rid:11,manufacturer:M,fixture:F,revision:'v3 essai',uploader:'fabricant',lastModified:1700000000,modes:[{name:'Default',dmxfootprint:17}]},{rid:12,manufacturer:M,fixture:F+' Wash XL',revision:'v1',uploader:'x',lastModified:1600000000,modes:[]},{rid:13,manufacturer:'Autre Marque',fixture:F,revision:'v1',uploader:'x',lastModified:1,modes:[]},{rid:14,manufacturer:M,fixture:'Tout Autre Chose 9000',revision:'v1',uploader:'x',lastModified:1,modes:[]}];
if(process.env.MOCK_LIST)list=JSON.parse(process.env.MOCK_LIST);
// 4.95 (t212) : identifiants et port réglables ; chaque connexion ouvre une NOUVELLE session ; /__expire ferme la session en cours ; /__pass?p=… change le mot de passe ; /__stat compte les connexions
let USER=process.env.MOCK_USER||'ben',PASS=process.env.MOCK_PASS||'ok',sid='abc',logins=0,tries=0;
http.createServer((q,s)=>{const u=new URL(q.url,'http://x');const ch=[];q.on('data',c=>ch.push(c));q.on('end',()=>{const body=Buffer.concat(ch).toString(),j=(c,o,h)=>{s.writeHead(c,{'Content-Type':'application/json',...(h||{})});s.end(JSON.stringify(o))};
 if(u.pathname==='/__expire'){sid='ferme'+Date.now();return j(200,{ok:true})} if(u.pathname==='/__pass'){PASS=u.searchParams.get('p');return j(200,{ok:true})} if(u.pathname==='/__stat')return j(200,{logins,tries});
 if(u.pathname.endsWith('login.php')){const ct=q.headers['content-type']||'';if(!/x-www-form-urlencoded/.test(ct))return j(200,{result:false,error:'format'});const p=new URLSearchParams(body);tries++;if(p.get('user')===USER&&p.get('password')===PASS){logins++;sid=logins===1?'abc':'abc'+logins;return j(200,{result:true},{'Set-Cookie':'PHPSESSID='+sid+'; path=/'})}return j(200,{result:false,error:'Wrong user or password'})}
 if(!(q.headers.cookie||'').split(/;\s*/).includes('PHPSESSID='+sid))return j(401,{result:false,error:'login'});
 if(u.pathname.endsWith('getList.php'))return j(200,{result:true,list});
 if(u.pathname.endsWith('downloadFile.php')){if(process.env.MOCK_EXPIRE)return j(401,{result:false,error:'login'});if(u.searchParams.get('rid')!=='11')return j(404,{result:false});s.writeHead(200,{'Content-Type':'application/octet-stream'});return s.end(fs.readFileSync(FILE))}
 j(404,{})})}).listen(+process.env.MOCK_PORT||8799,'127.0.0.1');
