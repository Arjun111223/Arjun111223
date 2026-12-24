#!/usr/bin/env python3
"""Draw the animated SVGs used by the profile README.

Every image is plain SVG with CSS and SMIL animation, no JavaScript and no
external fonts, so it animates inside GitHub's <img> sandbox. Layouts that
would be tedious by hand (the header network, the PhishGraph clusters, the
CivicSignal timeline) are generated from a fixed seed, so a rebuild is
byte-identical.

    python scripts/build_assets.py
"""
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")

# Aurora palette: deep navy ground, cyan / violet / pink light.
BG, BG2, PANEL, LINE = "#060912", "#0b1222", "#0b1120", "#1c2740"
INK, INK2, INK3 = "#e6edf7", "#8b9bb4", "#4b5a75"
CYAN, VIOLET, PINK, LIME, AMBER = "#22d3ee", "#8b5cf6", "#f472b6", "#a3e635", "#fbbf24"

FONTS = """
.sans{font-family:'Segoe UI',Inter,system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif}
.mono{font-family:ui-monospace,SFMono-Regular,'Cascadia Code',Consolas,Menlo,monospace}
@media (prefers-reduced-motion: reduce){*{animation:none!important}}
"""


def f(x):
    """Compact number formatting for coordinates."""
    return ("%.1f" % x).rstrip("0").rstrip(".")


def write(name, svg):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(svg)
    print("wrote assets/%s (%.1f KB)" % (name, len(svg.encode()) / 1024))


# --------------------------------------------------------------------- header
def header():
    W, H = 1200, 420
    rnd = random.Random(7)

    # A constellation on the right half: nodes kept apart, each wired to its
    # two nearest neighbours, with packets running along some of the wires.
    nodes = []
    while len(nodes) < 28:
        p = (rnd.uniform(770, 1170), rnd.uniform(36, 384))
        if all(math.dist(p, q) > 52 for q in nodes):
            nodes.append(p)
    edges = set()
    for i, p in enumerate(nodes):
        near = sorted(range(len(nodes)), key=lambda j: math.dist(p, nodes[j]))[1:3]
        for j in near:
            edges.add(tuple(sorted((i, j))))
    edges = sorted(edges)
    tones = [CYAN, VIOLET, PINK]

    net = []
    for i, j in edges:
        (x1, y1), (x2, y2) = nodes[i], nodes[j]
        net.append('<line x1="%s" y1="%s" x2="%s" y2="%s"/>' % (f(x1), f(y1), f(x2), f(y2)))
    wires = '<g stroke="%s" stroke-width="1" opacity=".9">%s</g>' % (LINE, "".join(net))

    dots = []
    for k, (x, y) in enumerate(nodes):
        c = tones[k % 3]
        r = 2.4 + (k % 4) * 0.9
        dots.append(
            '<circle class="tw" style="animation-delay:-%ss" cx="%s" cy="%s" r="%s" fill="%s"/>'
            % (f(rnd.uniform(0, 4)), f(x), f(y), f(r), c)
        )

    packets = []
    for k in range(14):
        i, j = edges[rnd.randrange(len(edges))]
        (x1, y1), (x2, y2) = nodes[i], nodes[j]
        if k % 2:
            x1, y1, x2, y2 = x2, y2, x1, y1
        dur = rnd.uniform(1.8, 3.6)
        packets.append(
            '<circle r="2.2" fill="%s"><animateMotion dur="%ss" begin="-%ss" repeatCount="indefinite" '
            'path="M%s %s L%s %s"/><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.15;.85;1" '
            'dur="%ss" begin="-%ss" repeatCount="indefinite"/></circle>'
            % (tones[k % 3], f(dur), f(rnd.uniform(0, dur)), f(x1), f(y1), f(x2), f(y2), f(dur), f(rnd.uniform(0, dur)))
        )

    # Typed command: a clip that widens one character at a time.
    prompt, cmd = "arjun@github:~$ ", "whoami"
    cw, px, py = 10.8, 72, 104
    start = px + len(prompt) * cw
    steps = [f(i * cw) for i in range(len(cmd) + 1)]
    cursor_x = [f(start + i * cw) for i in range(len(cmd) + 1)]
    kt = ";".join(f(i / len(cmd)) for i in range(len(cmd) + 1))

    lines = [
        ("Raft consensus, a SQL engine, a Kafka-style log", CYAN),
        ("threat hunting that finds the intrusion in noise", PINK),
        ("ML pipelines that refuse to invent numbers", LIME),
        ("AI agents with guardrails and a red-team gate", VIOLET),
    ]
    rot = "".join(
        '<text class="sans rot" style="animation-delay:%ss" x="72" y="292" font-size="25" fill="%s">%s</text>'
        % (i * 4, c, t) for i, (t, c) in enumerate(lines)
    )

    chips, cx = [], 72
    for label, n, c in [("AI", 4, CYAN), ("ML", 4, LIME), ("SECURITY", 4, PINK), ("SYSTEMS", 4, VIOLET), ("FUSION", 2, AMBER)]:
        text = "%s \u00d7%d" % (label, n)
        w = len(text) * 8.6 + 26
        chips.append(
            '<g class="chip" style="animation-delay:%ss"><rect x="%s" y="336" width="%s" height="30" rx="15" '
            'fill="%s" fill-opacity=".08" stroke="%s" stroke-opacity=".55"/>'
            '<text class="mono" x="%s" y="356" font-size="13" fill="%s" text-anchor="middle">%s</text></g>'
            % (f(1.6 + len(chips) * 0.12), f(cx), f(w), c, c, f(cx + w / 2), c, text)
        )
        cx += w + 10

    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Arjun. I build from first principles.">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>
<radialGradient id="gc"><stop offset="0" stop-color="{CYAN}" stop-opacity=".30"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<radialGradient id="gv"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".32"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
<radialGradient id="gp"><stop offset="0" stop-color="{PINK}" stop-opacity=".22"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></radialGradient>
<linearGradient id="name" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="520" y2="0" spreadMethod="reflect">
<stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/>
<animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="1040 0" dur="9s" repeatCount="indefinite"/>
</linearGradient>
<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{BG}" stop-opacity=".55"/><stop offset=".5" stop-color="{BG}" stop-opacity=".45"/><stop offset=".72" stop-color="{BG}" stop-opacity="0"/></linearGradient>
<linearGradient id="rule" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>
<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{LINE}"/></pattern>
<clipPath id="type"><rect x="{start}" y="80" height="34" width="0"><animate attributeName="width" values="{steps}" keyTimes="{kt}" dur="1s" begin=".5s" calcMode="discrete" fill="freeze"/></rect></clipPath>
</defs>
<style>{FONTS}
.blob{{animation:drift 16s ease-in-out infinite alternate}}
.b2{{animation-duration:21s;animation-direction:alternate-reverse}}
.b3{{animation-duration:26s}}
@keyframes drift{{0%{{transform:translate(0,0)}}50%{{transform:translate(60px,-30px)}}100%{{transform:translate(-40px,25px)}}}}
.tw{{animation:tw 4s ease-in-out infinite}}
@keyframes tw{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
.in{{opacity:0;animation:up .9s cubic-bezier(.2,.8,.2,1) forwards}}
@keyframes up{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
.rot{{opacity:0;animation:rot 16s ease-in-out infinite backwards}}
@keyframes rot{{0%{{opacity:0;transform:translateY(10px)}}3%{{opacity:1;transform:none}}22%{{opacity:1;transform:none}}25%{{opacity:0;transform:translateY(-10px)}}100%{{opacity:0}}}}
.chip{{opacity:0;animation:up .7s ease-out forwards}}
.blink{{animation:blink 1.05s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.scan{{animation:scan 7s linear infinite}}
@keyframes scan{{from{{transform:translateY(-40px)}}to{{transform:translateY({H}px)}}}}
</style>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<circle class="blob" cx="980" cy="90" r="300" fill="url(#gv)"/>
<circle class="blob b2" cx="260" cy="380" r="280" fill="url(#gc)"/>
<circle class="blob b3" cx="700" cy="420" r="240" fill="url(#gp)"/>
<rect width="{W}" height="{H}" fill="url(#dots)" opacity=".55"/>
{wires}
<g>{dots}</g>
<g>{packets}</g>
<rect width="{W}" height="{H}" fill="url(#fade)"/>
<rect class="scan" x="0" y="0" width="{W}" height="40" fill="{CYAN}" opacity=".025"/>
<text class="mono" x="{px}" y="{py}" font-size="18" fill="{INK3}" textLength="{plen}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{prompt}</text>
<text class="mono" x="{start}" y="{py}" font-size="18" fill="{CYAN}" clip-path="url(#type)" textLength="{clen}" lengthAdjust="spacingAndGlyphs">{cmd}</text>
<rect class="blink" x="{start}" y="88" width="10" height="20" fill="{CYAN}"><animate attributeName="x" values="{cursor_x}" keyTimes="{kt}" dur="1s" begin=".5s" calcMode="discrete" fill="freeze"/></rect>
<g class="in" style="animation-delay:1.5s"><text class="sans" x="68" y="200" font-size="96" font-weight="800" letter-spacing="-2" fill="url(#name)">Arjun</text></g>
<rect class="in" style="animation-delay:1.7s" x="72" y="218" width="120" height="3" rx="1.5" fill="url(#rule)"/>
<g class="in" style="animation-delay:1.8s"><text class="sans" x="72" y="258" font-size="25" fill="{INK}">I build from first principles:</text></g>
<g>{rot}</g>
{chips}
</svg>
""".format(
        W=W, H=H, BG=BG, BG2=BG2, CYAN=CYAN, VIOLET=VIOLET, PINK=PINK, LINE=LINE, INK=INK, INK3=INK3,
        FONTS=FONTS, wires=wires, dots="".join(dots), packets="".join(packets), start=f(start),
        steps=";".join(steps), cursor_x=";".join(cursor_x), kt=kt, px=px, py=py, prompt=prompt,
        plen=f(len(prompt) * cw), clen=f(len(cmd) * cw - 1.5), cmd=cmd, rot=rot, chips="".join(chips),
    )
    write("header.svg", svg)


# ----------------------------------------------------------------- card frame
def card(name, tag, title, track, color, body, caption, extra_style=""):
    W, H = 600, 340
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{title}">
<defs>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>
<radialGradient id="glow" cx=".85" cy="0" r=".9"><stop offset="0" stop-color="{color}" stop-opacity=".16"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>
</defs>
<style>{FONTS}
.pulse{{animation:pulse 2s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
{extra}
</style>
<rect x="1" y="1" width="{w}" height="{h}" rx="14" fill="{PANEL}"/>
<rect x="1" y="1" width="{w}" height="{h}" rx="14" fill="url(#glow)"/>
<rect x="1" y="1" width="{w}" height="{h}" rx="14" fill="none" stroke="url(#edge)" stroke-opacity=".45"/>
<text class="mono" x="24" y="34" font-size="12" fill="{color}">{tag}</text>
<text class="sans" x="24" y="58" font-size="19" font-weight="700" fill="{INK}">{title}</text>
<g transform="translate({tx} 20)"><rect width="{tw}" height="22" rx="11" fill="{color}" fill-opacity=".1" stroke="{color}" stroke-opacity=".5"/>
<circle class="pulse" cx="12" cy="11" r="3.5" fill="{color}"/>
<text class="mono" x="22" y="15" font-size="11" fill="{color}">{track}</text></g>
{body}
<text class="sans" x="24" y="318" font-size="12.5" fill="{INK2}">{caption}</text>
</svg>
""".format(
        W=W, H=H, w=W - 2, h=H - 2, PANEL=PANEL, CYAN=CYAN, VIOLET=VIOLET, PINK=PINK, INK=INK, INK2=INK2, FONTS=FONTS,
        extra=extra_style, color=color, tag=tag, title=title, track=track, body=body, caption=caption,
        tw=f(len(track) * 7 + 32), tx=f(W - 24 - (len(track) * 7 + 32)),
    )
    write(name, svg)


# ------------------------------------------------------------------ raft card
def raft():
    cx, cy, R, T = 300, 192, 88, 2.4  # T: heartbeat interval
    pos = [(cx + R * math.cos(math.radians(-90 + 72 * k)), cy + R * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
    lx, ly = pos[0]
    C = 2 * math.pi * 30
    a, b = 0.54 * 0.62 * C, (0.54 + 0.45) * 0.62 * C  # election timer drain, see README notes

    parts = ['<g stroke="%s" stroke-dasharray="3 5">' % LINE]
    for x, y in pos[1:]:
        parts.append('<line x1="%s" y1="%s" x2="%s" y2="%s"/>' % (f(lx), f(ly), f(x), f(y)))
    parts.append("</g>")

    for k, (x, y) in enumerate(pos[1:], 1):
        d = "M%s %s L%s %s" % (f(lx), f(ly), f(x), f(y))
        back = "M%s %s L%s %s" % (f(x), f(y), f(lx), f(ly))
        parts.append(
            '<circle r="4.5" fill="{c}"><animateMotion dur="{T}s" repeatCount="indefinite" path="{d}" keyPoints="0;1;1" keyTimes="0;.45;1" calcMode="linear"/>'
            '<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.44;.46;1" dur="{T}s" repeatCount="indefinite"/></circle>'
            '<circle r="3" fill="{g}"><animateMotion dur="{T}s" repeatCount="indefinite" path="{back}" keyPoints="0;0;1;1" keyTimes="0;.5;.85;1" calcMode="linear"/>'
            '<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;.49;.5;.84;.86;1" dur="{T}s" repeatCount="indefinite"/></circle>'
            .format(c=CYAN, g=LIME, T=T, d=d, back=back)
        )
        # follower: election timer drains, snaps back when the heartbeat lands
        parts.append(
            '<circle cx="{x}" cy="{y}" r="30" fill="none" stroke="{v}" stroke-opacity=".25" stroke-width="3"/>'
            '<circle cx="{x}" cy="{y}" r="30" fill="none" stroke="{v}" stroke-width="3" stroke-linecap="round" '
            'stroke-dasharray="{C} {C}" transform="rotate(-90 {x} {y})">'
            '<animate attributeName="stroke-dashoffset" values="{a};{b};0;{a}" keyTimes="0;.45;.46;1" dur="{T}s" repeatCount="indefinite"/></circle>'
            '<circle cx="{x}" cy="{y}" r="22" fill="#0f1a2e" stroke="{v}" stroke-opacity=".8"/>'
            '<text class="mono" x="{x}" y="{ty}" font-size="12" fill="{ink}" text-anchor="middle">S{k}</text>'
            .format(x=f(x), y=f(y), v=VIOLET, C=f(C), a=f(a), b=f(b), T=T, ty=f(y + 4), ink=INK, k=k + 1)
        )

    parts.append(
        '<circle cx="{x}" cy="{y}" r="22" fill="none" stroke="{c}"><animate attributeName="r" values="22;44" dur="{T}s" repeatCount="indefinite"/>'
        '<animate attributeName="opacity" values=".8;0" dur="{T}s" repeatCount="indefinite"/></circle>'
        '<circle cx="{x}" cy="{y}" r="24" fill="#0c2230" stroke="{c}" stroke-width="2"/>'
        '<text class="mono" x="{x}" y="{ty}" font-size="12" font-weight="700" fill="{c}" text-anchor="middle">S1</text>'
        '<text class="mono" x="{lx2}" y="{ty}" font-size="10" fill="{c}" letter-spacing="2">LEADER</text>'
        .format(x=f(lx), y=f(ly), c=CYAN, T=T, ty=f(ly + 4), lx2=f(lx + 34))
    )

    # leader log: entries are appended (violet) and turn lime once committed on a majority
    cyc = 8 * T
    for i in range(8):
        x, y = 470 + (i % 4) * 25, 236 + (i // 4) * 25
        t0 = (i * T) / cyc
        t1 = min(t0 + 0.6 * T / cyc, 0.96)
        parts.append(
            '<rect x="{x}" y="{y}" width="19" height="19" rx="4" fill="{p}" stroke="{l}">'
            '<animate attributeName="fill" values="{p};{p};{v};{g};{g};{p}" keyTimes="0;{t0};{ta};{t1};.97;1" dur="{cyc}s" repeatCount="indefinite"/></rect>'
            .format(x=x, y=y, p=PANEL, l=LINE, v=VIOLET, g=LIME, t0=f(t0), ta=f(min(t0 + .01, t1 - .01)), t1=f(t1), cyc=f(cyc))
        )
    parts.append('<text class="mono" x="470" y="226" font-size="10.5" fill="%s">leader log</text>' % INK2)
    parts.append(
        '<g class="mono" font-size="11" fill="%s"><circle cx="30" cy="236" r="4.5" fill="%s"/><text x="42" y="240">AppendEntries</text>'
        '<circle cx="30" cy="256" r="3" fill="%s"/><text x="42" y="260">ack</text>'
        '<circle cx="30" cy="276" r="6" fill="none" stroke="%s" stroke-width="2"/><text x="42" y="280">election timer</text></g>'
        % (INK2, CYAN, LIME, VIOLET)
    )
    card("card-raft.svg", "sw-01 / raft-kv-store", "Raft consensus, built from the paper", "SYSTEMS", CYAN, "".join(parts),
         "Heartbeats reset each follower's election timer; entries commit once a majority has them.")


# ------------------------------------------------------------ phishgraph card
def phishgraph():
    rnd = random.Random(11)
    D = 10
    kt = "0;.15;.45;.82;1"
    spl = ".4 0 .2 1;.4 0 .2 1;.4 0 .2 1;.4 0 .2 1"
    hubs = [((150, 188), CYAN, "A"), ((302, 168), VIOLET, "B"), ((452, 194), PINK, "C")]
    lines, nodes, decor = [], [], []

    for (hx, hy), c, label in hubs:
        decor.append(
            '<circle cx="{x}" cy="{y}" r="62" fill="{c}" fill-opacity=".05" stroke="{c}" stroke-opacity=".5" stroke-dasharray="4 6" opacity="0">'
            '<animate attributeName="opacity" values="0;0;0;1;1;0" keyTimes="0;.15;.4;.48;.82;1" dur="{D}s" repeatCount="indefinite"/>'
            '<animateTransform attributeName="transform" type="rotate" from="0 {x} {y}" to="360 {x} {y}" dur="30s" repeatCount="indefinite"/></circle>'
            '<text class="mono" x="{x}" y="{ty}" font-size="10.5" fill="{c}" text-anchor="middle" opacity="0">campaign {l}'
            '<animate attributeName="opacity" values="0;0;0;1;1;0" keyTimes="0;.15;.42;.5;.82;1" dur="{D}s" repeatCount="indefinite"/></text>'
            .format(x=hx, y=hy, c=c, D=D, l=label, ty=hy + 80)
        )
        for k in range(7):
            a = k / 7 * 2 * math.pi + rnd.uniform(-.3, .3)
            r = rnd.uniform(26, 48)
            px, py = hx + r * math.cos(a), hy + r * math.sin(a)
            sx, sy = rnd.uniform(40, 560), rnd.uniform(84, 270)
            xs = "%s;%s;%s;%s;%s" % (f(sx), f(sx), f(px), f(px), f(sx))
            ys = "%s;%s;%s;%s;%s" % (f(sy), f(sy), f(py), f(py), f(sy))
            anim = lambda attr, v: '<animate attributeName="%s" values="%s" keyTimes="%s" calcMode="spline" keySplines="%s" dur="%ss" repeatCount="indefinite"/>' % (attr, v, kt, spl, D)
            lines.append(
                '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" opacity="0">%s%s'
                '<animate attributeName="opacity" values="0;0;0;.55;.55;0" keyTimes="0;.15;.35;.45;.82;1" dur="%ss" repeatCount="indefinite"/></line>'
                % (hx, hy, f(sx), f(sy), c, anim("x2", xs), anim("y2", ys), D)
            )
            nodes.append(
                '<circle cx="%s" cy="%s" r="5" fill="%s">%s%s'
                '<animate attributeName="fill" values="%s;%s;%s;%s;%s" keyTimes="%s" dur="%ss" repeatCount="indefinite"/></circle>'
                % (f(sx), f(sy), INK3, anim("cx", xs), anim("cy", ys), INK3, INK3, c, c, INK3, kt, D)
            )
        # the shared infrastructure node: domain / IP / kit fingerprint
        nodes.append(
            '<g opacity="0"><animate attributeName="opacity" values="0;0;0;1;1;0" keyTimes="0;.15;.3;.42;.82;1" dur="%ss" repeatCount="indefinite"/>'
            '<rect x="%s" y="%s" width="16" height="16" rx="3" transform="rotate(45 %s %s)" fill="%s" stroke="%s" stroke-width="2"/></g>'
            % (D, hx - 8, hy - 8, hx, hy, PANEL, c)
        )
    # legitimate mail: never joins a campaign
    for k in range(9):
        x, y = rnd.uniform(40, 560), rnd.uniform(84, 270)
        nodes.append('<circle cx="%s" cy="%s" r="3.5" fill="none" stroke="%s"/>' % (f(x), f(y), INK3))

    legend = (
        '<g class="mono" font-size="10.5" fill="%s"><circle cx="400" cy="294" r="4" fill="%s"/><text x="409" y="298">message</text>'
        '<rect x="468" y="289" width="9" height="9" rx="2" transform="rotate(45 472.5 293.5)" fill="none" stroke="%s" stroke-width="1.6"/>'
        '<text x="482" y="298">shared infra</text></g>' % (INK2, INK3, INK2)
    )
    card("card-phishgraph.svg", "phishgraph", "Phishing, grouped into campaigns", "SECURITY", VIOLET,
         "".join(decor) + "".join(lines) + "".join(nodes) + legend,
         "Messages linked by the domains, IPs, registrars and kit fingerprints they share.")


# ----------------------------------------------------------- civicsignal card
def civicsignal():
    D = 12
    x0, x1, base, days = 44, 572, 262, 62
    sx = (x1 - x0) / days
    bursts = [range(2, 8), range(24, 29), range(39, 44), range(50, 55)]
    closures = [9, 31, 45]
    gaps = [(9, 24, "15 d"), (31, 39, "9 d"), (45, 50, "6 d")]  # closure -> relapse, as in the README figure
    rnd = random.Random(5)
    t_of = lambda d: 0.04 + 0.70 * d / days  # when day d is drawn, as a fraction of the loop

    parts = ['<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s"/>' % (x0, base, x1, base, LINE)]
    for d in range(0, days + 1, 10):
        x = x0 + d * sx
        parts.append('<text class="mono" x="%s" y="%s" font-size="10" fill="%s" text-anchor="middle">d%d</text>' % (f(x), base + 15, INK3, d))
    for bi, br in enumerate(bursts):
        for d in br:
            h = rnd.randint(30, 110) if bi < 3 else rnd.randint(55, 130)
            x = x0 + d * sx
            t = t_of(d)
            parts.append(
                '<rect x="{x}" y="{b}" width="{w}" height="0" rx="2" fill="{c}">'
                '<animate attributeName="height" values="0;0;{h};{h};0" keyTimes="0;{t};{t2};.94;1" dur="{D}s" repeatCount="indefinite"/>'
                '<animate attributeName="y" values="{b};{b};{y};{y};{b}" keyTimes="0;{t};{t2};.94;1" dur="{D}s" repeatCount="indefinite"/></rect>'
                .format(x=f(x + 1), b=base, w=f(sx - 2.5), c=PINK if bi == 3 else VIOLET, h=h, y=base - h, t=f(t), t2=f(t + .03), D=D)
            )
    vis = lambda t: 'opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;%s;%s;.94;1" dur="%ss" repeatCount="indefinite"/>' % (f(t), f(t + .03), D)
    for d in closures:
        x = x0 + (d + .5) * sx
        parts.append(
            '<g %s<line x1="%s" y1="96" x2="%s" y2="%s" stroke="%s" stroke-dasharray="3 4"/>'
            '<text class="mono" x="%s" y="90" font-size="10" fill="%s" text-anchor="middle">closed \u2713</text></g>'
            % (vis(t_of(d)), f(x), f(x), base, LIME, f(x), LIME)
        )
    for a, b, label in gaps:
        xa, xb, y = x0 + (a + .5) * sx, x0 + b * sx, 120
        parts.append(
            '<g %s<path d="M%s %s v-6 H%s v6" fill="none" stroke="%s" stroke-width="1.5"/>'
            '<text class="mono" x="%s" y="%s" font-size="12" font-weight="700" fill="%s" text-anchor="middle">%s</text></g>'
            % (vis(t_of(b)), f(xa), y, f(xb), AMBER, f((xa + xb) / 2), y - 12, AMBER, label)
        )
    parts.append(
        '<g %s<rect x="316" y="146" width="250" height="26" rx="13" fill="%s" fill-opacity=".12" stroke="%s"/>'
        '<text class="mono" x="441" y="163" font-size="11.5" fill="%s" text-anchor="middle">repeat failure: each fix holds less</text></g>'
        % (vis(0.78), PINK, PINK, PINK)
    )
    card("card-civicsignal.svg", "civicsignal", "The problem a city keeps \u201cfixing\u201d", "ML", LIME, "".join(parts),
         "Three closures, three relapses, gaps of 15, 9 and 6 days. A ticket system logs three wins.")


# ------------------------------------------------------------------ SIEM card
def radar():
    cx, cy, R, S = 158, 188, 104, 4.0
    parts = []
    for r in (R, R * .66, R * .33):
        parts.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s"/>' % (cx, cy, f(r), LINE))
    parts.append('<path d="M%s %s h%s M%s %s v%s" stroke="%s"/>' % (cx - R, cy, 2 * R, cx, cy - R, 2 * R, LINE))
    # sweep wedge: trailing 50 degrees behind a leading edge that starts at 0 deg
    a0 = math.radians(-50)
    wedge = "M%s %s L%s %s A%s %s 0 0 1 %s %s Z" % (cx, cy, f(cx + R * math.cos(a0)), f(cy + R * math.sin(a0)), R, R, cx + R, cy)
    parts.append(
        '<defs><linearGradient id="sw" gradientUnits="userSpaceOnUse" x1="%s" y1="%s" x2="%s" y2="%s">'
        '<stop offset="0" stop-color="%s" stop-opacity="0"/><stop offset="1" stop-color="%s" stop-opacity=".45"/></linearGradient></defs>'
        '<g><animateTransform attributeName="transform" type="rotate" from="0 %s %s" to="360 %s %s" dur="%ss" repeatCount="indefinite"/>'
        '<path d="%s" fill="url(#sw)"/><line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="2"/></g>'
        % (f(cx + R * math.cos(a0)), f(cy + R * math.sin(a0)), cx + R, cy, CYAN, CYAN, cx, cy, cx, cy, S, wedge, cx, cy, cx + R, cy, CYAN)
    )
    rnd = random.Random(3)
    for k in range(16):
        ang, rr = rnd.uniform(0, 360), rnd.uniform(.2, .95) * R
        hot = k < 7
        x, y = cx + rr * math.cos(math.radians(ang)), cy + rr * math.sin(math.radians(ang))
        parts.append(
            '<circle cx="%s" cy="%s" r="%s" fill="%s" opacity=".15"><animate attributeName="opacity" values="1;.15;.15" keyTimes="0;.7;1" '
            'dur="%ss" begin="%ss" repeatCount="indefinite"/></circle>'
            % (f(x), f(y), 4 if hot else 2.2, PINK if hot else INK2, S, f(ang / 360 * S))
        )
    parts.append('<circle cx="%s" cy="%s" r="3" fill="%s"/>' % (cx, cy, CYAN))

    chain = [("T1110", "brute force"), ("T1078", "impossible travel"), ("T1003", "credential dumping"), ("T1021", "lateral movement"),
             ("T1098", "cloud privilege escalation"), ("T1071", "C2 beaconing"), ("T1048", "exfiltration")]
    step, n = 1.1, len(chain)
    cyc = step * n + 3
    for i, (tid, name) in enumerate(chain):
        y = 94 + i * 24
        t = i * step / cyc
        parts.append(
            '<rect x="296" y="{ry}" width="280" height="20" rx="5" fill="{p}" fill-opacity="0">'
            '<animate attributeName="fill-opacity" values="0;0;.16;.06;.06;0" keyTimes="0;{t};{t1};{t2};.96;1" dur="{c}s" repeatCount="indefinite"/></rect>'
            '<text class="mono" x="306" y="{ty}" font-size="11.5" fill="{i3}">{tid}'
            '<animate attributeName="fill" values="{i3};{i3};{p};{p};{i3}" keyTimes="0;{t};{t1};.96;1" dur="{c}s" repeatCount="indefinite"/></text>'
            '<text class="sans" x="364" y="{ty}" font-size="12.5" fill="{i3}">{name}'
            '<animate attributeName="fill" values="{i3};{i3};{ink};{ink};{i3}" keyTimes="0;{t};{t1};.96;1" dur="{c}s" repeatCount="indefinite"/></text>'
            .format(ry=y - 14, ty=y, p=PINK, i3=INK3, ink=INK, tid=tid, name=name, t=f(t), t1=f(t + .02), t2=f(t + step / cyc), c=f(cyc))
        )
    parts.append(
        '<text class="mono" x="296" y="275" font-size="11.5" fill="%s">2,090 events <tspan fill="%s">\u2192</tspan> 14 detections '
        '<tspan fill="%s">\u2192</tspan> <tspan fill="%s" font-weight="700">2 incidents</tspan></text>' % (INK2, CYAN, CYAN, LIME)
    )
    card("card-siem.svg", "sec-04 / siem-threat-hunting", "A 7-stage intrusion, found", "SECURITY", PINK, "".join(parts),
         "UEBA baselines and 8 detection rules over 7 days of auth, process, network and cloud logs.")


if __name__ == "__main__":
    header()
    raft()
    phishgraph()
    civicsignal()
    radar()
