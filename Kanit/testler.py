import sys,json,subprocess
from pathlib import Path
from urllib.request import urlopen,Request
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import kanit as k
cases=[("Türkiye 81 ilden oluşmaktadır.","Destekleniyor"),("Türkiye 82 ilden oluşmaktadır.","Çelişiyor"),("Türkiye’nin başkenti İstanbul’dur.","Çelişiyor"),("Türkiye'nin başkenti Ankara'dır.","Destekleniyor"),("Mars gezegeninde yaşam vardır.","Doğrulanamadı"),("Türkiye 81 ilden oluşmamaktadır.","Doğrulanamadı")]
p=subprocess.Popen([sys.executable,"-X","utf8",str(root/"uygulama.py"),"--test"],stdout=subprocess.PIPE)
try:
    url=p.stdout.readline().decode().strip()
    assert "Kanıt" in urlopen(url).read().decode()
    for q,status in cases:
        req=Request(url+"/check",data=json.dumps(dict(q=q)).encode(),headers={"Content-Type":"application/json","Origin":url})
        r=json.load(urlopen(req))
        assert r["status"]==status,(q,r)
finally:
    p.terminate()
    p.wait()
k.search=lambda q: [("Test","Deneme ilinin merkezi Örnek kasabasıdır.", "https://tr.wikipedia.org/")]
r=k.evaluate_claim("Deneme ilinin merkezi Örnek kasabasıdır.",True,lambda docs,q:[[.99,.01,0]]*len(docs))
assert r["status"]=="Destekleniyor"
print("6 HTTP + 1 simulated retrieval OK")
