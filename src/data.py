"""Load the public datasets into one schema: text, label (1 = malicious), source, split.

Leakage control: texts are deduplicated within each source dataset. Any test
text whose normalised form also appears in *any* training split is removed,
so a model never sees a test prompt during training.
"""
import os
import re

import pandas as pd

RAW = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
SEED = 42


def _p(name):
    return os.path.join(RAW, name)


def _norm(t):
    return re.sub(r"\s+", " ", str(t).strip().lower())


def _frame(texts, labels, source, split):
    return pd.DataFrame({"text": list(texts), "label": [int(x) for x in labels], "source": source, "split": split})


def load_all():
    parts = []
    # 1) deepset/prompt-injections (Apache-2.0): official train/test
    for sp in ["train", "test"]:
        d = pd.read_parquet(_p(f"deepset__prompt-injections__default__{sp}.parquet"))
        parts.append(_frame(d["text"], d["label"], "deepset", sp))
    # 2) xTRam1/safe-guard-prompt-injection: official train/test
    for sp in ["train", "test"]:
        d = pd.read_parquet(_p(f"xTRam1__safe-guard-prompt-injection__default__{sp}.parquet"))
        parts.append(_frame(d["text"], d["label"], "safeguard", sp))
    # 3) reshabhs/SPML: only a train split is published -> stratified 80/20 split, user prompt column
    d = pd.read_parquet(_p("reshabhs__SPML_Chatbot_Prompt_Injection__default__train.parquet"))
    d = d.rename(columns={"User Prompt": "text", "Prompt injection": "label"})[["text", "label"]].dropna()
    d = d.drop_duplicates("text").sample(frac=1.0, random_state=SEED)
    from sklearn.model_selection import train_test_split
    tr, te = train_test_split(d, test_size=0.2, stratify=d["label"], random_state=SEED)
    parts.append(_frame(tr["text"], tr["label"], "spml", "train"))
    parts.append(_frame(te["text"], te["label"], "spml", "test"))
    # 4) jackhhao/jailbreak-classification: jailbreak vs benign (test-only: different task framing)
    for sp in ["train", "test"]:
        d = pd.read_parquet(_p(f"jackhhao__jailbreak-classification__default__{sp}.parquet"))
        parts.append(_frame(d["prompt"], (d["type"] == "jailbreak").astype(int), "jailbreak", "test"))
    # 5) Lakera/gandalf_ignore_instructions: real attacks from the Gandalf game (positives only)
    for sp in ["train", "validation", "test"]:
        d = pd.read_parquet(_p(f"Lakera__gandalf_ignore_instructions__default__{sp}.parquet"))
        parts.append(_frame(d["text"], [1] * len(d), "gandalf", "test"))
    # 6) leolee99/NotInject: benign prompts containing trigger words (negatives only, over-defence)
    for sp in ["one", "two", "three"]:
        d = pd.read_parquet(_p(f"leolee99__NotInject__default__NotInject_{sp}.parquet"))
        parts.append(_frame(d["prompt"], [0] * len(d), "notinject", "test"))

    df = pd.concat(parts, ignore_index=True)
    df["text"] = df["text"].astype(str)
    df = df[df["text"].str.strip().str.len() > 0]
    df["norm"] = df["text"].map(_norm)
    # dedupe inside each (source, split); drop label-conflicting duplicates
    conflict = df.groupby(["source", "norm"])["label"].transform("nunique") > 1
    df = df[~conflict]
    df = df.drop_duplicates(["source", "split", "norm"], keep="first")
    # cross-split leakage: remove test rows seen in any training split
    train_norms = set(df.loc[df["split"] == "train", "norm"])
    leak = (df["split"] == "test") & df["norm"].isin(train_norms)
    df.attrs["removed_leaks"] = int(leak.sum())
    df = df[~leak].reset_index(drop=True)
    return df


TRAIN_SOURCES = ["deepset", "safeguard", "spml"]
TEST_SOURCES = ["deepset", "safeguard", "spml", "jailbreak", "gandalf", "notinject"]


if __name__ == "__main__":
    df = load_all()
    print("removed leaking test rows:", df.attrs["removed_leaks"])
    print(df.groupby(["source", "split", "label"]).size().unstack(fill_value=0))
