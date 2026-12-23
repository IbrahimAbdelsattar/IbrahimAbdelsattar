"""Export the few glyphs the daily job needs, so CI runs on plain Python."""
import json
import os
from fontTools.pens.svgPathPen import SVGPathPen
from lettering import _font

CHARS = "0123456789,abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ .-+'"
out = {}
for w in (400, 600, 700):
    tt, gs, _, _ = _font(w)
    cmap = tt.getBestCmap()
    out[w] = {}
    for ch in CHARS:
        pen = SVGPathPen(gs, ntos=lambda v: str(round(v)))
        gs[cmap[ord(ch)]].draw(pen)
        out[w][ch] = [gs[cmap[ord(ch)]].width, pen.getCommands()]
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "glyphs.json")
json.dump(out, open(p, "w"), separators=(",", ":"))
