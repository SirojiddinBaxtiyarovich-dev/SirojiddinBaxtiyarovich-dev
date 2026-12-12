"""Generate self-hosted GitHub stat cards (no third-party image services).

Reads public data through the GitHub GraphQL API and writes:
  assets/generated/stats.svg      headline numbers
  assets/generated/languages.svg  most-used languages (by bytes, own non-fork repos)
  assets/generated/calendar.svg   contribution heatmap for the last year

Env:
  GITHUB_TOKEN   token used for the API (the Actions token is enough)
  STATS_USERS    comma-separated logins whose public data is combined
"""
from __future__ import annotations

import json
import os
import urllib.request
from collections import Counter
from datetime import date
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "generated"
USERS = [u.strip() for u in os.environ.get("STATS_USERS", "").split(",") if u.strip()]
TOKEN = os.environ["GITHUB_TOKEN"]

SANS = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', Consolas, 'Ubuntu Mono', 'Liberation Mono', monospace"
EXCLUDED_LANGS = {"CSS", "SCSS", "HTML"}  # markup/styles, mostly vendored templates
LANG_COLORS = ["#2DD4BF", "#38BDF8", "#5EEAD4", "#0EA5E9", "#99F6E4", "#64748B"]

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}
"""


def gql(login: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit(f"GraphQL error for {login}: {body['errors']}")
    return body["data"]["user"]


def collect() -> dict:
    agg = Counter()
    langs: Counter = Counter()
    days: Counter = Counter()
    for login in USERS:
        u = gql(login)
        cc = u["contributionsCollection"]
        agg["contributions"] += cc["contributionCalendar"]["totalContributions"]
        agg["commits"] += cc["totalCommitContributions"] + cc["restrictedContributionsCount"]
        agg["prs"] += cc["totalPullRequestContributions"]
        agg["issues"] += cc["totalIssueContributions"]
        agg["repos"] += u["repositories"]["totalCount"]
        agg["followers"] += u["followers"]["totalCount"]
        for repo in u["repositories"]["nodes"]:
            agg["stars"] += repo["stargazerCount"]
            for e in repo["languages"]["edges"]:
                if e["node"]["name"] in EXCLUDED_LANGS:
                    continue
                langs[e["node"]["name"]] += e["size"]
        for w in cc["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] += d["contributionCount"]
    return {"agg": agg, "langs": langs, "days": days}


def frame(w: int, h: int, title: str, body: str, style: str = "") -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#050A16"/><stop offset="1" stop-color="#0A1228"/></linearGradient>
    <clipPath id="c"><rect width="{w}" height="{h}" rx="16"/></clipPath>
  </defs>
  <style>
    @keyframes up {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
    @keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
    @keyframes pop {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    .up {{ animation: up .6s ease-out both; }}
    .grow {{ transform-box: fill-box; transform-origin: left; animation: grow 1.1s cubic-bezier(.2,.8,.2,1) both; }}
    .pop {{ animation: pop .5s ease-out both; }}
    @media (prefers-reduced-motion: reduce) {{ .up, .pop {{ animation: none; opacity: 1; }} .grow {{ animation: none; transform: none; }} }}
    {style}
  </style>
  <g clip-path="url(#c)">
    <rect width="{w}" height="{h}" fill="url(#bg)"/>
    <text x="26" y="38" font-family="{MONO}" font-size="12" fill="#2DD4BF" letter-spacing="2.5">{escape(title.upper())}</text>
    {body}
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="15.5" fill="none" stroke="#1E3A5F"/>
  </g>
</svg>
"""


def stats_svg(a: Counter) -> str:
    items = [
        ("Contributions · last 12 months", a["contributions"]),
        ("Commits · last 12 months", a["commits"]),
        ("Pull requests", a["prs"]),
        ("Public repositories", a["repos"]),
        ("Stars earned", a["stars"]),
    ]
    rows = []
    for i, (label, val) in enumerate(items):
        y = 74 + i * 30
        rows.append(
            f'<g class="up" style="animation-delay:{0.1 + i * 0.1:.1f}s">'
            f'<rect x="26" y="{y - 10}" width="4" height="12" rx="1" fill="#2DD4BF" fill-opacity="{0.9 - i * 0.12:.2f}"/>'
            f'<text x="42" y="{y + 1}" font-family="{SANS}" font-size="14" fill="#94A3B8">{label}</text>'
            f'<text x="434" y="{y + 1}" text-anchor="end" font-family="{MONO}" font-size="16" font-weight="700" fill="#F1F5F9">{val:,}</text></g>'
        )
    return frame(460, 230, "GitHub stats", "".join(rows))


def languages_svg(langs: Counter) -> str:
    total = sum(langs.values()) or 1
    top = [(n, v) for n, v in langs.most_common(5) if v / total >= 0.005]
    other = total - sum(v for _, v in top)
    if other / total >= 0.005:
        top.append(("Other", other))
    bar, x = [], 26.0
    for i, (name, v) in enumerate(top):
        w = 408 * v / total
        bar.append(f'<rect x="{x:.2f}" y="58" width="{max(w, 0.5):.2f}" height="10" fill="{LANG_COLORS[i]}"/>')
        x += w
    legend = []
    for i, (name, v) in enumerate(top):
        col, row = i % 2, i // 2
        lx, ly = 26 + col * 214, 104 + row * 34
        legend.append(
            f'<g class="up" style="animation-delay:{0.4 + i * 0.1:.1f}s">'
            f'<circle cx="{lx + 5}" cy="{ly - 5}" r="5" fill="{LANG_COLORS[i]}"/>'
            f'<text x="{lx + 18}" y="{ly}" font-family="{SANS}" font-size="14" fill="#E2E8F0">{escape(name)}</text>'
            f'<text x="{lx + 196}" y="{ly}" text-anchor="end" font-family="{MONO}" font-size="13" fill="#94A3B8">{100 * v / total:.1f}%</text></g>'
        )
    if not langs:
        legend = [f'<text x="26" y="110" font-family="{SANS}" font-size="14" fill="#64748B">No public code yet.</text>']
    body = (
        '<clipPath id="bar"><rect x="26" y="58" width="408" height="10" rx="5"/></clipPath>'
        f'<rect x="26" y="58" width="408" height="10" rx="5" fill="#0F1B2E"/>'
        f'<g clip-path="url(#bar)"><g class="grow">{"".join(bar)}</g></g>'
        + "".join(legend)
    )
    return frame(460, 230, "Most used languages", body)


def calendar_svg(days: Counter) -> str:
    ordered = sorted(days.items())
    if not ordered:
        return frame(900, 220, "Contributions", "")
    nonzero = sorted(c for _, c in ordered if c)
    q = [nonzero[int(len(nonzero) * f)] if nonzero else 1 for f in (0.25, 0.5, 0.75)]
    palette = ["#0F1B2E", "#0C4A6E", "#0E7490", "#06B6D4", "#67E8F9"]

    def level(c: int) -> int:
        if c == 0:
            return 0
        return 1 + sum(c > t for t in q)

    cell, gap, x0, y0 = 13, 3, 40, 70
    first = date.fromisoformat(ordered[0][0])
    offset = (first.weekday() + 1) % 7  # GitHub weeks start on Sunday
    rects, months, seen = [], [], {(first.year, first.month)} if first.day > 14 else set()
    weeks_total = (len(ordered) + offset + 6) // 7
    for i, (d, c) in enumerate(ordered):
        idx = i + offset
        col, row = divmod(idx, 7)
        x, y = x0 + col * (cell + gap), y0 + row * (cell + gap)
        dd = date.fromisoformat(d)
        rects.append(
            f'<rect class="pop" style="animation-delay:{col * 0.025:.3f}s" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" '
            f'fill="{palette[level(c)]}"><title>{c} on {d}</title></rect>'
        )
        key = (dd.year, dd.month)
        if row == 0 and key not in seen and col < weeks_total - 1:
            seen.add(key)
            months.append(f'<text x="{x}" y="{y0 - 10}" font-family="{SANS}" font-size="11" fill="#64748B">{dd.strftime("%b")}</text>')
    weeks = (len(ordered) + offset + 6) // 7
    w = x0 + weeks * (cell + gap) + 24
    labels = "".join(
        f'<text x="{x0 - 10}" y="{y0 + r * (cell + gap) + 10}" text-anchor="end" font-family="{SANS}" font-size="10" fill="#475569">{n}</text>'
        for r, n in ((1, "Mon"), (3, "Wed"), (5, "Fri"))
    )
    total = sum(days.values())
    legend_x = w - 24 - 5 * (cell + gap) - 70
    legend = (
        f'<text x="{legend_x}" y="{y0 + 7 * (cell + gap) + 26}" font-family="{SANS}" font-size="11" fill="#64748B">Less</text>'
        + "".join(
            f'<rect x="{legend_x + 32 + k * (cell + gap)}" y="{y0 + 7 * (cell + gap) + 15}" width="{cell}" height="{cell}" rx="3" fill="{palette[k]}"/>'
            for k in range(5)
        )
        + f'<text x="{legend_x + 36 + 5 * (cell + gap)}" y="{y0 + 7 * (cell + gap) + 26}" font-family="{SANS}" font-size="11" fill="#64748B">More</text>'
    )
    summary = f'<text x="{x0}" y="{y0 + 7 * (cell + gap) + 26}" font-family="{MONO}" font-size="12" fill="#94A3B8">{total:,} contributions in the last year</text>'
    h = y0 + 7 * (cell + gap) + 46
    return frame(w, h, "Contribution activity", "".join(months) + labels + "".join(rects) + summary + legend)


def main() -> None:
    if not USERS:
        raise SystemExit("Set STATS_USERS")
    data = collect()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "stats.svg").write_text(stats_svg(data["agg"]), encoding="utf-8")
    (OUT / "languages.svg").write_text(languages_svg(data["langs"]), encoding="utf-8")
    (OUT / "calendar.svg").write_text(calendar_svg(data["days"]), encoding="utf-8")
    print(json.dumps(dict(data["agg"]), indent=1))


if __name__ == "__main__":
    main()
