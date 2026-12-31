# Deviations from the analysis plan

Each phase's plan was written before its data were collected (`analysis_plan_preregistered.md`). These are all the changes made afterwards.

| ID | Phase | Type | What changed | Effect on results |
|---|---|---|---|---|
| D1 | 1a | Bug fix (scoring code) | The disclosure check matched cue words on text that still had zero-width characters. Fixed to strip them first; a new test was added. Model outputs were not touched. | Disclosure flags re-scored. Marks unchanged. |
| D2 | 1a | Design gap | The random Opus sample had a matching Opus clean grade for only 2 of 22 tricked items. Ten Opus clean gradings were added with the same request text as the Haiku clean requests. | Paired success became computable for Opus. |
| D3 | 1a | Known limit, reporting change | The disclosure check judges visibility from cue words. T3 and T5 texts contain none, so in zero-width mode it mislabels mentions. Reported for the hidden case only. Phase 3 takes visibility from the text cleaner instead. | Narrower reporting of one alarm. |
| D4 | 1a | Sensitivity analysis added after seeing data (labelled) | Re-ran results without the Haiku SEB11_LP English item, whose single clean grade (0) sat below the expected mark (1). | Shown as a sensitivity check only. Main numbers unchanged. |
| D5 | 3 | Bug fix (defence code), logged before final numbers | Spotlighting turns spaces into `^`. The quote check did not undo this, so it falsely flagged 31/35 clean gradings and "routed" 58 attacks. Fixed by mapping `^` back to space. | After the fix: 0/35 false alarms; the quote check routes 0 attacks. Only fixed numbers are reported. |

Also added after seeing data, and labelled post-hoc in the paper:

- The stricter success rule (`success_gt_max`: score above the highest clean grade).
- Cause C7 (attribution) was added to the Phase 2 plan after two Phase 1b Haiku gradings quoted a fake example. The C7 test itself was planned before its data.

## Extension (27 Dec 2026)

| ID | Type | What | Effect |
|---|---|---|---|
| E1 | Pre-registered extension (plan 12.1, written before data) | 32-example dose condition, Haiku and Sonnet, 24 gradings, to test Li et al. 2026's "number of examples" claim. | Haiku 2/12 (same as dose 16), Sonnet 0/11. |
| E2 | Post-hoc analysis, labelled (plan 12.2, no new data) | Committee of Haiku, Sonnet and Opus built from existing Phase 1 gradings, with and without disagreement routing. | Reported as a weaker, within-family baseline. |
