"""FACTurk: iddia metninden etiket tahmini. Python 3.10+, ek paket gerektirmez."""
import json
import sys
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parent
if __package__:
    from .model import NaiveBayes, TfidfSVM
    from .veri import FACTurkDataset, clean, labels
else:
    sys.path.insert(0, str(root))
    from model import NaiveBayes, TfidfSVM
    from veri import FACTurkDataset, clean, labels

prepare = FACTurkDataset.prepare


def download():
    return FACTurkDataset(root).download()


def fit(rows):
    return NaiveBayes.fit(rows).weights


def predict(model, s):
    return NaiveBayes(model).predict(s)


def report(rows,preds):
    matrix = [[0,0],[0,0]]
    for (_,y),p in zip(rows,preds,strict=True):
        matrix[y][p]+=1
    a,b = matrix[0]
    c,d = matrix[1]
    return dict(accuracy=(a+d)/len(rows),macro_f1=a/(2*a+b+c)+d/(2*d+b+c),matrix=matrix)

def run(parts, svm=False):
    train,val,test = parts
    model = NaiveBayes.fit(train)
    majority = Counter(y for _,y in train).most_common(1)[0][0]
    results = {}
    for name,rows in zip(["train","validation","test"],parts):
        print(name,Counter(labels[y] for _,y in rows))
        if name!="train":
            results[name] = {"majority":report(rows,[majority]*len(rows)),
                             "naive_bayes":report(rows,[model.predict(s) or 0 for s,_ in rows])}
    if svm:
        classifier = TfidfSVM.fit(train, val)
        results["svm_validation_macro_f1"] = classifier.scores
        results["test"]["svm"] = report(test, [classifier.predict(s) for s, _ in test])
    print(json.dumps(results,indent=2))
    model.save(root / "model.json")
    (root / "sonuclar.json").write_text(json.dumps(results, ensure_ascii=False), encoding="utf8")

def main():
    if "--dene" in sys.argv:
        model = NaiveBayes.load(root / "model.json")
        while s:=input("İddia yazın (çıkış için Enter): ").strip():
            p = model.predict(s)
            print("Bilinen kelime yok." if p is None else ["Yanlış","Doğru"][p]+" etiketine benziyor. Kanıt kontrolü yapılmadı.")
    else:
        run(FACTurkDataset(root).load(), svm="--svm" in sys.argv)

if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,KeyError) as e:
        sys.exit(f"{e}\nEğitim için FACTurk CSV dosyasını facturk.csv adıyla bu klasöre koyun. Önce eğitip sonra deneme yapın.")
