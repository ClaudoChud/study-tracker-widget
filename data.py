# data.py — loads the database and labels every sample (no pandas needed)
import re
import sqlite3
from datetime import datetime, date, timedelta
from pathlib import Path
from config import CATEGORIES, WORK, DISTRACTION, WATCHING, PHONE_AFTER, AWAY_AFTER, GOALS, SUCCESS, LEVEL_UP

DB = Path(__file__).with_name("activity.db")
SAMPLE_MIN = 5 / 60   # each row = 5 seconds


def fmt(minutes):
    m = int(round(minutes))
    return f"{m // 60}h{m % 60:02d}" if m >= 60 else f"{m} min"


def matches(word, title):
    """Short keywords (DI, VR…) must be a whole word, longer ones can be inside a word."""
    w = word.lower()
    if len(w) <= 3:
        return re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", title) is not None
    return w in title


def categorize(title):
    t = title.lower()
    for cat, words in CATEGORIES.items():
        if any(matches(w, t) for w in words):
            return cat
    return "Other"


def is_watching(title):
    t = title.lower()
    return any(w.lower() in t for w in WATCHING)


def load_rows(day=None):
    """Every sample as a dict (ts, app, title, idle, category, state). Pass a date to get one day only."""
    query, params = "SELECT ts, app, title, idle FROM samples", ()
    if day is not None:                       # only read the rows of that day
        query += " WHERE ts >= ? AND ts < ?"
        params = (day.isoformat(), (day + timedelta(days=1)).isoformat())
    with sqlite3.connect(DB) as con:
        raw = con.execute(query + " ORDER BY ts", params).fetchall()
    rows = [{"ts": datetime.fromisoformat(ts), "app": app, "title": title or "", "idle": idle or 0}
            for ts, app, title, idle in raw]

    # Cut the rows into stretches: a new stretch starts every time you touched something.
    # Untouched, idle grows by ~5 s per row; if it grew by less, there was an input in between.
    stretches, current = [], []
    for r in rows:
        if current and r["idle"] < current[-1]["idle"] + 4:
            stretches.append(current)
            current = []
        current.append(r)
    if current:
        stretches.append(current)

    # Label every row: active / phone / away
    for stretch in stretches:
        length = max(r["idle"] for r in stretch)
        for r in stretch:
            r["category"] = categorize(r["title"])
            if is_watching(r["title"]):
                r["state"] = "active"          # watching a video without touching = still watching
            elif length >= AWAY_AFTER:
                r["state"] = "away"
            elif length >= PHONE_AFTER:
                r["state"] = "phone"
            else:
                r["state"] = "active"
    return rows


def minutes(rows, condition):
    return sum(1 for r in rows if condition(r)) * SAMPLE_MIN


def day_stats(rows):
    """Studying, GOONAGE, Efficiency and minutes per category for a list of rows."""
    studying = minutes(rows, lambda r: r["category"] in WORK and r["state"] == "active")
    phone    = minutes(rows, lambda r: r["category"] not in DISTRACTION | set(LEVEL_UP)
                                       and r["state"] == "phone")
    videos   = minutes(rows, lambda r: r["category"] in DISTRACTION and r["state"] != "away")
    goonage  = phone + videos
    total = studying + goonage
    efficiency = studying / total * 100 if total else 0

    per_category = {}
    for r in rows:
        if r["state"] == "active":
            per_category[r["category"]] = per_category.get(r["category"], 0) + SAMPLE_MIN

    return {"studying": studying, "phone": phone, "videos": videos, "goonage": goonage,
            "efficiency": efficiency, "per_category": per_category}


def day_verdict(s):
    """Colour of a day ('green' / 'amber' / 'red' / 'none') + its main cause in one short line."""
    if not s["per_category"] and not s["goonage"]:
        return "none", "no data"

    checks = []                                   # (goal, minutes done, minutes needed, reached?)
    for cat, share in SUCCESS.items():
        need = GOALS[cat] * share
        done = s["per_category"].get(cat, 0)
        checks.append((cat, done, need, done >= need))
    reached = sum(ok for *_, ok in checks)

    if reached == len(checks):                    # success: what went best
        cat, done, need, _ = max(checks, key=lambda c: c[1] / c[2] if c[2] else 0)
        return "green", f"✓ {cat} {fmt(done)} ({done / need:.0%} of target)"

    # failure: the goal with the most minutes missing
    cat, done, need, _ = max((c for c in checks if not c[3]), key=lambda c: c[2] - c[1])
    colour = "amber" if reached else "red"
    if s["goonage"] >= need - done:               # the time was there, it went to distraction
        return colour, f"✗ GOONAGE {fmt(s['goonage'])} · {cat} {fmt(done)}/{fmt(need)}"
    return colour, f"✗ {cat} {fmt(done)} / {fmt(need)}"


if __name__ == "__main__":
    today = load_rows(date.today())
    s = day_stats(today)

    print("Minutes per category today:")
    for cat, mins in sorted(s["per_category"].items(), key=lambda x: -x[1]):
        print(f"  {cat:<10} {mins:5.1f}")

    print(f"\nStudying:   {s['studying']:.0f} min")
    print(f"GOONAGE:    {s['goonage']:.0f} min  (phone {s['phone']:.0f} + YouTube/anime {s['videos']:.0f})")
    print(f"Efficiency: {s['efficiency']:.0f} %")

    print("\nLast 7 days:")
    for back in range(6, -1, -1):
        d = date.today() - timedelta(days=back)
        colour, cause = day_verdict(day_stats(load_rows(d)))
        print(f"  {d:%a %d %b}  {colour:<6} {cause}")