"""California clock. Space previews the other scene. Escape restores live mode."""
import tkinter as tk
from datetime import datetime
from math import sin, pi, ceil
from time import monotonic
from random import Random


def is_night(hour):
    return hour >= 17 or hour < 6


def landscape(c, w, h, night):
    rng = Random(42)
    c.delete("all")
    x, y = w / 1000, h / 600
    scale = min(x, y)

    def shape(color, points):
        c.create_polygon([(a*x, b*y) for a, b in points], fill=color, outline="")

    def box(color, a, b, width, height):
        c.create_rectangle(a*x, b*y, (a+width)*x, (b+height)*y, fill=color, outline="")

    def disk(color, a, b, r):
        c.create_oval(a*x-r*scale, b*y-r*scale, a*x+r*scale, b*y+r*scale,
                      fill=color, outline="")

    top, bottom = ((21, 30, 54), (170, 107, 98)) if night else ((242, 215, 176), (255, 237, 198))
    for i in range(180):
        color = "#%02x%02x%02x" % tuple(round(a+(b-a)*i/179) for a, b in zip(top, bottom))
        box(color, 0, i*2.5, 1000, 2.5+1/y)

    if night:
        for _ in range(110):
            a, b = rng.randrange(1000), rng.randrange(285)
            if a < 215 or a > 785 or b > 220 or b < 36:
                disk(rng.choice(["#938ca1", "#ffdfb7"]), a, b, rng.uniform(.6, 1.8))
        disk("#ffe3ad", 851, 111, 37)
        disk("#34324a", 838, 100, 33)
    else:
        disk("#e79256", 804, 252, 66)
        for a, b, r in [(90, 210, 10), (136, 192, 15), (181, 199, 8)]:
            c.create_line((a-r)*x, b*y, a*x, (b+5)*y, (a+r)*x, (b-2)*y,
                          fill="#69513c", smooth=True, width=max(1, 2*scale))

    def ridge(base, slope, wave, phase):
        return lambda a: base + slope*(a-500) + wave*sin(a*pi/530+phase) + 5*sin(a/52+phase)

    def hill(color, curve):
        shape(color, [(0, 600)] + [(a, curve(a)) for a in range(0, 1001, 4)] + [(1000, 600)])

    hill("#51465d" if night else "#d79b70", ridge(305, -.04, 32, -1))
    hill("#413c51" if night else "#bb714d", ridge(350, .11, 37, -.45))

    if night:
        # Staggered skyline along the waterfront.
        for layer, color in enumerate(["#39354a", "#24283e", "#151d2d"]):
            a = -10
            while a < 1000:
                width = rng.randint(24, 64)
                b = rng.randint(252, 374) + layer*37
                if layer == 1 and 690 < a < 760:
                    b = 215
                    box(color, a+width/2, b-42, 2, 45)
                    disk("#fb9271", a+width/2, b-42, 2)
                box(color, a, b, width, 470-b)
                box(color, a+6, b-8, width*.52, 10)
                for u in range(a+6, a+width-5, 9):
                    for v in range(b+7, 465, 13):
                        if rng.random() < .29:
                            box(rng.choice(["#efb379", "#af8270", "#ffda99"]), u, v, 4, 5)
                a += width + rng.randint(1, 7)
        box("#19283a", 0, 469, 1000, 131)
        for a in range(0, 1000, 29):
            color = rng.choice(["#3b4053", "#2b354a", "#966655", "#da9864"])
            for _ in range(12):
                box(color, a+rng.uniform(-10, 10), 471+122*rng.random()**2, rng.randint(3, 23), 1.7)
        hill("#101927", ridge(590, -.04, 17, 1))
    else:
        hill("#dfa957", ridge(385, -.13, 44, -1.5))
        hill("#939053", ridge(427, .14, 39, -1))
        near = ridge(488, -.19, 43, -.4)
        hill("#536444", near)

        def cypress(a, b, size, color):
            box("#473f30", a-size*.018, b-size*.6, size*.036, size*.62)
            outline = [(0, 1), (.05, .8), (.076, .47), (.065, .24), (0, .12),
                       (-.067, .22), (-.08, .43), (-.045, .82)]
            shape(color, [(a+u*size, b-v*size) for u, v in outline])
            shape("#394e39", [(a, b-size), (a+.05*size, b-.36*size), (a, b-.16*size)])

        for a, size in [(607, 65), (627, 90), (654, 54), (837, 155), (874, 205), (914, 138)]:
            cypress(a, near(a)+2, size, "#253f35")
        front = ridge(547, .19, 29, -.8)
        hill("#293f34", front)
        for a, size in [(45, 152), (91, 223), (128, 177), (178, 111)]:
            cypress(a, front(a)+4, size, "#1e342d")

    ink = "#ffebca" if night else "#383b2d"
    for tag, pos, size, font in [("date", 78, 23, "DejaVu Sans"), ("time", 156, 99, "DejaVu Sans Mono")]:
        c.create_text(w/2, pos*y, font=(font, -round(size*scale), "bold"), fill=ink, tags=tag)


class StudyTimer:
    """One study session followed by one break. Durations are in seconds."""
    STUDY = 30 * 60
    REST = 10 * 60

    def __init__(self):
        self.reset()

    def reset(self):
        self.phase = "Ready"
        self.remaining = self.STUDY
        self.deadline = None

    def advance(self, now):
        if self.deadline is None:
            return
        if now >= self.deadline and self.phase == "Study":
            self.phase = "Rest"
            self.deadline += self.REST
        self.remaining = max(0, self.deadline - now)
        if not self.remaining:
            self.phase = "Complete"
            self.deadline = None

    def toggle(self, now):
        self.advance(now)
        if self.deadline is not None:
            self.deadline = None
        else:
            if self.phase in ("Ready", "Complete"):
                self.reset()
                self.phase = "Study"
            self.deadline = now + self.remaining


def add_controls(window):
    timer = StudyTimer()
    bg, cream, gold = "#192e29", "#fff0d6", "#f4bd77"
    bar = tk.Frame(window, bg=bg, padx=14, pady=12)
    bar.pack(side="bottom", fill="x")
    status = tk.Label(bar, bg=bg, fg=cream, anchor="w", font=("DejaVu Sans", -14, "bold"))
    countdown = tk.Label(bar, bg=bg, fg=gold, font=("DejaVu Sans Mono", -25, "bold"))

    def refresh():
        old = timer.phase
        timer.advance(monotonic())
        if old != timer.phase:
            window.bell()
        paused = timer.deadline is None and timer.phase in ("Study", "Rest")
        label = timer.phase + (" · paused" if paused else "")
        if timer.phase == "Ready":
            label = "Study + 10m rest"
        status.config(text=label)
        minutes, seconds = divmod(ceil(timer.remaining), 60)
        countdown.config(text=f"{minutes:02}:{seconds:02}",
                         fg="#a5dfc9" if timer.phase == "Rest" else gold)
        action.config(text="Resume" if paused else "Pause" if timer.deadline else "Start")

    def start_pause():
        timer.toggle(monotonic())
        refresh()

    def reset():
        timer.reset()
        refresh()

    style = dict(font=("DejaVu Sans", -14, "bold"), relief="flat", bd=0,
                 cursor="hand2", pady=8, highlightbackground=bg)
    action = tk.Button(bar, command=start_pause, bg=gold, fg=bg, width=8, **style)
    clear = tk.Button(bar, text="Reset", command=reset, bg="#354d43", fg=cream, width=6, **style)
    clear.pack(side="right")
    action.pack(side="right", padx=8)
    countdown.pack(side="right", padx=8)
    status.pack(fill="x", expand=True)
    refresh()
    return refresh


def main():
    window = tk.Tk()
    window.geometry("850x575")
    window.minsize(500, 350)
    refresh = add_controls(window)
    canvas = tk.Canvas(window, highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    preview = False
    previous = None

    def draw():
        nonlocal previous
        now = datetime.now()
        scene = (canvas.winfo_width(), canvas.winfo_height(), is_night(now.hour) != preview)
        if min(scene[:2]) < 2:
            return
        if scene != previous:
            landscape(canvas, *scene)
            previous = scene
        canvas.itemconfigure("time", text=now.strftime("%H:%M:%S"))
        canvas.itemconfigure("date", text=now.strftime("%A  ·  %d %B").upper())

    def toggle(event):
        nonlocal preview
        if event.keysym == "space" and isinstance(event.widget, tk.Button):
            return
        preview = not preview if event.keysym == "space" else False
        window.title("California Clock — Preview · Esc to return" if preview else "California Clock")
        draw()

    def tick():
        draw()
        refresh()
        window.after(200, tick)

    window.title("California Clock")
    window.bind("<space>", toggle)
    window.bind("<Escape>", toggle)
    canvas.bind("<Configure>", lambda event: draw())
    tick()
    window.mainloop()


if __name__ == "__main__":
    main()
