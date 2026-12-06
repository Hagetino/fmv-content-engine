#!/usr/bin/env python3
"""Ecosystem network database for the FMV team, modelled on the master-contact-database pattern
I run at i5growth (Airtable master DB + per-teammate "LinkedIn Network" tags + dedup + invite campaigns).

Idea: one master list of everyone who matters in European deep tech (startups, founders, angels,
co-investors, TTOs, accelerators, ecosystem builders), and for each person WHO ON THE TEAM already
knows them. That turns cold outreach into warm intros and stops two partners pinging the same founder.

  python3 network.py init
  python3 network.py import people.csv               add people; pre-import dedup on normalised LinkedIn URL / email
  python3 network.py connections <teammate> Connections.csv
                                                     tag who already knows whom (LinkedIn "Get a copy of your data" export)
  python3 network.py week <teammate> [100]           this week's queue for one teammate: warm intros first, then
                                                     cold connects ranked by segment weight + engagement signals
  python3 network.py mark <id> <stage>               identified -> requested -> connected -> conversation -> relationship
  python3 network.py signal <id> <text>              they liked/commented on a post, met at an event, pitched us
  python3 network.py learn                           loop: re-weight segments by real acceptance/conversation rates
  python3 network.py stats

A human sends every request: no LinkedIn automation, no scraping behind a login.
"""
import csv, datetime as dt, json, re, sqlite3, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB, WEIGHTS = ROOT / "data" / "network.db", ROOT / "data" / "segment_weights.json"
TODAY = dt.date.today().isoformat()
STAGES = ["identified", "requested", "connected", "conversation", "relationship"]

# Starting weights: why each segment matters to a pre-seed deep-tech fund. `learn` adjusts these from results.
DEFAULT_WEIGHTS = {
    "founder":           5,  # founders of European deep-tech startups: the deal flow itself
    "scientist_founder": 5,  # PhDs/postdocs about to spin out (KIT, TUM, ETH, DESY, MPI, Fraunhofer): deal flow before anyone else
    "tto_accelerator":   4,  # tech-transfer offices, accelerators, university founder clubs: repeatable deal-flow sources
    "angel":             3,  # operator angels in hardware/AI: co-investors and references
    "co_investor":       3,  # seed/Series A deep-tech VCs, CVCs, SPRIND/EIC/HTGF: syndicates and follow-ons
    "ecosystem_builder": 3,  # Sifted, Slush, Bits & Pretzels, Hello Tomorrow, podcast hosts: reach
    "lp":                2,  # family offices, funds of funds: next fund
    "talent":            2,  # senior hardware engineers for portfolio hiring
}


def weights():
    return json.loads(WEIGHTS.read_text()) if WEIGHTS.exists() else dict(DEFAULT_WEIGHTS)


def norm_li(url):
    m = re.search(r"linkedin\.com/in/([^/?#]+)", url or "", re.I)
    return m.group(1).lower() if m else None


def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def init():
    DB.parent.mkdir(exist_ok=True)
    db().executescript("""
    CREATE TABLE IF NOT EXISTS companies(id INTEGER PRIMARY KEY, name TEXT, domain TEXT UNIQUE, kind TEXT, stage TEXT, notes TEXT);
    CREATE TABLE IF NOT EXISTS people(
      id INTEGER PRIMARY KEY, name TEXT, role TEXT, org TEXT, segment TEXT, topic TEXT,
      source_url TEXT, linkedin TEXT, li_key TEXT UNIQUE, email TEXT,
      stage TEXT DEFAULT 'identified', owner TEXT, signals INTEGER DEFAULT 0, last_touch TEXT, added TEXT);
    CREATE TABLE IF NOT EXISTS network(person_id INTEGER, teammate TEXT, since TEXT, UNIQUE(person_id, teammate));
    CREATE TABLE IF NOT EXISTS touches(person_id INTEGER, date TEXT, kind TEXT, note TEXT);
    """)
    print(f"init: {DB}")


def find(con, li_key, email):
    # pre-import dedup: LinkedIn profile first, then email. Name-only matches are never merged.
    if li_key and (r := con.execute("SELECT id FROM people WHERE li_key=?", (li_key,)).fetchone()):
        return r["id"]
    if email and (r := con.execute("SELECT id FROM people WHERE lower(email)=lower(?)", (email,)).fetchone()):
        return r["id"]


def import_csv(path):
    con, new, dup = db(), 0, 0
    for r in csv.DictReader(open(path)):
        li = r.get("linkedin_url") or r.get("linkedin")
        if find(con, norm_li(li), r.get("email")):
            dup += 1
            continue
        con.execute("INSERT INTO people(name,role,org,segment,topic,source_url,linkedin,li_key,email,added) VALUES(?,?,?,?,?,?,?,?,?,?)",
                    (r["name"], r.get("role"), r.get("org"), r["segment"], r.get("topic"), r.get("source_url"),
                     li, norm_li(li), r.get("email"), TODAY))
        new += 1
    con.commit()
    print(f"import: {new} new, {dup} already in the database (reused, not duplicated)")


def connections(teammate, path):
    # LinkedIn Connections.csv has 3 note lines before the header
    lines = open(path, encoding="utf-8-sig").read().splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith("First Name"))
    con, tagged, unmatched = db(), 0, 0
    for r in csv.DictReader(lines[start:]):
        pid = find(con, norm_li(r.get("URL")), r.get("Email Address"))
        if not pid:
            unmatched += 1
            continue
        con.execute("INSERT OR IGNORE INTO network VALUES(?,?,?)", (pid, teammate, r.get("Connected On")))
        tagged += 1
    con.commit()
    print(f"connections: {tagged} people tagged as known by {teammate}; {unmatched} connections not in the database")


def week(teammate, n=100):
    con, w = db(), weights()
    rows = con.execute("""SELECT p.*, group_concat(n.teammate) AS known_by FROM people p
                          LEFT JOIN network n ON n.person_id=p.id GROUP BY p.id""").fetchall()
    warm = [p for p in rows if p["known_by"] and teammate not in p["known_by"].split(",") and p["stage"] == "identified"]
    cold = [p for p in rows if not p["known_by"] and p["stage"] == "identified"]
    rank = lambda p: w.get(p["segment"], 1) + 2 * p["signals"]
    warm.sort(key=rank, reverse=True); cold.sort(key=rank, reverse=True)
    batch = (warm + cold)[:int(n)]
    out = [f"# {teammate}: network queue {TODAY} ({len(batch)} people)\n",
           "Warm intros first (a teammate already knows them), then cold connects. ~20 a day, sent by hand.\n"]
    for p in batch:
        how = f"ask {p['known_by']} for an intro" if p["known_by"] else "connect"
        note = subprocess.run(["claude", "-p", f"Write a LinkedIn connection note from {teammate} (First Momentum Ventures, "
                               f"pre-seed deep tech in Europe) to {p['name']}, {p['role']} at {p['org']}. Context: {p['topic']}. "
                               "Under 200 characters, warm, specific to their startup or work, honest, no pitch. Only the note."],
                              capture_output=True, text=True).stdout.strip()
        out.append(f"## [{p['id']}] {p['name']} · {p['role']}, {p['org']} · {p['segment']} · **{how}**\n{p['linkedin'] or ''}\n\n> {note}\n")
    f = ROOT / "review" / f"network-{teammate.lower().replace(' ', '-')}-{TODAY}.md"
    f.write_text("\n".join(out))
    print(f"week: {f}  ({sum(1 for p in batch if p['known_by'])} warm, {sum(1 for p in batch if not p['known_by'])} cold)")


def mark(pid, stage, owner=None):
    assert stage in STAGES, STAGES
    con = db()
    con.execute("UPDATE people SET stage=?, last_touch=?, owner=coalesce(?, owner) WHERE id=?", (stage, TODAY, owner, pid))
    con.execute("INSERT INTO touches VALUES(?,?,?,?)", (pid, TODAY, "stage", stage))
    con.commit()


def signal(pid, text):
    con = db()
    con.execute("UPDATE people SET signals=signals+1 WHERE id=?", (pid,))
    con.execute("INSERT INTO touches VALUES(?,?,?,?)", (pid, TODAY, "signal", text))
    con.commit()


def learn():
    """Loop: segments that accept and turn into conversations get more of next week's 100 slots."""
    con, w = db(), weights()
    for seg in w:
        sent = con.execute("SELECT COUNT(*) FROM people WHERE segment=? AND stage!='identified'", (seg,)).fetchone()[0]
        if sent < 10:   # not enough data yet: keep the prior
            continue
        good = con.execute("SELECT COUNT(*) FROM people WHERE segment=? AND stage IN ('conversation','relationship')", (seg,)).fetchone()[0]
        acc = con.execute("SELECT COUNT(*) FROM people WHERE segment=? AND stage IN ('connected','conversation','relationship')", (seg,)).fetchone()[0]
        score = 0.4 * acc / sent + 0.6 * good / sent           # conversations count more than accepts
        w[seg] = round(0.7 * w[seg] + 0.3 * (1 + 9 * score), 2)  # move 30% towards what the data says
    WEIGHTS.write_text(json.dumps(w, indent=1))
    print("learn:", w)


def stats():
    con = db()
    for r in con.execute("SELECT segment, stage, COUNT(*) c FROM people GROUP BY 1,2 ORDER BY 1,2"):
        print(f"{r['segment']:18} {r['stage']:13} {r['c']}")
    for r in con.execute("SELECT teammate, COUNT(*) c FROM network GROUP BY 1"):
        print(f"known by {r['teammate']}: {r['c']}")


if __name__ == "__main__":
    a = sys.argv[1:]
    {"init": init, "import": lambda: import_csv(a[1]), "connections": lambda: connections(a[1], a[2]),
     "week": lambda: week(a[1], *a[2:3]), "mark": lambda: mark(*a[1:4]), "signal": lambda: signal(a[1], " ".join(a[2:])),
     "learn": learn, "stats": stats}[a[0]]()
