"""A tiny 3D-to-animated-SVG engine (standard library only).

GitHub strips JavaScript from READMEs, so real 3D has to be baked: a scene is a
function of time that returns projected shapes, it gets sampled at N moments,
and every shape becomes one <path> whose outline is interpolated by SMIL.

The projection is orthographic. That keeps vertical motion a plain translate
and keeps painter's-order depth sorting constant while the camera stays inside
one 90 degree quadrant, which is what makes solid (not just wireframe) shapes
possible without a renderer.
"""
import math

THEMES = {
    # Sapphire Veil, the palette used on ibrahim-abdelsattar.cloud
    "dark": dict(
        bg0="#091B31", bg1="#0F2A4B", line="#244873", ink="#E7F0FA", body="#A9C4E0",
        mute="#7BA4D0", edge="#7BA4D0", top="#24507F", left="#0F2C50", right="#193F6B",
        glass="#2E5E99", hi="#E7F0FA", hiL="#7BA4D0", hiR="#B4CEE8", grid="#1B3A60",
        sig="#FFB46A", sigL="#B8722F", sigR="#E0924A",
        side="#123A69", s0="#14304F", s1="#25507F", s2="#3F74AE", s3="#7BA4D0", s4="#E7F0FA"),
    "light": dict(
        bg0="#F6FAFE", bg1="#E3EDF8", line="#C3D6EA", ink="#0D2440", body="#38587C",
        mute="#4A73A3", edge="#2E5E99", top="#FFFFFF", left="#A9C5E3", right="#CBDDF0",
        glass="#BCD3EB", hi="#2E5E99", hiL="#163A66", hiR="#224C80", grid="#CFDFF0",
        sig="#E8752B", sigL="#A94C12", sigR="#CB5F1C",
        side="#3E6AA0", s0="#D8E5F3", s1="#A9C5E3", s2="#7BA4D0", s3="#2E5E99", s4="#0D2440"),
}


def mix(a, b, k):
    """Blend hex colour a towards b by k (0..1)."""
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k):02X}" for i in (1, 3, 5))


class Cam:
    def __init__(self, theta, elev=24, cx=0, cy=0, s=1.0):
        t, e = math.radians(theta), math.radians(elev)
        self.ct, self.st, self.se, self.ce = math.cos(t), math.sin(t), math.sin(e), math.cos(e)
        self.cx, self.cy, self.s = cx, cy, s

    def p(self, x, y, z=0):
        return (self.cx + self.s * (x * self.ct - y * self.st),
                self.cy + self.s * ((x * self.st + y * self.ct) * self.se - z * self.ce))

    def poly(self, pts, close=True):
        return line2d([self.p(*q) for q in pts], close)

    def box(self, x0, x1, y0, y1, z0, z1):
        """(left, right, top) faces; valid while theta stays within 0..90."""
        return (self.poly([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]),
                self.poly([(x1, y1, z0), (x1, y0, z0), (x1, y0, z1), (x1, y1, z1)]),
                self.poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]))


def n(v):
    s = f"{v:.1f}"
    s = s[:-2] if s.endswith(".0") else s
    return "0" if s == "-0" else s


def line2d(pts, close=False):
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts) + ("Z" if close else "")


def dots(pts):
    """Round-capped zero-length strokes: one path can hold many dots."""
    return "".join(f"M{n(x)} {n(y)}h0" for x, y in pts)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def bake(scene, frames, dur, still=None):
    """scene(t) -> [(attrs, d)], same shapes in the same order for every t."""
    if still is not None:
        return "".join(f'<path {a} d="{d}"/>' for a, d in scene(still))
    samples = [scene(i / frames) for i in range(frames)]
    samples.append(scene(1 - 1e-9))
    out = []
    for i, (a, d0) in enumerate(samples[0]):
        ds = [s[i][1] for s in samples]
        if all(d == d0 for d in ds):
            out.append(f'<path {a} d="{d0}"/>')
        else:
            out.append(f'<path {a} d="{d0}"><animate attributeName="d" dur="{dur}s" '
                       f'repeatCount="indefinite" values="{";".join(ds)}"/></path>')
    return "".join(out)


def svg(w, h, title, desc, body, defs="", css=""):
    style = f"<style>{css}</style>" if css else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-labelledby="t d"><title id="t">{title}</title><desc id="d">{desc}</desc>'
            f'{style}<defs>{defs}</defs>{body}</svg>\n')


def panel(w, h, T, r=16):
    d = (f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{T["bg0"]}"/>'
         f'<stop offset="1" stop-color="{T["bg1"]}"/></linearGradient>')
    return d, (f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{r}" fill="url(#bg)" '
               f'stroke="{T["line"]}"/>')
