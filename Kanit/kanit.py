import json, re, math, unicodedata
from urllib.parse import urlencode
from urllib.request import Request, urlopen

MINISTRY="https://www.icisleri.gov.tr/valilikler"
TBMM="https://cdn.tbmm.gov.tr/TbmmWeb/Anayasa/anayasa_2018.pdf"
SOURCES=[
 ("İçişleri Bakanlığı · Valilikler","Türkiye'de 81 il bulunmaktadır.",MINISTRY),
 ("TBMM · Anayasa, Madde 3","Türkiye'nin başkenti Ankara'dır.",TBMM),
 ("TBMM · Anayasa, Madde 3","Türkiye Devleti'nin dili Türkçedir.",TBMM),
 ("TBMM · Anayasa, Madde 3","Türkiye'nin milli marşı İstiklal Marşı'dır.",TBMM)]
def norm(t):
    t=t.replace("ı","i").replace("İ","i").lower()
    t=unicodedata.normalize("NFKD",t).encode("ascii","ignore").decode()
    return re.sub(r"\s+"," ",t.replace("'","").strip(" .!?")).strip()
def terms(s):
    return {w[:5] for w in re.findall(r"[a-z0-9]+",norm(s)) if len(w)>1}
def rank(q,docs):
    a=terms(q)
    def score(d):
        b=terms(d[1])
        return len(a&b)/math.sqrt(max(1,len(a)*len(b)))
    return sorted([d for d in docs if score(d)>=.24],key=score,reverse=True)[:5]
def exact(q):
    s=norm(q)
    m=re.fullmatch(r"turkiye(?:de|nin)? (\d{1,3}) il(?:den olus(?:maktadir|ur)|i var(?:dir)?| bulunmaktadir| var(?:dir)?)",s)
    if m: return int(m[1])==81,0
    m=re.fullmatch(r"turkiye(?: cumhuriyeti)?nin baskenti (ankara|istanbul|izmir|bursa)(?:dir|dur|tir|tur)?",s)
    if m: return m[1]=="ankara",1
    for i,d in enumerate(SOURCES):
        if s==norm(d[1]): return True,i
    return None
def search(q):
    args=dict(action="query",format="json",formatversion=2,generator="search",
              gsrsearch=q,gsrlimit=4,gsrnamespace=0,prop="extracts|info",
              inprop="url",exintro=1,explaintext=1,exchars=2000,exlimit=4)
    req=Request("https://tr.wikipedia.org/w/api.php?"+urlencode(args),
                headers={"User-Agent":"FACTurkStudentDemo/1.0 (educational retrieval; Python urllib)"})
    with urlopen(req,timeout=10) as r:
        obj=json.loads(r.read(2000000))
    if "error" in obj: raise ValueError("API")
    docs=[]
    for p in obj.get("query",{}).get("pages",[]):
        if not p.get("fullurl","").startswith("https://tr.wikipedia.org/"): continue
        for sentence in re.split(r"(?<=[.!?])\s+",p.get("extract","")):
            if 30<len(sentence)<550:
                docs.append(("Vikipedi · "+p["title"],sentence,p["fullurl"]))
    return docs
def evaluate_claim(q,online=False,nli=None):
    q=q.strip()
    if not 5<=len(q)<=400: raise ValueError("5–400 karakterlik tek bir iddia gir.")
    out=dict(status="Doğrulanamadı",detail="Karar için yeterli kanıt yok.",sources=[],note="")
    match=exact(q)
    if match:
        ok,i=match
        out.update(status="Destekleniyor" if ok else "Çelişiyor",sources=[SOURCES[i]],
                   detail="Resmî kaynak özetindeki bilgiyle doğrudan karşılaştırıldı.")
        return out
    docs=SOURCES.copy()
    if online:
        try: docs+=search(q)
        except (OSError,ValueError,KeyError):
            out["note"]="Vikipedi bağlantısı kurulamadı. Yalnızca yerel kaynaklar tarandı."
    docs=rank(q,docs)
    out["sources"]=docs
    if not docs or not nli: return out
    votes=set()
    for d,probs in zip(docs,nli(docs,q),strict=True):
        ent,neutral,contra=probs
        # Sayı farkı tek başına çelişki kanıtı sayılmaz.
        nums=set(re.findall(r"\d+",q))
        if nums and not nums.issubset(set(re.findall(r"\d+",d[1]))): continue
        if max(ent,contra)>=.90:
            votes.add("Destekleniyor" if ent>contra else "Çelişiyor")
    if len(votes)==1:
        out.update(status=votes.pop(),detail="Metinsel çıkarım modelinin ön değerlendirmesi. Kaynakları kontrol et.")
    elif len(votes)>1: out["detail"]="Kaynaklar için farklı sonuçlar çıktı."
    return out
