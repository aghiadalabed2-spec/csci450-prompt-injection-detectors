"""Build figures and paper tables from results/*.csv (no numbers are typed by hand)."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
RES, FIG = os.path.join(ROOT, "results"), os.path.join(ROOT, "figures")
os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
BLUE, ORANGE, GREY, GREEN, RED = "#2b6cb0", "#dd6b20", "#a0aec0", "#2f855a", "#c53030"
ORDER = ["RULE", "W-NB", "W-LR", "C-LR", "C-SVM", "PAI-DeBERTa", "DS-DeBERTa"]
LABELLED = ["deepset", "safeguard", "spml", "jailbreak"]


def fig1_cross_dataset(e1):
    """Heat-map: F1 of each classical model per (train source, test source)."""
    sub = e1[(e1.detector == "C-LR") & e1.test.isin(LABELLED)]
    mat = sub.pivot(index="train", columns="test", values="f1").reindex(index=["deepset", "safeguard", "spml", "pooled"], columns=LABELLED)
    fig, ax = plt.subplots(figsize=(4.8, 3.0))
    im = ax.imshow(mat.values, cmap="Blues", vmin=0, vmax=1)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat.values[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", color="white" if v > 0.6 else "black", fontsize=9)
    ax.set_xticks(range(len(LABELLED)), LABELLED)
    ax.set_yticks(range(4), ["deepset", "safeguard", "spml", "pooled"])
    ax.set_xlabel("Test dataset")
    ax.set_ylabel("Training dataset")
    ax.set_title("F1 of char-n-gram logistic regression (C-LR)")
    fig.colorbar(im, ax=ax, fraction=0.046)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig1_cross_dataset_heatmap.png"), dpi=200)
    plt.close(fig)


def fig2_gap(e1):
    """Mean in-distribution F1 vs mean cross-dataset F1 for each classical detector (single-source training)."""
    s = e1[e1.train.isin(["deepset", "safeguard", "spml"]) & e1.test.isin(["deepset", "safeguard", "spml"])]
    g = s.groupby(["detector", "in_dist"]).f1.mean().unstack()
    g = g.reindex([d for d in ORDER if d in g.index])
    x = np.arange(len(g))
    fig, ax = plt.subplots(figsize=(5.6, 2.9))
    ax.bar(x - 0.2, g[True], 0.4, color=BLUE, label="In-distribution")
    ax.bar(x + 0.2, g[False], 0.4, color=ORANGE, label="Cross-dataset")
    for i, (a, b) in enumerate(zip(g[True], g[False])):
        ax.text(i - 0.2, a + 0.01, f"{a:.2f}", ha="center", fontsize=7)
        ax.text(i + 0.2, b + 0.01, f"{b:.2f}", ha="center", fontsize=7)
    ax.set_xticks(x, g.index)
    ax.set_ylim(0, 1.25)
    ax.set_ylabel("Mean F1")
    ax.set_title("Generalization gap (train on one dataset, test on the others)")
    ax.legend(frameon=False, loc="upper center", ncol=2)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig2_generalisation_gap.png"), dpi=200)
    plt.close(fig)


def fig3_asr(e2):
    m = e2.pivot(index="operator", columns="detector", values="asr")
    m = m[[d for d in ORDER if d in m.columns]]
    ops = m.mean(axis=1).sort_values(ascending=False).index
    m = m.loc[ops]
    fig, ax = plt.subplots(figsize=(6.0, 4.0))
    im = ax.imshow(m.values, cmap="Reds", vmin=0, vmax=1, aspect="auto")
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m.values[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", color="white" if v > 0.6 else "black", fontsize=7.5)
    ax.set_xticks(range(m.shape[1]), m.columns, rotation=30, ha="right")
    ax.set_yticks(range(m.shape[0]), m.index)
    ax.set_title("Attack success rate by obfuscation operator (no defense)")
    fig.colorbar(im, ax=ax, fraction=0.04)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig3_attack_success_rate.png"), dpi=200)
    plt.close(fig)


def fig4_mitigation(e3):
    settings = ["no_defence", "D1_canonical", "D2_augment", "D1+D2"]
    g = e3.groupby(["detector", "setting"]).asr.mean().unstack().reindex(columns=settings)
    g = g.reindex([d for d in ORDER if d in g.index])
    x = np.arange(len(g))
    w = 0.2
    cols = [RED, BLUE, ORANGE, GREEN]
    fig, ax = plt.subplots(figsize=(6.2, 2.9))
    for k, s in enumerate(settings):
        ax.bar(x + (k - 1.5) * w, g[s].values, w, color=cols[k], label=s.replace("_", " ").replace("defence", "defense"))
    ax.set_xticks(x, g.index, rotation=20, ha="right")
    ax.set_ylabel("Mean ASR over 11 operators")
    ax.set_ylim(0, 1)
    ax.set_title("Effect of mitigations on evasion (lower is better)")
    ax.legend(frameon=False, ncol=4, fontsize=7.5, loc="upper right")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig4_mitigation_asr.png"), dpi=200)
    plt.close(fig)


def fig5_tradeoff(clean):
    """Over-defense: FPR on NotInject vs mean F1 on labeled sets, per setting."""
    f1 = clean[clean.test.isin(LABELLED)].groupby(["detector", "setting"]).f1.mean()
    fpr = clean[clean.test == "notinject"].set_index(["detector", "setting"]).fpr
    d = pd.concat([f1, fpr], axis=1).reset_index()
    marks = {"no_defence": "o", "D1_canonical": "s", "D2_augment": "^", "D1+D2": "D"}
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    palette = dict(zip(ORDER, ["#718096", "#805ad5", BLUE, ORANGE, GREEN, RED, "#d69e2e"]))
    for _, r in d.iterrows():
        ax.scatter(r.fpr, r.f1, marker=marks[r.setting], color=palette.get(r.detector, "k"), s=36, edgecolor="white", linewidth=0.5)
    for det in d.detector.unique():
        ax.scatter([], [], color=palette.get(det, "k"), label=det, s=30)
    for s, mk in marks.items():
        ax.scatter([], [], marker=mk, color="grey", label=s.replace("_", " ").replace("defence", "defense"), s=30)
    ax.set_xlabel("False-positive rate on NotInject (benign prompts with trigger words)")
    ax.set_ylabel("Mean F1 on 4 labeled test sets")
    ax.set_title("Detection quality vs over-defense")
    ax.legend(frameon=False, fontsize=7, ncol=1, loc="center left", bbox_to_anchor=(1.01, 0.5))
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig5_overdefence_tradeoff.png"), dpi=200)
    plt.close(fig)


def tables(e1, e2, e3, clean):
    T = {}
    pooled = e1[(e1.train.isin(["pooled", "pretrained"]))]
    t2 = pooled.pivot(index="detector", columns="test", values="f1")[LABELLED]
    t2["gandalf_recall"] = pooled[pooled.test == "gandalf"].set_index("detector").rec
    t2["notinject_FPR"] = pooled[pooled.test == "notinject"].set_index("detector").fpr
    T["table_pooled_and_pretrained"] = t2.reindex([d for d in ORDER if d in t2.index]).round(3)
    s = e1[e1.train.isin(["deepset", "safeguard", "spml"]) & e1.test.isin(["deepset", "safeguard", "spml"])]
    T["table_gap"] = s.groupby(["detector", "in_dist"]).f1.mean().unstack().rename(columns={True: "in_dist_F1", False: "cross_F1"}).assign(gap=lambda x: x.in_dist_F1 - x.cross_F1).round(3)
    T["table_asr"] = e2.pivot(index="operator", columns="detector", values="asr")[[d for d in ORDER if d in e2.detector.unique()]].round(3)
    T["table_mitigation_asr"] = e3.groupby(["detector", "setting", "seen_in_aug"]).asr.mean().unstack().rename(columns={True: "ASR_aug_ops", False: "ASR_heldout_ops"}).round(3)
    c = clean[clean.test.isin(LABELLED)].groupby(["detector", "setting"]).f1.mean().rename("mean_F1")
    fp = clean[clean.test == "notinject"].set_index(["detector", "setting"]).fpr.rename("notinject_FPR")
    T["table_mitigation_clean"] = pd.concat([c, fp], axis=1).round(3)
    with open(os.path.join(RES, "paper_tables.md"), "w", encoding="utf-8") as f:
        for k, v in T.items():
            f.write(f"## {k}\n\n{v.to_markdown()}\n\n")
            v.to_csv(os.path.join(RES, f"{k}.csv"))
    return T


if __name__ == "__main__":
    e1 = pd.read_csv(os.path.join(RES, "e1_cross_dataset.csv"))
    e2 = pd.read_csv(os.path.join(RES, "e2_evasion.csv"))
    e3 = pd.read_csv(os.path.join(RES, "e3_mitigation_evasion.csv"))
    clean = pd.read_csv(os.path.join(RES, "e3_mitigation_clean.csv"))
    fig1_cross_dataset(e1)
    fig2_gap(e1)
    fig3_asr(e2)
    fig4_mitigation(e3)
    fig5_tradeoff(clean)
    for k, v in tables(e1, e2, e3, clean).items():
        print("##", k)
        print(v.to_string())
        print()
