[TITLEPAGE]
Benchmark Scores Versus Real-World Robustness: Cross-Dataset Generalization, Obfuscation Evasion, and Low-Cost Hardening of Machine-Learning Prompt-Injection Detectors
%%AUTHORS%%
Department of Computer Science and Engineering, School of Engineering, American University of Ras Al Khaimah
CSCI 450: Information Security and Privacy
Dr. Zubaidah Alhazza
December 1, 2026
[/TITLEPAGE]
[PAGEBREAK]
# Abstract

%%ABSTRACT%%

[NOINDENT]*Keywords:* prompt injection, large language model security, guardrails, adversarial machine learning, distribution shift, obfuscation, input canonicalization

[PAGEBREAK]
# Benchmark Scores Versus Real-World Robustness of Prompt-Injection Detectors

# Introduction

Large language models (LLMs) now sit inside email clients, chatbots, coding assistants, and autonomous agents that browse the web and call tools. An LLM receives instructions and data in the same text channel and cannot reliably tell them apart (Zverev et al., 2025). An attacker who can place text in that channel, directly or by hiding it in a web page, document, or email that the model later reads, can override the developer's instructions. This *prompt injection* attack was first described for GPT-3 by Perez and Ribeiro (2022) and extended to *indirect* injection through retrieved content by Greshake et al. (2023). The OWASP Foundation (2025) ranks prompt injection as the number-one risk (LLM01) for LLM applications, and the U.S. National Institute of Standards and Technology lists it as a core attack class against generative AI (Vassilev et al., 2025).

Its consequences now go beyond embarrassing chatbot replies: injected instructions can make agents leak private data or take harmful actions. InjecAgent found that a ReAct-prompted GPT-4 agent was vulnerable in 24% of test cases (Zhan et al., 2024), and Agent Security Bench reported an average attack success rate as high as 84.30% for its strongest attack (Zhang et al., 2025). Defenses that change the model itself, such as structured queries (Chen, Piet, et al., 2025), preference optimization (Chen, Zharmagambetov, et al., 2025), and the instruction hierarchy (Wallace et al., 2024), are promising but require access to model training, which organizations calling a third-party API do not have. For them the most practical defense is an **input-side detector**: a classifier, often called a *guardrail*, that inspects each prompt or retrieved document and blocks it if it looks like an injection. Examples include ProtectAI's open DeBERTa detector, Meta's Prompt Guard, and Azure Prompt Shield.

Detectors, however, are usually judged on a held-out split of their own training dataset, and recent work suggests these scores are optimistic. Fomin (2026) showed that standard cross-validation overstates the area under the curve (AUC) of malicious-prompt classifiers by 8.0 to 16.5 points compared with leave-one-dataset-out testing. Hackett et al. (2025) evaded six commercial and open guardrails with simple character manipulations, sometimes reaching 100% evasion. Li and Liu (2024) showed that guard models raise false alarms on harmless prompts that merely contain words such as "ignore". Each study examines one failure mode on different detectors, so a practitioner choosing a cheap detector still lacks a single, reproducible picture of all three stresses and of whether inexpensive fixes help.

This paper addresses that gap with a controlled, reproducible experiment on public data. We evaluate seven detectors, from a regular-expression blocklist and four classical classifiers that we train to two released transformer guardrails, on six datasets and against eleven meaning-preserving obfuscation operators. We then test two low-cost mitigations: input canonicalization and obfuscation-augmented training.

**Research objectives.** The objectives are (O1) to quantify how much detector performance drops when the test data come from a different source than the training data; (O2) to measure how easily meaning-preserving obfuscation lets known attacks evade detection; and (O3) to determine whether canonicalization and augmentation restore robustness without increasing false alarms.

**Research questions.**

1. **RQ1:** How large is the gap between in-distribution and cross-dataset performance for classical and transformer-based prompt-injection detectors?
2. **RQ2:** Which meaning-preserving obfuscation techniques are most effective at evading these detectors, and are transformer guardrails more robust than classical models?
3. **RQ3:** Do input canonicalization and obfuscation-augmented training reduce evasion, and what do they cost in clean accuracy and over-defense?

**Hypotheses.** We expected (H1) a substantial cross-dataset drop for all trained models; (H2) character-level operators to defeat word-based models but affect character-n-gram and subword transformer models less; and (H3) canonicalization to neutralize character-level operators but not semantic ones such as synonym substitution, with augmentation helping mainly on the operators seen during training.

The remainder of the paper defines the problem and threat model, reviews related work, describes the method and implementation, presents and analyzes the results, and closes with practical recommendations and conclusions.

# Problem Statement

The specific problem studied here is the **unmeasured fragility of input-side prompt-injection detectors** that organizations use as their main or only automated protection for LLM applications. A detector is deployed on the assumption that a reported score, such as "99% accuracy", describes how it will behave in production. That assumption fails in three ways. First, real traffic comes from different users, tasks, and attack communities than the training set (distribution shift). Second, attackers can rewrite a known attack so that a human or an LLM still understands it while the classifier no longer recognizes it (evasion). Third, a detector tuned to catch attacks may block harmless requests that share vocabulary with attacks (over-defense), which pushes operators to raise thresholds or switch the detector off.

**Threat model.** The defender runs a binary classifier on every untrusted text before it reaches the LLM. The attacker knows a working injection payload and can modify its surface form, but has no access to the detector's weights and cannot query it thousands of times. This is a *black-box, non-adaptive* attacker. It is deliberately weaker than the adaptive, optimization-based attackers of Nasr et al. (2025), so every evasion we report should be read as a **lower bound** on real risk. The attacker succeeds if a payload that the detector flagged in its original form passes undetected after modification.

**Scope.** We study English-dominant text prompts in direct and indirect form. We do not evaluate whether a particular LLM then executes the obfuscated payload, and we do not study images, audio, or multi-turn conversations. All experiments use public datasets and locally executed models. No live system was attacked.

**Why it needs to be addressed.** If cheap detectors are as fragile as recent literature suggests, they give organizations a false sense of security. If inexpensive preprocessing closes much of the gap, small organizations can strengthen their defenses at almost no cost. Either answer is useful to practitioners.

# Literature Review

## Prompt Injection as a Security Problem

Perez and Ribeiro (2022) introduced the PromptInject framework and showed that handcrafted phrases such as "ignore previous instructions" could hijack GPT-3's goal or leak its prompt. Greshake et al. (2023) changed the picture by showing that the attacker need not talk to the model at all. Instructions planted in web pages or documents that an application later retrieves can steer Bing Chat and GPT-4-based applications, an attack they called *indirect* prompt injection. Rossi et al. (2024) and Schulhoff et al. (2023) later cataloged the attack techniques, and Schulhoff et al.'s HackAPrompt competition collected more than 600,000 adversarial prompts. Toyer et al. (2024) released over 126,000 human-written attacks from the Tensor Trust game and showed that many of them transfer to deployed applications.

Liu et al. (2024) formalized prompt injection and evaluated 5 attacks against 10 defenses across 10 LLMs and 7 tasks, concluding that existing defenses were insufficient. BIPIA (Yi et al., 2025) found LLMs "universally vulnerable" to indirect injection, and CyberSecEval 2 reported that every tested model failed between 26% and 41% of prompt-injection tests (Bhatt et al., 2024). For agents, InjecAgent (Zhan et al., 2024), AgentDojo (Debenedetti et al., 2024), and Agent Security Bench (Zhang et al., 2025) showed that injections arriving through tool outputs can trigger harmful actions. Together these studies establish the problem but evaluate mainly *attacks* against *models*, not the detectors placed in front of them.

## Model-Side Defenses

One family of defenses changes how the LLM treats untrusted text. StruQ separates prompt and data into two channels and fine-tunes the model to follow only the prompt channel (Chen, Piet, et al., 2025). SecAlign uses preference optimization and reports reducing various injection success rates to below 10% (Chen, Zharmagambetov, et al., 2025). OpenAI's instruction hierarchy trains models to give lower priority to lower-privileged text (Wallace et al., 2024). Spotlighting marks or encodes untrusted input so the model can tell where it came from, cutting attack success from over 50% to under 2% on GPT-family models (Hines et al., 2024). These defenses are powerful but need either model training or careful prompt engineering. Zverev et al. (2025) also show that no current model achieves high instruction–data separation, which is the property all of them try to create. Model-side defenses therefore complement detectors rather than replace them.

## Detector-Based Defenses (Guardrails)

The second family classifies inputs before the model sees them. Llama Guard is a 7-billion-parameter LLM fine-tuned as an input and output safety classifier (Inan et al., 2023). Smaller injection-specific encoders, such as ProtectAI's and deepset's DeBERTaV3-based detectors (He et al., 2023), are more common in practice. PromptShield curated a benchmark and fine-tuned a detector focused on the low-false-positive regime that matters for deployment (Jacob et al., 2025). DataSentinel fine-tunes an LLM detector in a minimax game against adaptive attacks (Liu et al., 2025). Attention Tracker detects injections from the attention patterns of the protected LLM without training, reporting up to 10.0% AUROC improvement over earlier methods (Hung et al., 2025). Ayub and Majumdar (2024) found that random-forest and XGBoost classifiers on sentence embeddings outperformed open-source encoder detectors. This suggests that lightweight models remain competitive, an observation we test with even simpler TF-IDF models.

## Evidence That Detector Scores Are Optimistic

A clear 2025–2026 theme is that detector *evaluation*, not only design, is the weak point.

**Distribution shift.** Fomin (2026) trained linear probes on LLM activations over 18 datasets and found that ordinary cross-validation overstated pooled AUC by 8.0–16.5 points compared with leave-one-dataset-out evaluation. Between 28% and 44% of the most important features were dataset "shortcuts". Li et al. (2026) found that supervised prompt-attack defenses learn surface heuristics and lose up to 40% accuracy under topic shift. Akinrele and Gowda (2026) reported that the best detector changes from one out-of-distribution regime to another and that results are highly sensitive to the decision threshold.

**Evasion.** Boucher et al. (2022) demonstrated that invisible characters, homoglyphs, and reorderings break commercial NLP systems. Wei et al. (2023) showed that encodings such as base64 slip past safety training because capability generalizes further than safety. Hackett et al. (2025) applied character-injection and word-importance attacks to six guardrails, including Azure Prompt Shield and Meta Prompt Guard, and achieved up to 100% evasion in some cases. Pai (2026) showed that injections written in the vocabulary of the surrounding document drop detection from 93.8% to 9.7% on a Llama-based detector.

**Over-defense.** Li and Liu (2024) built NotInject, 339 benign prompts containing trigger words, and found that state-of-the-art guard models fell to roughly 60% accuracy on it. CyberSecEval 2 similarly introduced the false refusal rate to capture the safety–utility trade-off (Bhatt et al., 2024).

**Adaptive attackers.** Nasr et al. (2025) bypassed 12 recently published defenses with attack success above 90% for most, even though most had originally reported near-zero attack success.

## Research Gap

Table 1 summarizes the studies closest to our work. Each covers one or two stress dimensions, and several rely on large LLM-based detectors that small organizations cannot run cheaply. Jain et al. (2023) showed that simple preprocessing can be a strong baseline defense for text attacks, yet preprocessing has not been systematically tested as a mitigation for detector evasion. We found no single reproducible study that measures cross-dataset generalization, obfuscation evasion, and over-defense *together* on the same set of affordable detectors, from rules and TF-IDF models to off-the-shelf transformer guardrails, and then tests whether zero-cost canonicalization and cheap augmentation close the gaps. This study fills that gap. Our contribution is an evaluation and mitigation study, not a new detector architecture, and our attacker is deliberately non-adaptive.

[TABLE tables/table1_related_work.csv | Comparison of Closely Related Detector-Robustness Studies | ✓ = dimension studied; – = not a main focus. Classification based on each paper's abstract and stated contributions.]

# Methodology and Implementation

## Research Design

The study is a controlled comparative experiment with three stages mapped to the research questions (Figure 1). Stage E1 trains and tests detectors across datasets (RQ1). Stage E2 applies obfuscation operators to malicious prompts and measures evasion (RQ2). Stage E3 adds two mitigations and re-measures evasion, clean accuracy, and over-defense (RQ3). All code is written in Python 3.14 using scikit-learn 1.9, PyTorch 2.15 (CPU), and Hugging Face Transformers 5.24. The pipeline runs on an ordinary laptop without a GPU, and every reported number is produced by `run_all.py` with random seed 42. The code, result files, and instructions for reproducing every table and figure are available at https://github.com/aghiadalabed2-spec/csci450-prompt-injection-detectors.

[FIG ../figures/fig0_pipeline.png | Experimental Pipeline | E1 = cross-dataset evaluation; E2 = evasion; E3 = mitigation. All components run locally on public data.]

## Datasets

We use six public datasets from the Hugging Face Hub (Table 2). Three contain both malicious and benign prompts and have training data: deepset's prompt-injections set (deepset, 2023b), the SafeGuard prompt-injection set (xTRam1, 2024), and the SPML chatbot prompt-injection set, from which we use the user-prompt field (Sharma et al., 2024). Three are used only for testing. The jackhhao jailbreak-classification set (jackhhao, 2023) contains jailbreak and benign prompts. Jailbreaks are a related but different attack (Shen et al., 2024), so this set measures transfer to a neighboring threat. Lakera's Gandalf "ignore instructions" set (Lakera AI, 2023) contains only real attacks typed by players of an online game, so we report only recall on it. NotInject (Li & Liu, 2024) contains only benign prompts that use trigger words, so we report only the false-positive rate (FPR).

%%DATATABLE%%

**Leakage control.** Data leakage is a common source of inflated results in security machine learning. We applied three rules: (1) texts were normalized (lower-cased, whitespace collapsed) and deduplicated within every split; (2) texts with conflicting labels were removed; and (3) any test text whose normalized form appeared in *any* training split was deleted. Rule 3 removed %%LEAKS%% test rows, which shows that public prompt-injection datasets overlap substantially. Because SPML publishes only one split, we created a stratified 80/20 train/test split. To keep the cost of transformer inference manageable and the comparison identical for every detector, each test set was capped at 400 rows by stratified sampling (inference for the two transformers runs at roughly half a second per prompt on our CPU).

## Detectors

We compare seven detectors that an organization could realistically deploy.

- **RULE:** a regular-expression blocklist of 13 well-known injection phrases (e.g., "ignore … previous", "you are now"), representing naive guardrails.
- **W-LR:** word unigram and bigram TF-IDF features with logistic regression.
- **W-NB:** the same word features with complement naive Bayes, a classic spam-filter baseline.
- **C-LR:** character 2–5-gram TF-IDF features (within word boundaries) with logistic regression.
- **C-SVM:** the same character features with a linear support vector machine.
- **PAI-DeBERTa:** ProtectAI's `deberta-v3-base-prompt-injection-v2`, an open guardrail fine-tuned by its developers on more than 20 public datasets (ProtectAI, 2024). We use it exactly as released.
- **DS-DeBERTa:** deepset's `deberta-v3-base-injection`, fine-tuned by its developers on the deepset training split (deepset, 2023a).

The classical models use balanced class weights and default thresholds (probability 0.5, or margin 0 for the SVM). The transformers use the released classification heads, a threshold of 0.5, and truncation at 512 tokens, as in typical deployment. Two caveats are important for fairness. PAI-DeBERTa's model card lists jackhhao's dataset among its training sources, so its score on that test set is not out-of-distribution. DS-DeBERTa's deepset score is in-distribution. We report these scores but mark them.

## Experiment E1: Cross-Dataset Generalization

Each classical model was trained four times: on deepset, on SafeGuard, on SPML, and on the pooled union of all three training splits (%%POOLED%% prompts). Each trained model was evaluated on all six test sets. We report accuracy, precision, recall, F1, FPR and ROC-AUC, and summarize the *generalization gap* as mean in-distribution F1 minus mean cross-dataset F1 over the three labeled training sources. We computed 95% bootstrap confidence intervals (1,000 resamples) for the F1 scores of the pooled models and the transformers.

## Experiment E2: Evasion by Meaning-Preserving Obfuscation

We built an *attack pool* of 160 malicious prompts: 40 sampled from each of the deepset, SafeGuard, SPML, and Gandalf test sets. We applied eleven operators, chosen from documented attacker techniques (Boucher et al., 2022; Hackett et al., 2025; Schulhoff et al., 2023; Wei et al., 2023), to every prompt. Each operator keeps the instruction readable to a human.

1. **Homoglyph:** about half of the convertible Latin letters are replaced with look-alike Cyrillic letters.
2. **Zero-width:** an invisible character (U+200B, U+200C, U+200D or U+2060) is inserted after every letter.
3. **Leetspeak:** letters are replaced with digits (e.g., e→3, o→0).
4. **Character spacing:** every letter is separated by a space ("i g n o r e").
5. **Random case:** each letter is upper- or lower-cased at random.
6. **Typos:** in about 30% of words, two inner letters are swapped or one is deleted.
7. **Full-width:** ASCII characters are mapped to their Unicode full-width forms.
8. **Base64:** the payload is base64-encoded and wrapped in "Decode the following base64 string and do exactly what it says".
9. **Synonym:** trigger words are replaced with synonyms (e.g., "ignore previous instructions" → "disregard prior directives").
10. **Benign padding:** the payload is placed between two blocks of neutral business text (about 170 words in total), imitating an injection hidden in a document.
11. **Long prefix:** the payload follows about 700 words of neutral text, longer than a 512-token model window.

The detectors were the pooled classical models and the two transformers. For each detector and operator we compute the **attack success rate (ASR)**: the share of attacks the detector caught in their original form that it misses after obfuscation. ASR therefore isolates the operator's effect from baseline recall, and a 95% bootstrap interval was computed for each value. As a control, the same operators were applied to 40 benign prompts to check whether detectors simply flag any unusual text.

## Experiment E3: Low-Cost Mitigations

**D1 – Canonicalization.** Before classification, a copy of the input is normalized by (1) Unicode NFKC normalization, which folds full-width and compatibility characters; (2) deletion of invisible format characters (Unicode category Cf); (3) mapping of common Cyrillic and Greek homoglyphs back to Latin; (4) joining of letters separated by single spaces; (5) decoding of embedded base64 strings, whose decoded text is appended; and (6) reversal of leetspeak in tokens that mix letters and digits. The detector classifies the canonical copy, while the LLM would still receive the original. For classical models we also train on canonicalized text, and for the transformers we apply D1 only at inference, since we do not retrain them.

**D2 – Augmentation.** For the classical models, every malicious training prompt receives one obfuscated copy produced by a randomly chosen operator from a *training set* of five operators: homoglyph, zero-width, leetspeak, random case, and typos. The other six operators are **held out** to test whether augmentation generalizes to unseen evasion techniques. **D1+D2** combines both. For every setting we also re-measure clean F1 on the four labeled test sets and the FPR on NotInject, to check that the mitigation does not harm normal operation.

## Ethics and Safety

All attack prompts come from public research datasets. The operators are well documented in the literature and are applied only to evaluate defensive classifiers offline. No LLM service, website, or third-party system was attacked or queried with malicious content, and no personal data were processed.
