"""Daily refresh: 3D contribution skyline + recently pushed public repositories.

Standard library only. Needs GITHUB_TOKEN. For local previews, point
CONTRIB_JSON at a file shaped like [{"date": "2026-01-31", "count": 4}, ...].
"""
import datetime as dt
import json
import os
import re
import urllib.request
from iso import THEMES, Cam, mix, panel, svg

USER = "IbrahimAbdelsattar"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
GLYPHS = json.load(open(os.path.join(ROOT, "scripts", "glyphs.json")))
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


# ---------------------------------------------------------------- data

def call(url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers={
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "Accept": "application/vnd.github+json", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def contributions():
    if os.environ.get("CONTRIB_JSON"):
        return json.load(open(os.environ["CONTRIB_JSON"]))
    q = ("query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{"
         "weeks{contributionDays{date contributionCount}}}}}}")
    res = call("https://api.github.com/graphql", {"query": q, "variables": {"u": USER}})
    if res.get("errors"):
        raise SystemExit(f"GraphQL error: {res['errors']}")
    weeks = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [{"date": d["date"], "count": d["contributionCount"]} for w in weeks for d in w["contributionDays"]]


def stats(days):
    best = max(days, key=lambda d: d["count"])
    run = longest = 0
    for d in days:
        run = run + 1 if d["count"] else 0
        longest = max(longest, run)
    b = dt.date.fromisoformat(best["date"])
    return dict(total=sum(d["count"] for d in days), active=sum(1 for d in days if d["count"]),
                longest=longest, best=best["count"], best_day=f"{b.day} {MONTHS[b.month - 1]}")


# ---------------------------------------------------------------- drawing

def text(w, s, size, x, y, fill, anchor="start"):
    g, k = GLYPHS[str(w)], size / 1000
    total = sum(g[c][0] for c in s) * k
    x -= {"start": 0, "middle": total / 2, "end": total}[anchor]
    out, cur = [], 0
    for c in s:
        if g[c][1]:
            out.append(f'<path transform="translate({cur})" d="{g[c][1]}"/>')
        cur += g[c][0]
    return f'<g fill="{fill}" transform="translate({x:.1f} {y}) scale({k:.4f} -{k:.4f})">{"".join(out)}</g>'


def shade_index(count, cuts):
    return sum(count > c for c in cuts) + (1 if count else 0)


def skyline(days, T, mobile, still):
    st = stats(days)
    first = dt.date.fromisoformat(days[0]["date"])
    lead = (first.weekday() + 1) % 7                       # calendar weeks start on Sunday
    cells = {}
    for i, d in enumerate(days):
        cells[((i + lead) // 7, (i + lead) % 7)] = d
    weeks = max(w for w, _ in cells) + 1
    if mobile:                                             # last six months, at a readable size
        cut = weeks - 26
        cells = {(w - cut, d): v for (w, d), v in cells.items() if w >= cut}
        weeks = 26
        W, H, step, cam = 400, 400, 11.6, Cam(24, 34, 66, 204)
    else:
        W, H, step, cam = 880, 420, 14.4, Cam(17, 32, 74, 192)
    active = sorted(d["count"] for d in days if d["count"]) or [1]
    q = lambda f: active[min(len(active) - 1, int(len(active) * f))]
    cuts, peak = (q(.35), q(.7), q(.93)), q(.985)

    def height(c):
        return 2 if not c else 5 + 96 * min(1.12, (c / peak)) ** .72

    pal = [T["s0"], T["s1"], T["s2"], T["s3"], T["s4"]]
    top_day = max(days, key=lambda d: d["count"])
    css = "".join(f".c{i}{{fill:{c}}}.l{i}{{fill:{mix(c, T['side'], .5)}}}.r{i}{{fill:{mix(c, T['side'], .26)}}}"
                  for i, c in enumerate(pal))
    css += f".c5{{fill:{T['sig']}}}.l5{{fill:{T['sigL']}}}.r5{{fill:{T['sigR']}}}"
    if not still:
        css += ("@keyframes w{0%,9%,100%{transform:translateY(0)}4%{transform:translateY(-9px)}}"
                ".w{animation:w 9s cubic-bezier(.4,0,.3,1) infinite}"
                "@media(prefers-reduced-motion:reduce){.w{animation:none}}")
    d, bg = panel(W, H, T)
    out, months, seen, size = [], [], None, step - 2.4
    for w in range(weeks):
        faces = []
        for wd in range(7):
            day = cells.get((w, wd))
            if not day:
                continue
            c = 5 if day is top_day else shade_index(day["count"], cuts)
            x, y = w * step, wd * step
            l, r, t = cam.box(x, x + size, y, y + size, 0, height(day["count"]))
            faces.append(f'<path class="l{c}" d="{l}"/><path class="r{c}" d="{r}"/><path class="c{c}" d="{t}"/>')
            m = day["date"][:7]
            if m != seen and int(day["date"][8:]) <= 7:
                seen = m
                months.append((w, MONTHS[int(m[5:]) - 1]))
        delay = f' style="animation-delay:{w * .07 - 9:.2f}s"' if not still else ""
        out.append(f'<g class="w"{delay}>{"".join(faces)}</g>')
    for w, name in months:
        if w < weeks - 1:
            px, py = cam.p(w * step, 7 * step + 9)
            out.append(text(400, name, 12, px - 4, round(py + 9, 1), T["mute"]))
    big = f"{st['total']:,}"
    if mobile:
        head = (text(700, big, 44, 24, 60, T["ink"]) + text(400, "contributions in the last year", 14, 25, 84, T["body"])
                + text(400, f"{st['active']} active days", 14, 25, 366, T["body"])
                + text(400, f"{st['longest']} day best streak", 14, W - 24, 366, T["body"], "end"))
    else:
        head = (text(700, big, 58, 562, 82, T["ink"]) + text(400, "contributions in the last year", 16, 564, 110, T["body"]))
        for i, (v, lab) in enumerate([(str(st["active"]), "active days"), (str(st["longest"]), "days, longest streak"),
                                      (str(st["best"]), f"on {st['best_day']}, the busiest day")]):
            y = 312 + i * 32
            head += (text(600, v, 21, 92, y, T["sig"] if i == 2 else T["ink"], "end") + text(400, lab, 14.5, 102, y, T["body"]))
    desc = (f"{big} contributions in the last year, {st['active']} active days, longest streak {st['longest']} days, "
            f"busiest day {st['best_day']} with {st['best']}.")
    return svg(W, H, "Contribution skyline", desc, bg + "".join(out) + head, d, css)


# ---------------------------------------------------------------- README

def recent_repos(limit=3):
    repos = call(f"https://api.github.com/users/{USER}/repos?sort=pushed&per_page=60&type=owner")
    rows = [r for r in repos if not r["private"] and not r["fork"] and not r["archived"] and r["name"] != USER]
    rows.sort(key=lambda r: r["pushed_at"], reverse=True)
    out = []
    for r in rows[:limit]:
        when = dt.date.fromisoformat(r["pushed_at"][:10])
        about = re.sub(r"\s+", " ", re.sub(r"[<>|`\[\]]", "", r["description"] or "")).strip()
        bits = [f"[{r['name']}]({r['html_url']})", about, r["language"] or "",
                f"{when.day} {MONTHS[when.month - 1]} {when.year}"]
        out.append("- " + ", ".join(b for b in bits if b))
    return "\n".join(out)


def splice(readme, name, body):
    pat = re.compile(rf"(<!-- {name}:start -->).*?(<!-- {name}:end -->)", re.S)
    if not pat.search(readme):
        raise SystemExit(f"README is missing the {name} markers")
    return pat.sub(lambda m: f"{m[1]}\n{body}\n{m[2]}", readme)


def main():
    days = contributions()
    if len(days) < 300:
        raise SystemExit(f"only {len(days)} days returned, keeping the previous skyline")
    for th, T in THEMES.items():
        for mob in (False, True):
            for still in (False, True):
                name = f"skyline{'-mobile' if mob else ''}-{th}{'-still' if still else ''}.svg"
                with open(os.path.join(ROOT, "assets", name), "w", encoding="utf-8") as f:
                    f.write(skyline(days, T, mob, still))
    if os.environ.get("GITHUB_TOKEN"):
        path = os.path.join(ROOT, "README.md")
        text_ = open(path, encoding="utf-8").read()
        new = splice(text_, "recent", recent_repos())
        if new != text_:
            open(path, "w", encoding="utf-8").write(new)
    print(stats(days))


if __name__ == "__main__":
    main()
