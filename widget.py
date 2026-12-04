# widget.py — small always-on-top "today" panel. Drag to move, right-click to close.
import ctypes
import tkinter as tk
from datetime import date, timedelta
from config import GOALS, LEVEL_UP
from data import load_rows, day_stats, day_verdict, fmt

ctypes.windll.shcore.SetProcessDpiAwareness(1)   # sharp text on high-resolution screens

BG, BORDER, TEXT, MUTED, TRACK = "#12111f", "#2a2940", "#e6e4f0", "#8b88a3", "#2a2940"
PURPLE, AMBER, GREEN, RED = "#7c5cff", "#f5b041", "#4ade80", "#ff5c7a"
DOT = {"green": GREEN, "amber": AMBER, "red": RED, "none": TRACK}
REFRESH_MS = 60_000
FONT = "Segoe UI"


class Widget:
    def __init__(self):
        self.root = tk.Tk()
        self.k = self.root.winfo_fpixels("1i") / 96     # screen scaling (1.0 = 100 %, 1.5 = 150 %)
        self.W, self.P = self.u(280), self.u(18)          # width and padding
        self.cache = {}                                   # past days never change: compute them once

        self.root.overrideredirect(True)          # no title bar
        self.root.attributes("-topmost", True)    # always on top
        x = self.root.winfo_screenwidth() - self.W - self.u(24)
        self.root.geometry(f"+{x}+{self.u(40)}")  # top-right corner

        self.c = tk.Canvas(self.root, width=self.W, height=self.u(200), bg=BG, highlightthickness=0)
        self.c.pack()
        self.c.bind("<Button-1>", self.start_drag)
        self.c.bind("<B1-Motion>", self.drag)
        self.c.bind("<Button-3>", lambda e: self.root.destroy())   # right-click = close
        self.c.bind("<Double-Button-1>", self.toggle_top)            # double-click = on top / behind
        self.refresh()

    def u(self, v):
        """Design size (at 100 % scaling) -> real pixels."""
        return int(v * self.k)

    def verdict(self, d):
        """Colour + main cause of a past day (cached)."""
        if d not in self.cache:
            self.cache[d] = day_verdict(day_stats(load_rows(d)))
        return self.cache[d]

    # --- dragging -------------------------------------------------------
    def start_drag(self, e):
        self.dx, self.dy = e.x, e.y

    def drag(self, e):
        self.root.geometry(f"+{e.x_root - self.dx}+{e.y_root - self.dy}")

    def toggle_top(self, e=None):
        on = not self.root.attributes("-topmost")
        self.root.attributes("-topmost", on)
        if not on:
            self.root.lower()          # send it behind the other windows

    # --- drawing --------------------------------------------------------
    def bar(self, y, ratio, color):
        x0, x1 = self.P, self.W - self.P
        self.c.create_line(x0, y, x1, y, width=self.u(6), capstyle=tk.ROUND, fill=TRACK)
        if ratio > 0:
            end = x0 + (x1 - x0) * min(ratio, 1)
            self.c.create_line(x0, y, max(end, x0 + 1), y, width=self.u(6), capstyle=tk.ROUND, fill=color)

    def refresh(self):
        c, u, W, P = self.c, self.u, self.W, self.P
        c.delete("all")
        today = date.today()
        try:
            s = day_stats(load_rows(today))
        except Exception as err:                  # e.g. database busy — try again next minute
            c.create_text(P, u(30), text=f"No data yet ({err.__class__.__name__})",
                          fill=MUTED, font=(FONT, 9), anchor="w")
            self.root.after(REFRESH_MS, self.refresh)
            return

        y = P
        c.create_text(P, y, text="TODAY", fill=MUTED, font=(FONT, 9, "bold"), anchor="nw")
        c.create_text(W - P, y, text=today.strftime("%a %d %b"),
                      fill=MUTED, font=(FONT, 9), anchor="ne")

        # Big efficiency number
        y += u(24)
        eff = s["efficiency"]
        eff_color = GREEN if eff >= 75 else AMBER if eff >= 50 else RED
        c.create_text(P, y, text=f"{eff:.0f}%", fill=eff_color, font=(FONT, 28, "bold"), anchor="nw")
        c.create_text(P + u(3), y + u(50), text="efficiency", fill=MUTED, font=(FONT, 9), anchor="nw")

        # Studying / GOONAGE
        col = W // 2 + u(10)
        c.create_text(col, y + u(8), text="Studying", fill=MUTED, font=(FONT, 9), anchor="nw")
        c.create_text(W - P, y + u(6), text=fmt(s["studying"]), fill=TEXT,
                      font=(FONT, 11, "bold"), anchor="ne")
        c.create_text(col, y + u(34), text="GOONAGE", fill=MUTED, font=(FONT, 9), anchor="nw")
        c.create_text(W - P, y + u(32), text=fmt(s["goonage"]), fill=RED,
                      font=(FONT, 11, "bold"), anchor="ne")

        # Divider
        y += u(80)
        c.create_line(P, y, W - P, y, fill=BORDER)
        y += u(14)

        # One row per goal (negative goal = maximum)
        for cat, goal in GOALS.items():
            done = s["per_category"].get(cat, 0)
            target = abs(goal)
            if goal >= 0:
                color = GREEN if done >= target else PURPLE
                right = f"{fmt(done)} / {fmt(target)}" + ("  ✓" if done >= target else "")
            else:
                color = RED if done > target else AMBER
                right = f"{fmt(done)} / {fmt(target)} max"
            c.create_text(P, y, text=cat, fill=TEXT, font=(FONT, 10), anchor="nw")
            c.create_text(W - P, y, text=right, fill=MUTED, font=(FONT, 9), anchor="ne")
            self.bar(y + u(27), done / target if target else 0, color)
            y += u(44)

        # Just-for-fun goals: a checkbox, ticked once the minutes are reached
        for cat, target in LEVEL_UP.items():
            done = s["per_category"].get(cat, 0)
            ok = done >= target
            box = u(14)
            bx, by = W - P - box, y + u(2)
            c.create_text(P, y, text=cat, fill=TEXT, font=(FONT, 10), anchor="nw")
            c.create_text(bx - u(10), y + u(1), text=f"{fmt(done)} / {fmt(target)}",
                          fill=MUTED, font=(FONT, 9), anchor="ne")
            c.create_rectangle(bx, by, bx + box, by + box, outline=GREEN if ok else MUTED,
                               fill=GREEN if ok else BG, width=max(1, u(1.5)))
            if ok:
                c.create_text(bx + box / 2, by + box / 2, text="✓", fill=BG, font=(FONT, 9, "bold"))
            y += u(34)

        # This week: one dot per day — hover a dot to see why it went well / badly
        c.create_line(P, y, W - P, y, fill=BORDER)
        y += u(14)
        c.create_text(P, y, text="THIS WEEK", fill=MUTED, font=(FONT, 9, "bold"), anchor="nw")
        y += u(30)
        monday = today - timedelta(days=today.weekday())
        yesterday = today - timedelta(days=1)
        y_colour, y_cause = self.verdict(yesterday)
        default = f"{yesterday:%a}  {y_cause}"
        step = (W - 2 * P) / 7
        dot_y = y + u(20)

        for i in range(7):
            d = monday + timedelta(days=i)
            cx = P + step * i + step / 2
            is_today = d == today
            c.create_text(cx, y, text="MTWTFSS"[i], fill=TEXT if is_today else MUTED,
                          font=(FONT, 9, "bold" if is_today else "normal"))
            if d > today:                         # future: small grey dot
                c.create_oval(cx - u(3), dot_y - u(3), cx + u(3), dot_y + u(3), fill=TRACK, outline="")
                continue
            colour, cause = day_verdict(s) if is_today else self.verdict(d)
            label = f"{d:%a}  {cause}" + ("  (so far)" if is_today else "")
            tag, r = f"day{i}", u(7)
            c.create_oval(cx - u(14), dot_y - u(14), cx + u(14), dot_y + u(14),
                          fill=BG, outline="", tags=tag)          # invisible, bigger hover area
            c.create_oval(cx - r, dot_y - r, cx + r, dot_y + r, fill=DOT[colour],
                          outline=TEXT if is_today else "", width=u(2) if is_today else 0, tags=tag)
            c.tag_bind(tag, "<Enter>", lambda e, t=label: c.itemconfig("highlight", text=t))
            c.tag_bind(tag, "<Leave>", lambda e: c.itemconfig("highlight", text=default))

        y = dot_y + u(22)
        c.create_text(P, y, text=default, fill=TEXT, font=(FONT, 9), anchor="nw",
                      width=W - 2 * P, tags="highlight")
        y += u(40)

        height = y
        c.config(height=height)
        c.create_rectangle(0, 0, W - 1, height - 1, outline=BORDER)   # thin frame
        self.root.after(REFRESH_MS, self.refresh)


if __name__ == "__main__":
    Widget().root.mainloop()