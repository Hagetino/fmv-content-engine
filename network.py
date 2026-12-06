#!/usr/bin/env python3
"""Network engine: a database of the people Max should know in European deep tech,
and a weekly person-by-person connect queue. Drafts notes only; a human sends every request
(no LinkedIn automation or scraping behind a login, which breaks LinkedIn's terms and gets accounts restricted).

  python3 network.py init                 create data/network.db
  python3 network.py import people.csv    add people (name,role,org,segment,source_url,linkedin_url,topic)
  python3 network.py week [100]           pick this week's batch by priority, draft a note each -> review/connect-<date>.md
  python3 network.py mark <id> <stage>    identified -> requested -> connected -> conversation -> relationship
  python3 network.py signal <id> <text>   log an engagement signal (liked/commented on Max's post, met at event)
  python3 network.py stats                funnel by segment
"""
import csv, datetime as dt, sqlite3, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "network.db"
TODAY = dt.date.today().isoformat()

# Who matters, and why: each segment maps to a pillar and to a business goal of the fund.
SEGMENTS = {
    "scientist_founder": 5,  # PhDs/postdocs about to spin out: future pre-seed deal flow (pillar 1+2)
    "spinout_founder":   5,  # founders of fresh spinouts (KIT, TUM, ETH, DESY, MPI, Fraunhofer)
    "tto_lab_head":      4,  # tech-transfer offices and professors: repeatable deal-flow source
    "co_investor":       3,  # deep-tech VCs, CVCs, SPRIND/EIC/HTGF people: syndicates for follow-ons
    "lp":                3,  # family offices, funds of funds: Fund III
    "media_stage":       2,  # podcast hosts, journalists (Sifted, Handelsblatt), event organisers: reach
    "talent":            2,  # senior hardware engineers for portfolio hiring
}
STAGES = ["identified", "requested", "connected", "conversation", "relationship"]


def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def init():
    DB.parent.mkdir(exist_ok=True)
    db().executescript("""
    CREATE TABLE IF NOT EXISTS people(
      id INTEGER PRIMARY KEY, name TEXT, role TEXT, org TEXT, segment TEXT, topic TEXT,
      source_url TEXT, linkedin_url TEXT UNIQUE, stage TEXT DEFAULT 'identified',
      signals INTEGER DEFAULT 0, last_touch TEXT, added TEXT);
    CREATE TABLE IF NOT EXISTS touches(person_id INTEGER, date TEXT, kind TEXT, note TEXT);
    """)
    print(f"init: {DB}")


def import_csv(path):
    con, n = db(), 0
    for r in csv.DictReader(open(path)):
        try:
            con.execute("INSERT INTO people(name,role,org,segment,topic,source_url,linkedin_url,added) VALUES(?,?,?,?,?,?,?,?)",
                        (r["name"], r.get("role"), r.get("org"), r["segment"], r.get("topic"),
                         r.get("source_url"), r.get("linkedin_url"), TODAY))
            n += 1
        except sqlite3.IntegrityError:
            pass
    con.commit()
    print(f"import: {n} new people")


def priority(p):
    # segment weight + warm signals (people already engaging with Max's content go first)
    return SEGMENTS.get(p["segment"], 1) + 2 * p["signals"]


def week(n=100):
    con = db()
    people = sorted(con.execute("SELECT * FROM people WHERE stage='identified'"), key=priority, reverse=True)[:int(n)]
    lines = [f"# Connect queue {TODAY} ({len(people)} people)\n",
             "Send by hand, ~20 a day. After sending: `python3 network.py mark <id> requested`.\n"]
    for p in people:
        prompt = (f"Write a LinkedIn connection note from Dr. Maximilian Ochs (Principal at First Momentum Ventures, "
                  f"PhD physics, pre-seed deep tech) to {p['name']}, {p['role']} at {p['org']}. Topic: {p['topic']}. "
                  f"Under 200 characters, warm, specific, honest, no pitch, no flattery. Only the note.")
        note = subprocess.run(["claude", "-p", prompt], capture_output=True, text=True).stdout.strip()
        lines.append(f"## [{p['id']}] {p['name']} · {p['role']}, {p['org']} · {p['segment']}\n{p['linkedin_url']}\n\n> {note}\n")
    out = ROOT / "review" / f"connect-{TODAY}.md"
    out.write_text("\n".join(lines))
    print(f"week: {out}")


def mark(pid, stage):
    assert stage in STAGES, STAGES
    con = db()
    con.execute("UPDATE people SET stage=?, last_touch=? WHERE id=?", (stage, TODAY, pid))
    con.execute("INSERT INTO touches VALUES(?,?,?,?)", (pid, TODAY, "stage", stage))
    con.commit()


def signal(pid, text):
    con = db()
    con.execute("UPDATE people SET signals=signals+1 WHERE id=?", (pid,))
    con.execute("INSERT INTO touches VALUES(?,?,?,?)", (pid, TODAY, "signal", text))
    con.commit()


def stats():
    for r in db().execute("SELECT segment, stage, COUNT(*) c FROM people GROUP BY 1,2 ORDER BY 1,2"):
        print(f"{r['segment']:18} {r['stage']:13} {r['c']}")


if __name__ == "__main__":
    a = sys.argv[1:]
    {"init": init, "import": lambda: import_csv(a[1]), "week": lambda: week(*a[1:2]),
     "mark": lambda: mark(a[1], a[2]), "signal": lambda: signal(a[1], " ".join(a[2:])), "stats": stats}[a[0]]()
