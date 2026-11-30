# Results and Analysis

All results come from a single execution of the pipeline (seed 42). Values in square brackets are 95% bootstrap confidence intervals.

## RQ1: In-Distribution Versus Cross-Dataset Performance

Table 3 reports the pooled classical models and the two released guardrails on every test set. On the SafeGuard and SPML test splits, which share a source with most of the pooled training data, every learned classical model reached F1 between 0.97 and 1.00. In this setting simple TF-IDF models therefore match or exceed PAI-DeBERTa (0.91 and 0.99).

[TABLE tables/table3_pooled.csv | Performance of Pooled Classical Models and Released Transformer Guardrails | F1 with 95% bootstrap CI (1,000 resamples). Gandalf contains only attacks (recall reported); NotInject contains only benign prompts (false-positive rate reported). PAI-DeBERTa's developers list the jailbreak dataset among its training sources, and DS-DeBERTa was trained on the deepset training split, so those two cells are not out-of-distribution.]

High scores did not hold on every test set. Although deepset's training split is part of the pooled data (21,396 prompts in total), the pooled classical models reached only 0.53–0.69 F1 on the held-out deepset test set, probably because the much larger SafeGuard and SPML data dominate training. This is a held-out test, not a cross-dataset one; Table 4 measures true cross-dataset transfer. They had perfect or near-perfect precision but caught only 37% to 53% of the attacks. On the jailbreak set, a related but different threat, F1 was 0.63–0.80. PAI-DeBERTa, trained by its developers on more than 20 datasets, showed the same weakness on deepset (F1 0.54 [0.40, 0.67]), detecting only 37% of the attacks.

Table 4 isolates the generalization gap by training each classical model on one dataset and testing it on the other two. Mean F1 fell from 0.95–0.97 in-distribution to 0.53–0.64 across datasets, a loss of 31 to 44 percentage points (Figure 2), and some transfers were catastrophic. For example, the character-n-gram logistic regression trained on SafeGuard reached F1 of only 0.16 on deepset (Figure 3). Ranking quality declined much less, with mean cross-dataset AUC around 0.79–0.81. The models still tend to score attacks above benign prompts, but the decision threshold learned on one dataset does not transfer. A large part of the failure is therefore one of *calibration*, consistent with Akinrele and Gowda's (2026) finding that detector performance is highly threshold-sensitive.

[TABLE tables/table4_gap.csv | Generalization Gap of Classical Detectors Trained on a Single Dataset | In-distribution = trained and tested on the same source (deepset, SafeGuard or SPML); cross-dataset = mean over the two other sources. RULE has no training and therefore no gap.]

[FIG ../figures/fig2_generalisation_gap.png | Mean In-Distribution and Cross-Dataset F1 per Classical Detector | Each model was trained separately on deepset, SafeGuard and SPML and tested on all three test sets.]

[FIG ../figures/fig1_cross_dataset_heatmap.png | Cross-Dataset F1 Matrix for the Character-N-Gram Logistic Regression (C-LR) | Rows are training sources; columns are test sources.]

The transformer trained on a single small dataset is the clearest warning. DS-DeBERTa scored F1 0.99 [0.97, 1.00] on its own deepset distribution, yet it flagged 76% of the benign SafeGuard prompts and 96% of the benign jailbreak-set prompts as attacks. PAI-DeBERTa, trained on far more diverse data, was much more stable, so data diversity mattered more than architecture.

Two properties of the data explain much of the gap. First, the datasets disagree about what an "injection" is. About 39% of the deepset attacks are in German, and some of its positives are ordinary role-play requests, while SafeGuard and SPML are dominated by explicit English "override" phrasing. Second, the datasets overlap. Our leakage control removed 450 test prompts that also appeared in a training split, and without this step a detector would have been rewarded for memorization. These observations extend Fomin's (2026) finding that random-split evaluation overstates generalization from LLM-activation probes to the TF-IDF and encoder detectors that small organizations actually deploy.

**Over-defense.** On NotInject, PAI-DeBERTa flagged 43% of the harmless trigger-word prompts and DS-DeBERTa 71%. The pooled classical models flagged between 24% (W-LR) and 55% (W-NB). The RULE baseline had the lowest false-positive rate (4%) but missed half of the Gandalf attacks. No detector was both sensitive and specific across all datasets. **H1 is supported:** every learned detector lost substantial performance under dataset shift.
