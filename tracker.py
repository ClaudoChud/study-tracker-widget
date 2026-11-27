# tracker.py — records the window in front + seconds since last input, every 5 s
import time, sqlite3, psutil, win32gui, win32process, win32api
from datetime import datetime
from pathlib import Path

DB = Path(__file__).with_name("activity.db")   # always next to this file
INTERVAL = 5

def idle_seconds():
    return int((win32api.GetTickCount() - win32api.GetLastInputInfo()) / 1000)

def active_window():
    hwnd = win32gui.GetForegroundWindow()
    title = win32gui.GetWindowText(hwnd)
    _, pid = win32process.GetWindowThreadProcessId(hwnd)
    try:
        app = psutil.Process(pid).name()
    except psutil.Error:
        app = "unknown"
    return app, title

con = sqlite3.connect(DB)
con.execute("CREATE TABLE IF NOT EXISTS samples (ts TEXT, app TEXT, title TEXT, idle INTEGER)")
con.execute("CREATE INDEX IF NOT EXISTS idx_ts ON samples(ts)")

while True:
    try:
        app, title = active_window()
        con.execute("INSERT INTO samples VALUES (?,?,?,?)",
                    (datetime.now().isoformat(timespec="seconds"), app, title, idle_seconds()))
        con.commit()
    except Exception:
        pass            # e.g. lock screen — never crash, just skip this sample
    time.sleep(INTERVAL)