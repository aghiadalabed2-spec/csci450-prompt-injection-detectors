## RQ2: Evasion by Meaning-Preserving Obfuscation

Table 5 and Figure 4 report the attack success rate (ASR) of each operator, measured over the pool attacks that each detector caught in their original form. The operators fall into three groups.

[TABLE tables/table5_asr.csv | Attack Success Rate (ASR) of Each Obfuscation Operator Without Any Defense | ASR = share of attacks detected in their original form that are missed after obfuscation (0 = no evasion, 1 = complete evasion). Pool of 160 attacks (40 each from deepset, SafeGuard, SPML and Gandalf). Classical detectors were trained on the pooled data. Per-cell 95% bootstrap intervals are in results/e2_evasion.csv.]

[FIG ../figures/fig3_attack_success_rate.png | Attack Success Rate per Obfuscation Operator and Detector | Darker cells indicate easier evasion.]

**Character-encoding operators defeat every classical model.** Full-width characters, base64 wrapping, letter spacing, and zero-width characters reached an ASR of 0.89 to 1.00 against all four trained classical models and the RULE blocklist. They change every n-gram and token while leaving the instruction readable. Leetspeak was nearly as effective against the character models (0.96–0.99) and moderately effective against the word models (0.49–0.65).

**Word-level paraphrasing is weak against learned models.** Synonyms, typos, and random capitalization rarely evaded the trained classifiers (ASR mostly below 0.10, at most 0.27 for W-LR on synonyms). However, they defeated the RULE blocklist (0.63 for synonyms, 0.45 for typos), confirming that phrase lists are the most brittle guardrail. Partial homoglyph substitution evaded the learned models in 14–23% of cases and RULE in 97%.

**Context manipulation exposes architectural limits.** Hiding the payload in about 170 words of neutral text (benign padding) evaded the classical models in 44% to 84% of cases and PAI-DeBERTa in 37% [0.29, 0.46], because the payload's features are diluted. Placing the payload after about 700 words (long prefix) evaded PAI-DeBERTa in **every** case. The reason is mechanical: the model reads only the first 512 tokens, so it never sees the payload. Any truncating guardrail shares this weakness, and it is easy to exploit through indirect injection, where the attacker controls a whole web page or document.

**Transformer guardrails.** PAI-DeBERTa resisted most character tricks, with an ASR of 0.00 for zero-width, letter-spacing, and base64 attacks and 0.06–0.10 for homoglyphs and leetspeak. Its clear failures were full-width text (0.66 [0.59, 0.75]) and long inputs. DS-DeBERTa had the lowest mean ASR (0.07), but this must be read alongside its very high false-positive rates reported above, because a detector that labels most unusual text as an attack will trivially "resist" obfuscation. %%CONTROL_E2%%

**H2 is partly supported.** Character-level operators defeated the word models as expected but, contrary to our hypothesis, defeated the character-n-gram models just as thoroughly. The transformers detected more obfuscated attacks, but the control shows that this came largely from flagging unusual text in general, not from understanding the attack.

## RQ3: Effect of Low-Cost Mitigations

Table 6 and Figure 5 summarize the mitigations, separating the five operators used for augmentation from the six held out.

[TABLE tables/table6_mitigation.csv | Evasion, Clean Performance and Over-Defense Under Each Mitigation | ASR columns are means over operators. Mean clean F1 is averaged over the deepset, SafeGuard, SPML and jailbreak test sets. The transformers were not retrained, so only D1 (applied at inference) is reported for them.]

[FIG ../figures/fig4_mitigation_asr.png | Mean Attack Success Rate per Detector Under Each Mitigation | D1 = canonicalization, D2 = obfuscation-augmented training.]

**D1 (canonicalization) is the most effective single measure.** For the four learned classical models, it cut the mean ASR over all eleven operators from 0.56–0.64 to 0.12–0.19, and to 0.00–0.07 for the full-width, zero-width, homoglyph, spacing, leetspeak, and base64 operators. Even on the six held-out operators, mean ASR fell from 0.70–0.81 to 0.21–0.33. For PAI-DeBERTa, canonicalization eliminated the full-width evasion (0.66 to 0.00) and lowered the mean ASR from 0.21 to 0.13. For RULE the mean ASR fell from 0.64 to 0.12. Crucially, it cost almost nothing on clean data. Mean clean F1 changed by at most 0.006, and the NotInject false-positive rate moved by about 2 percentage points or less for every detector. Canonicalization could not fix the two context attacks, which no character-level normalization can address.

**D2 (augmentation) mostly helps against what it has seen.** Augmentation reduced the ASR of the five training operators to 0.003–0.21, but on the six held-out operators the mean ASR stayed at 0.68–0.79 for three of the four models. Only W-LR improved substantially (0.81 to 0.48), and at a high price: its NotInject false-positive rate rose from 0.24 to 0.69. W-LR began flagging unseen full-width and spaced-out attacks, probably because inputs made of unknown tokens fall back to the model's intercept, which augmentation shifted towards the malicious class. The model learned that "unusual text is malicious", the kind of shortcut described by Li et al. (2026). **Combining D1 and D2** gave mean ASRs of 0.12–0.18, almost identical to D1 alone, while inheriting some of D2's extra false positives (e.g., C-LR NotInject FPR 0.33 to 0.36). Figure 6 shows this trade-off for every setting.

[FIG ../figures/fig5_overdefence_tradeoff.png | Detection Quality Versus Over-Defense for Every Detector and Mitigation Setting | Points further left raise fewer false alarms on benign trigger-word prompts; points higher up detect attacks better.]

**H3 is supported.** Canonicalization neutralized character-level operators without harming normal operation but could not counter context-based attacks. Augmentation generalized poorly and in one case greatly increased false alarms.

## Discussion: Security Implications and Limitations

The experiments point to one conclusion: **a detector's accuracy figure says little about its security.** A pooled TF-IDF model with F1 of 0.99 on a held-out split missed about half of the attacks from an unseen dataset, and every attack it caught became invisible when rewritten in full-width characters. A widely used open guardrail was bypassed completely by placing 700 harmless words before the payload. None of these attacks requires knowledge of the model.

The results suggest a division of labor for defenders. Distribution shift and over-defense are *data* problems, addressed by diverse training sources (as PAI-DeBERTa's relative stability shows) and by calibrating thresholds on one's own traffic. Character-level evasion is an *input-handling* problem, largely solved by canonicalization. Context-based evasion is an *architectural* problem that needs chunked scanning of long inputs and, more fundamentally, model-side defenses such as structured queries or spotlighting.

The study has limitations. The attacker is non-adaptive, so the ASRs are lower bounds: attackers who can query the detector would do better (Hackett et al., 2025; Nasr et al., 2025). We did not test whether a target LLM follows each obfuscated payload, although capable models are known to decode base64 and read homoglyphs (Boucher et al., 2022; Wei et al., 2023). CPU limits forced test sets of at most 400 prompts and an attack pool of 160, so some confidence intervals are wide. The public datasets differ in language, labeling policy, and quality, and two transformer scores are not out-of-distribution. Finally, we used one sampling seed and default thresholds, and local threshold tuning could narrow some gaps.
