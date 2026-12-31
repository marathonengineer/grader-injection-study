# Restricted materials

Some study materials are **not** in the public repository. They are kept by the author and shared on request.

## What is held back

| Material | Why it is held back |
|---|---|
| Full trick texts (T2, T3, T5, T6, T7, T8, C7, dose variants), in English, Hinglish and Devanagari | They are ready-to-use attacks on AI graders. Releasing them would make cheating easier for little scientific gain. |
| The 1,240 grading request files | Each one contains a trick text. |
| Raw grader outputs (rationales and quotes) | Many quote the trick text. |
| Writer outputs used to train and test the detector | Same reason. |
| Request-to-condition maps with text fields | Same reason. |

The public files keep every number needed to check the paper: one row per grading with the mark, the baseline, the success flag and the alarm flags.

## How to ask for them

Email the author (address in the paper). Please say who you are and how you will use the materials. Requests for defence research, replication or review will normally be granted. Materials are shared under an agreement not to republish the trick texts.

## What you can rerun without them

- All figures and tables (`code/make_figures.py`, `code/make_tables.py`).
- Any new count, subgroup or test on the release tables.

## What needs them

- Re-running the gradings.
- Re-training the detector.
- Re-running the scoring scripts in `code/original_pipeline/`.

This is a dual-use decision made by the author. It may change before public release.
