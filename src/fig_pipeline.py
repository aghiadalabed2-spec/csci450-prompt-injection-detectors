"""Draw the conceptual pipeline diagram (Figure 1). Contains no experimental numbers."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = os.path.join(os.path.dirname(__file__), "..", "figures", "fig0_pipeline.png")
fig, ax = plt.subplots(figsize=(7.5, 3.3)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 4.4)
def box(x, y, w, h, t, c):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=c, ec="#2d3748", lw=0.8))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=7.5)
def arr(x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", lw=0.9, color="#2d3748"))
box(0.1, 2.9, 2.0, 1.3, "6 public datasets\n(deepset, SafeGuard, SPML,\njailbreak, Gandalf, NotInject)", "#ebf4ff")
box(0.1, 1.0, 2.0, 1.4, "Leakage control\nnormalize + dedupe\nremove test ∩ train\ncap 400 per test set", "#ebf4ff")
arr(1.1, 2.9, 1.1, 2.45)
box(2.7, 2.9, 2.2, 1.3, "Detectors\nRULE, W-LR, W-NB,\nC-LR, C-SVM (trained)\nPAI-/DS-DeBERTa (released)", "#fefcbf")
arr(2.15, 1.7, 2.7, 3.3)
box(5.5, 3.1, 2.0, 1.0, "E1  Cross-dataset\ntrain A → test B\nF1, AUC, gap", "#c6f6d5")
box(5.5, 1.75, 2.0, 1.0, "E2  Evasion\n160 attacks × 11\noperators → ASR", "#fed7d7")
box(5.5, 0.4, 2.0, 1.0, "E3  Mitigation\nD1 canonicalize\nD2 augment, D1+D2", "#e9d8fd")
for y in [3.6, 2.25, 0.9]: arr(4.95, 3.55, 5.5, y)
box(8.1, 1.6, 1.8, 1.4, "Outputs\nCSV results, bootstrap\n95% CIs, figures,\nrecommendations", "#edf2f7")
for y in [3.6, 2.25, 0.9]: arr(7.55, y, 8.1, 2.3)
fig.tight_layout(); fig.savefig(OUT, dpi=200)
