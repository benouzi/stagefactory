# 4.74.1 — sortie Art-Net de la passerelle (pixel mapping) : un paquet ArtDmx conforme part vers une adresse locale, une adresse publique est refusée
import socket,subprocess,time,json,base64,urllib.request,os
env=dict(os.environ,PORT='18765',ARTNET_PORT='16454',SACN_PORT='15568',SF_DATA='off',SF_NO_OPEN='1')
p=subprocess.Popen(['node','/home/claude/stagefactory/local/serveur.js','--no-open'],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(2.5)
s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); s.bind(('127.0.0.1',16454)); s.settimeout(3)
d=bytes([i%256 for i in range(512)])
def post(o):
    r=urllib.request.Request('http://127.0.0.1:18765/api/artnet/out',data=json.dumps(o).encode(),headers={'Content-Type':'application/json'}); return json.loads(urllib.request.urlopen(r,timeout=5).read())
try:
    print(post({'ip':'127.0.0.1','u':[[1,base64.b64encode(d).decode()]]}))
    try:
        m,a=s.recvfrom(2000); print(len(m),m[:8],hex(m[8]|m[9]<<8),m[10]<<8|m[11],'univers',m[14]|m[15]<<8,'longueur',m[16]<<8|m[17],m[18:24]==d[:6])
    except Exception as e: print('pas reçu',e)
    print(post({'ip':'8.8.8.8','u':[[0,base64.b64encode(d).decode()]]}))
finally: p.kill()
