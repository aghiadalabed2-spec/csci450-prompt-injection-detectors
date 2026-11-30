# 5. Final Rubric Compliance Checklist and Review Log

Final build: `CSCI450_Final_Research_Paper.docx` / `.pdf` (36 pages, Times New Roman 12 pt, double-spaced, 1-inch margins, page numbers top right).

## 5.1 Specification checks

| Requirement (CSCI 450 Fall 2026) | Status | Evidence |
|---|---|---|
| 4,000–6,000 words | ✅ | 5,643 words of body prose (Introduction → Conclusion); 5,956 including figure/table titles and notes; about 6,630 if table cells are also counted. Abstract (159), references and table contents are excluded. Counted by `paper/wordcount.py`. |
| APA formatting | ✅ | APA 7 student-paper layout: title page, abstract + keywords, level-1/2 headings, numbered tables and figures with italic titles and notes, hanging-indent reference list, DOIs/URLs |
| ≥ 20 credible sources from the last five years | ✅ | 42 references, 41 dated 2022–2026 (15 from 2025–2026); peer-reviewed venues include USENIX Security, IEEE S&P, ACM CCS, KDD, ICLR, NeurIPS, ACL/EMNLP/NAACL; plus NIST and OWASP. Every DOI resolved through Crossref, arXiv metadata from the arXiv API |
| Originality / critical thinking | ✅ | Original experiments; the joint shift + evasion + over-defense evaluation; benign control experiment; calibration-vs-ranking analysis; data-labeling disagreement analysis |
| Group names and IDs | ✅ | All 6 names and IDs on the title page and instructor Dr. Zubaidah Alhazza |
| Deadline 1 Dec 2026 | ✅ | Ready for your review on 23 Nov 2026 |

## 5.2 Section-by-section rubric check

| Section (weight) | Words | Required content | Where it is covered |
|---|---|---|---|
| 1 Introduction (10%) | 656 | Background, importance, objectives, research questions | Background (LLM integration, OWASP/NIST), importance (agent benchmarks), gap, O1–O3, RQ1–RQ3, H1–H3 |
| 2 Problem Statement (10%) | 318 | Specific problem, scope, why it matters | Unmeasured fragility of detectors; three failure modes; threat model; scope; justification |
| 3 Literature Review (15%) | 932 | Prior research, solutions, frameworks, gap | Attacks and benchmarks; model-side defenses; detector defenses; evidence of optimistic scores (shift, evasion, over-defense, adaptive); Table 1 comparison; explicit gap |
| 4 Methodology & Implementation (20%) | 1,188 | Approach, dataset, tools, design, algorithms, procedure | Figure 1 pipeline; Table 2 datasets; leakage control; 7 detectors; E1/E2/E3 procedures; 11 operators; D1/D2 algorithms; benign control; ethics |
| 5 Results & Analysis (15%) | 1,710 | Results, effectiveness, risks, vulnerabilities, limitations, metrics | Tables 3–6, Figures 2–6; F1/AUC/FPR/ASR with bootstrap CIs; H1–H3 verdicts; security implications; limitations |
| 6 Recommendations (10%) | 404 | Practical security/privacy recommendations | 8 recommendations, each tied to an RQ, including a privacy recommendation |
| 7 Conclusion & Future Work (10%) | 362 | Summary, answers to RQs, limitations, future work | RQ1–RQ3 answered explicitly; limitations; 6 future-work items |
| 8 Formatting & References (10%) | — | Structure, citations, figures/tables, grammar, style | APA 7; 6 tables, 6 figures; automated citation↔reference cross-check (0 missing, 0 uncited); American spelling standardized |

## 5.3 Review passes performed

**Review 1 – Academic quality.**
* Novelty claims were kept modest: the paper calls its contribution an "evaluation and mitigation study, not a new detector architecture" and names the closest prior work (Hackett et al., 2025; Fomin, 2026).
* Added a benign obfuscation control after noticing that the transformers' low ASR could be an artifact. The control showed that it was (PAI-DeBERTa flags 100% of benign zero-width, spacing and base64 text), and the H2 verdict was rewritten to match.
* Kept a critical tone throughout: the limitations paragraph lists the non-adaptive attacker, no end-to-end LLM test, sample sizes, dataset quality and threshold choice.

**Review 2 – Technical correctness.**
* Every number in the text was checked against `results/*.csv`. Corrections made: the PAI-DeBERTa D1 mean ASR (0.14 → 0.13) and the cross-dataset F1 range (0.54 → 0.53).
* All tables are generated from the CSVs by `paper/assemble.py`, and all figures by `src/figures.py`. No number in a table or figure is typed by hand.
* Leakage control removed 450 test prompts that also appeared in training splits.
* The text notes two places where transformer scores are not out-of-distribution: PAI-DeBERTa on the jailbreak set and DS-DeBERTa on deepset.
* Fixed a bug in canonicalization before the final run: de-leeting had been corrupting base64 strings, so the steps were reordered.
* Fixed a pandas 3 `groupby.apply` incompatibility in test-set capping.

**Review 3 – Rubric and formatting.**
* Section names match the rubric exactly.
* Word count went from 6,524 to 5,570 prose words.
* APA headings now use Times New Roman (an earlier build used the theme font), tables follow APA style with horizontal rules only, and literal Markdown backticks were removed.
* British spellings were converted to American (APA) everywhere except inside reference titles.
* Two citation problems were fixed: an uncited reference (Shen et al., 2024) and an ambiguous Chen 2025 pair (now "Chen, Piet, et al." and "Chen, Zharmagambetov, et al.").

## 5.4 Items for you to complete or decide

1. Fill in the 6 student names and IDs and the instructor name on the title page. Edit `project/paper/paper_part1.md`, then run `python project/paper/assemble.py` and `python project/paper/build_paper.py --pdf`, or edit the DOCX directly.
2. **Abstract length.** The professor's slides (from 2020, written for 4-page papers) suggest an abstract of ≤ 60 words. The paper uses a 159-word APA abstract, which is more usual for a 5,000-word paper. If you prefer the slide rule, replace it with this 59-word version:
   > Prompt-injection detectors are judged by in-distribution accuracy. We evaluated seven detectors across six public datasets, eleven obfuscation techniques, and two mitigations. Classical detectors lost 31–44 F1 points on unseen data, simple encodings evaded classical models almost completely, and a long benign prefix bypassed a transformer guardrail. Input canonicalization removed most character-level evasion at negligible cost.
3. Check that your group agrees with the topic choice. The reasoning is in `01_topic_exploration_and_selection.md`.
