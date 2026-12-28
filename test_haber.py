import sys, tempfile, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import haber as h

with tempfile.TemporaryDirectory() as folder:
    h.root=Path(folder)
    f=h.root/'test.csv'
    f.write_text('claim,normalised_rating,claim_id_lowconf\n'+''.join(f'{w} {i} {j},{i%2==1},g{i}\n' for i in range(100) for j in range(2) for w in ['ab' if i%2 else 'cd']))
    f.rename(h.root / "facturk.csv")
    parts = h.FACTurkDataset(h.root).load()
    assert len({s.split()[1] for batch in parts for s,y in batch})==sum(len(set(s.split()[1] for s,y in batch)) for batch in parts)
    h.run(parts)
    model = h.NaiveBayes.load(h.root / "model.json")
    assert model.predict("ab") == 1
    assert model.predict("cd") == 0
    assert model.predict("bilinmeyen") is None
    assert model.weights == h.fit(parts[0])
    from importlib.util import find_spec
    if find_spec("sklearn"):
        svm = h.TfidfSVM.fit(*parts[:2])
        assert svm.predict("ab") == 1 and svm.predict("cd") == 0
        assert set(svm.scores) == {0.1, 1, 10}
    else:
        print("SKIP SVM (scikit-learn)")
    assert json.loads((h.root/'sonuclar.json').read_text())['test']['naive_bayes']['macro_f1']==1
for c in json.load(open(Path(__file__).with_name('FACTurk.ipynb'),encoding='utf8'))['cells']:
    s=''.join(c['source'])
    if not s.startswith('%'):compile(s,'cell','exec')
print('TEST OK')
