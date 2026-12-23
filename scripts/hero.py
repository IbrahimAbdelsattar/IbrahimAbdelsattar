"""The hero: a five-layer product stack that turns, comes apart and locks together."""
import math
import random
from iso import Cam, bake, dots, ease, line2d, panel, svg
from lettering import text

A, TH, DUR, ELEV = 92, 13, 14, 23
LAYERS = ["Data", "Model", "API", "Interface", "Deploy"]


def spread(t):
    """0 = locked together, 1 = fully apart. One beat of the loop is the 'shipped' block."""
    if t < .62: return 1
    if t < .74: return 1 - ease((t - .62) / .12)
    if t < .84: return 0
    return ease((t - .84) / .16)


def slab(T):
    def f(t):
        c = Cam(t * 90, ELEV)
        l, r, top = c.box(-A, A, -A, A, -TH, 0)
        e = f'stroke="{T["edge"]}" stroke-width="1" stroke-linejoin="round"'
        return [(f'fill="{T["left"]}" {e}', l), (f'fill="{T["right"]}" {e}', r),
                (f'fill="{T["glass"]}" fill-opacity=".82" {e}', top)]
    return f


def stroke(c, w, extra=""):
    return f'fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}'


def data(T):
    rnd = random.Random(4)
    pts = []
    for i in range(6):
        for j in range(6):
            x, y = -70 + i * 28, -70 + j * 28
            pts.append((x, y, 8 + 12 * (1 + math.sin(i * .9 + j * .55)) + rnd.random() * 8))

    def f(t):
        c = Cam(t * 360, ELEV)
        return [(stroke(T["mute"], 1), "".join(line2d([c.p(x, y), c.p(x, y, z)]) for x, y, z in pts)),
                (stroke(T["ink"], 4.4), dots(c.p(*q) for q in pts))]
    return f


def model(T):
    cols = [(-66, 4), (-22, 6), (22, 6), (66, 3)]
    nodes = [[(x, (k - (m - 1) / 2) * 27, 14) for k in range(m)] for x, m in cols]

    def f(t):
        c = Cam(t * 360, ELEV)
        edges = "".join(line2d([c.p(*a), c.p(*b)]) for L, R in zip(nodes, nodes[1:]) for a in L for b in R)
        return [(stroke(T["mute"], .8, 'stroke-opacity=".75"'), edges),
                (stroke(T["ink"], 7.5), dots(c.p(*q) for L in nodes for q in L))]
    return f


def api(T):
    ends = [(math.cos(k * math.pi / 4) * 72, math.sin(k * math.pi / 4) * 72) for k in range(8)]
    ring = [(math.cos(k * math.pi / 20), math.sin(k * math.pi / 20)) for k in range(40)]

    def f(t):
        c = Cam(t * 360, ELEV)
        return [(stroke(T["mute"], 1.2), c.poly([(x * 72, y * 72, 2) for x, y in ring])),
                (stroke(T["mute"], 1.2), "".join(line2d([c.p(x * .3, y * .3, 2), c.p(x, y, 2)]) for x, y in ends)),
                (f'fill="{T["hi"]}"', c.poly([(x * 20, y * 20, 2) for x, y in ring])),
                (stroke(T["ink"], 9), dots(c.p(x, y, 2) for x, y in ends))]
    return f


def interface(T):
    def rect(c, x0, y0, x1, y1): return c.poly([(x0, y0, 1), (x1, y0, 1), (x1, y1, 1), (x0, y1, 1)])

    def f(t):
        c = Cam(t * 360, ELEV)
        return [(f'fill="{T["bg0"]}" stroke="{T["edge"]}"', rect(c, -76, -58, 76, 58)),
                (f'fill="{T["mute"]}"', rect(c, -76, -58, 76, -44)),
                (f'fill="{T["mute"]}" fill-opacity=".4"', rect(c, -68, -36, -36, 50)),
                (f'fill="{T["ink"]}"', rect(c, -26, -36, 30, -14) + rect(c, -26, -4, 16, 2) + rect(c, -26, 10, 26, 16)),
                (f'fill="{T["mute"]}"', rect(c, 38, -36, 68, 50) + rect(c, -26, 26, 30, 50))]
    return f


def deploy(T):
    def f(t):
        c, out = Cam(t * 90, ELEV), []
        e = f'stroke="{T["bg0"]}" stroke-width="1" stroke-linejoin="round"'
        for x in (-62, 8):
            for y in (-62, 8):
                l, r, top = c.box(x, x + 54, y, y + 54, 0, 34)
                out += [(f'fill="{T["hiL"]}" {e}', l), (f'fill="{T["hiR"]}" {e}', r), (f'fill="{T["hi"]}" {e}', top)]
        return out
    return f


def tower(T, cx, cy, gap, still, labels="side"):
    makers = [data, model, api, interface, deploy]
    closed, out = [0, 15, 30, 45, 60], []
    keys = [i / 56 for i in range(57)]
    ks = ";".join(f"{k:.4f}".rstrip("0").rstrip(".") or "0" for k in keys)
    mid = 2 * gap
    # soft contact shadow
    def floor(t): return -(mid - 34) * (1 - spread(t))
    move = "" if still else (f'<animateTransform attributeName="transform" type="translate" dur="{DUR}s" '
                             f'repeatCount="indefinite" keyTimes="{ks}" values="{";".join(f"0 {floor(k):.1f}" for k in keys)}"/>')
    out.append(f'<ellipse cx="{cx}" cy="{cy + mid + 22}" rx="158" ry="56" fill="url(#sh)">{move}</ellipse>')
    for i, (name, mk) in enumerate(zip(LAYERS, makers)):
        def lift(t):
            s = spread(t)
            bob = 3 * math.sin(2 * math.pi * (t * 2 + i * .16)) * s
            return cy + mid - (i * gap) * s - (closed[i] + mid - 30) * (1 - s) + bob
        inner = bake(slab(T), 16, 9, .5 if still else None)
        if name == "Deploy":
            inner += bake(mk(T), 16, 9, .5 if still else None)
        else:
            inner += bake(mk(T), 48, 36, .11 if still else None)
        y0 = lift(.3)
        anim = "" if still else (
            f'<animateTransform attributeName="transform" type="translate" dur="{DUR}s" repeatCount="indefinite" '
            f'keyTimes="{ks}" values="{";".join(f"{cx} {lift(k):.1f}" for k in keys)}"/>')
        lab = ""
        if labels:
            lx = 150
            fade = "" if still else (f'<animate attributeName="opacity" dur="{DUR}s" repeatCount="indefinite" '
                                     f'keyTimes="0;.62;.68;.9;1" values="1;1;0;0;1"/>')
            lab = (f'<g>{fade}<path d="M134 -6H{lx - 6}" stroke="{T["mute"]}"/>'
                   + text(500, name, 14, lx, -1, T["ink"]) + "</g>")
        out.append(f'<g transform="translate({cx} {y0:.1f})">{anim}{inner}{lab}</g>')
    if not still:
        out.append(f'<g opacity="0"><animate attributeName="opacity" dur="{DUR}s" repeatCount="indefinite" '
                   f'keyTimes="0;.735;.755;.83;.86;1" values="0;0;1;1;0;0"/>'
                   f'<path d="M{cx + 134} {cy}h10" stroke="{T["sig"]}"/>'
                   + text(600, "Shipped", 15, cx + 150, cy + 5, T["sig"]) + "</g>")
    # the signal: one request travelling up through every layer
    if not still:
        top, bot = cy - mid - 52, cy + mid + 4
        out.append(
            f'<g><animate attributeName="opacity" dur="{DUR}s" repeatCount="indefinite" '
            f'keyTimes="0;.04;.56;.6;1" values="0;1;1;0;0"/>'
            f'<path stroke="{T["sig"]}" stroke-width="2.5" stroke-linecap="round" d="M{cx} {bot}V{bot}">'
            f'<animate attributeName="d" dur="{DUR}s" repeatCount="indefinite" keyTimes="0;.04;.12;.5;.58;1" '
            f'values="M{cx} {bot}V{bot};M{cx} {bot}V{bot};M{cx} {bot}V{bot - 46};M{cx} {top + 46}V{top};M{cx} {top}V{top};M{cx} {top}V{top}"/></path>'
            f'<circle cx="{cx}" cy="{bot}" r="5" fill="{T["sig"]}"><animate attributeName="cy" dur="{DUR}s" '
            f'repeatCount="indefinite" keyTimes="0;.04;.12;.5;1" values="{bot};{bot};{bot - 46};{top};{top}"/></circle></g>')
    return "".join(out)


def build(T, mobile=False, still=False):
    sh = (f'<radialGradient id="sh"><stop stop-color="#000" stop-opacity=".28"/>'
          f'<stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>')
    title = "Ibrahim Abdelsattar, Full Stack AI Engineer"
    desc = ("A rotating 3D stack of five layers, data, model, API, interface and deploy, "
            "which separates and locks back into a single block.")
    if mobile:
        W, H = 400, 660
        d, bg = panel(W, H, T)
        b = (text(700, "Ibrahim", 46, 26, 70, T["ink"], track=-1.2) + text(700, "Abdelsattar", 46, 26, 118, T["ink"], track=-1.2)
             + text(500, "Full Stack AI Engineer", 19, 27, 156, T["mute"])
             + tower(T, 168, 415, 76, still))
    else:
        W, H = 880, 490
        d, bg = panel(W, H, T)
        x = 48
        b = (text("ar", "إبراهيم عبد الستار", 25, x, 112, T["mute"])
             + text(700, "Ibrahim", 66, x - 3, 190, T["ink"], track=-2)
             + text(700, "Abdelsattar", 66, x - 3, 258, T["ink"], track=-2)
             + text(500, "Full Stack AI Engineer", 22, x, 306, T["ink"])
             + text(400, "I take AI products from raw data", 17, x, 352, T["body"])
             + text(400, "to something people can open and use.", 17, x, 377, T["body"])
             + tower(T, 612, 262, 78, still))
    return svg(W, H, title, desc, bg + b, d + sh)
