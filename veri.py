import csv
import json
import random
import re
import urllib.request
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

labels = ("false", "true")


def clean(s):
    return " ".join(re.findall(r"\w+", re.sub(r"https?://\S+", " ", s.translate(str.maketrans("Iİ","ıi")).lower())))


class FACTurkDataset:
    def __init__(self, directory):
        self.directory = Path(directory)

    def load(self):
        return self.prepare(self.download())

    def download(self):
        file = self.directory / "facturk.csv"
        if file.exists():
            return file
        repo = "ealtuncu/FACTurk"
        with urllib.request.urlopen("https://huggingface.co/api/datasets/"+repo, timeout=30) as src:
            meta = json.load(src)
        for item in meta["siblings"]:
            name = item["rfilename"]
            if not name.lower().endswith(".csv"):
                continue
            url = f"https://huggingface.co/datasets/{repo}/resolve/{meta['sha']}/{quote(name)}"
            with urllib.request.urlopen(url, timeout=120) as src:
                data = src.read()
            if all(key in data[:2048].lower() for key in (b"claim", b"normalised_rating", b"claim_id_lowconf")):
                file.write_bytes(data)
                (self.directory/"kaynak.txt").write_text(url, encoding="utf8")
                return file
        raise ValueError("FACTurk ana CSV dosyası bulunamadı. Dosyayı facturk.csv adıyla kaydedin.")

    @staticmethod
    def prepare(file):
        csv.field_size_limit(10_000_000)
        groups = defaultdict(list)
        parent = {}
        def find(x):
            parent.setdefault(x,x)
            while x != parent[x]:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        records = []
        with file.open(encoding="utf-8-sig",newline="") as f:
            for r in csv.DictReader(f):
                y = (r["normalised_rating"] or "").strip().lower()
                s = (r["claim"] or "").strip()
                key = clean(s)
                if not key or y not in labels:
                    continue
                group = (r["claim_id_lowconf"] or "").strip()
                if group.lower() not in ("","nan","null","none"):
                    parent[find("g:"+group)] = find(key)
                records.append((key,s,labels.index(y)))
        unique = defaultdict(dict)
        for key,s,y in records:
            unique[key][y] = s
        for key,items in unique.items():
            if len(items)==1:
                y,s = next(iter(items.items()))
                groups[find(key)].append((s,y))
        # Aynı iddia kümesinin tamamı tek bölüme atanır.
        blocks = list(groups.values())
        rng = random.Random(42)
        for _ in range(100):
            rng.shuffle(blocks)
            a,b = int(len(blocks)*.7),int(len(blocks)*.85)
            parts = [[row for block in batch for row in block] for batch in (blocks[:a],blocks[a:b],blocks[b:])]
            if all(len(set(y for _,y in part))==2 for part in parts):
                return parts
        raise ValueError("İki sınıfı içeren üç bölüm oluşturulamadı. CSV başlıklarını ve etiketleri kontrol edin.")

