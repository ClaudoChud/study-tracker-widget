CATEGORIES = {
    "GMAT":     ["gmat", "gmatclub", "target test prep", "Kaplanlearn"],
    "Language": ["duolingo", "anki", "busuu", "China Education Center"],
    "Studying": ["ECON 308", "ECON 306", "FINE 448", "ECON 313", "mycourses",
                 ".pdf", "- Excel", "- Word", "Underground_Economy", "Claude"],
    "YouTube":  ["youtube"],
    "Anime":    ["miruro", "crunchyroll"],
}
WORK = {"GMAT", "Studying", "Language"}   # categories that count as "working"
DISTRACTION = {"YouTube", "Anime"}         # all time here counts as GOONAGE

# Windows where not touching anything is normal (watching, not slacking)
WATCHING = ["youtube", "netflix", "miruro", "crunchyroll", "zoom", "teams", "lecture"]

PHONE_AFTER = 180    # 3 min without input = on your phone / zoned out
AWAY_AFTER  = 1800   # 30 min without input = you left the computer (not counted)

GOALS = {"GMAT": 120, "Studying": 180, "Language": 10, "YouTube": -25}  # min; negative = max

# A day is a SUCCESS (green) when every goal below reaches this share of its target.
# Some reached = amber, none reached = red.
SUCCESS = {"GMAT": 1.0, "Language": 1.0, "Studying": 1 / 3}