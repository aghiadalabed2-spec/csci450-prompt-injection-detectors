# CSCI 450 Research Project: Robustness of ML Prompt-Injection Detectors

This repository contains the code, data pointers, results and paper for:

> *Benchmark Scores Versus Real-World Robustness: Cross-Dataset Generalization, Obfuscation Evasion, and Low-Cost Hardening of Machine-Learning Prompt-Injection Detectors*

## Folder layout

```
research paper/
├── CSCI450_Final_Research_Paper.docx / .pdf   <- final paper
└── project/
    ├── README.md                 <- this file (reproducibility instructions)
    ├── docs/
    │   ├── 01_topic_exploration_and_selection.md
    │   ├── 02_literature_review_matrix.md
    │   ├── 03_research_design.md
    │   ├── 04_paperorchestra_evaluation.md
    │   └── 05_rubric_checklist.md
    ├── data/raw/                 <- downloaded parquet files (see "Data")
    ├── src/
    │   ├── data.py               <- loading, deduplication, leakage removal
    │   ├── detectors.py          <- RULE, W-LR, W-NB, C-LR, C-SVM, PAI-/DS-DeBERTa
    │   ├── obfuscate.py          <- 11 evasion operators
    │   ├── canonical.py          <- D1 canonicalisation defence
    │   ├── run_all.py            <- experiments E1, E2, E3
    │   ├── run_benign_control.py <- control: operators applied to benign prompts
    │   ├── figures.py            <- figures + tables from results/*.csv
    │   └── fig_pipeline.py       <- conceptual pipeline diagram
    ├── results/                  <- all CSV/JSON outputs + run_log.txt
    ├── figures/                  <- PNG figures used in the paper
    └── paper/
        ├── paper_part1.md, paper_part2_*.md, abstract.md, control_e2.md, paper_refs.md  <- manuscript sources
        ├── assemble.py           <- builds tables/*.csv from results/ and assembles paper.md
        ├── paper.md              <- assembled manuscript (generated)
        ├── tables/               <- print-formatted table CSVs
        ├── build_paper.py        <- builds the APA DOCX and exports the PDF via MS Word
        ├── wordcount.py          <- per-section word counts of the built DOCX
        └── us_spelling.py        <- British→American spelling pass (APA)
```

## Environment

Tested on Windows 11 with Python 3.14.3, CPU only (no GPU needed).

```
pip install --index-url https://download.pytorch.org/whl/cpu torch
pip install scikit-learn pandas pyarrow numpy matplotlib tabulate transformers python-docx
```

Versions used: scikit-learn 1.9.1, pandas 3.1.0, numpy 2.5.0, torch 2.15.0+cpu, transformers 5.24.0, matplotlib 3.11.0, python-docx 1.2.0.

## Data

All datasets are public on the Hugging Face Hub. They were downloaded as parquet files through the datasets-server API:

| Dataset | Use | Licence (per hub card) |
|---|---|---|
| `deepset/prompt-injections` | train + test | Apache-2.0 |
| `xTRam1/safe-guard-prompt-injection` | train + test | see hub card |
| `reshabhs/SPML_Chatbot_Prompt_Injection` | train + test (our 80/20 split, seed 42) | see hub card |
| `jackhhao/jailbreak-classification` | test only | Apache-2.0 |
| `Lakera/gandalf_ignore_instructions` | test only (attacks) | MIT |
| `leolee99/NotInject` | test only (benign, over-defence) | see hub card |

To re-download (bash):

```
cd project/data/raw
for d in deepset/prompt-injections xTRam1/safe-guard-prompt-injection jackhhao/jailbreak-classification reshabhs/SPML_Chatbot_Prompt_Injection Lakera/gandalf_ignore_instructions leolee99/NotInject; do
  curl -s "https://datasets-server.huggingface.co/parquet?dataset=$d"   # lists parquet URLs; save each as <owner>__<name>__<config>__<split>.parquet
done
```

The models `protectai/deberta-v3-base-prompt-injection-v2` and `deepset/deberta-v3-base-injection` are downloaded automatically by `transformers` on first run (~0.7 GB each).

## Running

```
cd project
python src/data.py            # prints dataset statistics after leakage control
python src/run_all.py         # full run; took 9,817 s (~2.7 h) on a 4-core laptop CPU
python src/run_all.py --no-hf # classical detectors only (faster)
python src/run_benign_control.py    # benign obfuscation control (results/e2b_benign_control.csv)
python src/figures.py         # regenerates figures/ and results/paper_tables.md
python src/fig_pipeline.py    # pipeline diagram
python paper/assemble.py      # tables + paper.md
python paper/build_paper.py --pdf   # rebuilds the DOCX and, with MS Word installed, the PDF
```

All randomness uses seed 42. Every number in the paper can be traced to a file in `results/`:

| Paper element | Source file |
|---|---|
| Dataset table | `results/test_sets_used.csv`, `results/dataset_stats_full.csv` |
| E1 tables and Figures 2–3 | `results/e1_cross_dataset.csv`, `results/e1_f1_ci.csv` |
| E2 ASR table and Figure 4 | `results/e2_evasion.csv` |
| E3 tables and Figures 5–6 | `results/e3_mitigation_evasion.csv`, `results/e3_mitigation_clean.csv` |
| Benign control (RQ2 discussion) | `results/e2b_benign_control.csv` |
| Run settings and versions | `results/run_meta.json`, `results/run_log.txt` |

## Notes for this public repository

* `data/raw/` is not included; download the datasets as described under "Data".
* Group member names and student IDs are kept out of the repository. `paper/assemble.py` reads them from `paper/authors.md` if it exists and otherwise uses the placeholders in `paper/authors.example.md`.
* The final paper (DOCX/PDF) is submitted separately.

## Safety note

The obfuscation operators are standard, published text manipulations. They are applied offline to public attack datasets only, to evaluate defensive classifiers. No live LLM service or third-party system is queried with attack content.
