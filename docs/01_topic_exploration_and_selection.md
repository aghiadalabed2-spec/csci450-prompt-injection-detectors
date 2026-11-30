# 1. Topic Exploration, Comparison and Selection

Date of analysis: 23 November 2026
Inputs: *CSCI 450 Fall 2026 Project* (requirements and rubric) and *How to Write a Paper* (writing guidance).

## 1.1 Constraints that shaped the decision

| Constraint | Consequence for topic choice |
|---|---|
| Deadline: 1 December 2026 (8 days) | Experiments must run on a CPU laptop in hours, not days |
| No paid LLM API keys on the machine (no OpenAI/Gemini/Vertex key) | Topics that need *generating* new LLM content at scale (e.g., thousands of AI-written phishing emails) cannot be run honestly |
| No GPU | Fine-tuning large models is out; inference of a ~184M-parameter DeBERTa model on CPU is feasible |
| Rubric: 20% Methodology/Implementation, 15% Results | The topic must support a real, measurable experiment |
| ≥20 credible sources from the last five years | The area needs an active 2022–2026 literature |

## 1.2 Candidate topics (seven considered, five scored)

1. **T1 – AI-generated phishing vs. traditional ML detectors** (user suggestion 1).
2. **T2 – Prompt injection against AI agents/RAG** (user suggestion 2, offensive framing: attack an agent end to end).
3. **T3 – Robustness and generalization of ML prompt-injection *detectors* (guardrails) under dataset shift and obfuscation evasion** (new; a defensive, measurable slice of T2).
4. **T4 – Malicious URL detection with ML under adversarial URL manipulation** (professor's list, with an adversarial twist).
5. **T5 – Network intrusion detection cross-dataset generalization (CIC-IDS2017 → UNSW-NB15)** (professor's list).
6. *(considered, not scored)* Membership-inference / training-data leakage in LLMs – needs model training/large-model access.
7. *(considered, not scored)* Deepfake voice fraud detection – heavy audio datasets and GPU training.

## 1.3 Scored comparison (1–10, higher is better)

| Criterion | T1 AI phishing | T2 Agent/RAG attacks | **T3 PI-detector robustness** | T4 Adv. URL | T5 NIDS shift |
|---|---|---|---|---|---|
| 1 Novelty / relevance in Nov 2026 | 8 | 10 | **9** | 5 | 5 |
| 2 Interesting research questions | 8 | 9 | **9** | 6 | 6 |
| 3 Cyber + AI connection | 9 | 10 | **10** | 7 | 7 |
| 4 Literature availability (2022–26) | 8 | 10 | **10** | 7 | 8 |
| 5 Public data / environment | 5 | 6 | **9** | 8 | 8 |
| 6 Feasibility of a real system | 4 | 4 | **9** | 9 | 8 |
| 7 Potential for original analysis | 6 | 6 | **8** | 5 | 5 |
| 8 Fit to 4,000–6,000 words | 8 | 6 | **9** | 8 | 8 |
| 9 Completable before 1 Dec 2026 | 3 | 3 | **9** | 9 | 7 |
| 10 Rubric alignment | 7 | 6 | **9** | 8 | 8 |
| **Total / 100** | **66** | **70** | **91** | **72** | **70** |

### Justification of key scores

* **T1 (AI phishing).** Highly relevant (e.g., Heiding et al.'s work on LLM-automated phishing; 2026 systematic reviews), but an honest experiment needs a *fresh* corpus of LLM-written phishing emails. Generating one needs paid API access we do not have, and the public corpora that exist are small and of unknown provenance. Prior work already reports very high F1 (~99%) on such corpora, so the main finding is easy to reproduce but hard to extend. Feasibility 4, deadline 3.
* **T2 (attacking agents/RAG).** The most exciting area (AgentDojo, InjecAgent, ASB, BIPIA, "The Attacker Moves Second"). But a meaningful end-to-end evaluation needs a capable tool-using LLM running many episodes, which means API cost or a GPU. A small local model would make the results unrepresentative. It is also mainly offensive, which needs extra care for a course project.
* **T3 (selected).** This is the defensive side of T2 and can be run fully on our hardware. Lightweight classifiers ("guardrails") that flag injected prompts before they reach an LLM are what organisations actually deploy (ProtectAI DeBERTa, Meta Prompt Guard, Lakera, PromptShield). 2025–2026 papers show these detectors (a) look much better on random splits than under true distribution shift (Fomin, 2026; Li et al., 2026) and (b) can be evaded with character-level tricks (Hackett et al., 2025). Several open, licensed datasets exist (deepset, SafeGuard, SPML, jackhhao, Gandalf, NotInject), and a strong open model detector can be run on CPU. Every result can be measured.
* **T4/T5.** Fully feasible, but they are mature problems with hundreds of near-identical papers, so there is little room for original insight in 2026.

## 1.4 Why T3 is the strongest choice

* **Why it matters in 2026:** OWASP ranks prompt injection as LLM01, the top risk for LLM applications (2025 list). NIST AI 100-2e2025 lists it as a core GenAI attack class. As agents gain tools, the input classifier is often the only automated barrier.
* **Realistic gap:** Existing studies look at *either* cross-dataset shift (Fomin, 2026; Li et al., 2026) *or* character-level evasion of guardrails (Hackett et al., 2025) *or* over-defense on benign trigger words (Li & Liu, 2024). Few studies measure all three on the *same* set of detectors, from cheap classical ML to a deployed transformer. Fewer still test whether *cheap, model-agnostic defences* (Unicode canonicalisation, obfuscation-augmented training) recover robustness without raising false alarms on benign inputs. We do not claim to be first on any single axis; the contribution is the joint, reproducible evaluation plus the low-cost mitigation analysis.
* **Implementation:** A Python benchmark harness with 6 public datasets, a rule baseline, 4 classical detectors and 2 pretrained transformer guardrails, 11 obfuscation operators, 2 mitigation strategies, and a benign control.
* **Measurable results:** In-distribution and cross-dataset F1/AUC/recall, the transfer gap, attack success rate (ASR) per obfuscation, the false-positive rate on NotInject, and the robustness recovered by each mitigation.

## 1.5 Note on the user's suggestions

Suggestion 2 is kept, narrowed to its defensive and measurable core. Suggestion 1 was rejected *only* on feasibility (no generation budget, and it cannot be completed honestly by 1 December). If API access becomes available later, T1 is a good follow-up project.
