# Scene 3 : Mare. blender -b -P scene3.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
S = Scene("S3", "S3_Mare"); DIR = os.path.join(ROOT, "mare-la-mentorum_scene-3"); R = random.Random(33)
S.mat("Regolithe", "S3_Regolithe.png", "S3_Regolithe_N.png", .95, nstr=.7); S.mat("Monolithe", "S3_Monolithe.png", "S3_Monolithe_N.png", .45, .2, .6); S.mat("Pierre", "S1_Pierre.png", "S1_Pierre_N.png"); S.mat("Pierre_Gravee", "S1_Pierre_Gravee.png", "S1_Pierre_Gravee_N.png")
S.mat("Metal", "S1_Metal.png", "S1_Metal_N.png", .40, .45, .5); S.mat("Details", "S3_Details.png", tint=False, rough=.8); S.mat("Ecrans", "S3_Details.png", tint=False, rough=.4, emis="S3_Details.png", estr=1.3); S.mat("Tech_Violet", glow=1.35); S.mat("Lampe", glow=1.4); S.mat("Rai_Lumiere", blend=(.62, .40, 1), estr=1.1)
GR = (.60, .59, .64); BK = (.23, .22, .28); B2 = (.33, .32, .39); PA = (.80, .77, .78); P2_ = (.66, .63, .67); GO = (.86, .64, .32); BR = (.42, .33, .26); AS = (.52, .50, .54); WH = (.86, .84, 1.)
Z1 = S.col("Z1_Esplanade"); ce = S.col("Esplanade", "Z1_Esplanade"); cl1 = S.col("Lumieres_Esplanade", "Z1_Esplanade"); ct1 = S.col("Teleporteur_Esplanade", "Z1_Esplanade"); cg1 = S.col("Gameplay_Z1", "Z1_Esplanade")
C0 = S.col("Mer_Grise"); cd = S.col("Terrain", "Mer_Grise"); cm = S.col("Machine_Anneau", "Mer_Grise"); co = S.col("Obelisques", "Mer_Grise")
Z2 = S.col("Z2_Salle_Controle"); cp = S.col("Palais", "Z2_Salle_Controle"); cq = S.col("Decor_Salle", "Z2_Salle_Controle"); cl2 = S.col("Lumieres_Salle", "Z2_Salle_Controle"); ct2 = S.col("Teleporteurs_Salle", "Z2_Salle_Controle"); cg2 = S.col("Gameplay_Z2", "Z2_Salle_Controle"); S.col("Gameplay")
PX, PY, PZ = 0., 150., 3.; MY, MZ, MR = 268., 60., 62.; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))

# ------------------------------------------------------------------ terrain
CR = [(-46, 34, 17), (52, 62, 24), (-70, 120, 30), (38, 14, 8), (-24, -26, 11), (30, -40, 16), (90, 150, 36), (-34, 78, 9), (24, 100, 8), (-120, 20, 40), (130, 30, 34), (-15, 40, 5)]
def H(x, y):
    d1 = max(abs(x) / 4.6, abs(y) / 8.2); d2 = math.hypot(x - PX, y - PY); k = ss(1.0, 3.6, d1) * ss(21, 46, d2) * (.25 + .75 * ss(5, 20, abs(x)) if 0 < y < 150 else 1)
    v = Vector((x, y, 0)); far = ss(125, 340, math.hypot(x, y - 90)); h = k * (2.6 * mn.noise(v * .035) + 1.0 * mn.noise(v * .11 + Vector((9, 0, 0)))) + far * (12 + 20 * mn.noise(v * .008 + Vector((3, 5, 0))))
    for cx, cy, r in CR: q = math.hypot(x - cx, y - cy) / r; h += k * (r * .13 * math.exp(-((q - 1) / .24) ** 2) - r * .16 * math.exp(-(q / .8) ** 4))
    h -= 7 * math.exp(-((math.hypot(x, (y - MY)) - 40) / 26) ** 2) * ss(210, 235, y)
    return h - .10
p = Part(S, "Dunes", cd, uv=.16); xs = grid(-560, 560, 3.0, 34); ys = [v for v in grid(-420, 0, 3.2, 40)][:-1] + [3.4 * i for i in range(12)] + [41 + 5.2 * i for i in range(43)]; ys += [ys[-1] + v for v in (12, 30, 56, 94, 150, 230, 340)]
sun = Vector((-.72, -.30, .45)).normalized(); terrain(p, H, xs, ys, lambda c, n: mul(lerp((.64, .63, .67), (.50, .48, .56), ss(120, 420, math.hypot(c.x, c.y - 100))), .90 + .16 * mn.noise(c * .05)), "Regolithe"); p.done(False)
p = Part(S, "Rochers", cd, uv=.3)
for i in range(46):
    a, r = R.uniform(0, TAU), R.uniform(11, 95) if i < 34 else R.uniform(6.5, 11); x, y = r * math.cos(a), r * math.sin(a) + (0 if i % 3 else 90)
    if abs(x) < 6 and -9.5 < y < 150 or math.hypot(x, y - PY) < 25: continue
    s = R.uniform(.25, .8) if r < 14 else R.uniform(.7, 3.4); p.rock(x, y, H(x, y) + s * .1, s, s * R.uniform(.7, 1.2), s * R.uniform(.5, .9), mul(GR, R.uniform(.7, .95)), "Regolithe", i)
p.done()

# ------------------------------------------------------------------ la machine : anneau immense, rompu vers la planete
M = T(0, MY, MZ, 0, math.radians(-6)); p = Part(S, "Machine_Anneau", cm, uv=.07); N = 60; g0, g1 = 47, 82
for i in range(N):
    a = 360 * (i + .5) / N
    if g0 < a < g1: continue
    o = .0 if not (g0 - 14 < a < g1 + 16) else 2.2 * (1 - min(abs(a - g0), abs(a - g1)) / 16)      # claveaux qui se disjoignent
    m = M @ T(o * math.cos(math.radians(a)), 0, o * math.sin(math.radians(a))); a0, a1 = math.radians(a - 3), math.radians(a + 3); p.ring(MR, 9, 11, 1, BK if i % 3 else B2, "Monolithe", m, a0, a1, gap=.35 if not o else 1.4)
    if i % 5 == 0: p.ring(MR, 10.4, 12.4, 1, GO, "Metal", m, a0 + .035, a1 - .035)
pd = Vector((.30, .86, .56)).normalized(); s0 = M @ Vector((MR * math.cos(math.radians(64)), 0, MR * math.sin(math.radians(64))))
for i in range(22):      # fragments aspires vers la planete
    t = i / 21; q = s0 + pd * (170 * t ** 1.5) + Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))) * (7 + 12 * t); s = (5.2 - 3.6 * t) * R.uniform(.6, 1.1)
    p.box(0, 0, -s * .6, s * 1.4, s * 1.2, s * 1.2, BK if i % 4 else GO, "Monolithe" if i % 4 else "Metal", M=Matrix.Translation(q) @ Matrix.Rotation(R.uniform(0, 6), 4, (R.random(), R.random(), .5)), top=.75)
p.done()
p = Part(S, "Machine_Anneau_Interieur", cm, uv=.1); m2 = M @ T(0, 0, 0, math.radians(34), 0, .3); p.ring(43, 2.6, 3.4, 48, GO, "Metal", m2)
for s in (-1, 1): p.lathe([(2.6, -3), (2.6, 3)], 8, BR, "Metal", m2 @ T(s * 43, 0, 0))
for s in (-1, 1):         # berceaux
    m = T(s * 62, MY, 0); p.box(0, 0, -8, 24, 30, 30, BK, "Monolithe", M=m, top=.7); p.box(-s * 2, 0, 22, 15, 19, 26, B2, "Monolithe", M=m, top=.62); p.box(0, 0, 21, 18.5, 22.5, 1.6, GO, "Metal", M=m)
p.box(0, MY, -12, 46, 22, 14, BK, "Monolithe", top=.8); p.done()
p = Part(S, "Machine_Lueur", cm); p.ring(MR - 4.7, .5, 2.4, 50, VIO, "Tech_Violet", M, math.radians(g1 + 2), math.radians(360 + g0 - 2)); p.lathe([(0, -7), (3.4, 0), (0, 9)], 7, (.72, .50, 1.), "Tech_Violet", M, cap=False); p.done()
p = Part(S, "Machine_Rai", cm); q = M @ Vector((0, 0, 0)); a = pd.cross(Vector((0, 0, 1))).normalized(); b = a.cross(pd); n = 8; L = 900
for r0, r1, k0 in ((1.3, 9, .55),):
    vs = [q + (a * math.cos(TAU * i / n) + b * math.sin(TAU * i / n)) * r0 for i in range(n)] + [q + pd * L + (a * math.cos(TAU * i / n) + b * math.sin(TAU * i / n)) * r1 for i in range(n)]; p.add(vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], (k0,) * 3, "Rai_Lumiere")
o = p.done(); ca = o.data.color_attributes["Col"]
for l in o.data.loops: ca.data[l.index].color_srgb = (.62, .62, .62, 1) if l.vertex_index < n else (.12, .12, .12, 1)

# obelisques noirs et cables, repris de la scene d'origine
p = Part(S, "Obelisques", co, uv=.10); pc = Part(S, "Cables", co)
def obel(x, y, h, w, tilt=0, rz=0, cab=2):
    z = H(x, y) - 2; M = T(x, y, z, rz, tilt); p.box(0, 0, 0, w, w, h, BK, "Monolithe", M=M, top=.62); p.box(0, 0, h, w * .62, w * .62, w * 1.3, B2, "Monolithe", M=M, top=.02); p.box(0, 0, h * .72, w * .80, w * .80, .9, GO, "Metal", M=M); p.box(0, 0, -.5, w * 1.7, w * 1.7, 4, B2, "Monolithe", M=T(x, y, z, rz), top=.85)
    for i in range(cab):
        a = rz + i * TAU / cab + .6; e = Vector((x + h * .7 * math.cos(a), y + h * .7 * math.sin(a), 0)); e.z = H(e.x, e.y); s = M @ Vector((0, 0, h * .72)); pc.tube([s.lerp(e, t) - Vector((0, 0, h * .16 * math.sin(pi * t))) for t in (0, .25, .5, .75, 1)], .16, 4, BR, "Metal"); pc.box(e.x, e.y, e.z - .6, 1.8, 1.8, 1.6, B2, "Monolithe", top=.7)
for q in ((-38, 62, 44, 5, 0, .2), (44, 88, 52, 5.5, .04, .5), (-62, 150, 66, 7, 0, .1), (70, 168, 60, 7, -.06, .3), (-104, 90, 58, 6.5, .10, .7), (108, 84, 50, 6, 0, .9), (-40, -48, 40, 5, .05, .3), (46, -64, 46, 5, 0, .6), (-110, -30, 54, 6, -.08, 0), (0, -120, 62, 7, 0, .4)): obel(*q)
M = T(27, 34, H(27, 34) + 1.0, .62, pi / 2 - .07); p.box(0, 0, 0, 4.6, 4.6, 30, BK, "Monolithe", M=M, top=.62); p.box(0, 0, 31.5, 2.9, 2.9, 5, B2, "Monolithe", M=M, top=.02); p.box(0, 0, 21, 3.7, 3.7, .9, GO, "Metal", M=M)     # obelisque abattu
p.done(); pc.done()
p = Part(S, "Allee_Bornes", co); pl = Part(S, "Allee_Lueur", co)
for i in range(8):
    y = 15 + i * 14.5
    for s in (-1, 1):
        x = s * (6.4 + .1 * i); z = H(x, y) - .4; t = R.uniform(-.05, .05) if i % 3 else .16 * s; M = T(x, y, z, 0, 0, t); h = 4.6 if (i, s) != (2, 1) else 1.7; p.box(0, 0, 0, 1.3, .8, h, BK, "Monolithe", M=M, top=.8); p.box(0, 0, 0, 1.8, 1.3, .7, B2, "Monolithe", M=M, top=.9)
        if h > 2: pl.box(0, -.37, 3.3, .13, .06, .8, WH, "Lampe", M=M)
p.done(); pl.done()

# ------------------------------------------------------------------ Z1 : esplanade
p = Part(S, "Esplanade_Dalles", ce, uv=.25); r2 = random.Random(4); gx = [-5.6, -3.4, -1.1, 1.2, 3.5, 5.7]; gy = [-9.4 + 2.1 * i for i in range(10)]; J = {(i, j): (gx[i] + r2.uniform(-.28, .28), gy[j] + r2.uniform(-.28, .28)) for i in range(6) for j in range(10)}
for i in range(5):
    for j in range(9):
        q = [J[i, j], J[i + 1, j], J[i + 1, j + 1], J[i, j + 1]]; c = (sum(v[0] for v in q) / 4, sum(v[1] for v in q) / 4); edge = i in (0, 4) or j in (0, 8)
        if edge and r2.random() < .24: continue
        q = [(c[0] + (x - c[0]) * .975, c[1] + (y - c[1]) * .975) for x, y in q]
        if edge: M = T(c[0], c[1], -.03 - r2.random() * .10, 0, r2.uniform(-.045, .045), r2.uniform(-.045, .045)) @ T(-c[0], -c[1], 0)
        else: M = None
        p.slab(q, -.35, .35, mul((.50, .48, .54), r2.uniform(.88, 1.1)), "Monolithe", M)
p.done()
p = Part(S, "Esplanade_Mobilier", ce)
M = T(3.35, 1.6, 0, -pi / 2 + .25)      # pupitre encore allume
p.box(0, 0, 0, .9, .55, .12, B2, "Monolithe", M=M); p.box(0, .05, .12, .34, .24, .85, BK, "Monolithe", M=M, top=.8); D = M @ T(0, 0, 1.0, 0, math.radians(35)); p.box(0, 0, 0, .95, .62, .07, BK, "Monolithe", M=D); p.box(0, -.32, 0, .95, .03, .09, GO, "Metal", M=D); p.quad(D @ T(0, 0, .074, 0, -pi / 2) @ T(0, 0, -.27), .56, .54, (.75, .75, 1, 1), "Ecrans")
def crate(x, y, rz, s, z=0, c=B2, rx=0): M = T(x, y, z, rz, rx); p.box(0, 0, 0, 1.0 * s, .72 * s, .62 * s, c, "Monolithe", M=M); p.box(-.3 * s, 0, -.01, .09 * s, .76 * s, .66 * s, GO, "Metal", M=M); p.box(.3 * s, 0, -.01, .09 * s, .76 * s, .66 * s, GO, "Metal", M=M)
crate(-3.5, -5.4, .3, 1.1); crate(-3.45, -5.35, .7, .85, .68); crate(-4.5, -4.5, 1.2, 1.0, -.05); crate(-2.7, -6.7, -.5, .8, 0, B2, 0); crate(4.6, -1.2, .4, 1.0, -.12, B2, .22)
for x, y in ((-3.9, -3.2), (-4.35, -2.85)): p.lathe([(.18, 0), (.21, .06), (.21, .85), (.12, 1.0), (.06, 1.02), (.06, 1.10)], 9, (.62, .60, .64), "Metal", T(x, y, 0)); p.ring(.215, .02, .08, 9, GO, "Metal", T(x, y, .62, 0, pi / 2))
M = T(-7.0, .6, H(-7.0, .6) + .25, 1.25, .06, .10)      # traineau echoue
p.box(0, 0, .25, 1.7, 4.0, .4, (.62, .60, .66), "Metal", M=M, top=(.9, .94)); p.box(0, 0, -.02, 1.45, 3.6, .27, BK, "Metal", M=M); p.box(0, -1.35, .65, 1.35, .9, .6, (.62, .60, .66), "Metal", M=M, top=(.8, .45)); [p.box(s * .75, .55, .65, .08, 2.5, .3, GO, "Metal", M=M) for s in (-1, 1)]
[p.ring(.52, .13, .32, 16, GO if s > 0 else BR, "Metal", M @ T(s * 1.15, 1.1, .35, pi / 2)) for s in (-1, 1)]; p.box(-.1, .9, .65, .9, .8, .55, B2, "Monolithe", M=M); p.done()
p = Part(S, "Fragment_Machine", ce, uv=.2); M = T(9.6, 2.6, -1.6, .5, .32, .45); p.ring(12, 3.1, 3.6, 3, None, "Monolithe", M @ T(-12, 0, 0), -.20, .30, gap=.12, cols=[BK, B2]); p.ring(12, 3.6, 4.1, 1, GO, "Metal", M @ T(-12, 0, 0), .02, .09); p.done()
p = Part(S, "Fragment_Machine_Lueur", ce); p.ring(12 - 1.60, .14, .3, 3, VIO, "Tech_Violet", M @ T(-12, 0, 0), -.19, .29); p.done()
p = Part(S, "Cable_Rompu", ce); p.tube([(16, -9, H(16, -9) + .1), (11, -7.6, H(11, -7.6) + .2), (7.4, -5.2, .12), (5.4, -3.0, .20), (4.9, -.4, .16), (5.5, 1.2, .55)], .17, 7, BK, "Metal"); [p.tube([(5.5, 1.2, .55), (5.6 + .15 * i, 1.6, .75 - .12 * i), (5.55 + .3 * i, 1.95, .62 - .26 * i)], .035, 4, GO, "Metal") for i in range(-1, 3)]; p.done()

# modules d'habitation a demi ensevelis
p = Part(S, "Modules_Ensevelis", ce, uv=.25); pl = Part(S, "Modules_Lueur", ce)
for x, y, rz, r in ((-15, -17, 2.4, 4.2), (13, -21, -2.6, 5.0), (-19, 9, 1.3, 4.6), (2, -30, 3.1, 5.6)):
    M = T(x, y, H(x, y) - .7, rz, .05, .04); p.lathe([(r * 1.06, -1.5), (r * 1.06, .5), (r, .5), (r * .93, r * .34), (r * .70, r * .62), (r * .34, r * .78), (0, r * .82)], 12, P2_, "Pierre", M, cap=False); p.lathe([(r * 1.0, r * .20), (r * .985, r * .30)], 12, GO, "Metal", M, cap=False); p.box(0, -r * .95, -.6, 2.2, 1.6, 3.2, B2, "Monolithe", M=M, top=(.85, .9)); p.box(0, -r * .95 - .76, .2, 1.2, .12, 2.0, BK, "Monolithe", M=M); pl.box(0, -r * .95 - .76, 2.32, .7, .1, .09, WH, "Lampe", M=M)
p.done(); pl.done()

# silhouettes figees, tournees vers la planete
def ash(p, x, y, h, pose, dz=0, dr=0, base=H): p.person(T(x, y, (base(x, y) if callable(base) else base) + dz, pi - math.atan2(.30, .86) + dr, .0), h, mul((.60, .57, .60), R.uniform(.90, 1.08)), "Pierre", pose)
p = Part(S, "Silhouettes_Esplanade", ce)
for q in ((-1.7, 9.6, 1.74, 'down'), (-.95, 9.45, 1.16, 'reach', 0, .7), (1.7, 10.4, 1.80, 'shade'), (-5.6, 5.0, 1.70, 'up'), (5.7, 7.2, 1.66, 'pray'), (-7.4, 11.5, 1.76, 'down'), (4.2, 15.0, 1.75, 'shade'), (-3.8, 17.5, 1.70, 'down'), (7.8, 19.5, 1.78, 'up'), (-9.5, 24, 1.72, 'down'), (2.6, 25, 1.70, 'pray'), (-6.8, -9.5, 1.74, 'down'), (6.2, -11.8, 1.68, 'shade'), (-1.2, -14.5, 1.76, 'up')): ash(p, *q[:4], *(q[4:] or (-.04,)))
p.done()

# ------------------------------------------------------------------ Z2 : salle de controle, rotonde eventree au pied de la machine
O = T(PX, PY, PZ); NW = 14; RW = 16.; am = lambda i: -pi / 2 + TAU * i / NW      # i = 0 au sud
Hw = {0: 13, 1: 13, 2: 13, 3: 12, 4: 10.5, 5: 6.5, 6: 1.8, 7: .9, 8: 1.6, 9: 5.5, 10: 11.5, 11: 12, 12: 4.2, 13: 7}
p = Part(S, "Palais_Socle", cp, uv=.25); p.lathe([(24, -6), (23, -1.0), (21.5, -1.0), (21.5, -.5), (20, -.5), (20, 0)], 28, P2_, "Pierre", O, cap=False); p.add([(q * math.cos(TAU * i / 28), q * math.sin(TAU * i / 28), 0) for q in (15.2, 20) for i in range(28)], [(i, 28 + i, 28 + (i + 1) % 28, (i + 1) % 28) for i in range(28)], P2_, "Pierre", O, keep=True)
for i in range(6): p.box(0, -20.5 - i * .7, -.5 - i * .5 - 1.5, 9, 1.4, 1.5 + .0, PA, "Pierre", M=O)
p.done()
p = Part(S, "Palais_Murs", cp)
for i in range(NW):
    a0, a1 = am(i) - pi / NW, am(i) + pi / NW; h = Hw[i]; h0 = min(13, (h + Hw[(i - 1) % NW]) / 2 + (0 if h > 11 else R.uniform(-.6, .8))); h1 = min(13, (h + Hw[(i + 1) % NW]) / 2 + (0 if h > 11 else R.uniform(-.6, .8))); tp = [h0, h if h > 11 else h + R.uniform(-.9, .9), h1]; aa = [a0, (a0 + a1) / 2, a1]
    sub = 2 if h > 11 else 5; ip = lambda t: tp[0] + (tp[1] - tp[0]) * t * 2 if t < .5 else tp[1] + (tp[2] - tp[1]) * (t - .5) * 2
    for k in range(sub):      # assises en gradins la ou le mur est rompu
        b0, b1 = a0 + (a1 - a0) * k / sub, a0 + (a1 - a0) * (k + 1) / sub; t = ip((k + .5) / sub) if h <= 11 else 13; t = max(.6, round((t + R.uniform(-.7, .7)) / .8) * .8) if h <= 11 else t
        vs = [(q * math.cos(a), q * math.sin(a), z) for z in (0, t) for q, a in ((RW, b0), (RW + 1.1, b0), (RW + 1.1, b1), (RW, b1))]; p.add(vs, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], P2_, "Pierre", O, keep=True)
    if h > 11: p.lathe([(RW - .35, 11.2), (RW - .75, 12.2), (RW - .75, 13), (RW + 1.7, 13), (RW + 1.7, 12)], 2, PA, "Pierre", O, a0, a1, cap=False, flip=True); p.lathe([(RW - .06, 9.7), (RW - .06, 10.9)], 2, (.50, .46, .52), "Pierre_Gravee", O, a0, a1, cap=False, u=5, flip=True)
    p.lathe([(RW - .2, 0), (RW - .2, 1.0), (RW, 1.0)], 2, BK, "Monolithe", O, a0, a1, cap=False, flip=True)
    hc = min(Hw[i], Hw[(i + 1) % NW]); hc = 11.3 if hc > 10 else max(1.2, hc * R.uniform(.8, 1.3)); pr = [(.85, 0), (.85, .5), (.62, .8), (.52, hc)] + ([(.80, hc + .5), (.80, hc + .9)] if hc > 11 else []); p.lathe(pr, 8, PA, "Pierre", O @ T((RW - .5) * math.cos(a1), (RW - .5) * math.sin(a1), 0))
for i in range(NW):          # nervures de la coupole disparue
    if Hw[i] > 10 and Hw[(i + 1) % NW] > 10:
        a = am(i) + pi / NW; n = 5 if i % 2 else 3; p.tube([((RW - .3 - 12 * math.sin(t * 1.25) * t) * math.cos(a), (RW - .3 - 12 * math.sin(t * 1.25) * t) * math.sin(a), 12.8 + 8.4 * math.sin(t * 1.45)) for t in [k / 6 for k in range(n + 1)]], .42, 5, GO if i % 2 else BR, "Metal", O, r1=.26)
for i in (2, 5, 9, 12):      # contreforts exterieurs en fleche
    a = am(i) + pi / NW; m = O @ T(19.4 * math.cos(a), 19.4 * math.sin(a), 0, a); h = 27 if i in (2, 12) else 21; p.box(0, 0, -5, 2.4, 2.4, h, P2_, "Pierre", M=m, top=.6); p.box(0, 0, h - 5, 1.44, 1.44, 7, B2, "Monolithe", M=m, top=.03)
p.done()
p = Part(S, "Palais_Porte", cp); m = O @ T(0, -15.75, 0, pi); p.box(0, 0, 0, 4.6, .7, 7.2, PA, "Pierre", M=m); p.box(0, -.28, 0, 3.4, .3, 6.2, BK, "Monolithe", M=m); p.box(0, -.45, 0, .07, .06, 6.2, GO, "Metal", M=m); p.ring(1.05, .20, .14, 20, GO, "Metal", m @ T(0, -.50, 3.5)); p.box(0, -.45, 1.3, 3.4, .06, .14, GO, "Metal", M=m); p.done()
p = Part(S, "Palais_Reliefs", cp)
for k, i in enumerate((3, 2, 11, 10)):     # la chute, en quatre tableaux
    a = am(i); m = O @ T((RW - 1.0) * math.cos(a), (RW - 1.0) * math.sin(a), 0, a - pi / 2); q = (0, 1, 2, 3)[k]; p.box(0, .28, 1.7, 5.0, .5, 6.2, (.40, .38, .44), "Pierre", M=m); p.quad(m @ T(0, 0, 1.95), 4.55, 5.68, (q * .25, .1875, q * .25 + .25, .5), "Details")
p.done()
# sol : ile centrale fissuree, dalles exterieures affaissees, faille
p = Part(S, "Salle_Sol", cp, uv=.25); IS = [(-5.2, -8.7), (-2.0, -9.3), (1.6, -8.9), (5.0, -8.8), (4.7, -5.6), (5.3, -3.0), (4.6, -.8), (5.1, 1.8), (4.5, 4.4), (5.2, 6.6), (4.4, 8.6), (1.4, 8.2), (-1.0, 9.0), (-3.6, 8.3), (-5.2, 8.8), (-4.8, 5.4), (-5.4, 2.6), (-4.7, .4), (-5.3, -2.6), (-4.8, -5.8)]
p.slab(IS, -1.3, 1.3, (.52, .50, .56), "Monolithe", O); n = 22
for i in range(n):
    a0, a1 = TAU * i / n + .015, TAU * (i + 1) / n - .015; a = (a0 + a1) / 2; ri = max(9.9, 0) + r2.uniform(-.2, .9); rm = ri + r2.uniform(1.8, 2.6)
    if abs(math.cos(a)) > .80: ri -= 2.6; rm -= 1.6
    for r0, r1, k in ((ri, rm - .06, 1), (rm, 15.4, .35)):
        if k == 1 and r2.random() < .25: continue
        q = [(r0 * math.cos(a0), r0 * math.sin(a0)), (r1 * math.cos(a0), r1 * math.sin(a0)), (r1 * math.cos(a1), r1 * math.sin(a1)), (r0 * math.cos(a1), r0 * math.sin(a1))]; c = (sum(v[0] for v in q) / 4, sum(v[1] for v in q) / 4); m = O @ T(c[0], c[1], -k * r2.uniform(.0, .5), 0, k * r2.uniform(-.12, .12), k * r2.uniform(-.12, .12)) @ T(-c[0], -c[1], 0); p.slab(q, -.7, .7, mul((.44, .42, .48), r2.uniform(.85, 1.1)), "Monolithe", m)
p.add([(15.6 * math.cos(TAU * i / 20), 15.6 * math.sin(TAU * i / 20), -5.2) for i in range(20)], [tuple(range(20))], (.16, .12, .24), "Monolithe", O, keep=True); p.lathe([(15.6, -5.2), (15.3, 0)], 20, (.24, .21, .30), "Monolithe", O, cap=False, phase=0, flip=True); p.done()
p = Part(S, "Faille_Lueur", cp); p.add([(9.2 * math.cos(TAU * i / 26) * (1 + .1 * (i % 3)) * .82, 11.0 * math.sin(TAU * i / 26) * (1 - .06 * (i % 2)), -5.0) for i in range(26)] + [(7.6 * math.cos(TAU * i / 26) * (1 + .08 * (i % 2)) * .82, 10.0 * math.sin(TAU * i / 26), -5.0) for i in range(26)], [(26 + i, i, (i + 1) % 26, 26 + (i + 1) % 26) for i in range(26)], (.42, .18, .85), "Tech_Violet", O, keep=True); p.done(False)
p = Part(S, "Salle_Medaillon", cq); p.disc(O @ T(0, 0, .012), 3.5, (.25, .75, .2485), "Details"); p.done(False)

p = Part(S, "Salle_Consoles", cq); m0 = O @ T(1.9, 5.7, 0)
for k in (-1, 0, 1):
    m = m0 @ T(1.35 * math.sin(k * .62), 1.35 * (math.cos(k * .62) - 1), 0, -k * .62); p.box(0, .1, 0, .98, .55, .82, BK, "Monolithe", M=m, top=(1, .8)); D = m @ T(0, -.02, .82, 0, .30); p.box(0, 0, 0, 1.0, .74, .06, B2, "Monolithe", M=D); p.box(0, -.38, 0, 1.0, .03, .08, GO, "Metal", M=D)
    for u in range(4): p.box(-.33 + .22 * u, -.18, .06, .10, .07, .035, GO if (u + k) % 3 else (.60, .58, .66), "Metal", M=D)
    e = m @ T(0, .34, .98, 0, -.14); p.box(0, .04, 0, .92, .07, .84, BK, "Monolithe", M=e); u, v = ((.5, .75), (.75, .75), (.5, .5))[k + 1]; p.quad(e @ T(0, -.002, .04), .78, .76, (u, v, u + .25, v + .25), "Ecrans")
p.done()
p = Part(S, "Salle_Orrery", cq); m = O @ T(-3.35, -1.6, 0); p.lathe([(.62, 0), (.62, .12), (.34, .24), (.24, .72), (.44, .92), (.44, .98)], 10, BK, "Monolithe", m); p.tube([(0, 0, .98), (0, 0, 1.25)], .03, 5, GO, "Metal", m)      # planete, lune et anneau en miniature
p.rock(0, 0, 1.52, .27, .27, .27, (.30, .44, .60), "Metal", 3, sub=2, M=m, amp=.02); p.ring(.52, .03, .05, 24, GO, "Metal", m @ T(0, 0, 1.52, .4, pi / 2 + .25)); q = m @ T(0, 0, 1.52, .4, pi / 2 + .25); p.rock(.52, 0, 0, .085, .085, .085, (.74, .72, .74), "Metal", 4, M=q, amp=.05); p.ring(.16, .022, .03, 16, GO, "Metal", q @ T(.52, 0, 0), .4, 5.3); p.done()
p = Part(S, "Salle_Gravats", cq)
def drum(x, y, r, l, rz, z=0): p.lathe([(r, 0), (r * .96, l)], 9, PA, "Pierre", O @ T(x, y, z + r * .92, rz, pi / 2))
drum(-4.6, 3.6, .52, 1.7, .5); drum(-6.4, 6.4, .52, 2.2, 1.9, -.5); drum(6.9, -5.6, .52, 2.4, .2, -.3); drum(4.7, -6.9, .50, 1.1, 1.2)
for i, (x, y, s) in enumerate(((4.4, -3.4, .5), (4.7, -2.7, .3), (-4.7, -4.3, .42), (-4.4, -5.0, .24), (4.3, 2.6, .36), (-3.9, 7.4, .5), (-1.0, 8.2, .4), (.2, 8.6, .25), (3.9, 7.9, .3))): p.box(x, y, -.02, s * 1.5, s, s * .8, (PA, P2_)[i % 2], "Pierre", M=O, rz=i * 1.1, top=.82, ry=.1 * (i % 3 - 1))
for i, (x, y, l) in enumerate(((-3.6, -7.2, 2.3), (-4.45, 1.2, 1.9))): m = O @ T(x, y, 0, 0 if i == 0 else pi / 2); p.box(0, 0, .38, l, .52, .11, PA, "Pierre", M=m); [p.box(s * l * .34, 0, 0, .28, .42, .38, B2, "Monolithe", M=m) for s in (-1, 1)]
m = O @ T(4.2, .9, 0, -pi / 2 + .15); p.box(0, 0, 0, 1.7, .45, .25, B2, "Monolithe", M=m); p.box(0, 0, .25, 1.5, .2, .95, (.40, .38, .44), "Pierre", M=m); p.quad(m @ T(0, -.104, .42), 1.4, .55, (0, .004, .5, .186), "Details")
p.done()
p = Part(S, "Debris_En_Suspension", cq)          # la pesanteur a lache
for i in range(30):
    a, r = R.uniform(0, TAU), R.uniform(3, 14); s = R.uniform(.15, .7) * (1 + (r > 9) * .8); z = R.uniform(4.4, 13) if r < 9 else R.uniform(9.5, 16); p.box(0, 0, -s / 2, s * 1.4, s, s, (PA, P2_, B2, GO)[i % 4 if i % 8 != 3 else 3], ("Pierre", "Pierre", "Monolithe", "Metal")[i % 4 if i % 8 != 3 else 3], M=O @ T(r * math.cos(a), r * math.sin(a), z, a * 3, a * 5, a * 2), top=.8)
p.done()
p = Part(S, "Silhouettes_Salle", cq); zf = lambda x, y: PZ
for x, y, h, pose, dr in ((1.15, 4.75, 1.75, 'reach', .15), (2.9, 4.55, 1.70, 'shade', -.2), (-1.4, 7.0, 1.78, 'down', 0), (-4.3, -7.9, 1.66, 'pray', 2.4)): p.person(T(PX + x, PY + y, PZ, pi - math.atan2(.30, .86) + dr), h, mul((.60, .57, .60), R.uniform(.90, 1.08)), "Pierre", pose)
p.done()
p = Part(S, "Appliques", cq)
for i in (0, 2, 3, 10, 11, 13): a = am(i) + pi / NW if i not in (13,) else am(13) - pi / NW; m = O @ T((RW - 1.35) * math.cos(a), (RW - 1.35) * math.sin(a), 3.6, a - pi / 2); p.lathe([(0, -.55), (.16, -.2), (.16, .2), (0, .55)], 6, (1., .80, .52), "Lampe", m, cap=False)
p.done()

# ------------------------------------------------------------------ teleporteurs, lumieres, jeu
o = S.from_s1(["S1_TP_Mineur_Parvis_Pierre", "S1_TP_Mineur_Parvis_Lueur", "S1_TP_Majeur_Scene2_Pierre", "S1_TP_Majeur_Scene2_Lueur"], {"S1_Pierre": "Pierre", "S1_Pierre_Gravee": "Pierre_Gravee", "S1_Metal": "Metal", "S1_Tech_Violet": "Tech_Violet"})
P1 = (-2.5, 5.6, 0); P2 = (PX + 2.5, PY - 5.6, PZ); P3 = (PX - 2.4, PY + 4.9, PZ)
for k in ("Pierre", "Lueur"): S.place(o["S1_TP_Mineur_Parvis_" + k], "TP_Mineur_Esplanade_" + k, ct1, P1); S.place(o["S1_TP_Mineur_Parvis_" + k], "TP_Mineur_Salle_" + k, ct2, P2, pi); S.place(o["S1_TP_Majeur_Scene2_" + k], "TP_Majeur_Scene4_" + k, ct2, P3)
p = Part(S, "Dalle_Arrivee", ce); p.lathe([(1.0, 0), (1.0, .03), (.86, .04), (0, .04)], 20, (.60, .57, .62), "Pierre", T(2.3, -4.9, 0), cap=False); p.ring(.78, .05, .012, 28, GO, "Metal", T(2.3, -4.9, .041, 0, pi / 2)); p.done()
S.world(os.path.join(DIR, "360", "S3_ciel_360_v1.jpg"), (.34, .31, .52), .62); S.light("Soleil_TempsReel", C0, 'SUN', (-60, 40, 80), 4.2, (1, .95, .90), .006, to=tuple(Vector((-60, 40, 80)) - sun))
S.light("Machine_Precalcule", C0, 'POINT', (0, MY - 20, MZ), 90000, (.42, .20, 1), 8, False); S.light("Pupitre_Precalcule", cl1, 'POINT', (2.9, 1.5, 1.5), 9, (.55, .35, 1), .3, False); S.light("TP_Esplanade_Precalcule", cl1, 'POINT', (-2.5, 5.3, .7), 16, (.32, .11, 1), .4, False); S.light("Planete_Rebond_Precalcule", cl1, 'AREA', (6, 22, 16), 1500, (.45, .55, 1), 10, False, to=(0, 0, 0))
S.light("Salle_Nord_Precalcule", cl2, 'AREA', (PX + 4, PY + 19, PZ + 11), 2000, (.72, .70, 1), 10, False, to=(PX, PY - 2, PZ)); S.light("Consoles_Precalcule", cl2, 'POINT', (PX + 1.9, PY + 4.9, PZ + 1.7), 14, (.55, .35, 1), .4, False); S.light("TP_Majeur_Precalcule", cl2, 'POINT', (PX - 2.4, PY + 4.3, PZ + 1.6), 40, (.32, .11, 1), .5, False); S.light("TP_Salle_Precalcule", cl2, 'POINT', (PX + 2.5, PY - 5.4, PZ + .7), 14, (.32, .11, 1), .4, False); S.light("Faille_Precalcule", cl2, 'AREA', (PX, PY, PZ - 4), 180, (.42, .16, 1), 14, False, to=(PX, PY, PZ + 10))
for k, i in enumerate((2, 10, 0)): a = am(i) + pi / NW; S.light(f"Applique_{k + 1}_Precalcule", cl2, 'POINT', (PX + 13.6 * math.cos(a), PY + 13.6 * math.sin(a), PZ + 3.6), 260, (1, .62, .32), .4)
S.zone("Z1", "Esplanade", cg1, (0, 0, 0), 0); S.zone("Z2", "Salle", cg2, (PX, PY, PZ), pi)
S.empty("Arrivee_Scene2", cg1, (2.3, -4.9, 0), 0, 'CIRCLE', .9); S.empty("Declencheur_TP_Esplanade", cg1, P1, 0, 'CIRCLE', .9); S.empty("Arrivee_Salle", cg2, P2, pi, 'CIRCLE', .9); S.empty("Declencheur_TP_Sortie_Scene4", cg2, P3, 0, 'CIRCLE', .9)
S.cam("1_Arrivee", (2.3, -5.4, 1.7), (.2, 20, 5.2)); S.cam("2_Esplanade", (.4, 2.4, 1.7), (2.5, 30, 10.5)); S.cam("3_Est", (-2.4, -1.4, 1.7), (9, 3, 1.5)); S.cam("4_Ouest", (2.6, .5, 1.7), (-9, -1.6, .8)); S.cam("5_Sud", (-.6, 6.4, 1.7), (.6, -30, 4))
S.cam("6_Salle_Arrivee", (PX + 2.3, PY - 6.0, PZ + 1.7), (PX - .4, PY + 14, PZ + 6.0)); S.cam("7_Salle_Consoles", (PX + 1.2, PY + 2.2, PZ + 1.7), (PX + 2.0, PY + 6.4, PZ + 1.55), 18); S.cam("8_Salle_Est", (PX - 3.2, PY + .5, PZ + 1.7), (PX + 14, PY - 3.4, PZ + 4)); S.cam("9_Salle_Ouest", (PX + 3.2, PY + .2, PZ + 1.7), (PX - 14, PY - 4.2, PZ + 4)); S.cam("10_Salle_Sud", (PX - .4, PY + 5.4, PZ + 1.7), (PX, PY - 16, PZ + 4.2))
S.finish(os.path.join(DIR, "mare_v1.blend"))
