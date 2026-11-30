# 3. Research Gap, Questions and Design

**Title.** Benchmark Scores Versus Real-World Robustness: Cross-Dataset Generalization, Obfuscation Evasion, and Low-Cost Hardening of Machine-Learning Prompt-Injection Detectors

**Problem statement.** Organisations protect LLM applications with cheap input-side classifiers, judging them by in-distribution accuracy. 2025–2026 evidence shows that these scores can hide three failure modes: distribution shift, meaning-preserving evasion, and over-defence. No single reproducible study measures all three on affordable detectors and then tests zero-cost mitigations.

**Objectives.** O1 quantify the cross-dataset gap; O2 quantify obfuscation evasion; O3 test whether canonicalisation and augmentation restore robustness without harming clean accuracy or raising false alarms.

**Research questions and hypotheses.**

| RQ | Question | Hypothesis | Experiment / metric |
|---|---|---|---|
| RQ1 | How large is the in-distribution vs cross-dataset gap? | H1: substantial drop for all trained models | E1; F1, AUC, gap = in-dist F1 − cross F1 |
| RQ2 | Which obfuscations evade best; are transformers more robust? | H2: character operators beat word models; char-n-gram/subword models are more robust | E2; attack success rate (ASR) with 95% bootstrap CI |
| RQ3 | Do canonicalisation and augmentation help, and at what cost? | H3: D1 fixes character operators but not semantic ones; D2 helps mainly on seen operators | E3; ASR on seen vs held-out operators; clean F1; NotInject FPR |

**Technical approach.** See README and the Methodology section of the paper. Seven detectors (RULE, W-LR, W-NB, C-LR, C-SVM, PAI-DeBERTa, DS-DeBERTa); six public datasets; leakage control (dedupe + test∩train removal); 160-prompt attack pool × 11 operators; D1 canonicalisation (NFKC, Cf strip, homoglyph map, de-spacing, base64 decode, de-leet); D2 augmentation with 5 operators (6 held out).

**Expected contributions.** (1) A reproducible, CPU-only benchmark harness; (2) joint measurement of shift, evasion and over-defence on affordable detectors; (3) evidence on which zero-cost mitigations work and which do not; (4) practical recommendations.

**Limitations (known before running).** Non-adaptive attacker (lower bound); does not test whether an LLM executes obfuscated payloads; English-dominant data; public datasets with mixed provenance; PAI-DeBERTa's training data overlaps the jailbreak test set; one random seed for sampling (bootstrap CIs are given instead).
