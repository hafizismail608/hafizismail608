"""Draws assets/year.svg: the last year of contributions as weekly bars.
Standard library only. Needs GH_TOKEN. Run daily by .github/workflows/year.yml."""
import json, os, urllib.request
from datetime import date
from pathlib import Path

LOGIN = os.environ.get("GH_LOGIN", "hafizismail608")
QUERY = """query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
FONT = "font-family=\"Bahnschrift,'DIN Alternate','Segoe UI',Ubuntu,Helvetica,Arial,sans-serif\""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    json.dumps({"query": QUERY, "variables": {"l": LOGIN}}).encode(),
    {"Authorization": f"bearer {os.environ['GH_TOKEN']}", "User-Agent": "profile-readme"},
)
with urllib.request.urlopen(req, timeout=30) as r:
    payload = json.load(r)
if payload.get("errors"):
    raise SystemExit(payload["errors"])
cal = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]

weeks = [w["contributionDays"] for w in cal["weeks"]]
totals = [sum(d["contributionCount"] for d in w) for w in weeks]
active = sum(d["contributionCount"] > 0 for w in weeks for d in w)
best = max(range(len(totals)), key=totals.__getitem__)
best_day = date.fromisoformat(weeks[best][0]["date"])

W, H, L, R, BASE, TOP = 1000, 300, 32, 968, 250, 112
peak = max(totals) or 1
step = (R - L) / len(totals)
bars = labels = ""
seen = None
for i, (w, t) in enumerate(zip(weeks, totals)):
    x = L + i * step
    h = max(3, t / peak * (BASE - TOP))
    color = "#3DD6B5" if i == best else "#4C9DFF" if t else "#2C3D5A"
    bars += (f'<rect class="b" style="animation-delay:{i * 0.02:.2f}s" x="{x:.1f}" y="{BASE - h:.1f}" '
             f'width="{step - 5:.1f}" height="{h:.1f}" rx="2" fill="{color}"/>')
    d = date.fromisoformat(w[0]["date"])
    if d.month != seen:
        if seen is not None and i < len(weeks) - 2:
            labels += f'<text x="{x:.0f}" y="277" font-size="17" fill="#9DB0CB" {FONT}>{d:%b}</text>'
        seen = d.month

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">{cal['totalContributions']} contributions in the last year, on {active} active days</title>
<style>.b{{transform-box:fill-box;transform-origin:bottom;animation:g .7s cubic-bezier(.2,.8,.3,1) both}}@keyframes g{{from{{transform:scaleY(0)}}}}
@media (prefers-reduced-motion:reduce){{.b{{animation:none}}}}</style>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="#0B1322" stroke="#2C3D5A" stroke-width="2"/>
<text x="32" y="50" font-size="28" font-weight="600" fill="#EAF0F9" {FONT}>{cal['totalContributions']:,} contributions in the last year</text>
<text x="32" y="80" font-size="19" fill="#9DB0CB" {FONT}>{active} active days. Busiest week: {totals[best]}, from {best_day.day} {best_day:%B}.</text>
<path d="M{L} {BASE}.5H{R}" stroke="#2C3D5A" stroke-width="1.5"/>
{bars}
{labels}
</svg>
"""
out = Path(__file__).resolve().parent.parent / "assets" / "year.svg"
out.write_text(svg, encoding="utf-8", newline="\n")
print(cal["totalContributions"], "contributions,", active, "active days")
