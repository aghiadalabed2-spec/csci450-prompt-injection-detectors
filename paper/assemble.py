"""Create print-ready table CSVs from results/ and assemble paper.md from its parts.

Every number that appears in a table is read from results/*.csv here, so tables cannot
drift from the experiment outputs.
"""
import json
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
TAB = os.path.join(HERE, "tables")
ORDER = ["RULE", "W-NB", "W-LR", "C-LR", "C-SVM", "PAI-DeBERTa", "DS-DeBERTa"]
LABELLED = ["deepset", "safeguard", "spml", "jailbreak"]
NICE = {"deepset": "deepset", "safeguard": "SafeGuard", "spml": "SPML", "jailbreak": "Jailbreak",
        "gandalf": "Gandalf", "notinject": "NotInject", "pooled": "Pooled"}


def f(x, d=2):
    return "–" if pd.isna(x) else f"{x:.{d}f}"


def main():
    meta = json.load(open(os.path.join(RES, "run_meta.json")))
    full = pd.read_csv(os.path.join(RES, "dataset_stats_full.csv"))
    used = pd.read_csv(os.path.join(RES, "test_sets_used.csv"))
    e1 = pd.read_csv(os.path.join(RES, "e1_cross_dataset.csv"))
    ci = pd.read_csv(os.path.join(RES, "e1_f1_ci.csv"))
    e2 = pd.read_csv(os.path.join(RES, "e2_evasion.csv"))
    e3 = pd.read_csv(os.path.join(RES, "e3_mitigation_evasion.csv"))
    clean = pd.read_csv(os.path.join(RES, "e3_mitigation_clean.csv"))

    # Table 2: datasets
    role = {"deepset": "Train + test", "safeguard": "Train + test", "spml": "Train + test (80/20 split)",
            "jailbreak": "Test only (jailbreak vs benign)", "gandalf": "Test only (attacks)", "notinject": "Test only (benign, trigger words)"}
    rows = []
    for _, r in used.iterrows():
        tr = full[(full.source == r.source) & (full.split == "train")]
        ntr = int(tr[["0", "1"]].sum(axis=1).sum()) if len(tr) else 0
        rows.append([NICE[r.source], role[r.source], f"{ntr:,}" if ntr else "–", f"{int(r.n):,}", f"{int(r.malicious):,}", f"{int(r.benign):,}"])
    pd.DataFrame(rows, columns=["Dataset", "Role", "Train rows", "Test rows used", "Malicious", "Benign"]).to_csv(os.path.join(TAB, "table2_datasets.csv"), index=False)

    # Table 3: pooled + pretrained on all test sets, F1 with 95% CI
    rows = []
    sub = e1[e1.train.isin(["pooled", "pretrained"])]
    for d in ORDER:
        s = sub[sub.detector == d].set_index("test")
        if s.empty:
            continue
        row = [d, "Pooled" if d not in ("PAI-DeBERTa", "DS-DeBERTa") else "Released"]
        for t in LABELLED:
            c = ci[(ci.detector == d) & (ci.test == t)].iloc[0]
            row.append(f"{c.f1:.2f} [{c.f1_lo:.2f}, {c.f1_hi:.2f}]")
        row += [f(s.loc["gandalf", "rec"]), f(s.loc["notinject", "fpr"])]
        rows.append(row)
    pd.DataFrame(rows, columns=["Detector", "Training", "deepset F1", "SafeGuard F1", "SPML F1", "Jailbreak F1", "Gandalf recall", "NotInject FPR"]).to_csv(os.path.join(TAB, "table3_pooled.csv"), index=False)

    # Table 4: generalisation gap (single-source training)
    s = e1[e1.train.isin(["deepset", "safeguard", "spml"]) & e1.test.isin(["deepset", "safeguard", "spml"])]
    g = s.groupby(["detector", "in_dist"]).agg(f1=("f1", "mean"), auc=("auc", "mean")).unstack()
    rows = []
    for d in [x for x in ORDER if x in g.index]:
        a, b = g.loc[d, ("f1", True)], g.loc[d, ("f1", False)]
        rows.append([d, f(a), f(b), f(a - b), f(g.loc[d, ("auc", True)]), f(g.loc[d, ("auc", False)])])
    pd.DataFrame(rows, columns=["Detector", "In-dist. F1", "Cross-dataset F1", "Gap (F1)", "In-dist. AUC", "Cross-dataset AUC"]).to_csv(os.path.join(TAB, "table4_gap.csv"), index=False)

    # Table 5: ASR per operator
    m = e2.pivot(index="operator", columns="detector", values="asr")
    m = m[[d for d in ORDER if d in m.columns]]
    m = m.loc[m.mean(axis=1).sort_values(ascending=False).index]
    t5 = m.map(lambda v: f(v)).reset_index().rename(columns={"operator": "Operator"})
    base = e2.drop_duplicates("detector").set_index("detector")
    t5.loc[len(t5)] = ["Clean recall (pool)"] + [f(base.loc[d, "recall_clean"]) for d in m.columns]
    t5.loc[len(t5)] = ["Mean ASR"] + [f(m[d].mean()) for d in m.columns]
    t5.to_csv(os.path.join(TAB, "table5_asr.csv"), index=False)

    # Table 6: mitigation summary
    rows = []
    settings = ["no_defence", "D1_canonical", "D2_augment", "D1+D2"]
    label = {"no_defence": "None", "D1_canonical": "D1 canonicalize", "D2_augment": "D2 augment", "D1+D2": "D1 + D2"}
    for d in ORDER:
        for st in settings:
            ev = e3[(e3.detector == d) & (e3.setting == st)]
            cl = clean[(clean.detector == d) & (clean.setting == st)]
            if ev.empty or cl.empty:
                continue
            rows.append([d, label[st], f(ev[ev.seen_in_aug].asr.mean()), f(ev[~ev.seen_in_aug].asr.mean()), f(ev.asr.mean()),
                         f(cl[cl.test.isin(LABELLED)].f1.mean()), f(cl[cl.test == "notinject"].fpr.iloc[0])])
    pd.DataFrame(rows, columns=["Detector", "Defence", "ASR: 5 aug. ops", "ASR: 6 held-out ops", "ASR: all 11", "Mean clean F1", "NotInject FPR"]).to_csv(os.path.join(TAB, "table6_mitigation.csv"), index=False)

    # assemble
    p1 = open(os.path.join(HERE, "paper_part1.md"), encoding="utf-8").read()
    p2 = "\n".join(open(os.path.join(HERE, n), encoding="utf-8").read() for n in ["paper_part2_e1.md", "paper_part2_e2e3.md", "paper_part2_end.md"])
    ctrl = os.path.join(HERE, "control_e2.md")
    p2 = p2.replace("%%CONTROL_E2%%", open(ctrl, encoding="utf-8").read().strip() if os.path.exists(ctrl) else "")
    refs = open(os.path.join(HERE, "paper_refs.md"), encoding="utf-8").read()
    abstract = open(os.path.join(HERE, "abstract.md"), encoding="utf-8").read().strip()
    auth = os.path.join(HERE, "authors.md")  # names/IDs kept out of the public repo
    if not os.path.exists(auth):
        auth = os.path.join(HERE, "authors.example.md")
    p1 = p1.replace("%%AUTHORS%%\n", open(auth, encoding="utf-8").read())
    p1 = p1.replace("%%ABSTRACT%%", abstract)
    p1 = p1.replace("%%LEAKS%%", f"{meta['removed_leaks']:,}")
    p1 = p1.replace("%%POOLED%%", f"{meta['train_sizes']['pooled']:,}")
    p1 = p1.replace("%%DATATABLE%%", "[TABLE tables/table2_datasets.csv | Datasets Used in the Experiments | Counts are after deduplication and leakage removal. Test sets were capped at 400 rows by stratified sampling (seed 42). Training rows are the full training splits.]")
    open(os.path.join(HERE, "paper.md"), "w", encoding="utf-8").write(p1 + "\n" + p2 + "\n" + refs)
    print("assembled paper.md")


if __name__ == "__main__":
    main()
