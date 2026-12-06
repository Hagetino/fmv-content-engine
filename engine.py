#!/usr/bin/env python3
"""Personal-brand content engine for a VC investor (FMV case study prototype).

Stages (run all with `python3 engine.py run`, or one at a time):
  research   pull RSS/arXiv/news -> data/items.json (new items only, deduped)
  ideate     claude -p picks ideas per pillar (40/40/20 mix, one thing per post) -> data/ideas.json
  draft      claude -p writes each idea in the person's voice -> drafts/*.md
  check      claude -p flags every claim without a source -> appended to each draft
  queue      builds review/queue.md for the person (approve / edit / kill)
  learn      folds review/feedback.md into config/voice.md (the loop that makes drafts sound like him)
  interview  biweekly 20-min interview questions mapped to the pillars -> interviews/
  analytics  reads a LinkedIn analytics CSV export -> analytics/report.md

LLM steps use the local Claude Code CLI (`claude -p`), so the engine runs on the Mac mini
on a launchd schedule with no extra API keys. Nothing is ever posted automatically.
"""
import datetime as dt, hashlib, json, re, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CFG, DATA, DRAFTS, REVIEW = ROOT / "config", ROOT / "data", ROOT / "drafts", ROOT / "review"
for d in (DATA, DRAFTS, REVIEW, ROOT / "interviews", ROOT / "analytics"):
    d.mkdir(exist_ok=True)
TODAY = dt.date.today().isoformat()


def claude(prompt: str, timeout=600, web=True) -> str:
    # web=True lets the draft and fact-check steps open the source URLs (headless runs need explicit permission)
    args = ["claude", "-p", prompt] + (["--allowedTools", "WebFetch,WebSearch"] if web else [])
    r = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        sys.exit(f"claude -p failed: {r.stderr[:500]}")
    return r.stdout.strip()


def load_json(p: Path, default):
    return json.loads(p.read_text()) if p.exists() else default


def extract_json(text: str):
    m = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    return json.loads(m.group(1) if m else text[text.find("["): text.rfind("]") + 1])


def ctx() -> str:
    return "\n\n".join((CFG / f).read_text() for f in ("strategy.md", "voice.md", "lessons.md") if (CFG / f).exists())


# 1. research ---------------------------------------------------------------
def research():
    src = load_json(CFG / "sources.json", {})
    seen = set(load_json(DATA / "seen.json", []))
    items = []
    for feed in src["rss"]:
        try:
            req = urllib.request.Request(feed["url"], headers={"User-Agent": "content-engine/0.1"})
            root = ET.fromstring(urllib.request.urlopen(req, timeout=20).read())
        except Exception as e:
            print(f"  skip {feed['name']}: {e}")
            continue
        n = 0
        for it in root.iter("item"):
            title, link = (it.findtext("title") or "").strip(), (it.findtext("link") or "").strip()
            key = hashlib.sha1(link.encode()).hexdigest()[:12]
            if not link or key in seen:
                continue
            desc = re.sub("<[^>]+>", "", it.findtext("description") or "")[:400]
            items.append({"id": key, "source": feed["name"], "pillar_hint": feed["pillar_hint"],
                          "title": title, "url": link, "summary": desc})
            seen.add(key)
            n += 1
            if n >= src.get("max_items_per_feed", 8):
                break
        print(f"  {feed['name']}: {n} new")
    (DATA / "items.json").write_text(json.dumps(items, indent=1))
    (DATA / "seen.json").write_text(json.dumps(sorted(seen)))
    print(f"research: {len(items)} new items")


# 2. ideate -----------------------------------------------------------------
def ideate(n=3):
    items = load_json(DATA / "items.json", [])
    if not items:
        return print("ideate: no new items")
    prompt = f"""{ctx()}

You plan this week's {n} LinkedIn posts for Max. Pick from the research items below.
Keep the 40/40/20 pillar mix across weeks (for {n} posts: pillar 1, pillar 2, then pillar 1/2/3 by best material).
Each post conveys exactly ONE thing. At least one post per week should be a data-curation post if the items allow it.
Only use items whose facts are in the item text or at its URL. Skip hype without substance.

Return ONLY a JSON array, each object:
{{"pillar": 1|2|3, "funnel": "TOFU|MOFU|BOFU", "format": "text+image|data-curation|carousel",
  "one_thing": "the single point in one sentence", "type": "story|take|framework|list|news",
  "hook": "first line, under 12 words", "why_this_post": "why this serves the pillar and audience",
  "source_ids": ["..."], "source_urls": ["..."]}}

Research items:
{json.dumps(items, indent=0)[:30000]}"""
    ideas = extract_json(claude(prompt))
    (DATA / "ideas.json").write_text(json.dumps(ideas, indent=1))
    for i in ideas:
        print(f"  P{i['pillar']} {i['format']}: {i['one_thing']}")


# 3. draft + 4. check ---------------------------------------------------------
def draft():
    for k, idea in enumerate(load_json(DATA / "ideas.json", []), 1):
        prompt = f"""{ctx()}

Write one LinkedIn post as Max, in his voice, for this plan:
{json.dumps(idea, indent=1)}

Rules: 120-220 words. Start with the hook. Every line serves the one_thing; cut anything that doesn't.
Use only facts you can attribute to the source URLs (open them if needed). If format is data-curation,
add after the post a section "VISUAL BRIEF" (dataset columns, chart type, 3 patterns Max comments on)
and a section "DATASET" with the rows and a source URL per row.
Output the post text, then the sections. No preamble."""
        body = claude(prompt)
        check = claude(f"""Fact-check this LinkedIn draft. List every factual claim (numbers, names, dates, technical facts)
and mark each SOURCED (give URL from {idea.get('source_urls')}) or UNVERIFIED. Then one line: PASS if nothing is
UNVERIFIED, else FIX. Also flag if the post says more than one thing. Be brief.\n\n{body}""")
        slug = re.sub(r"[^a-z0-9]+", "-", idea["one_thing"].lower())[:50].strip("-")
        out = DRAFTS / f"{TODAY}-{k}-{slug}.md"
        out.write_text(f"""---
pillar: {idea['pillar']} ({idea['funnel']})
format: {idea['format']}
one_thing: {idea['one_thing']}
why: {idea.get('why_this_post','')}
sources: {', '.join(idea.get('source_urls', []))}
status: in_review
---

{body}

## Fact check
{check}
""")
        print(f"  draft -> {out.name}")
    queue()


# 5. review queue -------------------------------------------------------------
def queue():
    rows = [f"# Review queue {TODAY}\n",
            "For each draft: APPROVE, EDIT (write the change in feedback.md) or KILL. Takes ~10 min a week.\n"]
    for f in sorted(DRAFTS.glob("*.md")):
        if "status: in_review" in f.read_text():
            rows.append(f"- [ ] {f.name}")
    (REVIEW / "queue.md").write_text("\n".join(rows) + "\n")
    print(f"queue: {REVIEW / 'queue.md'}")


# 6. learn from feedback -------------------------------------------------------
def learn():
    fb = REVIEW / "feedback.md"
    if not fb.exists() or not fb.read_text().strip():
        return print("learn: no feedback yet")
    new_voice = claude(f"""Here is the current voice guide and the person's edit feedback on drafts.
Update the voice guide so future drafts would not need these edits. Keep its structure, keep it short,
return the full updated markdown only.\n\nVOICE GUIDE:\n{(CFG/'voice.md').read_text()}\n\nFEEDBACK:\n{fb.read_text()}""")
    (CFG / "voice.md").write_text(new_voice + "\n")
    fb.rename(REVIEW / f"feedback-{TODAY}.applied.md")
    print("learn: voice.md updated")


# 7. biweekly interview ---------------------------------------------------------
def interview():
    out = ROOT / "interviews" / f"{TODAY}-questions.md"
    out.write_text(claude(f"""{ctx()}

Write 8 interview questions for a 20-minute call with Max (2-3 per pillar) that will pull out stories,
opinions and frameworks only he has: recent deep dives, what surprised him in pitches, physics he finds
underrated, mistakes hardware founders make when raising. Public-safe topics only. Numbered list, no preamble.""") + "\n")
    print(f"interview: {out}  (record the call, transcribe with whisper.cpp, drop the .txt in interviews/ as research input)")


# 8. analytics --------------------------------------------------------------------
def analytics(csv_path: str):
    report = claude(f"""{ctx()}

Below is a LinkedIn post analytics export. Find which pillars, formats, hooks and posting days work,
compare against the 40/40/20 plan, and give 3 concrete changes for next month. Short markdown.\n\n{Path(csv_path).read_text()[:40000]}""")
    (ROOT / "analytics" / f"{TODAY}-report.md").write_text(report + "\n")
    print("analytics: report written")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "run":
        research(); ideate(); draft()
    elif cmd == "analytics":
        analytics(sys.argv[2])
    else:
        globals()[cmd]()
