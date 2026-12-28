import json
import math
from collections import Counter
from pathlib import Path

if __package__:
    from .veri import clean
else:
    from veri import clean


class NaiveBayes:
    def __init__(self, weights):
        self.weights = weights

    @classmethod
    def fit(cls, rows):
        counts = [Counter(), Counter()]
        for text, label in rows:
            counts[label].update(clean(text).split())
        vocab = set(counts[0]) | set(counts[1])
        totals = [sum(c.values()) + len(vocab) for c in counts]
        return cls({
            w: math.log((counts[1][w] + 1) * totals[0] /
                        ((counts[0][w] + 1) * totals[1]))
            for w in vocab
        })

    def predict(self, text):
        scores = [self.weights[t] for t in clean(text).split() if t in self.weights]
        return int(sum(scores) > 0) if scores else None

    def save(self, path):
        Path(path).write_text(json.dumps(self.weights, ensure_ascii=False), encoding="utf8")

    @classmethod
    def load(cls, path):
        return cls(json.loads(Path(path).read_text(encoding="utf8")))


class TfidfSVM:
    """V4 ile aynı doğrulama kümesinde C seçimi."""

    def __init__(self, pipeline, scores):
        self.pipeline = pipeline
        self.scores = scores

    @classmethod
    def fit(cls, train, validation):
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics import f1_score
        from sklearn.pipeline import make_pipeline
        from sklearn.svm import LinearSVC

        texts, labels = zip(*train)
        val_texts, val_labels = zip(*validation)
        scores = {}
        best = None
        for c in (0.1, 1, 10):
            pipeline = make_pipeline(
                TfidfVectorizer(preprocessor=clean, ngram_range=(1, 2), min_df=2),
                LinearSVC(C=c, class_weight="balanced", random_state=42),
            )
            pipeline.fit(texts, labels)
            score = f1_score(val_labels, pipeline.predict(val_texts), average="macro")
            if not scores or score > max(scores.values()):
                best = pipeline
            scores[c] = float(score)
        return cls(best, scores)

    def predict(self, text):
        return int(self.pipeline.predict([text])[0])
