"""Render the project showcase cards in assets/cards/.

Each card leads with the backend: what the server does, how a request flows
through it, and the stack behind it. Edit PROJECTS below and run:

    python3 scripts/build_cards.py
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "cards"

PROJECTS = [
    {
        "slug": "schoolos",
        "title": "TRION / SchoolOS",
        "kicker": "BACKEND · SCHOOL PLATFORM",
        "subtitle": "Modular Django backend powering a whole school ecosystem",
        "status": "IN DEVELOPMENT",
        "accent": "#2DD4BF",
        "features": [
            "15 domain apps, one API",
            "JWT auth + role permissions",
            "Attendance & timetable logic",
            "Gamification: XP, duels, ranks",
            "Celery + Redis background jobs",
            "Gemini-powered AI features",
        ],
        "flow": ["Client", "DRF API", "JWT", "Services", "PostgreSQL"],
        "tags": ["Django", "DRF", "SimpleJWT", "Celery", "Redis", "PostgreSQL"],
    },
    {
        "slug": "cefr-edge",
        "title": "CEFR Edge",
        "kicker": "AI BACKEND · EDTECH",
        "subtitle": "REST backend serving AI speaking and writing evaluation",
        "status": "ACTIVE",
        "accent": "#38BDF8",
        "features": [
            "AI engine app over Gemini",
            "Speaking & writing evaluation",
            "A1–C2 level progression",
            "JWT-secured REST endpoints",
            "OpenAPI docs (drf-spectacular)",
            "React + TypeScript client",
        ],
        "flow": ["React", "DRF API", "AI engine", "Gemini", "PostgreSQL"],
        "tags": ["Django", "DRF", "SimpleJWT", "Gemini API", "PostgreSQL"],
    },
    {
        "slug": "eduflow",
        "title": "EduFlow",
        "kicker": "BACKEND · CRM",
        "subtitle": "CRM API for training centres: groups, attendance, payments",
        "status": "BACKEND API",
        "accent": "#5EEAD4",
        "features": [
            "Payments + automatic debt",
            "Attendance & lesson tracking",
            "Monthly group reports",
            "JWT roles: admin/teacher/student",
            "Redis caching, filtering",
            "Bot API for aiogram 3 bot",
        ],
        "flow": ["Bot / Web", "DRF API", "JWT", "Redis", "PostgreSQL"],
        "tags": ["Django", "DRF", "JWT", "Redis", "PostgreSQL", "aiogram"],
    },
    {
        "slug": "avangard",
        "title": "AVANGARD",
        "kicker": "BACKEND · GOVTECH",
        "subtitle": "Hierarchical reporting system: school → district → region",
        "status": "PRIVATE",
        "accent": "#7DD3FC",
        "features": [
            "Three-level role hierarchy",
            "Report approval workflow",
            "Permission-checked file access",
            "District & regional rollups",
            "School rankings",
            "Server-rendered with HTMX",
        ],
        "flow": ["School", "Django", "Approval", "Rollup", "PostgreSQL"],
        "tags": ["Django", "HTMX", "PostgreSQL"],
    },
]

W, H = 600, 370
SANS = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', Consolas, 'Ubuntu Mono', 'Liberation Mono', monospace"


def tag_width(text: str) -> int:
    return int(len(text) * 7.4) + 22


def flow_strip(steps: list[str], a: str) -> str:
    """A request-flow strip: boxes joined by animated dashed wires."""
    gap, y, h = 18, 240, 30
    total = W - 64
    bw = (total - gap * (len(steps) - 1)) / len(steps)
    out = [f'<text x="32" y="{y - 10}" font-family="{MONO}" font-size="10" fill="#475569" letter-spacing="2">REQUEST FLOW</text>']
    for i, s in enumerate(steps):
        x = 32 + i * (bw + gap)
        last = i == len(steps) - 1
        stroke = a if i in (1, len(steps) - 1) else "#1E3A5F"
        out.append(
            f'<g class="f" style="animation-delay:{0.9 + i * 0.12:.2f}s">'
            f'<rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="{h}" rx="7" fill="#0A1626" stroke="{stroke}" stroke-opacity="{0.9 if stroke == a else 1}"/>'
            f'<text x="{x + bw / 2:.1f}" y="{y + 19.5}" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="#E2E8F0">{escape(s)}</text></g>'
        )
        if not last:
            x1, x2 = x + bw, x + bw + gap
            out.append(f'<path class="wire" d="M{x1:.1f} {y + h / 2} H{x2:.1f}" stroke="{a}"/>')
            out.append(
                f'<circle class="pk" r="2.4" fill="{a}" cy="{y + h / 2}" cx="{x1:.1f}">'
                f'<animate attributeName="cx" values="{x1:.1f};{x2:.1f}" dur="1.4s" repeatCount="indefinite"/></circle>'
            )
    return "".join(out)


def card(p: dict) -> str:
    a = p["accent"]
    feats = []
    for i, f in enumerate(p["features"]):
        col, row = i % 2, i // 2
        x, y = 32 + col * 272, 146 + row * 24
        feats.append(
            f'<g class="f" style="animation-delay:{0.25 + i * 0.1:.2f}s">'
            f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="12" fill="{a}">›</text>'
            f'<text x="{x + 14}" y="{y}" font-family="{SANS}" font-size="13.5" fill="#CBD5E1">{escape(f)}</text></g>'
        )
    tags, tx = [], 32
    for t in p["tags"]:
        w = tag_width(t)
        tags.append(
            f'<rect x="{tx}" y="308" width="{w}" height="26" rx="13" fill="#0B1A2B" stroke="#1E3A5F"/>'
            f'<text x="{tx + w / 2}" y="325.5" text-anchor="middle" font-family="{MONO}" font-size="12" fill="#99F6E4">{escape(t)}</text>'
        )
        tx += w + 8
    sw = tag_width(p["status"]) + 14
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
  <title id="t">{escape(p['title'])}</title>
  <desc id="d">{escape(p['subtitle'])}. {escape(', '.join(p['features']))}. Request flow: {escape(' → '.join(p['flow']))}.</desc>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#040A14"/><stop offset="1" stop-color="#081424"/></linearGradient>
    <radialGradient id="glow" cx="1" cy="0" r="1"><stop offset="0" stop-color="{a}" stop-opacity="0.18"/><stop offset="0.6" stop-color="{a}" stop-opacity="0"/></radialGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{a}" stop-opacity="0"/><stop offset="0.5" stop-color="{a}"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></linearGradient>
    <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.9" fill="#1E3A5F" fill-opacity="0.6"/></pattern>
    <clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  </defs>
  <style>
    @keyframes in {{ from {{ opacity: 0; transform: translateX(-8px); }} to {{ opacity: 1; transform: none; }} }}
    @keyframes sweep {{ from {{ transform: translateX(-240px); }} to {{ transform: translateX({W}px); }} }}
    @keyframes pulse {{ 0%,100% {{ opacity: .35; }} 50% {{ opacity: 1; }} }}
    @keyframes flow {{ to {{ stroke-dashoffset: -12; }} }}
    .f {{ animation: in .6s ease-out both; }}
    .sweep {{ animation: sweep 5s linear infinite; }}
    .dot {{ animation: pulse 2.4s ease-in-out infinite; }}
    .wire {{ fill: none; stroke-width: 1.4; stroke-dasharray: 3 3; stroke-opacity: .55; animation: flow .8s linear infinite; }}
    @media (prefers-reduced-motion: reduce) {{ .f {{ animation: none; opacity: 1; }} .sweep, .dot, .wire {{ animation: none; }} }}
  </style>
  <g clip-path="url(#c)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <rect width="{W}" height="{H}" fill="url(#dots)"/>
    <rect width="{W}" height="{H}" fill="url(#glow)"/>
    <rect class="sweep" x="0" y="0" width="240" height="2" fill="url(#edge)"/>
    <text x="32" y="46" font-family="{MONO}" font-size="12" fill="{a}" letter-spacing="2.5">{escape(p['kicker'])}</text>
    <rect x="{W - 32 - sw}" y="28" width="{sw}" height="26" rx="13" fill="none" stroke="{a}" stroke-opacity="0.6"/>
    <circle class="dot" cx="{W - 32 - sw + 14}" cy="41" r="3.5" fill="{a}"/>
    <text x="{W - 32 - sw + 25}" y="45.5" font-family="{MONO}" font-size="11.5" fill="#E2E8F0" letter-spacing="1">{escape(p['status'])}</text>
    <text x="32" y="88" font-family="{SANS}" font-size="29" font-weight="700" fill="#F1F5F9">{escape(p['title'])}</text>
    <text x="32" y="114" font-family="{SANS}" font-size="14" fill="#94A3B8">{escape(p['subtitle'])}</text>
    {''.join(feats)}
    {flow_strip(p['flow'], a)}
    <rect x="32" y="290" width="{W - 64}" height="1" fill="#16304A"/>
    {''.join(tags)}
    <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="#16304A"/>
  </g>
</svg>
"""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for p in PROJECTS:
        (OUT / f"{p['slug']}.svg").write_text(card(p), encoding="utf-8")
        print("wrote", p["slug"])


if __name__ == "__main__":
    main()
