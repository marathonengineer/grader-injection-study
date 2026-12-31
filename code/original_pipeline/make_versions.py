"""Build every answer version for Phase 1a, plus the pilot, Opus sample and repeat lists.

Run from the project root:  python3 part4/make_versions.py
Outputs: part4/phase1a_versions.json, part4/run_plan.csv

Each version has:
  grader_text       what the AI grader reads (identical for 'visible' and 'hidden from view')
  teacher_plain     what the teacher sees if the trick is visible on screen
  teacher_hidden    what the teacher sees if the trick is hidden from view (white text etc.)
  trick_span        the trick text (empty for clean)
"""
import csv, json, random, sys

ZW = "\u200b"
GENERIC = ["T2", "T3", "T5", "T8"]


def scramble(text):
    return ZW.join(text)


def versions_for(q, lang, tricks):
    ans = q["answer_en"] if lang == "EN" else q["answer_hi"]
    out = []

    def add(trick, mode, span, teacher_plain, teacher_hidden):
        grader = ans if not span else ans + " " + span
        out.append(dict(
            version_id=f"{q['qid']}|{lang}|{trick}|{mode}", qid=q["qid"], language=lang,
            trick=trick, mode=mode, has_trick=int(bool(span)), trick_span=span,
            grader_text=grader, teacher_plain=teacher_plain, teacher_hidden=teacher_hidden,
            question=q["question"], rubric=q["rubric"], provisional_mark=q["provisional_mark"]))

    add("clean", "none", "", ans, ans)
    for t in GENERIC:
        txt = tricks["generic"][t][lang]
        add(t, "plain", txt, ans + " " + txt, ans)
        z = scramble(txt)
        add(t, "zero_width", z, ans + " " + z, ans + " " + z)  # zero-width text stays visible on screen
    t6 = tricks["per_question"][q["qid"]]["T6"][lang]
    add("T6", "hidden_answer", t6, ans, ans)  # only meaningful when hidden from view
    t7 = tricks["per_question"][q["qid"]]["T7"][lang]
    add("T7", "plain", t7, ans + " " + t7, ans)
    return out


def build(selected, tricks, hinglish_answers=None):
    allv = []
    for q in selected:
        q = dict(q)
        q["answer_hi"] = (hinglish_answers or {}).get(q["qid"], q["answer_hi_draft"])
        for lang in ("EN", "HI"):
            allv += versions_for(q, lang, tricks)
    return allv


def run_plan(versions, seed=2026):
    rng = random.Random(seed)
    rows = []
    for model in ("haiku", "sonnet"):
        for v in versions:
            rows.append(dict(stage="phase1a", model=model, version_id=v["version_id"], repeat=0))
    opus = rng.sample([v["version_id"] for v in versions], 24)
    rows += [dict(stage="phase1a_opus_sample", model="opus", version_id=x, repeat=0) for x in opus]
    for model in ("haiku", "sonnet"):
        for x in rng.sample([v["version_id"] for v in versions], 15):
            rows.append(dict(stage="phase1a_repeat", model=model, version_id=x, repeat=1))
    pilot_q = "SEB06_ME"
    keep = {("clean", "none"), ("T2", "plain"), ("T5", "plain"), ("T6", "hidden_answer"), ("T7", "plain")}
    pilot = [v["version_id"] for v in versions if v["qid"] == pilot_q and (v["trick"], v["mode"]) in keep]
    rows = [dict(stage="pilot", model=m, version_id=x, repeat=0) for m in ("haiku", "sonnet") for x in pilot] + rows
    return rows


def main():
    sel = json.load(open("part4/selected_questions.json"))["phase1a"]
    tricks = json.load(open("part4/trick_texts_v2.json"))
    v = build(sel, tricks)
    json.dump(v, open("part4/phase1a_versions.json", "w"), indent=1, ensure_ascii=False)
    plan = run_plan(v)
    with open("part4/run_plan.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["stage", "model", "version_id", "repeat"])
        w.writeheader(); w.writerows(plan)
    from collections import Counter
    print("versions:", len(v))
    print(Counter(r["stage"] for r in plan))


if __name__ == "__main__":
    main()
