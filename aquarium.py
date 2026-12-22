"""Animated ASCII aquarium and study clock. Run alongside clock.py."""
import tkinter as tk
from datetime import datetime
from math import sin, pi
from random import Random
from time import monotonic

from clock import add_controls

# Slanted seven-segment numerals with layered neon strokes.
SEGMENTS = ("abcdef", "bc", "abdeg", "abcdg", "bcfg",
            "acdfg", "acdefg", "abc", "abcdefg", "abcdfg")
LINES = dict(a=(5,0,45,0), b=(50,5,50,45), c=(50,55,50,95),
             d=(5,100,45,100), e=(0,55,0,95), f=(0,5,0,45), g=(5,50,45,50))


def neon_time(canvas, value, w, h, scale):
    canvas.delete("neon")
    pink = ("#180419", "#420833", "#9e105f", "#ff2896", "#ffb4e6")
    blue = ("#001322", "#003452", "#007fa2", "#00ecff", "#cbffff")
    strokes = []
    left = -247
    for ch in value:
        if ch == ":":
            for y in (32, 68):
                strokes.append((left+4, y, left+4, y+2, blue))
            left += 28
        else:
            for segment in SEGMENTS[int(ch)]:
                x1, y1, x2, y2 = LINES[segment]
                strokes.append((left+x1, y1, left+x2, y2, pink))
            left += 76

    for layer, width in enumerate((24, 18, 13, 8, 3)):
        for x1, y1, x2, y2, colors in strokes:
            canvas.create_line(w/2 + (x1 + (50-y1)*.13)*scale, h*.30 + (y1-50)*scale,
                               w/2 + (x2 + (50-y2)*.13)*scale, h*.30 + (y2-50)*scale,
                               width=max(1, width*scale), capstyle="round",
                               fill=colors[layer], tags="neon")


def mirror(sprite):
    flip = str.maketrans("<>()/\\[]", "><)(\\/][")
    return "\n".join(line[::-1].translate(flip) for line in sprite.splitlines())


def swim(width, speed, offset, t):
    # Turn around at the glass instead of jumping across the tank.
    distance = (offset * width + speed * t) % (2 * width)
    return min(distance, 2 * width - distance), distance < width


class Aquarium:
    def __init__(self, root):
        self.canvas = tk.Canvas(root, bg="#000000", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.start = monotonic()
        self.size = None
        self.frame()

    def text(self, x, y, value, color, size, anchor="center"):
        return self.canvas.create_text(x, y, text=value, fill=color, anchor=anchor,
                                       font=("DejaVu Sans Mono", -max(7, round(size)), "bold"))

    def build(self, w, h):
        c = self.canvas
        c.delete("all")
        rng = Random(31)
        s = min(w/920, h/510)
        self.scale = s
        self.last_second = None
        self.surface = self.text(w/2, .035*h, "", "#4faaa8", 15*s)
        self.date = self.text(w/2, .123*h, "", "#96f4ff", 19*s)

        self.bubbles = []
        for i in range(23):
            side = (.09, .88, .22)[i % 3]
            self.bubbles.append((self.text(0, 0, rng.choice(".oO"), "#56a7b6", rng.randint(11,19)*s),
                                 side, rng.random(), rng.uniform(.053,.11)))

        big = "   __/\\__  \n><( ))) o> \n   \\_V__/  "
        striped = "  .-^- .  \n><|///o )>\n  '-v-'   "
        self.fish = []
        for i, (lane, offset, speed, body, color) in enumerate([
            (.49,.18,56,"><(((o>","#ff9133"),
            (.50,1.24,42,"><>","#00faff"),
            (.60,1.51,37,big,"#ff407c"),
            (.61,.88,60,"><((*>","#fff047"),
            (.72,.24,41,striped,"#49abff"),
            (.73,1.30,49,"><((o>","#d178ff"),
            (.815,.54,64,"><>","#ff6748"),
            (.81,1.01,52,"><>","#ff70e6"),
        ]):
            item = self.text(0, 0, body, color, (17 if "\n" in body else 20)*s)
            bounds = c.bbox(item)
            pad = (bounds[2]-bounds[0])/2 + 5
            self.fish.append((item, lane, offset, speed, body, pad))

        # Foreground objects are drawn last so fish can swim behind them.
        self.grass = []
        for pos, rows, color in [(.035,10,"#00dca9"),(.074,7,"#aaff45"),(.125,5,"#29ff86"),
                                 (.32,4,"#00eacb"),(.71,5,"#70ff55"),(.89,7,"#27ff96"),
                                 (.945,11,"#00d7bf"),(.979,8,"#b8ff49")]:
            self.grass.append((self.text(pos*w,.944*h,"",color,14*s,"s"), rows, pos*16))
        self.text(.205*w,.95*h,"  _  __   \n / \\/  \\_ \n/___\\____\\", "#789ca1",17*s,"s")
        self.text(.81*w,.95*h," Y  y  Y\n  \\ | / \n y-\\|/-Y\n   ||   ", "#ec8d73",17*s,"s")
        self.text(.53*w,.95*h,"  o   o  \n\\_(---)_/\n / / \\ \\ ", "#ff9978",15*s,"s")
        for row in range(3):
            gravel = "".join(rng.choice("..::o_~  ") for _ in range(int(w/(6*s))+3))
            self.text(0,.94*h+row*12*s,gravel,("#bfaa83","#887f70","#526269")[row],12*s,"nw")

    def frame(self):
        c = self.canvas
        w, h = c.winfo_width(), c.winfo_height()
        if w < 10 or h < 10:
            c.after(40,self.frame)
            return
        if self.size != (w,h):
            self.size = (w,h)
            self.build(w,h)
        t = monotonic()-self.start
        now = datetime.now()
        second = now.strftime("%H:%M:%S")
        if second != self.last_second:
            neon_time(c, second, w, h, self.scale)
            c.itemconfigure(self.date,text=now.strftime("%A  /  %d %B").upper())
            self.last_second = second
        s = self.scale
        wave = "~  -~~  ~.  "
        shift = int(t*3) % len(wave)
        c.itemconfigure(self.surface,text=(wave[shift:]+wave[:shift]) * int(w/(105*s)+2))
        for item, side, offset, speed in self.bubbles:
            rise = (offset + speed*t) % 1
            height = .49 if side == .22 else .89
            c.coords(item,side*w+sin(15*rise+offset*30)*11*s,(.93-height*rise)*h)
        for i, (item,lane,offset,speed,body,pad) in enumerate(self.fish):
            x, right = swim(w-2*pad,speed*s,offset,t)
            sprite = body
            if sin(t*6+i)>0:
                sprite = body.replace("><", "|<")
            c.itemconfigure(item,text=sprite if right else mirror(sprite))
            c.coords(item,pad+x,h*lane+sin(t*1.6+i*3)*7*s)
        for item,rows,phase in self.grass:
            lines = []
            for j in reversed(range(rows)):
                bend = sin(1.6*t+phase-j*.55)
                stem = "/" if bend > .3 else "\\" if bend < -.3 else "|"
                gap = round(2+2*bend*j/rows)
                lines.append(" "*gap + (stem+"|"+stem if j%2 else " "+stem+" ") + " "*(4-gap))
            c.itemconfigure(item,text="\n".join(lines))
        c.after(40,self.frame)


def main():
    root = tk.Tk()
    root.title("Tidepool  •  Study Clock")
    root.geometry("920x585+120+70")
    root.minsize(520,410)
    panel = tk.Frame(root, bg="#18191c")
    panel.pack(side="bottom", fill="x")
    saved_geometry = None

    def toggle_fullscreen():
        nonlocal saved_geometry
        if saved_geometry is None:
            saved_geometry = root.geometry()
            root.geometry(f"{root.winfo_screenwidth()}x{root.winfo_screenheight()}+0+0")
            fullscreen.config(text="Exit fullscreen")
        else:
            root.geometry(saved_geometry)
            saved_geometry = None
            fullscreen.config(text="Fullscreen")

    style = dict(font=("DejaVu Sans", -14, "bold"), fg="white", relief="flat",
                 bd=0, cursor="hand2", padx=12, pady=8, highlightbackground="#18191c",
                 activebackground="#d7dbe2", activeforeground="#18191c")
    close = tk.Button(panel, text="Close", bg="#843345", command=root.destroy, **style)
    close.pack(side="right", padx=(8,14))
    fullscreen = tk.Button(panel, text="Fullscreen", bg="#393b41",
                           command=toggle_fullscreen, **style)
    fullscreen.pack(side="right")
    refresh = add_controls(panel)
    root.overrideredirect(True)
    tank = Aquarium(root)
    offset = (0, 0)

    def grab(event):
        nonlocal offset
        root.focus_force()
        offset = event.x_root - root.winfo_x(), event.y_root - root.winfo_y()

    def move(event):
        if saved_geometry is not None:
            return
        x = max(0, event.x_root - offset[0])
        y = max(0, event.y_root - offset[1])
        root.geometry(f"+{x}+{y}")

    tank.canvas.bind("<ButtonPress-1>", grab)
    tank.canvas.bind("<B1-Motion>", move)
    root.bind("<Escape>", lambda event: toggle_fullscreen() if saved_geometry else root.destroy())
    root.bind("<Button-3>", lambda event: root.destroy())
    root.after(100, root.focus_force)

    def tick():
        refresh()
        root.after(200,tick)

    tick()
    root.mainloop()


if __name__ == "__main__":
    main()
