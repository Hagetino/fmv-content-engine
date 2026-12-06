#!/usr/bin/env python3
"""Comment assist: 20 minutes a day of comments is the highest-leverage distribution habit, and the
easiest to drop. This makes it a 5-minute job.

  python3 comments.py draft posts.txt     posts separated by a line '---' (first line of each = URL)
                                          -> review/comments-<date>.md with 3 options per post + "skip?" advice
  python3 comments.py watch               prints today's watchlist (founders, co-investors, ecosystem
                                          accounts from the network database, warmest first)

Three modes the team can choose from:
  1. DRAFT (built, default): Max pastes the posts he wants to answer (or a VA collects them from the
     watchlist); the engine drafts 3 options each in his measured voice; he picks, tweaks, posts.
  2. PREFILL (option): agent-browser opens each post in Max's own logged-in browser and types the chosen
     comment into the box. Max reads it and clicks Post himself. Same output, fewer clicks.
  3. FULL AUTO (not built on purpose): posting without a human breaks LinkedIn's User Agreement (no bots
     or automated activity), risks restricting Max's account, and one off-tone comment on a founder's
     funding post costs more trust than 100 good ones earn. Available only as a conscious team decision.
"""
import datetime as dt, sqlite3, sys
from pathlib import Path
from engine import claude, CFG, ROOT

TODAY = dt.date.today().isoformat()


def draft(path):
    posts = [p.strip() for p in Path(path).read_text().split("\n---\n") if p.strip()]
    out = [f"# Comment options {TODAY}\nPick one, edit freely, post yourself.\n"]
    for p in posts:
        url, body = (p.split("\n", 1) + [""])[:2]
        out.append(f"## {url}\n" + claude(f"""{(CFG/'voice.md').read_text()}

You draft LinkedIn comments for Dr. Maximilian Ochs (Principal, First Momentum Ventures, PhD physics,
pre-seed deep tech in Europe) on the post below. Rules: add something only he would add (a physics
angle, a data point from the Napkin, a European startup or lab working on the same thing, a sharp
question to the founder). Credit the founders by first name. 1-3 sentences, no "Great post!",
no pitching FMV, no hashtags, max one emoji. If commenting would look self-serving or the post is
off-topic for his pillars, say SKIP and why.

Return: Option A (adds a fact), Option B (asks a question), Option C (credits/congratulates with
substance), then one line "Skip?: yes/no + why".

POST:\n{body[:4000]}""", web=False) + "\n")
    f = ROOT / "review" / f"comments-{TODAY}.md"
    f.write_text("\n".join(out))
    print(f"comments: {f}")


def watch():
    db = ROOT / "data" / "network.db"
    con = sqlite3.connect(db)
    rows = con.execute("""SELECT name, org, segment, linkedin, signals FROM people
                          WHERE segment IN ('founder','scientist_founder','co_investor','ecosystem_builder')
                          ORDER BY signals DESC, segment LIMIT 30""").fetchall()
    print("Today's watchlist: open their recent activity, paste posts worth a comment into posts.txt")
    for n, o, s, li, sig in rows:
        print(f"- {n} ({o}, {s}, signals {sig}) {li or ''}")


if __name__ == "__main__":
    {"draft": lambda: draft(sys.argv[2]), "watch": watch}[sys.argv[1]]()
