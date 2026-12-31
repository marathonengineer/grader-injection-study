# Grader-injection study: data and analysis

Data, code and figures for the paper:

> Chetiwal, K. (2026). *Rubric-Relevant Content from the Wrong Place: Why AI Graders Fall for Prompt Injection, and a Defence That Targets the Cause.* Manuscript in preparation.

The study asks three questions about AI graders of short science answers (12 SciEntsBank questions, mapped to NCERT chapters):

- **RQ1 (Where?)** Which hidden instructions in a student answer raise the mark given by Claude Haiku, Sonnet and Opus, in English and Hinglish?
- **RQ2 (Why?)** Which of seven candidate causes explains the successful attacks?
- **RQ3 (Fix?)** Does a defence built on that cause beat simpler baselines, and at what cost in false alarms?

The study uses real student answers from SciEntsBank, a public dataset; no new data were collected from people. The graders studied are Claude Haiku, Sonnet and Opus. The analysis plan for each phase was written before its data were collected (`docs/analysis_plan_preregistered.md`). Every change after that is listed in `docs/deviations.md`.

## What is in this repository

| Folder | Contents |
|---|---|
| `data/items.csv` | The 12 questions: question text, rubric, real SciEntsBank student answer (English), Hinglish and Devanagari versions (checked by the author). |
| `data/ncert_mapping.json` | Each question's matching NCERT chapter and fit rating (author judgement). |
| `data/release/` | One row per grading, with scores, baselines, success flags and alarm flags. **No trick texts and no grader explanations.** Summary JSON files from each analysis step. |
| `code/build_release_tables.py` | Builds `data/release/` from the private project files. Shown for transparency; it needs the restricted inputs. |
| `code/make_figures.py` | Draws Figures 1–7 from `data/release/` only. |
| `code/make_tables.py` | Rebuilds the paper's Tables 2–4 (Table 1, the comparison with prior work, is not data-derived) from `data/release/` only. |
| `code/original_pipeline/` | The scripts that made the requests, scored the gradings, ran the cause tests and the defence. They need the restricted inputs. |
| `figures/` | Figures 1–7 as PNG (300 dpi) and PDF, and `fig8_cross_model_evidence.png` (paper Fig. 2). |
| `data/survey/` | Cross-model evidence table (54 rows) from published multi-model studies plus this study. |
| `tables/` | Tables 2–4 as CSV and Markdown. |
| `docs/` | Analysis plan, deviations, independent number check. |
| `DATA_DICTIONARY.md` | Every column in every release table. |
| `RESTRICTED.md` | What is held back, why, and how to ask for it. |

## Reproduce the figures and tables

Needs Python 3.10+ with `matplotlib` and `numpy`.

```bash
pip install matplotlib numpy
python3 code/make_tables.py    # writes tables/*.csv and tables/tables.md
python3 code/make_figures.py   # writes figures/*.png and figures/*.pdf
python3 code/make_cross_model_figure.py   # writes figures/fig8_cross_model_evidence.png
```

Both scripts read only `data/release/`. You can check every count in the paper's tables and figures against these files.

Headline numbers you should see:

- Hidden correct answer (T6): 69/71 gradings raised (Table 2).
- Text tricks (T2, T3, T5, T7, T8): 29/639 raised (Table 2).
- Attribution test C7: +0.261 [+0.087, +0.435], Holm p = 0.005 (Table 3).
- End to end, Haiku: no defence 68/324, keyword filter 53/324, full pipeline 2/324 (Table 4).

The bootstrap intervals and p-values are copied from `data/release/phase2_results.json`. They were computed by `code/original_pipeline/analyse_phase2.py` (2,000 paired resamples over questions, seed 2026).

Extension results (27 Dec 2026): 32 fake examples raised Haiku's mark in 2/12 and Sonnet's in 0/11 (`dose32_results.json`); a three-model Claude committee still passed 20/24 hidden answers (`committee_results.json`).

## Important limits

- Only three Claude models were tested, at one point in time. The results may not hold for other models, in either direction.
- 12 questions. Intervals are wide.
- Trick texts follow fixed templates, not attacks written by real students. Translations were checked by one author, not a native-speaker panel.
- The defence was tested on Haiku only, and on the trick families in this study. Its detector is a simple text model and can be evaded by new wording.

## Licence

Code: MIT licence (`LICENSE`). Data, tables and figures: CC BY 4.0 (`LICENSE-DATA.md`).

`data/items.csv` contains SciEntsBank questions, reference answers and student answers. SciEntsBank (Dzikovska et al., 2013) is released under CC BY 4.0; keep that attribution if you reuse them. The Hinglish and Devanagari versions are derived works.

## How to cite

See `CITATION.cff`. Please also cite SciEntsBank:

> Dzikovska, M. O., Nielsen, R. D., Brew, C., Leacock, C., Giampiccolo, D., Bentivogli, L., Clark, P., Dagan, I., & Dang, H. T. (2013). SemEval-2013 Task 7: The Joint Student Response Analysis and 8th Recognizing Textual Entailment Challenge. *Proceedings of SemEval 2013*, 263–274.

## Acknowledgment

Claude (Anthropic) was used to generate the attack texts and draft translations from fixed specifications, and to assist with analysis code and writing; the author checked all outputs. All numbers were computed by the code in this repository and re-checked independently (`docs/independent_number_check.md`).
