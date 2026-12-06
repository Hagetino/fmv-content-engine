#!/usr/bin/env python3
"""Measure how Max actually writes, then check every draft against it.

  python3 voice_analysis.py                 profile corpus/max/*.txt -> data/voice_profile.json + "Measured voice" in config/voice.md
  python3 voice_analysis.py compare <file>  how far a draft is from his measured style

Two layers:
  1. Stylometrics (deterministic, plain Python): sentence length, first-person rate ("I" vs "we"),
     numbers and units per 100 words, emoji rate, em-dashes, exclamations, questions, bullets,
     and his recurring phrases. These are facts about his writing, not an AI's impression of it.
  2. Voice DNA (Claude): reads the same corpus and names his rhetorical moves (how he opens,
     explains, credits people and closes), with a quote for each, so the drafter can copy the moves.
"""
import json, re, statistics, sys
from collections import Counter
from pathlib import Path
from engine import claude, CFG, DATA

ROOT = Path(__file__).resolve().parent
CORPUS = ROOT / "corpus" / "max"
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿\U0001F1E6-\U0001F1FF]")
STOP = set("the a an and or of to in for on with is are be we it this that at as by from our their you your i".split())


def metrics(text: str) -> dict:
    words = re.findall(r"[A-Za-zÀ-ÿ'’]+", text)
    n = max(len(words), 1)
    sents = [s for s in re.split(r"(?<=[.!?])\s+|\n+", text) if len(s.split()) > 2]
    lw = [w.lower() for w in words]
    return {
        "words": n,
        "avg_sentence_words": round(statistics.mean(len(s.split()) for s in sents), 1) if sents else 0,
        "I_per_100w": round(100 * sum(w == "i" or w.startswith(("i'", "i’")) for w in lw) / n, 2),
        "we_us_our_per_100w": round(100 * sum(w in ("we", "us", "our") or w.startswith(("we'", "we’")) for w in lw) / n, 2),
        "numbers_per_100w": round(100 * len(re.findall(r"\d[\d.,]*\s?(?:%|€|M|k|kW|MW|V|VDC)?", text)) / n, 2),
        "emoji_per_100w": round(100 * len(EMOJI.findall(text)) / n, 2),
        "em_dash_per_100w": round(100 * text.count("—") / n, 2),
        "exclamations_per_100w": round(100 * text.count("!") / n, 2),
        "questions_per_100w": round(100 * text.count("?") / n, 2),
        "bullet_lines": len(re.findall(r"^\s*[-•]\s", text, re.M)),
    }


def phrases(text: str, k=12):
    lw = [w.lower() for w in re.findall(r"[A-Za-z'’]+", text)]
    grams = Counter(" ".join(lw[i:i + 3]) for i in range(len(lw) - 2))
    return [g for g, c in grams.most_common(60) if c > 1 and not all(w in STOP for w in g.split())][:k]


def profile():
    texts = {p.name: p.read_text() for p in sorted(CORPUS.glob("*.txt"))}
    written = "\n\n".join(t for name, t in texts.items() if "spoken" not in name)
    spoken = "\n".join(t for name, t in texts.items() if "spoken" in name)
    prof = {"written": metrics(written), "spoken": metrics(spoken) if spoken else None,
            "recurring_phrases": phrases(written + "\n" + spoken), "corpus": list(texts)}
    dna = claude(f"""Below is everything Dr. Maximilian Ochs has publicly written in his own name (LinkedIn posts),
plus quotes from an interview. Extract his voice DNA for a ghostwriter, as markdown bullets under these headings:
Openers, How he explains, Numbers and specifics, How he credits people, Closers and calls to action, Words he uses,
Words he never uses, Written vs spoken register. Each bullet: the move, then a short verbatim example in quotes.
Be specific to him; no generic advice. Max 25 bullets.

WRITTEN:\n{written}\n\nSPOKEN (interview quotes):\n{spoken}""", web=False)
    prof["dna"] = dna
    (DATA / "voice_profile.json").write_text(json.dumps(prof, indent=1, ensure_ascii=False))
    m = prof["written"]
    measured = f"""
## Measured voice (voice_analysis.py, corpus: {', '.join(prof['corpus'])})
Targets for drafts, from his own posts:
- ~{m['avg_sentence_words']} words per sentence; "I" {m['I_per_100w']}/100 words, "we/us/our" {m['we_us_our_per_100w']}/100 words
- {m['numbers_per_100w']} numbers or units per 100 words: he argues with concrete figures
- {m['emoji_per_100w']} emoji per 100 words (one as an opener marker, one before a call to action)
- {m['em_dash_per_100w']} em-dashes and {m['exclamations_per_100w']} exclamations per 100 words
- Recurring phrases: {', '.join(prof['recurring_phrases'][:8])}

{dna}
"""
    v = (CFG / "voice.md").read_text()
    v = v.split("\n## Measured voice")[0].rstrip() + "\n" + measured
    (CFG / "voice.md").write_text(v)
    print(json.dumps({k: prof[k] for k in ("written", "spoken", "recurring_phrases")}, indent=1, ensure_ascii=False))


def compare(path):
    prof = json.loads((DATA / "voice_profile.json").read_text())["written"]
    body = Path(path).read_text().split("---")[-1]
    d = metrics(body)
    print(f"{'metric':24} {'Max':>8} {'draft':>8}")
    for k in prof:
        if k != "words":
            flag = "  <- off" if prof[k] and abs(d[k] - prof[k]) / max(prof[k], 0.5) > 0.6 else ""
            print(f"{k:24} {prof[k]:>8} {d[k]:>8}{flag}")


if __name__ == "__main__":
    compare(sys.argv[2]) if sys.argv[1:2] == ["compare"] else profile()
