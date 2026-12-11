"""Render the project showcase cards in assets/cards/.

Edit PROJECTS below and run:  python3 scripts/build_cards.py
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "cards"

PROJECTS = [
    {
        "slug": "cefr-edge",
        "title": "CEFR Edge",
        "kicker": "AI · EDTECH",
        "subtitle": "AI-powered English learning for Uzbekistan's CEFR exam candidates",
        "status": "LIVE DEMO",
        "accent": "#22D3EE",
        "features": [
            "AI Speaking Tutor",
            "Pronunciation Lab",
            "Writing Checker",
            "CEFR Practice",
            "Realistic Mock Exams",
            "A1–C2 progression",
        ],
        "tags": ["React", "TypeScript", "Vite", "Tailwind", "Django", "Gemini API"],
    },
    {
        "slug": "schoolos",
        "title": "TRION / SchoolOS",
        "kicker": "SCHOOL PLATFORM",
        "subtitle": "A digital ecosystem for running a school day to day",
        "status": "IN DEVELOPMENT",
        "accent": "#60A5FA",
        "features": [
            "Attendance management",
            "Timetables & lessons",
            "Role-based dashboards",
            "Student activity tracking",
            "XP & rankings (roadmap)",
            "Telegram integration (roadmap)",
        ],
        "tags": ["Django", "DRF", "React", "TypeScript", "Tailwind", "Docker"],
    },
    {
        "slug": "avangard",
        "title": "AVANGARD",
        "kicker": "GOVTECH · MONITORING",
        "subtitle": "School monitoring and reporting across districts and regions",
        "status": "PRIVATE",
        "accent": "#A78BFA",
        "features": [
            "School activity reports",
            "Document & photo submissions",
            "District-level monitoring",
            "Regional performance overview",
            "School rankings",
            "Approval workflow",
        ],
        "tags": [],
    },
    {
        "slug": "eduflow",
        "title": "EduFlow",
        "kicker": "CRM · BACKEND",
        "subtitle": "CRM for training centres: groups, attendance and payments",
        "status": "OPEN SOURCE",
        "accent": "#38BDF8",
        "features": [
            "Groups & enrollments",
            "Lesson attendance",
            "Payments & automatic debt",
            "Monthly group reports",
            "JWT roles: admin/teacher/student",
            "Telegram bot (aiogram 3)",
        ],
        "tags": ["Django", "DRF", "JWT", "PostgreSQL", "aiogram"],
    },
]

W, H = 600, 330
SANS = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', Consolas, 'Ubuntu Mono', 'Liberation Mono', monospace"


def tag_width(text: str) -> int:
    return int(len(text) * 7.4) + 22


def card(p: dict) -> str:
    a = p["accent"]
    feats = []
    for i, f in enumerate(p["features"]):
        col, row = i % 2, i // 2
        x, y = 32 + col * 272, 150 + row * 30
        feats.append(
            f'<g class="f" style="animation-delay:{0.25 + i * 0.12:.2f}s">'
            f'<rect x="{x}" y="{y - 9}" width="6" height="6" rx="1.5" fill="{a}"/>'
            f'<text x="{x + 16}" y="{y - 1}" font-family="{SANS}" font-size="14" fill="#CBD5E1">{escape(f)}</text></g>'
        )
    tags, tx = [], 32
    for t in p["tags"]:
        w = tag_width(t)
        tags.append(
            f'<rect x="{tx}" y="268" width="{w}" height="26" rx="13" fill="#0B1A33" stroke="#1E3A5F"/>'
            f'<text x="{tx + w / 2}" y="285.5" text-anchor="middle" font-family="{MONO}" font-size="12" fill="#93C5FD">{escape(t)}</text>'
        )
        tx += w + 8
    if not p["tags"]:
        tags.append(
            f'<text x="32" y="286" font-family="{MONO}" font-size="12.5" fill="#64748B">'
            "Closed-source · details shared on request</text>"
        )
    sw = tag_width(p["status"]) + 14
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
  <title id="t">{escape(p['title'])}</title>
  <desc id="d">{escape(p['subtitle'])}. {escape(', '.join(p['features']))}.</desc>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#050A16"/><stop offset="1" stop-color="#0A1228"/></linearGradient>
    <radialGradient id="glow" cx="1" cy="0" r="1"><stop offset="0" stop-color="{a}" stop-opacity="0.22"/><stop offset="0.6" stop-color="{a}" stop-opacity="0"/></radialGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{a}" stop-opacity="0"/><stop offset="0.5" stop-color="{a}"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></linearGradient>
    <clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  </defs>
  <style>
    @keyframes in {{ from {{ opacity: 0; transform: translateX(-8px); }} to {{ opacity: 1; transform: none; }} }}
    @keyframes sweep {{ from {{ transform: translateX(-240px); }} to {{ transform: translateX({W}px); }} }}
    @keyframes pulse {{ 0%,100% {{ opacity: .35; }} 50% {{ opacity: 1; }} }}
    .f {{ animation: in .6s ease-out both; }}
    .sweep {{ animation: sweep 5s linear infinite; }}
    .dot {{ animation: pulse 2.4s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{ .f {{ animation: none; opacity: 1; }} .sweep, .dot {{ animation: none; }} }}
  </style>
  <g clip-path="url(#c)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <rect width="{W}" height="{H}" fill="url(#glow)"/>
    <rect class="sweep" x="0" y="0" width="240" height="2" fill="url(#edge)"/>
    <text x="32" y="46" font-family="{MONO}" font-size="12" fill="{a}" letter-spacing="2.5">{escape(p['kicker'])}</text>
    <rect x="{W - 32 - sw}" y="28" width="{sw}" height="26" rx="13" fill="none" stroke="{a}" stroke-opacity="0.6"/>
    <circle class="dot" cx="{W - 32 - sw + 14}" cy="41" r="3.5" fill="{a}"/>
    <text x="{W - 32 - sw + 25}" y="45.5" font-family="{MONO}" font-size="11.5" fill="#E2E8F0" letter-spacing="1">{escape(p['status'])}</text>
    <text x="32" y="88" font-family="{SANS}" font-size="30" font-weight="700" fill="#F1F5F9">{escape(p['title'])}</text>
    <text x="32" y="114" font-family="{SANS}" font-size="14.5" fill="#94A3B8">{escape(p['subtitle'])}</text>
    {''.join(feats)}
    <rect x="32" y="250" width="{W - 64}" height="1" fill="#1E3A5F"/>
    {''.join(tags)}
    <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="#1E3A5F"/>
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
