# Study Tracker Widget

A tiny, **100 % local** time tracker for Windows that tells you how much you *really* study.
It records which window is in front every 5 seconds, sorts it into categories
(GMAT, Language, Studying, YouTube…), and shows the day on a minimalist always-on-top widget.

![widget](screenshot.png)

*(screenshot made with demo data)*

## What it shows
- **Efficiency**: studying ÷ (studying + GOONAGE)
- **GOONAGE**: time on YouTube/anime + time at your desk without touching anything for 3+ min (on your phone)
- **Daily goals** with progress bars (a negative goal = a maximum, e.g. YouTube ≤ 25 min)
- **This week**: one dot per day (green = success, amber = partial, red = missed). Hover a dot to see the main cause.

## Privacy
Nothing leaves your computer. No screenshots, no keylogging: only the **window title** and **seconds since last input**,
saved in a local SQLite file (`activity.db`, about 0.75 MB/day). `activity.db` is in `.gitignore`, so it is never uploaded.

## Setup (Windows 10/11)
1. Install [Python 3.10+](https://www.python.org/downloads/)
2. Download this repo (green **Code** button → Download ZIP) and unzip it
3. In a terminal inside the folder:
   ```
   pip install -r requirements.txt
   ```
4. Edit **`config.py`** with your own:
   - `CATEGORIES`: words found in window titles (e.g. `"duolingo"`, `"ECON 308"`, `".pdf"`)
   - `GOALS`: minutes per day
   - `SUCCESS`: which goals make a day green
5. Run it:
   ```
   python tracker.py     # records (leave running)
   python widget.py      # the widget (left-drag = move, double-click = on top / behind, right-click = close)
   python data.py        # text summary of today + the last 7 days
   ```

## Start automatically with Windows
`Win + R` → `shell:startup` → right-click → New → Shortcut, and create two shortcuts:
```
pythonw "C:\path\to\folder\tracker.py"
pythonw "C:\path\to\folder\widget.py"
```
`pythonw` runs them silently with no terminal window. To stop the tracker: Task Manager → `pythonw.exe` → End task.

## How it decides
| Situation | Counted as |
|---|---|
| Study window + you're typing/clicking | Studying |
| Any window except YouTube/anime + no input for 3+ min | GOONAGE (phone) |
| YouTube / anime | GOONAGE (always) |
| No input for 30+ min | Away (not counted) |

## Files
| File | Role |
|---|---|
| `tracker.py` | Records a sample every 5 s |
| `config.py` | **Your settings**: categories, goals, thresholds |
| `data.py` | Turns samples into minutes, efficiency and day verdicts |
| `widget.py` | The on-screen panel |
