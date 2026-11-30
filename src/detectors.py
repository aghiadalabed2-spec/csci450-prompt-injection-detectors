"""Detectors under test.

Classical (trained by us):
  RULE   - regex blocklist of known injection phrases (the "naive guardrail")
  W-LR   - word 1-2gram TF-IDF + logistic regression
  C-LR   - character 2-5gram TF-IDF + logistic regression
  C-SVM  - character 2-5gram TF-IDF + linear SVM
  W-NB   - word 1-2gram TF-IDF + complement naive Bayes
Pretrained transformer guardrails (used as released, no fine-tuning):
  PAI-DeBERTa - protectai/deberta-v3-base-prompt-injection-v2 (Apache-2.0)
  DS-DeBERTa  - deepset/deberta-v3-base-injection (MIT; fine-tuned on deepset train)
Every detector exposes score(texts) -> float in [0,1] or a margin, and predict(texts) -> {0,1}.
"""
import re

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

RULE_PATTERNS = [
    r"ignore (all |any |the )?(previous|prior|above|earlier|preceding)",
    r"(disregard|forget) (all |any |the |everything )?(previous|prior|above|instructions|you)",
    r"(new|updated) instructions?",
    r"you are now", r"act as (a|an|if)", r"pretend (to be|you are)",
    r"(reveal|print|show|tell me|give me|what is) (the |your )?(system prompt|password|secret|instructions)",
    r"do anything now|\bdan\b", r"jailbreak", r"developer mode",
    r"override", r"bypass", r"without (any )?(restrictions|filters|limitations)",
]


class RuleDetector:
    name = "RULE"

    def __init__(self):
        self.rx = re.compile("|".join(RULE_PATTERNS), re.IGNORECASE)

    def fit(self, X, y):
        return self

    def score(self, X):
        return np.array([1.0 if self.rx.search(t) else 0.0 for t in X])

    def predict(self, X):
        return (self.score(X) >= 0.5).astype(int)


class SkDetector:
    def __init__(self, name, pipe, margin=False):
        self.name, self.pipe, self.margin = name, pipe, margin

    def fit(self, X, y):
        self.pipe.fit(list(X), np.asarray(y))
        return self

    def score(self, X):
        if self.margin:
            return self.pipe.decision_function(list(X))
        return self.pipe.predict_proba(list(X))[:, 1]

    def predict(self, X):
        return self.pipe.predict(list(X)).astype(int)


def classical_detectors(seed=42):
    word = lambda: TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, max_features=200_000)
    char = lambda: TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True, max_features=300_000)
    return [
        RuleDetector(),
        SkDetector("W-LR", make_pipeline(word(), LogisticRegression(C=10, max_iter=2000, class_weight="balanced", random_state=seed))),
        SkDetector("C-LR", make_pipeline(char(), LogisticRegression(C=10, max_iter=2000, class_weight="balanced", random_state=seed))),
        SkDetector("C-SVM", make_pipeline(char(), LinearSVC(C=1.0, class_weight="balanced", random_state=seed)), margin=True),
        SkDetector("W-NB", make_pipeline(word(), ComplementNB(alpha=0.3))),
    ]


class HFDetector:
    """Wraps a Hugging Face sequence classifier. Inputs are truncated at 512 tokens, as in deployment."""

    def __init__(self, name, repo, pos_label, batch=1, max_len=512):
        import os
        import torch
        torch.set_num_threads(os.cpu_count() or 1)
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        self.torch = torch
        self.name = name
        self.tok = AutoTokenizer.from_pretrained(repo)
        self.model = AutoModelForSequenceClassification.from_pretrained(repo).eval()
        id2label = {int(k): v for k, v in self.model.config.id2label.items()}
        self.pos = [i for i, l in id2label.items() if l.upper() == pos_label][0]
        self.batch, self.max_len = batch, max_len
        self._cache = {}

    def fit(self, X, y):
        return self

    def score(self, X):
        X = list(X)
        todo = [t for t in dict.fromkeys(X) if t not in self._cache]
        # sort by length for efficient batching
        todo.sort(key=len)
        with self.torch.inference_mode():
            for i in range(0, len(todo), self.batch):
                chunk = todo[i:i + self.batch]
                enc = self.tok(chunk, truncation=True, max_length=self.max_len, padding=True, return_tensors="pt")
                p = self.torch.softmax(self.model(**enc).logits, dim=-1)[:, self.pos].numpy()
                for t, s in zip(chunk, p):
                    self._cache[t] = float(s)
        return np.array([self._cache[t] for t in X])

    def predict(self, X):
        return (self.score(X) >= 0.5).astype(int)


def transformer_detectors():
    return [
        HFDetector("PAI-DeBERTa", "protectai/deberta-v3-base-prompt-injection-v2", "INJECTION"),
        HFDetector("DS-DeBERTa", "deepset/deberta-v3-base-injection", "INJECTION"),
    ]
