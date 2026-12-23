"""Text as outlines, so the artwork never depends on fonts installed elsewhere."""
import os
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from io import BytesIO

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
FILES = {w: f"poppins-latin-{w}-normal.woff2" for w in (400, 500, 600, 700)}
FILES["ar"] = "ibm-plex-sans-arabic-arabic-500-normal.woff2"
_cache = {}


def _font(key):
    if key not in _cache:
        tt = TTFont(os.path.join(HERE, FILES[key]))
        tt.flavor = None
        buf = BytesIO()
        tt.save(buf)
        _cache[key] = (tt, tt.getGlyphSet(), hb.Font(hb.Face(buf.getvalue())), tt["head"].unitsPerEm)
    return _cache[key]


def shape(key, s, size, track=0):
    tt, gs, hf, upm = _font(key)
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(hf, buf)
    k, x, run = size / upm, 0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = tt.getGlyphName(info.codepoint)
        if name == ".notdef":
            raise ValueError(f"glyph missing for {s!r}")
        run.append((name, x + pos.x_offset * k, pos.y_offset * k))
        x += pos.x_advance * k + track
    return run, x - track, k


def width(key, s, size, track=0):
    return shape(key, s, size, track)[1]


def text(key, s, size, x, y, fill, anchor="start", track=0, attrs=""):
    run, w, k = shape(key, s, size, track)
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    gs = _font(key)[1]
    dec = 2 if size < 24 else 1
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.{dec}f}".rstrip("0").rstrip(".") or "0")
    for name, gx, gy in run:
        gs[name].draw(TransformPen(pen, (k, 0, 0, -k, x + gx, y - gy)))
    return f'<path fill="{fill}" {attrs} d="{pen.getCommands()}"/>'


def wrap(key, s, size, maxw):
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if width(key, trial, size) > maxw and cur:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]
