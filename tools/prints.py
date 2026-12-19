"""Generates the six block-print plates (SVG) for the portfolio.

Each plate is drawn like a dabu resist print: indigo ground, resist-white
motif, madder and turmeric as second and third inks, a carved border.
Run: python3 tools/prints.py  -> writes assets/prints/*.svg
"""
import math, random, os

W, H = 600, 800
INDIGO = "#1c2856"
DEEP = "#141d40"
WHITE = "#e9ecf1"
MADDER = "#c4482f"
TURMERIC = "#d6a03c"
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "prints")


def f(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


def defs(seed):
    return f"""
<defs>
  <filter id="press" x="-5%" y="-5%" width="110%" height="110%">
    <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="2" seed="{seed}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="2.6" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feTurbulence type="fractalNoise" baseFrequency="1.7" numOctaves="1" seed="{seed+7}" result="s"/>
    <feColorMatrix in="s" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -14 9.6" result="holes"/>
    <feComposite in="d" in2="holes" operator="in" result="speck"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="{seed+3}" result="m"/>
    <feColorMatrix in="m" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.7 0.6" result="mot"/>
    <feComposite in="speck" in2="mot" operator="in"/>
  </filter>
  <filter id="cloth" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.012 0.02" numOctaves="3" seed="{seed+11}" result="a"/>
    <feColorMatrix in="a" type="matrix" values="0 0 0 0 0.05  0 0 0 0 0.07  0 0 0 0 0.17  0 0 0 1.3 -0.45"/>
  </filter>
  <filter id="weave" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="turbulence" baseFrequency="0.9 0.06" numOctaves="1" seed="{seed+5}" result="w"/>
    <feColorMatrix in="w" type="matrix" values="0 0 0 0 0.55  0 0 0 0 0.62  0 0 0 0 0.9  0 0 0 0.07 0"/>
  </filter>
</defs>"""


def ground():
    return (f'<rect width="{W}" height="{H}" fill="{INDIGO}"/>'
            f'<rect width="{W}" height="{H}" filter="url(#cloth)"/>'
            f'<rect width="{W}" height="{H}" filter="url(#weave)"/>')


def border(ink=WHITE, accent=MADDER):
    """Carved border: two rules, a band of dots and small leaves, corner flowers."""
    out = []
    o, i = 26, 64
    out.append(f'<rect x="{o}" y="{o}" width="{W-2*o}" height="{H-2*o}" fill="none" stroke="{ink}" stroke-width="3"/>')
    out.append(f'<rect x="{i}" y="{i}" width="{W-2*i}" height="{H-2*i}" fill="none" stroke="{ink}" stroke-width="2"/>')
    mid = (o + i) / 2
    # band: alternating dot and lozenge along the four sides
    def band(x0, y0, x1, y1):
        L = math.hypot(x1 - x0, y1 - y0)
        n = int(L // 17)
        horiz = y0 == y1
        for k in range(n + 1):
            t = k / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            if k % 2 == 0:
                out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="3.6" fill="{ink}"/>')
            else:
                a = 0 if horiz else 90
                out.append(f'<path transform="translate({f(x)} {f(y)}) rotate({a})" d="M-7 0 Q0 -6 7 0 Q0 6 -7 0Z" fill="{ink}"/>')
    s = mid
    band(s + 24, s, W - s - 24, s)
    band(s + 24, H - s, W - s - 24, H - s)
    band(s, s + 24, s, H - s - 24)
    band(W - s, s + 24, W - s, H - s - 24)
    for cx, cy in [(s, s), (W - s, s), (s, H - s), (W - s, H - s)]:
        for a in range(0, 360, 90):
            out.append(f'<ellipse cx="{f(cx)}" cy="{f(cy-7)}" rx="4.2" ry="8" transform="rotate({a} {f(cx)} {f(cy)})" fill="{ink}"/>')
        out.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="3.4" fill="{accent}"/>')
    return "".join(out)


def plate(name, seed, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
           f'{defs(seed)}{ground()}<clipPath id="in"><rect x="70" y="70" width="{W-140}" height="{H-140}"/></clipPath>'
           f'<g filter="url(#press)">{border()}<g clip-path="url(#in)">{body}</g></g></svg>')
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name + ".svg"), "w") as fh:
        fh.write(svg)


# 1. Aether: topic clusters from on-device embeddings, joined as an item graph.
def aether():
    rnd = random.Random(4)
    clusters = [((210, 250), 78, WHITE, 52), ((405, 330), 64, MADDER, 38),
                ((235, 540), 86, WHITE, 60), ((420, 580), 56, TURMERIC, 30)]
    parts, pts = [], []
    for (cx, cy), sd, ink, n in clusters:
        cp = []
        for _ in range(n):
            r = abs(rnd.gauss(0, sd * 0.62))
            a = rnd.random() * math.tau
            x, y = cx + r * math.cos(a), cy + r * math.sin(a) * 1.08
            x = min(max(x, 100), 500); y = min(max(y, 100), 700)
            cp.append((x, y, rnd.choice([3.6, 4.6, 5.6, 7, 9.5]), ink))
        pts.append(cp)
    for cp in pts:  # graph edges to two nearest neighbours
        for i, (x, y, r, ink) in enumerate(cp):
            near = sorted(range(len(cp)), key=lambda j: (cp[j][0]-x)**2 + (cp[j][1]-y)**2)[1:3]
            for j in near:
                if j > i:
                    parts.append(f'<line x1="{f(x)}" y1="{f(y)}" x2="{f(cp[j][0])}" y2="{f(cp[j][1])}" stroke="{WHITE}" stroke-width="1.8"/>')
    # a few links between clusters: shared tags
    for a, b in [(0, 1), (0, 2), (2, 3), (1, 3)]:
        p, q = pts[a][0], pts[b][1]
        parts.append(f'<line x1="{f(p[0])}" y1="{f(p[1])}" x2="{f(q[0])}" y2="{f(q[1])}" stroke="{WHITE}" stroke-width="1.2" stroke-dasharray="2 7" stroke-linecap="round"/>')
    for cp in pts:
        for x, y, r, ink in cp:
            parts.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{ink}"/>')
    # cluster hulls drawn as carved rings
    for (cx, cy), sd, ink, n in clusters:
        parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{f(sd*1.55)}" ry="{f(sd*1.65)}" fill="none" stroke="{WHITE}" stroke-width="2" stroke-dasharray="1 9" stroke-linecap="round"/>')
    plate("aether", 11, "".join(parts))


# 2. MangoSync: two mangoes (kairi) hold each other, packets run between them.
def kairi(cx, cy, s, rot, ink, inner):
    d = ("M -20 -170 C 60 -150 112 -62 112 18 C 112 96 56 150 -8 150 C -74 150 -112 100 -112 40 "
         "C -112 -22 -62 -52 -22 -62 C 8 -70 20 -100 2 -124 C -8 -140 -26 -150 -20 -170 Z")
    g = [f'<g transform="translate({cx} {cy}) rotate({rot}) scale({s})">',
         f'<path d="{d}" fill="{ink}"/>',
         f'<path d="{d}" transform="translate(-4 18) scale(.78)" fill="none" stroke="{inner}" stroke-width="5"/>',
         f'<path d="{d}" transform="translate(-6 40) scale(.5)" fill="none" stroke="{inner}" stroke-width="7"/>']
    for k in range(11):
        a = -1.25 + k * 0.33
        g.append(f'<circle cx="{f(-4+70*math.cos(a))}" cy="{f(44+76*math.sin(a))}" r="5.5" fill="{inner}"/>')
    for a in range(0, 360, 60):
        g.append(f'<ellipse cx="-6" cy="42" rx="5" ry="14" transform="rotate({a} -6 56) translate(0 0)" fill="{inner}"/>')
    g.append(f'<circle cx="-6" cy="56" r="6" fill="{inner}"/>')
    g.append("</g>")
    return "".join(g)


def mango():
    parts = [kairi(250, 330, 1.02, -14, WHITE, INDIGO), kairi(350, 470, 1.02, 166, MADDER, INDIGO)]
    # packet stream along an S curve: [len][name][size][bytes]
    pts = []
    for k in range(40):
        t = k / 39
        x = 120 + 360 * t
        y = 640 - 480 * t + 60 * math.sin(t * math.tau)
        pts.append((x, y))
    for k, (x, y) in enumerate(pts[2:-2]):
        if k % 3 == 2:
            continue
        w = 9 if k % 5 else 15
        parts.append(f'<rect x="{f(x-w/2)}" y="{f(y-4.5)}" width="{w}" height="9" fill="{TURMERIC}" transform="rotate(-48 {f(x)} {f(y)})"/>')
    plate("mangosync", 23, "".join(parts))


# 3. PSP Pad: the four face buttons as a buti, repeated as a jaal.
def buti(cx, cy, s, ink, accent):
    u = 26 * s
    g = [f'<g transform="translate({f(cx)} {f(cy)})">']
    g.append(f'<path d="M0 {f(-2.3*u)} L{f(0.62*u)} {f(-1.3*u)} L{f(-0.62*u)} {f(-1.3*u)}Z" fill="none" stroke="{ink}" stroke-width="{f(4*s)}" stroke-linejoin="round"/>')
    g.append(f'<circle cx="{f(1.8*u)}" cy="0" r="{f(0.58*u)}" fill="none" stroke="{accent}" stroke-width="{f(4*s)}"/>')
    g.append(f'<path d="M{f(-0.5*u)} {f(1.3*u)} L{f(0.5*u)} {f(2.3*u)} M{f(0.5*u)} {f(1.3*u)} L{f(-0.5*u)} {f(2.3*u)}" stroke="{ink}" stroke-width="{f(4*s)}" stroke-linecap="round"/>')
    g.append(f'<rect x="{f(-2.3*u)}" y="{f(-0.5*u)}" width="{f(u)}" height="{f(u)}" fill="none" stroke="{ink}" stroke-width="{f(4*s)}"/>')
    g.append(f'<circle r="{f(0.22*u)}" fill="{accent}"/>')
    g.append("</g>")
    return "".join(g)


def psp():
    parts = []
    for row in range(6):
        for col in range(4):
            x = 125 + col * 117 + (58 if row % 2 else 0)
            y = 120 + row * 112
            if 96 < x < 504 and 100 < y < 700 and math.hypot(x - 300, y - 400) > 175:
                parts.append(buti(x, y, 0.56, WHITE, TURMERIC))
    parts.append(f'<circle cx="300" cy="400" r="160" fill="{DEEP}" opacity=".55"/>')
    for k in range(48):
        a = k / 48 * math.tau
        parts.append(f'<circle cx="{f(300+150*math.cos(a))}" cy="{f(400+150*math.sin(a))}" r="{4.4 if k%2 else 2.6}" fill="{WHITE}"/>')
    parts.append(f'<circle cx="300" cy="400" r="132" fill="none" stroke="{MADDER}" stroke-width="3"/>')
    parts.append(buti(300, 400, 1.5, WHITE, MADDER))
    plate("psp-pad", 37, "".join(parts))


# 4. EchoReset: rings of the same sound coming back; one ring breaks the loop.
def echo():
    parts = []
    cx, cy = 300, 400
    for k in range(11):
        r = 34 + k * 19
        if k == 7:
            parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{MADDER}" stroke-width="9" stroke-dasharray="{f(r*4.6)} {f(r*1.68)}" transform="rotate(-62 {cx} {cy})"/>')
        elif k % 3 == 1:
            n = int(r * math.tau / 15)
            for j in range(n):
                a = j / n * math.tau
                parts.append(f'<circle cx="{f(cx+r*math.cos(a))}" cy="{f(cy+r*math.sin(a))}" r="3.4" fill="{WHITE}"/>')
        else:
            parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{WHITE}" stroke-width="{6 if k%2 else 3}"/>')
    parts.append(f'<path d="M{cx-14} {cy-20} L{cx+22} {cy} L{cx-14} {cy+20}Z" fill="{TURMERIC}"/>')
    # a single dot escaping the loop through the break
    for j, t in enumerate([1.0, 1.25, 1.55, 1.9]):
        a = math.radians(-62 + 50)
        r = (34 + 7 * 19) * t
        parts.append(f'<circle cx="{f(cx+r*math.cos(a))}" cy="{f(cy+r*math.sin(a))}" r="{5-j}" fill="{WHITE}"/>')
    plate("echoreset", 41, "".join(parts))


# 5. Robotics: a two-link arm reaching, its poses fanned like a flower.
def robot():
    parts = []
    bx, by = 300, 640
    l1, l2 = 190, 150
    tx, ty = 382, 230
    # reach envelope
    parts.append(f'<path d="M{bx-l1-l2} {by} A {l1+l2} {l1+l2} 0 0 1 {bx+l1+l2} {by}" fill="none" stroke="{WHITE}" stroke-width="2" stroke-dasharray="1 10" stroke-linecap="round"/>')
    poses = [(-150, 70), (-128, 52), (-108, 38), (-90, 30), (-72, 26)]
    for i, (a1, a2) in enumerate(poses):
        r1, r2 = math.radians(a1), math.radians(a1 + a2)
        jx, jy = bx + l1 * math.cos(r1), by + l1 * math.sin(r1)
        ex, ey = jx + l2 * math.cos(r2), jy + l2 * math.sin(r2)
        last = i == len(poses) - 1
        ink = WHITE if last else WHITE
        sw = 18 if last else 8
        op = 1 if last else 0.42 + i * 0.1
        parts.append(f'<g opacity="{op}"><line x1="{bx}" y1="{by}" x2="{f(jx)}" y2="{f(jy)}" stroke="{ink}" stroke-width="{sw}" stroke-linecap="round"/>'
                     f'<line x1="{f(jx)}" y1="{f(jy)}" x2="{f(ex)}" y2="{f(ey)}" stroke="{ink}" stroke-width="{sw*0.8}" stroke-linecap="round"/>'
                     f'<circle cx="{f(jx)}" cy="{f(jy)}" r="{12 if last else 6}" fill="{MADDER if last else WHITE}"/>'
                     f'<circle cx="{f(ex)}" cy="{f(ey)}" r="{9 if last else 4}" fill="{WHITE}"/></g>')
        if last:
            tx, ty = ex, ey
    # the target and the tracked path
    path = " ".join(f"{'M' if k==0 else 'L'}{f(tx-150+k*12)} {f(ty+40*math.sin(k/4)-10)}" for k in range(26))
    parts.append(f'<path d="{path}" fill="none" stroke="{TURMERIC}" stroke-width="3" stroke-dasharray="6 6" stroke-linecap="round"/>')
    parts.append(f'<circle cx="{f(tx)}" cy="{f(ty)}" r="22" fill="none" stroke="{TURMERIC}" stroke-width="4"/>')
    parts.append(f'<rect x="{bx-80}" y="{by+6}" width="160" height="26" fill="{WHITE}"/>')
    parts.append(f'<circle cx="{bx}" cy="{by}" r="28" fill="{WHITE}"/><circle cx="{bx}" cy="{by}" r="11" fill="{INDIGO}"/>')
    plate("robotics", 53, "".join(parts))


# 6. Yatra Sathi: rail, road and flight path meet at one booking.
def yatra():
    parts = []
    vx, vy = 300, 168
    for side in (-1, 1):
        parts.append(f'<line x1="{vx+side*7}" y1="{vy+34}" x2="{300+side*96}" y2="740" stroke="{WHITE}" stroke-width="5"/>')
    for k in range(15):
        t = (k / 14) ** 1.7
        y = vy + 46 + t * 640
        half = 12 + t * 104
        parts.append(f'<rect x="{f(300-half)}" y="{f(y)}" width="{f(2*half)}" height="{f(4+t*8)}" fill="{WHITE}"/>')
    road = f"M540 740 C 520 520 420 330 {vx+10} {vy+26}"
    parts.append(f'<path d="{road}" fill="none" stroke="{WHITE}" stroke-width="34" stroke-linecap="round"/>')
    parts.append(f'<path d="{road}" fill="none" stroke="{INDIGO}" stroke-width="24" stroke-linecap="round"/>')
    parts.append(f'<path d="{road}" fill="none" stroke="{TURMERIC}" stroke-width="4" stroke-dasharray="20 14"/>')
    for k in range(24):
        t = k / 23
        x = 70 + (vx - 10 - 70) * t
        y = 640 - 560 * math.sin(t * math.pi / 2) ** 0.9
        y = y * (1 - t**3) + (vy + 18) * t**3
        parts.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(2.8+4*(1-t))}" fill="{WHITE}"/>')
    parts.append(f'<circle cx="{vx}" cy="{vy}" r="32" fill="{MADDER}"/><circle cx="{vx}" cy="{vy}" r="12" fill="{WHITE}"/>')
    for a in range(0, 360, 30):
        r = math.radians(a)
        parts.append(f'<line x1="{f(vx+42*math.cos(r))}" y1="{f(vy+42*math.sin(r))}" x2="{f(vx+56*math.cos(r))}" y2="{f(vy+56*math.sin(r))}" stroke="{WHITE}" stroke-width="4" stroke-linecap="round"/>')
    plate("yatra-sathi", 67, "".join(parts))


if __name__ == "__main__":
    for fn in (aether, mango, psp, echo, robot, yatra):
        fn()
    print("ok")
