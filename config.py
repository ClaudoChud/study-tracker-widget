# Checked from top to bottom: the first category with a matching word wins.
# Keywords of 3 letters or fewer (DI, VR, PPP…) must be a whole word; longer ones can be inside a word.
CATEGORIES = {
    "Finance Lvl Up": ["project finance", "infrastructure", "infra", "Renewables Valuation", "RVI",
                       "RVI_Certification", "SOFR", "modeling test", "modelling test", "Model Styles Template",
                       "DSCR", "CFADS", "LLCR", "debt sculpting", "PPP", "concession"],
    "Anime":    ["miruro", "crunchyroll"],
    "YouTube":  ["youtube"],
    "GMAT":     ["gmat", "gmatclub", "target test prep", "Kaplanlearn", "starttest", "Quant", "DI", "VR"],
    "Language": ["duolingo", "anki", "busuu", "China Education Center"],
    "Studying": ["ECON 308", "ECON 306", "FINE 448", "ECON 313", "mycourses",
                 ".pdf", "- Excel", "- Word", "Underground_Economy", "Claude", "economic", "finance", "analysis", "model"],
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

# Just-for-fun goals: a checkbox on the widget, NOT counted in efficiency, GOONAGE or the week dots.
LEVEL_UP = {"Finance Lvl Up": 15}   # minutes for the box to be ticked