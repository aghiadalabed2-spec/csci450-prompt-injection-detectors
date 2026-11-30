"""Control experiment for E2: apply the same 11 operators to BENIGN prompts.

A low attack-success rate can mean two different things: the detector really
understands the obfuscated attack, or it flags *any* unusual-looking text. To
tell these apart, we measure the false-positive rate (FPR) on obfuscated benign
prompts, with and without D1 canonicalisation. Output: results/e2b_benign_control.csv
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from canonical import canonicalize  # noqa: E402
from data import TRAIN_SOURCES, load_all  # noqa: E402
from detectors import classical_detectors, transformer_detectors  # noqa: E402
from obfuscate import OPERATORS  # noqa: E402

SEED = 42
PER_SOURCE = 10   # benign prompts per source (4 sources -> 40), CPU budget
OUT = os.path.join(os.path.dirname(__file__), "..", "results")


def main():
    df = load_all()
    tr = df[(df.split == "train") & df.source.isin(TRAIN_SOURCES)]
    ben = pd.concat([df[(df.source == s) & (df.split == "test") & (df.label == 0)].sample(PER_SOURCE, random_state=SEED)
                     for s in ["deepset", "safeguard", "spml", "jailbreak"]], ignore_index=True)
    texts = ben.text.tolist()
    variants = {"original": texts, **{op: [fn(t, seed=SEED) for t in texts] for op, fn in OPERATORS.items()}}
    dets = []
    for d in classical_detectors():
        d.fit(tr.text, tr.label)
        dets.append(d)
    dets += transformer_detectors()
    rows = []
    for d in dets:
        for op, X in variants.items():
            for setting, T in [("no_defence", X), ("D1_canonical_inference", [canonicalize(t) for t in X])]:
                rows.append({"detector": d.name, "operator": op, "setting": setting, "n": len(T),
                             "fpr": float(np.mean(d.predict(T)))})
        print(d.name, "done", flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "e2b_benign_control.csv"), index=False)


if __name__ == "__main__":
    main()
