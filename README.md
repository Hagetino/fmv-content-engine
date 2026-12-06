# FMV personal-brand engine

Built for the First Momentum Ventures Platform Associate case study (part 2: personal branding), 6 December 2026.
Case site: `case-site/` (password protected on Vercel). This repo is the working system behind Part 2; the films and inspiration boards are in [fmv-case-films](https://github.com/Hagetino/fmv-case-films).

**Goal:** make Dr. Maximilian Ochs the deep-tech VC European founders call first, with about 10 minutes a week of his time for content.
**Rule:** the engine drafts, scores, queues and learns. A person posts, sends and comments. Nothing goes out automatically.

## How it works

```
corpus/max ──► voice_analysis.py ──► config/voice.md (measured voice + voice DNA)
                                          │
engine.py   research ─► ideate ─► draft ─► fact-check ─► review/queue.md ─► Max approves ─► posts by hand
loop.py     draft ─► 2 judges ─► revise ≤3 ─► keep best ─► data/scores.jsonl ─► config/lessons.md ─┐
              ▲                                                                                      │
              └──────────────────────── next run reads the lessons ◄─────────────────────────────────┘
network.py  ecosystem DB ─► Connections.csv per teammate ─► weekly queue (warm intros first) ─► learn
comments.py posts Max wants to answer ─► 3 options in his voice + "skip?" ─► he posts
```

| File | What it does | Why |
|---|---|---|
| `config/strategy.md` | Positioning, 3 pillars (40/40/20), rules, formats, cadence | Change the strategy in one place, not inside prompts |
| `corpus/max/` | Everything Max has written publicly in his own name, plus interview quotes | The voice has to come from him, not from a generic "VC tone" |
| `voice_analysis.py` | Stylometrics (sentence length, I vs we, numbers, emoji, dashes, phrases) + Claude-extracted voice DNA | Measurable targets for every draft; `compare` flags a draft that drifts |
| `engine.py` | Weekly research → ideas → drafts → fact-check → review queue; biweekly interview questions; monthly analytics | About 80% of the work, automated |
| `loop.py` | Draft, judge with 2 judges on 6 criteria, revise, keep the best, write lessons for the next run | Each run should start better than the last |
| `network.py` | Ecosystem database (startups, founders, angels, co-investors, TTOs, LPs), who-knows-whom from LinkedIn exports, dedup before import, weekly queue, segment re-weighting | Warm intros over cold outreach; the network belongs to the firm |
| `comments.py` | 3 comment options per post in Max's voice, or a reason to skip | 20 minutes of daily comments down to 5 |
| `launchd/` | Weekly schedule on the Mac mini | Runs Monday 07:00 with no one starting it |
| `examples/` | Real output from the runs on 6 Dec | Proof it runs |

## Run it

Needs Python 3.11+ and the [Claude Code](https://claude.com/claude-code) CLI (`claude -p`). No other API keys.

```bash
python3 voice_analysis.py                    # profile Max's voice
python3 engine.py run                        # research + ideas + drafts + fact-check + review queue
python3 loop.py && python3 loop.py report    # improvement cycle + score trend
python3 network.py init
python3 network.py import people.csv
python3 network.py connections Sebastian Connections.csv
python3 network.py week Max 100
python3 comments.py draft posts.txt
```

## Results from 6 Dec (honest version)

- **Voice analysis:** Max writes as "we" far more than "I" (2.2 vs 0.5 per 100 words). He uses em-dashes, an emoji as an opener marker, hard units with a now-vs-later comparison in brackets ("1 MW per rack (vs. 30 to 120 kW today)"), and credits co-investors with "and us, First Momentum". The judge-written lessons had been pushing drafts towards "I", so the measured data now overrides them.
- **Loop:** 3 runs on the same 3 ideas. The first-draft scores were 6.95, 6.50 and 6.39, and the best version scored 7.11, 7.33 and 7.11. That is no measurable gain yet. With 3 posts per run the score is noisy (about ±1), and run 3 used a stricter judge. The drafts themselves did change: they now lead with European founders and end with an ask to founders. The next step is a fixed set of 10 test ideas with a frozen judge, and Max's real edits as the score that matters.
- **Network:** tested on placeholder records. Dedup caught the same profile in a different URL format, and a teammate's connection turned a cold connect into "ask Sebastian for an intro".

## Why the network design looks like this

It copies the master contact database I run at i5growth: one deduplicated master list, a "LinkedIn Network" tag per teammate built from LinkedIn data exports, invite campaigns per teammate, and duplicate checks before import. At FMV the same design means the network belongs to the firm rather than to one person's inbox.

## What's deliberately not automated

Posting and commenting. Connection requests are the one exception: the queue is built automatically and, if Max switches it on, sent by a tool at a human pace (about 100 a week, inside LinkedIn's invite limit, paused on any warning, no automated follow-ups). That carries some account risk, because LinkedIn's User Agreement prohibits automated activity, so it's capped and his call. For everything else: an investor's account is the brand, and one off-tone comment on a founder's funding post costs more trust than many good ones earn. `comments.py` documents an optional prefill mode, where the browser types the comment and Max clicks Post.

## Tools used

Claude Code (Opus) built, ran and tested all of this in one session. It runs on the Claude Code CLI, Python and SQLite, with whisper.cpp for interviews and launchd for scheduling. The network pattern comes from my i5growth contact database, built with Codex. The content method draws on short-form videos by a LinkedIn ghostwriter for founders.
