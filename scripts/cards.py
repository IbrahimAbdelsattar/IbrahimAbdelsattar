"""One small 3D scene per project. Each scene shows what the product does."""
import math
from iso import Cam, bake, dots, ease, line2d, panel, svg
from lettering import text, wrap

W, H, TAU = 400, 272, 2 * math.pi


def stroke(c, w, extra=""):
    return f'fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}'


def sway(t, mid=40, amp=16): return mid + amp * math.sin(TAU * t)


def solid(T, c, dims, kind="", out=None):
    fills = {"": ("left", "right", "top"), "hi": ("hiL", "hiR", "hi"), "sig": ("sigL", "sigR", "sig")}[kind]
    e = f'stroke="{T["bg0"] if kind else T["edge"]}" stroke-width=".7" stroke-linejoin="round"'
    out += [(f'fill="{T[k]}" {e}', d) for k, d in zip(fills, c.box(*dims))]


def supplymind(T):
    """Demand per product over time: history, this week (pale), then the forecast."""
    def f(t):
        c, out = Cam(sway(t, 32, 14), 27, 200, 118), []
        for i in range(12):
            for j in range(4):
                x, y = -126 + i * 21, -42 + j * 21
                h = 34 + 20 * math.sin(i * .75 + j * .9 - TAU * t) + 12 * math.sin(i * .35 + j) + i * 1.6
                solid(T, c, (x, x + 15, y, y + 15, 0, max(5, h)), "sig" if i > 8 else ("hi" if i == 8 else ""), out)
        return out
    return f, 20, 9


def eva(T):
    """A guideline stack; the page holding the evidence is pulled out and cited."""
    def f(t):
        c, out = Cam(sway(t, 40, 9), 30, 196, 131), []
        up = ease(t / .3) if t < .5 else 1 - ease((t - .72) / .26)
        for k in range(7):
            z, on = k * 9, k == 4
            shift = 62 * up if on else 0
            rise = 36 * up if k > 4 else (14 * up if on else 0)
            x0, y0, z = -60 + shift, -46 + shift * .1, z + rise
            solid(T, c, (x0, x0 + 120, y0, y0 + 92, z, z + 3), "hi" if on else "", out)
            for r in range(5):
                yy = y0 + 16 + r * 15
                ink = T["sig"] if on and r in (1, 2) else (T["bg1"] if on else T["mute"])
                out.append((stroke(ink, 4 if on and r in (1, 2) else 1.8),
                            line2d([c.p(x0 + 14, yy, z + 3), c.p(x0 + (106 if r % 2 else 84), yy, z + 3)])))
        return out
    return f, 28, 9


def wajehni(T):
    """A roadmap of mastery steps; the learner moves up only when a step is passed."""
    path = [(0, 2), (1, 2), (2, 2), (2, 1), (3, 1), (4, 1), (4, 0), (5, 0)]

    def f(t):
        c, out = Cam(sway(t, 34, 11), 27, 196, 138), []
        g = min(t / .86, 1) * (len(path) - 1)
        k, u = int(g), g - int(g)
        order = sorted(range(len(path)), key=lambda i: (path[i][0], path[i][1]))
        for i in order:
            x, y = -118 + path[i][0] * 40, -60 + path[i][1] * 40
            solid(T, c, (x, x + 34, y, y + 34, 0, 10 + i * 9.5), "hi" if i in (3, 7) else "", out)
        a, b = path[k], path[min(k + 1, len(path) - 1)]
        s = ease(u)
        px = -101 + (a[0] + (b[0] - a[0]) * s) * 40
        py = -43 + (a[1] + (b[1] - a[1]) * s) * 40
        pz = 19 + (k + s) * 9.5 + 20 * math.sin(math.pi * u)
        out.append((stroke(T["sig"], 13), dots([c.p(px, py, pz)])))
        return out
    return f, 42, 10


def dawrly(T):
    """Candidates below, roles above, and the closest vectors finding each other."""
    lo = [(-72 + (i % 4) * 48 + 13 * math.sin(i * 5.1), -51 + (i // 4) * 34 + 9 * math.sin(i * 3.7)) for i in range(16)]
    hi = [(-72 + (i % 4) * 48 + 13 * math.cos(i * 4.3), -51 + (i // 4) * 34 + 9 * math.cos(i * 2.9)) for i in range(16)]
    near = [min(range(16), key=lambda j: (hi[j][0] - a[0]) ** 2 + (hi[j][1] - a[1]) ** 2) for a in lo]

    def f(t):
        c, out = Cam(sway(t, 42, 26), 24, 200, 127), []
        z1, k = 78, int(t * 4) % 4
        pick = [2, 7, 11, 5][k]
        u = ease(((t * 4) % 1) / .55)
        solid(T, c, (-90, 90, -68, 68, -6, 0), "", out)
        out.append((stroke(T["mute"], .9, 'stroke-opacity=".7"'),
                    "".join(line2d([c.p(*lo[i], 0), c.p(*hi[near[i]], z1)]) for i in range(16))))
        out.append((stroke(T["ink"], 6), dots(c.p(x, y, 0) for x, y in lo)))
        a, b = lo[pick], hi[near[pick]]
        end = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, z1 * u)
        out.append((f'fill="{T["glass"]}" fill-opacity=".35" stroke="{T["edge"]}"',
                    c.poly([(-90, -68, z1), (90, -68, z1), (90, 68, z1), (-90, 68, z1)])))
        out.append((stroke(T["ink"], 6), dots(c.p(x, y, z1) for x, y in hi)))
        out.append((stroke(T["sig"], 2.6), line2d([c.p(*a, 0), c.p(*end)])))
        out.append((stroke(T["sig"], 10), dots([c.p(*a, 0), c.p(*end)])))
        return out
    return f, 40, 10


def voxmind(T):
    """A voice sample wrapped into a ring, turning as it is measured."""
    N = 60

    def f(t):
        c = Cam(0, 26, 200, 87)
        back, front, scan = [], [], ""
        for i in range(N):
            a = TAU * i / N
            th = a + TAU * t / 3
            x, y = 118 * math.cos(a), 118 * math.sin(a)
            amp = 5 + 28 * abs(math.sin(th * 3) * math.sin(th * 1.5 + 1)) * (.6 + .4 * math.sin(th * 9 + TAU * t))
            seg = line2d([c.p(x, y, -amp), c.p(x, y, amp)])
            (back if y < 0 else front).append(seg)
            if i == N // 4: scan = line2d([c.p(x, y, -34), c.p(x, y, 40)])
        return [(stroke(T["mute"], 3.4, 'stroke-opacity=".55"'), "".join(back)),
                (stroke(T["ink"], 4.4), "".join(front)), (stroke(T["sig"], 2.2), scan)]
    return f, 40, 9


def trio(T):
    """A workforce as a floor of tiles; finished courses rise."""
    order = [(i * 7 + 3) % 25 for i in range(25)]

    def f(t):
        c, out = Cam(sway(t, 45, 13), 28, 200, 98), []
        for i in range(5):
            for j in range(5):
                r = order[i * 5 + j] / 25
                up = ease((t - r * .55) / .09) * (1 - ease((t - .88) / .1))
                x, y = -85 + i * 34, -85 + j * 34
                solid(T, c, (x, x + 29, y, y + 29, 0, 6 + 20 * up), "", out)
                m = [(x + 14.5 + (u + v) * .7, y + 14.5 + (v - u) * .7) for u, v in ((-7, 0), (-2, 8), (8, -9))]
                mid = c.p(x + 14, y + 14, 6 + 20 * up)
                pts = [c.p(*q, 6 + 20 * up) for q in m]
                pts = [(mid[0] + (p[0] - mid[0]) * up, mid[1] + (p[1] - mid[1]) * up) for p in pts]
                out.append((stroke(T["ink"], 2.4), line2d(pts)))
        return out
    return f, 36, 11


def numerix(T):
    """Gradient steps settling into the minimum of a surface."""
    def z(x, y): return 44 * ((x / 90) ** 2 + .75 * (y / 90) ** 2) + 8 * math.sin(x / 24) * math.cos(y / 28)
    G = [-90 + i * 15 for i in range(13)]
    p, trail = [-84.0, 80.0], []
    for _ in range(13):
        trail.append((p[0], p[1], z(*p)))
        gx = (z(p[0] + 1, p[1]) - z(p[0] - 1, p[1])) / 2
        gy = (z(p[0], p[1] + 1) - z(p[0], p[1] - 1)) / 2
        p = [p[0] - 20 * gx, p[1] - 26 * gy]

    def f(t):
        c = Cam(sway(t, 40, 24), 30, 200, 128, .96)
        lines = "".join(line2d([c.p(x, y, z(x, y)) for y in G]) for x in G)
        lines += "".join(line2d([c.p(x, y, z(x, y)) for x in G]) for y in G)
        g = min(t / .7, 1) * (len(trail) - 1)
        pts = []
        for i in range(len(trail)):
            k = min(i, g)
            a, b, u = trail[int(k)], trail[min(int(k) + 1, len(trail) - 1)], k - int(k)
            pts.append(c.p(*(a[m] + (b[m] - a[m]) * u for m in range(3))))
        return [(stroke(T["mute"], .9), lines), (stroke(T["sig"], 2.6), line2d(pts)),
                (stroke(T["sig"], 7), dots(pts)), (stroke(T["ink"], 11), dots(pts[-1:]))]
    return f, 24, 9


def teatec(T):
    """One lesson, delivered to the web and to a native phone app."""
    def f(t):
        c, out = Cam(sway(t, 34, 12), 24, 212, 132, .88), []
        lift = .5 - .5 * math.cos(TAU * t)

        def wall(x0, x1, z0, z1, y): return c.poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)])
        solid(T, c, (-112, 40, -44, -38, 0, 108), "", out)
        out.append((f'fill="{T["bg0"]}"', wall(-107, 35, 5, 103, -38)))
        d = -38 + 4 + 20 * lift
        out += [(f'fill="{T["mute"]}"', wall(-107, 35, 92, 103, -38)),
                (f'fill="{T["hi"]}"', wall(-98, -38, 42, 84, d)), (f'fill="{T["hiL"]}"', wall(-30, 26, 42, 84, d)),
                (stroke(T["mute"], 3), line2d([c.p(-96, -38, 28), c.p(10, -38, 28)]) + line2d([c.p(-96, -38, 16), c.p(-20, -38, 16)]))]
        solid(T, c, (50, 104, 24, 32, 0, 104), "hi", out)
        out.append((f'fill="{T["bg0"]}"', wall(54, 100, 6, 98, 32)))
        d = 32 + 4 + 20 * lift
        out += [(f'fill="{T["sig"]}"', wall(59, 95, 58, 90, d)), (f'fill="{T["mute"]}"', wall(59, 95, 40, 50, d)),
                (f'fill="{T["mute"]}"', wall(59, 95, 24, 34, d))]
        return out
    return f, 20, 9


CARDS = [
    dict(id="supplymind", scene=supplymind, still=.2, name="SupplyMind AI", tag="Open source",
         line="Forecasts demand and says what to reorder. I led the team of six and built the backend and deployment.",
         stack="FastAPI, LangGraph, XGBoost, ChromaDB, React"),
    dict(id="eva", scene=eva, still=.45, name="Eva AI", tag="Source on GitHub",
         line="Answers clinical questions on adrenal insufficiency only from guideline text, and cites the page.",
         stack="Next.js, FastAPI, BM25, local embeddings"),
    dict(id="wajehni", scene=wajehni, still=.62, name="Wajehni", tag="Case study",
         line="An assessment builds your learning roadmap, and each step opens once you master the last.",
         stack="LangGraph, FastAPI, React, Clerk"),
    dict(id="dawrly", scene=dawrly, still=.2, name="Dawrly", tag="Case study",
         line="Matches people to jobs across Egypt and MENA by meaning, not by keywords.",
         stack="FastAPI, pgvector, Celery, Redis, React"),
    dict(id="voxmind", scene=voxmind, still=.1, name="VoxMind", tag="Research",
         line="Studies what speech can reveal about cognitive health, in Arabic and English.",
         stack="HuBERT, scikit-learn, Next.js, Kotlin, Flutter"),
    dict(id="trio", scene=trio, still=.8, name="Trio Academy", tag="In production",
         line="Staff training for a catering company: courses, exams, skill checks and verified certificates.",
         stack="ASP.NET Core 8, React, MySQL, FastAPI"),
    dict(id="numerix", scene=numerix, still=.75, name="NumeriX", tag="Source on GitHub",
         line="A numerical analysis lab where you step through each method and watch it converge.",
         stack="TypeScript, React, Three.js, mathjs"),
    dict(id="teatec", scene=teatec, still=.5, name="TeaTec", tag="Case study",
         line="Arabic-first tech courses in short practical sessions, on the web and in a native Android app.",
         stack="Next.js, ASP.NET Core, MySQL, Kotlin"),
]


def build(card, T, still=False):
    d, bg = panel(W, H, T, 14)
    scene, frames, dur = card["scene"](T)
    art = bake(scene, frames, dur, card["still"] if still else None)
    b = text(600, card["name"], 19, 22, 192, T["ink"]) + text(500, card["tag"], 12, W - 22, 191, T["mute"], "end")
    lines = wrap(400, card["line"], 13, W - 44)
    assert len(lines) <= 2, (card["id"], lines)
    for i, l in enumerate(lines):
        b += text(400, l, 13, 22, 214 + i * 18, T["body"])
    b += text(500, card["stack"], 11.5, 22, 255, T["mute"])
    return svg(W, H, card["name"], f'{card["line"]} Built with {card["stack"]}.', bg + art + b, d)
