#!/usr/bin/env python3
"""Render the profile's stats card from GitHub's own GraphQL API.

Generated here, in this repository's workflow, instead of by a shared public
stats service: those are rate-limited across thousands of profiles and often
show a broken image. The card is committed to the `output` branch.

Languages are ranked by bytes of code across public, non-fork repositories.
Notebooks and markup are left out, because notebook output and generated HTML
would drown the languages written by hand; the card says so.

    GITHUB_TOKEN=... python scripts/stats.py --user Arjun111223 --out dist/stats.svg
"""
import argparse
import datetime
import json
import os
import subprocess
import urllib.request

EXCLUDE = {"HTML", "CSS", "SCSS", "Jupyter Notebook"}
BG, PANEL, LINE = "#060912", "#0b1120", "#1c2740"
INK, INK2, INK3 = "#e6edf7", "#8b9bb4", "#4b5a75"
TONES = ["#22d3ee", "#8b5cf6", "#f472b6", "#a3e635", "#fbbf24", "#60a5fa"]

QUERY = """
query($login:String!){ user(login:$login){
  contributionsCollection{ contributionCalendar{ totalContributions } }
  repositories(ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC, first:100){
    totalCount
    nodes{ stargazerCount languages(first:12, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name } } } }
  }
}}"""


def token():
    t = os.environ.get("GITHUB_TOKEN")
    if t:
        return t
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()


def fetch(login):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": "bearer " + token(), "User-Agent": "profile-stats-card"},
    )
    data = json.load(urllib.request.urlopen(req))
    if "errors" in data:
        raise SystemExit("GitHub API error: %s" % data["errors"])
    u = data["data"]["user"]
    langs = {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            if e["node"]["name"] not in EXCLUDE:
                langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    return {
        "contributions": u["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        "repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "langs": sorted(langs.items(), key=lambda kv: -kv[1]),
    }


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render(s):
    W, H = 1200, 250
    stats = [
        (s["contributions"], "contributions, past year"),
        (s["repos"], "public repositories"),
        (len(s["langs"]), "languages by hand"),
        (s["stars"], "stars"),
    ]
    blocks = []
    for i, (n, label) in enumerate(stats):
        x = 40 + i * 160
        blocks.append(
            '<g class="in" style="animation-delay:%.2fs"><text class="sans" x="%d" y="122" font-size="46" font-weight="800" fill="url(#num)">%s</text>'
            '<text class="sans" x="%d" y="146" font-size="12" fill="%s">%s</text></g>' % (0.1 + i * 0.12, x, "{:,}".format(n), x, INK2, esc(label))
        )

    total = sum(v for _, v in s["langs"]) or 1
    top = s["langs"][:5]
    rest = total - sum(v for _, v in top)
    parts = top + ([("Other", rest)] if rest > 0 else [])
    bx, bw, by = 680, 480, 92
    bar, legend, x = [], [], bx
    for i, (name, v) in enumerate(parts):
        w = bw * v / total
        c = TONES[i % len(TONES)] if name != "Other" else INK3
        bar.append(
            '<rect x="%.1f" y="%d" width="0" height="14" fill="%s"><animate attributeName="width" from="0" to="%.1f" dur=".7s" begin="%.2fs" fill="freeze" '
            'calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/></rect>' % (x, by, c, max(w - 2, 0.5), 0.3 + i * 0.15)
        )
        lx, ly = bx + (i % 3) * 165, 140 + (i // 3) * 26
        legend.append(
            '<g class="in" style="animation-delay:%.2fs"><circle cx="%d" cy="%d" r="5" fill="%s"/>'
            '<text class="sans" x="%d" y="%d" font-size="13" fill="%s">%s <tspan fill="%s">%.1f%%</tspan></text></g>'
            % (0.4 + i * 0.1, lx + 5, ly - 4, c, lx + 16, ly, INK, esc(name), INK2, 100 * v / total)
        )
        x += w

    updated = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="GitHub stats">
<defs>
<linearGradient id="num" x1="0" x2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#8b5cf6"/></linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset=".5" stop-color="#8b5cf6"/><stop offset="1" stop-color="#f472b6"/></linearGradient>
<clipPath id="pill"><rect x="680" y="92" width="480" height="14" rx="7"/></clipPath>
</defs>
<style>
.sans{{font-family:'Segoe UI',Inter,system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif}}
.mono{{font-family:ui-monospace,SFMono-Regular,'Cascadia Code',Consolas,Menlo,monospace}}
.in{{opacity:0;animation:up .8s cubic-bezier(.2,.8,.2,1) forwards}}
@keyframes up{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
@media (prefers-reduced-motion: reduce){{.in{{animation:none;opacity:1}}}}
</style>
<rect x="1" y="1" width="{w}" height="{h}" rx="14" fill="{PANEL}" stroke="url(#edge)" stroke-opacity=".45"/>
<text class="mono" x="40" y="48" font-size="12" fill="#22d3ee">$ gh stats --user {user}</text>
<text class="mono" x="680" y="48" font-size="12" fill="#22d3ee">languages by bytes of code</text>
{blocks}
<rect x="680" y="92" width="480" height="14" rx="7" fill="{LINE}"/>
<g clip-path="url(#pill)">{bar}</g>
{legend}
<text class="sans" x="40" y="222" font-size="11" fill="{INK3}">Public, non-fork repositories. Notebooks and HTML/CSS are left out of the language split. Updated {updated} by this repo's workflow.</text>
</svg>
""".format(W=W, H=H, w=W - 2, h=H - 2, PANEL=PANEL, LINE=LINE, INK3=INK3, user=esc(s["user"]),
           blocks="".join(blocks), bar="".join(bar), legend="".join(legend), updated=updated)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    s = fetch(a.user)
    s["user"] = a.user
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render(s))
    print("wrote %s: %d contributions, %d repos, %d languages" % (a.out, s["contributions"], s["repos"], len(s["langs"])))


if __name__ == "__main__":
    main()
