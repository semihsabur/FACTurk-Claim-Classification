from pathlib import Path
import json
p=Path(__file__).parent
cells=[]
def add(s,md=False):
    s=s.strip()+'\n'
    if not md: compile(s,'cell','exec')
    cells.append(dict(cell_type='markdown' if md else 'code',metadata={},source=s.splitlines(True),**({} if md else dict(outputs=[],execution_count=None))))
add("""# FACTurk V4 | Ortak test ve kanıt değerlendirmesi
T4 GPU seçin ve tüm hücreleri çalıştırın. Drive erişimi V2 kayıtları içindir. V2 yeniden eğitilmez. İlk ZIP metin modellerini, son ZIP tüm tamamlanan aşamaları içerir. Otomatik indirme engellenirse son hücredeki dosya yolunu kullanın.

**Gizlilik:** Canlı arama varsayılan olarak kapalıdır. Açarsanız seçilen iddia metinleri Türkçe Vikipedi'ye gönderilir. Yalnızca paylaşılabilir verilerle açın. Arama olmadan da 100 aday ve inceleme dosyası hazırlanır. Çevrimiçi sonuçlar otomatik ön değerlendirmedir. İnsan denetimi için son bölümdeki yönergeyi kullanın.

V2 test sonuçları daha önce görüldü. Bu karşılaştırma keşif amaçlıdır. Yeni bir dış test kümesi değildir.""",True)
add("""from pathlib import Path
from google.colab import drive,files
import os, tempfile, shutil, hashlib, time, platform
import numpy as np, pandas as pd, matplotlib.pyplot as plt, torch, transformers, sklearn
from transformers import AutoTokenizer,AutoModelForSequenceClassification
from sklearn.metrics import classification_report,ConfusionMatrixDisplay
from tqdm.auto import tqdm
from datetime import datetime,timezone
canli_arama=False # @param {type:"boolean"}
drive_kullan=True # @param {type:"boolean"}
n=100 # @param {type:"integer"}
assert n>=100
base=None
if drive_kullan:
    try:
        drive.mount('/content/drive')
        base=Path('/content/drive/MyDrive/FACTurk_v2')
    except Exception as e: print('Drive açılamadı',e)
out=Path(tempfile.mkdtemp(prefix='V4_',dir='/content'))
device='cuda' if torch.cuda.is_available() else 'cpu'
print(device,out)
""")
v2=json.loads((p/'FACTurk_v2_1.ipynb').read_text(encoding='utf8'))
common=''.join(v2['cells'][2]['source']).split('root=base')[0]
add(common+"""
root=Path('/content')
src=base/'facturk.csv' if base and (base/'facturk.csv').exists() else download()
parts=prepare(src)
train,val,test=parts
data_id=hashlib.sha256(json.dumps(parts,ensure_ascii=False).encode()).hexdigest()
def save(name,obj):
    (out/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
def table(name,df):
    df.to_csv(out/name,index=False,encoding='utf-8-sig')
def plot(name):
    plt.tight_layout()
    plt.savefig(out/name,dpi=180,bbox_inches='tight')
    plt.show()
    plt.close()
with src.open(encoding='utf-8-sig',newline='') as f: raw=sum(1 for _ in csv.DictReader(f))
stats=pd.DataFrame([dict(bolum=k,toplam=len(r),yanlis=sum(y==0 for _,y in r),dogru=sum(y for _,y in r),ortalama_kelime=np.mean([len(s.split()) for s,_ in r])) for k,r in zip(['Eğitim','Doğrulama','Test'],parts)])
print('Ham kayıt',raw,'Temizleme ve birleştirme sonrası',stats.toplam.sum(),data_id)
display(stats)
table('veri.csv',stats)
stats.set_index('bolum')[['yanlis','dogru']].plot.bar(rot=0,color=['black','silver'])
plt.ylabel('İddia sayısı')
plot('dagilim.png')
meta=dict(veri=data_id,ham=raw,tarih=datetime.now(timezone.utc).isoformat(),python=platform.python_version(),torch=torch.__version__,transformers=transformers.__version__,sklearn=sklearn.__version__,cihaz=torch.cuda.get_device_name() if device=='cuda' else device,seed=42)
def bundle(name):
    save('deney.json',meta)
    z=shutil.make_archive(str(out.parent/(out.name+'_'+name)),'zip',out)
    print(z)
    return z
""")
add("""## Metin sınıflandırması
V2 ile aynı temizleme, bağlı iddia grupları ve 42 tohumu kullanılır. SVM için C ve BERTurk için tur ile eşik yalnızca doğrulama verisinden seçilir. Matrislerde satırlar gerçek, sütunlar tahmindir. Süreler eğitim ve model yükleme hariç toplu tahmin ortalamasıdır.""",True)
add("""
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
X,Y=zip(*train)
V,L=zip(*val)
T,G=zip(*test)
pred=pd.DataFrame(dict(iddia=T,gercek=G))
scores=[]
def measure(name,fn):
    start=time.perf_counter()
    a=np.asarray(fn(),dtype=int)
    ms=1000*(time.perf_counter()-start)/len(G)
    pred[name]=a
    r=classification_report(G,a,labels=[0,1],output_dict=True,zero_division=0)
    save(name+'.json',r)
    m=r['macro avg']
    scores.append(dict(model=name,accuracy=r['accuracy'],macro_precision=m['precision'],macro_recall=m['recall'],macro_f1=m['f1-score'],true_f1=r['1']['f1-score'],ms=ms))
    ConfusionMatrixDisplay.from_predictions(G,a,display_labels=['Yanlış','Doğru'],cmap='Greys',colorbar=False)
    plt.title(name)
    plot(name+'.png')
    table('metrikler.csv',pd.DataFrame(scores))
    table('tahminler.csv',pred)
major=Counter(Y).most_common(1)[0][0]
measure('Cogunluk',lambda:[major]*len(G))
nb=fit(train)
measure('NaiveBayes',lambda:[predict(nb,s) or 0 for s in T])
best=-1
meta['svm_val']={}
for c in [.1,1,10]:
    clf=make_pipeline(TfidfVectorizer(preprocessor=clean,ngram_range=(1,2),min_df=2),LinearSVC(C=c,class_weight='balanced',random_state=42))
    clf.fit(X,Y)
    f=report(val,clf.predict(V).tolist())['macro_f1']
    meta['svm_val'][str(c)]=f
    if f>best: best,svm,meta['C']=f,clf,c
measure('SVM',lambda:svm.predict(T))
bundle('temel')
""")
add("""
def bert_run():
    history=[]
    for path in sorted(base.glob('tur_*/tamam.json')) if base else []:
        h=json.loads(path.read_text(encoding='utf8'))
        if h['data']==data_id: history.append((path.parent,h))
    if not history: return 'Aynı veri kimliğine sahip V2 kaydı yok. BERTurk atlandı.'
    folder,win=max(history,key=lambda pair: pair[1]['f1'])
    meta['secim']=win
    hist=pd.DataFrame([h for _,h in history])
    table('turlar.csv',hist)
    hist.plot(x='epoch',y=['train_loss','val_loss'],marker='o',color=['black','grey'])
    plot('kayip.png')
    tok=AutoTokenizer.from_pretrained(folder,local_files_only=True)
    model=AutoModelForSequenceClassification.from_pretrained(folder,local_files_only=True).to(device).eval()
    probs=[]
    @torch.inference_mode()
    def infer():
        for i in tqdm(range(0,len(T),16)):
            x=tok(list(T[i:i+16]),padding=True,truncation=True,max_length=96,return_tensors='pt').to(device)
            probs.extend(model(**x).logits.softmax(1)[:,1].cpu().tolist())
        return np.array(probs)>=win['threshold']
    measure('BERTurk',infer)
    pred['BERTurk_skor']=probs
    return 'Tamamlandı'
if 'BERTurk' not in pred:
    try: meta['BERTurk']=bert_run()
    except Exception as e: meta['BERTurk']=str(e)
print(meta['BERTurk'])
if device=='cuda': torch.cuda.empty_cache()
display(pd.DataFrame(scores))
pd.DataFrame(scores).set_index('model')[['accuracy','macro_f1']].plot.bar(rot=0,ylim=(0,1.05),color=['black','silver'])
plot('karsilastirma.png')
table('tahminler.csv',pred)
table('hatalar.csv',pred[pred[[r['model'] for r in scores if r['model']!='Cogunluk']].ne(pred.gercek,axis=0).any(axis=1)])
bundle('metin')
""")
add("""## V3 | Kanıt incelemesi
Test kümesinden hazır kurallar dışında kalan, farklı iddia gruplarına ait örnekler seçilir. En fazla yarısı doğru olacak şekilde dengeli seçim hedeflenir. Bu alt kümenin oranları ana testten farklı olabilir. İlk çalışmada üretilen inceleme.csv dosyasını doldurup Colab dosyalarına /content/inceleme.csv olarak yükleyin. Son iki kod hücresini tekrar çalıştırın.

Her satırda bağımsız kaynaktan **kanit** metni, **url**, **tarih** (YYYY-MM-DD) ve kaynağın iddiayı destekleyip desteklemediğini belirten **etiket** (1 veya 0) girin. Tarih ve bağlamı kontrol edin. FACTurk sonucunu kanıt olarak kullanmayın. Aynı gruptan yalnız bir örnek seçilmesi anlamsal bağımsızlığı garanti etmez. Manuel deneyde kaynak doğrudan modele verilir. Canlı deneyde ise kaynak bulma da sınanır. Manuel sonuçlar yalnızca eksiksiz satırlar için hesaplanır.""",True)
# Retrieve group membership using the exact V2 grouping implementation.
add((p/'Kanit/kanit.py').read_text(encoding='utf8')+'\n'+common[common.index('def prepare('):common.index('def fit(')].split('    # Aynı')[0].split('    blocks =')[0].replace('def prepare(','def groups_for(')+"""
    return {clean(s):find(clean(s)) for rows in groups.values() for s,y in rows}
groups=groups_for(src)
pool=list(range(len(T)))
random.Random(42).shuffle(pool)
seen=set()
by=[[],[]]
for i in pool:
    g=groups[clean(T[i])]
    if g in seen or exact(T[i]) or not 5<=len(T[i])<=400: continue
    seen.add(g)
    by[G[i]].append(i)
ids=by[0][:n//2]+by[1][:n-n//2]
ids=(ids+by[0][n//2:]+by[1][n-n//2:])[:n]
random.Random(42).shuffle(ids)
print('Seçilen grup',len(ids),Counter(G[i] for i in ids))
if len(ids)<n: print('Yeterli grup yok. Hedefe ulaşılamadı.')
review=pd.DataFrame(dict(id=ids,iddia=[T[i] for i in ids],kanit='',url='',tarih='',etiket=''))
table('inceleme.csv',review)
table('alt_kume.csv',pred.iloc[ids].assign(id=ids))
bundle('adaylar')
""")
add("""
from urllib.parse import urlparse
def checked():
    path=Path('/content/inceleme.csv')
    if not path.exists(): return {}
    df=pd.read_csv(path,dtype=str,keep_default_na=False,encoding='utf-8-sig',sep=None,engine='python')
    accepted={}
    for row in df.to_dict('records'):
        if not row['kanit'].strip(): continue
        i=int(row['id'])
        assert i in ids and i not in accepted and row['iddia']==T[i], 'İddia veya kimlik uyuşmuyor'
        u=urlparse(row['url'])
        assert u.scheme in ('http','https') and u.hostname and row['etiket'] in ('0','1'),i
        datetime.strptime(row['tarih'],'%Y-%m-%d')
        accepted[i]=row
    return accepted
def nli_model():
    name='MoritzLaurer/mDeBERTa-v3-base-mnli-xnli'
    tok=AutoTokenizer.from_pretrained(name)
    model=AutoModelForSequenceClassification.from_pretrained(name).to(device).eval()
    names=[model.config.id2label[i].lower() for i in range(3)]
    order=[names.index(x) for x in ['entailment','neutral','contradiction']]
    @torch.inference_mode()
    def infer(docs,q):
        x=tok([d[1] for d in docs],[q]*len(docs),padding=True,truncation=True,max_length=512,return_tensors='pt').to(device)
        return model(**x).logits.softmax(1)[:,order].cpu().tolist()
    return infer
def evaluate_set(mode,rows,infer):
    records=[]
    for i in tqdm(rows,desc=mode):
        q=T[i]
        start=time.perf_counter()
        item=rows[i]
        if item:
            doc=('İncelenen kaynak',item['kanit'],item['url'])
            result=manual_claim(q,doc,infer)
            y=int(item['etiket'])
        else:
            result=evaluate_claim(q,True,infer)
            y=G[i]
        answer={'Destekleniyor':1,'Çelişiyor':0}.get(result['status'])
        records.append(dict(id=i,iddia=q,referans=y,facturk=G[i],tahmin=answer,durum=result['status'],notlar=result['note'],aciklama=result['detail'],aday=any(d not in SOURCES for d in result['sources']),kaynaklar=json.dumps(result['sources'],ensure_ascii=False),tarih=item['tarih'] if item else '',sn=time.perf_counter()-start))
        if len(records)%10==0: table(mode+'.csv',pd.DataFrame(records))
        if mode=='canli': time.sleep(1)
    df=pd.DataFrame(records)
    table(mode+'.csv',df)
    d=df.dropna(subset=['tahmin'])
    summary=dict(n=len(df),karar=len(d),kararsiz=len(df)-len(d),kapsam=len(d)/len(df),ortalama_sn=float(df.sn.mean()),arama_hatasi=int(df.notlar.ne('').sum()),kaynak_adayi_orani=float(df.aday.mean()),dogruluk=None)
    if len(d):
        summary['dogruluk']=float((d.referans==d.tahmin).mean())
        summary['karar_verilenler']=classification_report(d.referans,d.tahmin.astype(int),labels=[0,1],output_dict=True,zero_division=0)
    if mode=='canli':
        summary['uyari']='Aday cümle bulunması kanıtın yeterli olduğunu göstermez.'
    summary['ayni_orneklerde_metin']={r['model']:classification_report(df.referans,pred.loc[df.id,r['model']].tolist(),labels=[0,1],output_dict=True,zero_division=0) for r in scores}
    save(mode+'.json',summary)
    print(mode,'Karar',len(d),'/',len(df),'Karar verilenlerde doğruluk',summary['dogruluk'])
"""+"""
def manual_claim(q,doc,nli):
    docs=[doc]
    out=dict(status='Doğrulanamadı',detail='Yeterli sinyal yok.',sources=docs,note='')
    votes=set()
"""+(p/'Kanit/kanit.py').read_text(encoding='utf8').split('    votes=set()')[1]+"""
for k in ('manuel','canli'):
    for ext in ('.json','.csv'): (out/(k+ext)).unlink(missing_ok=True)
meta['canli_arama']=canli_arama
try:
    reviewed=checked()
    meta['manuel_adet']=len(reviewed)
    if reviewed or (canli_arama and ids):
        infer=nli_model()
        if reviewed: evaluate_set('manuel',reviewed,infer)
        if canli_arama and ids: evaluate_set('canli',dict.fromkeys(ids),infer)
    else: print('V3 için inceleme.csv doldurun veya canlı aramayı açın. V3 puanı hesaplanmadı.')
    meta.pop('v3_hata',None)
except Exception as e:
    meta['v3_hata']=repr(e)
    print('V3 eksik kaldı:',repr(e))
""")
add("""print('BERTurk:',meta['BERTurk'])
print('V3 tamamlanan değerlendirmeler:',[k for k in ('manuel','canli') if (out/(k+'.json')).exists()])
print('Manuel deney ve canlı deney ayrı yorumlanmalıdır. Kaynak adayı oranı, kanıt doğruluğu değildir.')
files.download(bundle('sonuclar'))""")
for i,c in enumerate(cells): c['id']=f'facturk-v4-{i}'
(p/'FACTurk_V4.ipynb').write_text(json.dumps(dict(cells=cells,metadata=dict(kernelspec=dict(name='python3',display_name='Python 3'),accelerator='GPU',colab=dict(gpuType='T4')),nbformat=4,nbformat_minor=5),ensure_ascii=False,indent=1),encoding='utf8')

