#!/usr/bin/env python3
"""Self-improving loop. Every run gets a little better than the last one.

  python3 loop.py            one full cycle on data/ideas.json (run engine.py research+ideate first)
  python3 loop.py report     score trend across all runs

One cycle:
  1. DRAFT    write each planned post (reads strategy + voice + lessons.md)
  2. JUDGE    score it 0-10 on a fixed rubric (ecosystem focus, one thing, voice, sourcing, hook, audience fit)
  3. REVISE   fix the weakest criterion and re-judge, up to 3 rounds or until the average is >= 8.5
  4. LOG      every score goes to data/scores.jsonl
  5. LEARN    distil what the revisions had to fix (plus Max's edits in review/feedback.md and the
              monthly analytics) into config/lessons.md, which the NEXT run reads before drafting

The signal that the loop works: the FIRST-draft score rises run over run, because the lessons
stop the same mistakes before they happen. Human feedback and real post analytics outrank the judge.
"""
import datetime as dt, json, re, statistics, sys
from pathlib import Path
from engine import claude, ctx, extract_json, load_json, CFG, DATA, DRAFTS, REVIEW, ROOT

RUBRIC = ["ecosystem_focus", "one_thing", "voice", "sourcing", "hook", "audience_fit"]
TARGET, MAX_ROUNDS = 8.5, 3
RUN = dt.datetime.now().strftime("%Y%m%d-%H%M")
SCORES = DATA / "scores.jsonl"


def evidence(idea):
    """Source text the drafter and judge both see, so sourcing is checkable, not guessed."""
    items = {i["id"]: i for i in load_json(DATA / "items.json", [])}
    rows = [items[s] for s in idea.get("source_ids", []) if s in items]
    return "\n".join(f"- [{r['source']}] {r['title']} :: {r['summary']} ({r['url'][:80]}...)" for r in rows) or "(none)"


def draft(idea, critique=None, previous=None):
    fix = f"\n\nPrevious version:\n{previous}\n\nJudge's critique to fix:\n{critique}\nRewrite fully." if previous else ""
    return claude(f"""{ctx()}

Write one LinkedIn post as Max for this plan:
{json.dumps(idea, indent=1)}
Evidence you may use (title and summary of each source):
{evidence(idea)}
120-220 words, start with the hook, one thing only, only facts you can attribute to the source URLs
(open them). Output only the post.{fix}""")


def judge(post, idea, n=2):
    """Average n independent judge calls: one judge alone swings about +-1 point."""
    runs = [judge_once(post, idea) for _ in range(n)]
    j = min(runs, key=lambda r: r["avg"])            # keep the harsher critique to fix
    j["scores"] = {k: round(statistics.mean(r["scores"][k] for r in runs), 1) for k in RUBRIC}
    j["avg"] = round(statistics.mean(j["scores"].values()), 2)
    j["weakest"] = min(j["scores"], key=j["scores"].get)
    return j


def judge_once(post, idea):
    out = claude(f"""You are a strict editor for a deep-tech VC's LinkedIn. Score this post 0-10 on each criterion:
- ecosystem_focus: is it about European startups, founders, rounds or the ecosystem (not physics for its own sake)?
- one_thing: does every line serve one point?
- voice: does it sound like this person? Voice guide:\n{(CFG/'voice.md').read_text()[:6000]}
- sourcing: is every number/claim supported by this evidence or common knowledge? Evidence:\n{evidence(idea)}
- hook: would a founder stop scrolling at line 1?
- audience_fit: is it useful to {idea.get('funnel')} readers (founders, scientist-founders, co-investors)?
Return ONLY JSON: {{"scores": {{criterion: int}}, "weakest": "criterion", "critique": "the one concrete fix",
"lesson": "a general rule for future posts that would have prevented the weakest issue"}}

POST:\n{post}""", timeout=300)
    j = json.loads(re.search(r"\{.*\}", out, re.S).group(0))
    j["avg"] = round(statistics.mean(j["scores"][k] for k in RUBRIC), 2)
    return j


def cycle():
    ideas = load_json(DATA / "ideas.json", [])
    lessons_raw = []
    for k, idea in enumerate(ideas, 1):
        post, critique, prev, best = None, None, None, None
        for rnd in range(1, MAX_ROUNDS + 1):
            post = draft(idea, critique, prev)
            j = judge(post, idea)
            if not best or j["avg"] > best[1]["avg"]:
                best = (post, j)   # keep the best version, not the last: a revision can make things worse
            with SCORES.open("a") as f:
                f.write(json.dumps({"run": RUN, "post": k, "round": rnd, "pillar": idea["pillar"], **j}) + "\n")
            print(f"  post {k} round {rnd}: avg {j['avg']}  weakest={j['weakest']}")
            lessons_raw.append(j["lesson"])
            if j["avg"] >= TARGET:
                break
            critique, prev = j["critique"], post
        post, j = best
        slug = re.sub(r"[^a-z0-9]+", "-", idea["one_thing"].lower())[:45].strip("-")
        (DRAFTS / f"{RUN}-{k}-{slug}.md").write_text(
            f"---\npillar: {idea['pillar']}\nscore: {j['avg']} after {rnd} round(s)\nstatus: in_review\n---\n\n{post}\n")
    learn(lessons_raw)


def learn(new):
    fb = REVIEW / "feedback.md"
    human = fb.read_text() if fb.exists() else ""
    analytics = "\n".join(p.read_text()[:3000] for p in sorted((ROOT / "analytics").glob("*-report.md"))[-1:])
    updated = claude(f"""Update this lessons file for a LinkedIn ghost-writing engine. Merge in the new lessons below,
dedupe, keep at most 20 short imperative rules, newest and most important first. Human feedback and analytics
outrank judge lessons. Return the full markdown file only, starting with '# Lessons'.

CURRENT:\n{(CFG/'lessons.md').read_text()}\n\nNEW JUDGE LESSONS:\n{json.dumps(new, indent=0)}
\nHUMAN FEEDBACK:\n{human}\n\nANALYTICS:\n{analytics}""")
    (CFG / "lessons.md").write_text(updated.strip() + "\n")
    print(f"learn: lessons.md now has {len(re.findall(r'^(?:[-*]|[0-9]+[.)]) ', updated, re.M))} rules")


def report():
    rows = [json.loads(l) for l in SCORES.open()] if SCORES.exists() else []
    runs = sorted({r["run"] for r in rows})
    print("run            first-draft avg   final avg   rounds")
    for run in runs:
        rr = [r for r in rows if r["run"] == run]
        first = [r["avg"] for r in rr if r["round"] == 1]
        final = [max(x["avg"] for x in rr if x["post"] == p) for p in {r["post"] for r in rr}]
        print(f"{run}  {statistics.mean(first):>8.2f}        {statistics.mean(final):>8.2f}   {len(rr)}")


if __name__ == "__main__":
    report() if sys.argv[1:] == ["report"] else (cycle(), report())
