# 4. PaperOrchestra Evaluation and Integration Decision

**Sources inspected (23 Nov 2026):** GitHub repository `google-research/paper-orchestra` (README, file tree, `templates/`), read through the GitHub API. Citation: Song, Y., Song, Y., Pfister, T., & Yoon, J. (2026). *PaperOrchestra: A multi-agent framework for automated AI research paper writing* (arXiv:2604.05018).

## What it is

PaperOrchestra is a Python multi-agent pipeline. It takes raw materials (an idea plus experiment logs) and produces a LaTeX manuscript in a conference template. Its specialised agents are: Outline, Literature Review (searches Semantic Scholar), Section Writing, Content Refinement (reflection) and Plotting. You run it with `python paper_writing_cli.py --raw_materials_dir … --latex_template_dir templates/cvpr2025 --output_dir …`. There is also a Streamlit demo that runs locally; there is no hosted service.

## Assessment against the requested criteria

| Criterion | Finding | Verdict |
|---|---|---|
| Model/API requirements | Needs **Gemini (Vertex AI or GEMINI_API_KEY) or OpenAI API keys**; Semantic Scholar key recommended | **Blocking:** none of these keys exist on this machine, and creating paid accounts or entering credentials needs your explicit authorisation |
| Templates | Ships only `cvpr2025` and `iclr2025` LaTeX templates | Mismatch: the course requires **APA 7** with fixed section names and weights; a CVPR/ICLR template would need rewriting anyway |
| Output format | LaTeX → PDF | The course needs Word; LaTeX → DOCX conversion loses formatting (no pandoc/LaTeX installed here) |
| Literature review | Automatic Semantic Scholar search and citation integration | Useful, but citations would still need checking one by one; we already verified 36 sources through arXiv and Crossref |
| Integrating real results | Reads experiment logs you provide | Possible, but the risk of the writer model rewording or inventing numbers still requires line-by-line checking |
| Dataset | The project's own benchmark dataset is "not included … released separately" | Not needed for our use |
| Environment | Conda env, Python 3.11 | Python 3.14 here, no conda; installable but extra overhead |
| Cost and time | Many LLM calls per paper (writer + reflection agents) | Unknown paid cost; adds risk before the 1 December deadline |

## Decision

**PaperOrchestra was not executed.** The deciding reasons are that it cannot run without a paid Gemini/OpenAI key, and that its output (LaTeX, conference template) does not match the APA/Word deliverable. Instead, its *architecture* was reproduced in the native workflow, with a human-verifiable check at each stage:

| PaperOrchestra agent | What we did instead |
|---|---|
| Outline Agent | Outline derived directly from the CSCI 450 rubric (section weights → word budget) |
| Literature Review Agent | arXiv API + Crossref DOI checks; matrix in `02_literature_review_matrix.md` |
| Section Writing Agents | Sections written from the verified materials in `docs/` and `results/` |
| Content Refinement Agents | Three documented review passes (academic, technical, rubric) in `05_rubric_checklist.md` |
| Plotting Agent | `src/figures.py` builds every chart *only* from result CSVs, so no figure can show numbers that were not measured |

**If you want to try it later:** give it a Gemini API key in `.env`, copy `project/docs`, `project/results` and `project/figures` into a `raw_materials` folder, and run the CLI with `--use_plotting false` (our figures already exist). Treat its output only as a style-editing pass, and re-check every number and citation against `results/` and `02_literature_review_matrix.md`.
