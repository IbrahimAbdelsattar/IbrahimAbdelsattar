"""Rebuild the hand-designed artwork. Run locally: pip install fonttools brotli uharfbuzz"""
import os
import sys
import hero
from iso import THEMES

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")


def write(name, s):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(s)
    print(f"{len(s) / 1024:7.0f} KB  {name}")


def main():
    for th, T in THEMES.items():
        for still in (False, True):
            tag = "-still" if still else ""
            write(f"hero-{th}{tag}.svg", hero.build(T, False, still))
            write(f"hero-mobile-{th}{tag}.svg", hero.build(T, True, still))
        try:
            import cards
        except ImportError:
            continue
        for c in cards.CARDS:
            for still in (False, True):
                write(f"card-{c['id']}-{th}{'-still' if still else ''}.svg", cards.build(c, T, still))


if __name__ == "__main__":
    sys.exit(main())
