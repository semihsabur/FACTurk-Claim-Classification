from pathlib import Path
import json
p=Path("Haber")
nb=json.loads((p/"FACTurk.ipynb").read_text(encoding="utf8"))
old=nb["cells"]
cells=[]
def add(s,md=False):
    s=s.strip()+"\n"
    if not md: compile(s,"cell","exec")
    c=dict(cell_type="markdown" if md else "code",source=s.splitlines(True),metadata={})
    if not md: c.update(outputs=[],execution_count=None)
    cells.append(c)
add("""# FACTurk · BERTurk ikinci deney
T4 seçip tümünü çalıştırın. Drive bağlantısını onaylayın. Yaklaşık 4 GB boş alan bırakın. Her tamamlanan turda model ve eğitim durumu kaydedilir. Bağlantı koparsa aynı defteri baştan çalıştırın. Yarım kalan tur tekrarlanır. Sadece kendi oluşturduğunuz kayıtları kullanın.
 
Önceki deneyin test sonucu %94,82 doğruluk ve %62,94 makro F1 idi. Bu deney dengeli örnekleme kullanır. Önceki test sonuçları görüldüğü için karşılaştırma keşif amaçlıdır.""",True)
add("""from google.colab import drive
from pathlib import Path
import torch, json, os, shutil
import tempfile
def connect():
    for path in ['/content/drive','/content/facturk_drive']:
        try:
            if not os.path.ismount(path):
                drive.mount(path,timeout_ms=300000)
            home=Path(path)/'MyDrive'
            if not home.is_dir():
                raise OSError('MyDrive görünmüyor')
            dest=home/'FACTurk_v2'
            dest.mkdir(exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=dest) as check:
                check.write(b'OK')
                check.flush()
            return dest
        except (ValueError,OSError) as exc:
            print(path, str(exc))
    raise RuntimeError('Drive yazma testi başarısız. Eğitime başlamadan bağlantıyı düzeltin.')
base=connect()
print('Kayıt yeri',base)
print('Tamamlanan turlar',list(base.glob('tur_*/tamam.json')))
assert torch.cuda.is_available(), 'GPU seçip tekrar çalıştırın'
print(torch.cuda.get_device_name(0))
import transformers
print(transformers.__version__)""")
add(''.join(old[0]['source']).split('parts = prepare(download())')[0]+"""
root=base
if not (root/'facturk.csv').exists() and Path('/content/facturk.csv').exists():
    shutil.copyfile('/content/facturk.csv',root/'facturk.csv')
parts=prepare(download())
run(parts)
train,val,test=parts
import hashlib
data_id=hashlib.sha256(json.dumps(parts,ensure_ascii=False).encode()).hexdigest()
print('Veri kimliği',data_id)""")
add(''.join(old[1]['source']).replace('"svm.joblib"','base/"svm.joblib"'))
add("""import numpy as np
from sklearn.metrics import f1_score
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from torch.utils.data import DataLoader, WeightedRandomSampler
from tqdm.auto import tqdm
import torch.nn.functional as F

def save_json(path,obj):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
    tmp.replace(path)

def batch(x):
    return tok(list(x),padding=True,truncation=True,max_length=96,return_tensors='pt').to('cuda')

@torch.no_grad()
def score(rows):
    bert.eval()
    total=0.
    probs=[]
    for x,y in DataLoader(rows,batch_size=16):
        z=bert(**batch(x)).logits
        total+=F.cross_entropy(z,y.cuda(),reduction='sum').item()
        probs.extend(z.softmax(1)[:,1].cpu().tolist())
    return total/len(rows),np.array(probs)

def tune(rows,probs):
    y=targets(rows)
    return max([(float(f1_score(y,probs>=t,average='macro')),float(t)) for t in np.arange(1,100)/100],
               key=lambda a:(a[0],-abs(a[1]-.5)))

epochs=5
history=[json.loads(f.read_text(encoding='utf8')) for f in sorted(base.glob('tur_*/tamam.json'))]
assert all(h['data']==data_id and h['epoch']==i for i,h in enumerate(history,1)), 'Veri veya kayıt sırası değişmiş. Yeni Drive klasörü seçin.'
def folder(n): return base/f'tur_{n:02d}'
def best_record(): return max(history,key=lambda h:h['f1'])
def stopped(): return bool(history) and len(history)-best_record()['epoch']>=2
torch.manual_seed(42)
source=str(folder(len(history))) if history else 'dbmdz/bert-base-turkish-cased'
tok=AutoTokenizer.from_pretrained(source)
bert=AutoModelForSequenceClassification.from_pretrained(source,num_labels=2).cuda()
optimizer=torch.optim.AdamW(bert.parameters(),lr=2e-5)
if history and len(history)<epochs and not stopped():
    optimizer.load_state_dict(torch.load(folder(len(history))/'optimizer.pt',map_location='cpu',weights_only=True))
counts=Counter(targets(train))
weights=[1/counts[y] for _,y in train]
for epoch in range(len(history)+1,epochs+1):
    if stopped(): break
    torch.manual_seed(42+epoch)
    sampler=WeightedRandomSampler(weights,len(train),replacement=True)
    loader=DataLoader(train,batch_size=8,sampler=sampler)
    bert.train()
    total=0.
    for x,y in tqdm(loader,desc=f'Tur {epoch}'):
        optimizer.zero_grad(set_to_none=True)
        logits=bert(**batch(x)).logits
        loss=F.cross_entropy(logits,y.cuda())
        total+=loss.item()*len(y)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(bert.parameters(),1.)
        optimizer.step()
    vl,pr=score(val)
    f1,t=tune(val,pr)
    record=dict(epoch=epoch,data=data_id,train_loss=total/len(train),val_loss=vl,f1=f1,threshold=t)
    dest=folder(epoch)
    dest.mkdir(exist_ok=True)
    bert.save_pretrained(dest)
    tok.save_pretrained(dest)
    torch.save(optimizer.state_dict(),dest/'optimizer.pt')
    save_json(dest/'tamam.json',record)
    history.append(record)
    print('Drive kaydı tamamlandı',record,flush=True)
    (folder(epoch-1)/'optimizer.pt').unlink(missing_ok=True)
print('En iyi tur',best_record())
del optimizer,bert
torch.cuda.empty_cache()""")
add("""import matplotlib.pyplot as plt
from sklearn.metrics import ConfusionMatrixDisplay
winner=best_record()
dest=folder(winner['epoch'])
tok=AutoTokenizer.from_pretrained(dest)
bert=AutoModelForSequenceClassification.from_pretrained(dest).cuda()
_,probs=score(test)
threshold=winner['threshold']
results={k:report(test,(probs>=t).astype(int).tolist()) for k,t in [('default',.5),('tuned',threshold)]}
print(results)
save_json(base/'rapor.json',dict(best=winner,test=results,history=history))
fig,ax=plt.subplots(1,3,figsize=(16,4))
for key in ['train_loss','val_loss']:
    ax[0].plot([h['epoch'] for h in history],[h[key] for h in history],marker='o',label=key)
ax[0].legend()
ax[0].set_xlabel('Tur')
for a,(name,result) in zip(ax[1:],results.items()):
    ConfusionMatrixDisplay(np.array(result['matrix']),display_labels=['Yanlış','Doğru']).plot(ax=a,colorbar=False)
    a.set_title(name)
fig.tight_layout()
fig.savefig(base/'grafikler.png',dpi=180)
plt.show()
print('Model:',dest,'Karar eşiği:',threshold)""")
add("""iddia='Türkiye 81 ilden oluşmaktadır.' # Burayı değiştirip bu hücreyi çalıştırın.
bert.eval()
with torch.no_grad():
    p=bert(**batch([iddia])).logits.softmax(1)[0,1].item()
print('Doğru sınıfı skoru',round(p,4),'Eşik',threshold)
print('Doğru' if p>=threshold else 'Yanlış','etiketine benziyor. Bu bir kanıt kontrolü değildir.')""")
nb['cells']=cells
(p/'FACTurk_v2_1.ipynb').write_text(json.dumps(nb,ensure_ascii=False,indent=1),encoding='utf8')
print(len(cells),'OK')
