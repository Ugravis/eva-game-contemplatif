# Scene 3 : Mare. blender -b -P scene3.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
S = Scene("S3", "S3_Lune"); DIR = os.path.join(ROOT, "lune_scene-3"); R = random.Random(33)
S.mat("Regolithe", "S3_Regolithe.png", "S3_Regolithe_N.png", .95, nstr=.7); S.mat("Monolithe", "S3_Monolithe.png", "S3_Monolithe_N.png", .45, .2, .6); S.mat("Pierre", "S1_Pierre.png", "S1_Pierre_N.png"); S.mat("Pierre_Gravee", "S1_Pierre_Gravee.png", "S1_Pierre_Gravee_N.png")
S.mat("Metal", "S1_Metal.png", "S1_Metal_N.png", .40, .45, .5); S.mat("Details", "S3_Details.png", tint=False, rough=.8); S.mat("Ecrans", "S3_Details.png", tint=False, rough=.4, emis="S3_Details.png", estr=1.3); S.mat("Livre", "S2_Details.png", tint=False, rough=.85); S.mat("Tech_Violet", glow=1.35); S.mat("Lampe", glow=1.4); S.mat("Rai_Lumiere", blend=(.62, .40, 1), estr=1.1)
GR = (.60, .59, .64); BK = (.23, .22, .28); B2 = (.33, .32, .39); PA = (.80, .77, .78); P2_ = (.66, .63, .67); GO = (.86, .64, .32); BR = (.42, .33, .26); AS = (.52, .50, .54); WH = (.86, .84, 1.)
Z1 = S.col("Z1_Esplanade"); ce = S.col("Esplanade", "Z1_Esplanade"); cl1 = S.col("Lumieres_Esplanade", "Z1_Esplanade"); ct1 = S.col("Teleporteur_Esplanade", "Z1_Esplanade"); cg1 = S.col("Gameplay_Z1", "Z1_Esplanade")
C0 = S.col("Mer_Grise"); cd = S.col("Terrain", "Mer_Grise"); cm = S.col("Machine_Anneau", "Mer_Grise"); co = S.col("Obelisques", "Mer_Grise")
Z2 = S.col("Z2_Salle_Controle"); cp = S.col("Palais", "Z2_Salle_Controle"); cq = S.col("Decor_Salle", "Z2_Salle_Controle"); cl2 = S.col("Lumieres_Salle", "Z2_Salle_Controle"); ct2 = S.col("Teleporteurs_Salle", "Z2_Salle_Controle"); cg2 = S.col("Gameplay_Z2", "Z2_Salle_Controle"); S.col("Gameplay")
PX, PY, PZ = 0., 150., 3.; MY, MZ, MR = 268., 60., 62.; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))

# ------------------------------------------------------------------ terrain
CR = [(-46, 34, 17), (52, 62, 24), (-70, 120, 30), (-24, -26, 11), (90, 150, 36), (-34, 78, 9), (24, 100, 8), (-15, 40, 5)]
BIG = [(47, -12, 27, 10), (-58, 8, 29, 11), (62, 66, 24, 9), (-6, -78, 34, 13), (-66, 106, 30, 11)]      # grands crateres : x, y, rayon, profondeur
def H(x, y):
    d1 = max(abs(x) / 4.6, abs(y) / 8.2); d2 = math.hypot(x - PX, y - PY); k = ss(1.0, 3.6, d1) * ss(21, 46, d2) * (.25 + .75 * ss(5, 20, abs(x)) if 0 < y < 150 else 1)
    v = Vector((x, y, 0)); far = ss(125, 340, math.hypot(x, y - 90)); h = k * (2.6 * mn.noise(v * .035) + 1.0 * mn.noise(v * .11 + Vector((9, 0, 0)))) + far * (12 + 20 * mn.noise(v * .008 + Vector((3, 5, 0))))
    for cx, cy, r in CR: q = math.hypot(x - cx, y - cy) / r; h += k * (r * .13 * math.exp(-((q - 1) / .24) ** 2) - r * .16 * math.exp(-(q / .8) ** 4))
    for cx, cy, r, dp in BIG:      # levre basse du cote du chemin, haute au fond : on voit l'interieur
        dx, dy = x - cx, y - cy; q = math.hypot(dx, dy) / r
        if q < 2.2:
            ax, ay = cx, cy - min(110, max(0, cy)); s = (dx * ax + dy * ay) / (math.hypot(ax, ay) * r * max(q, .01)); wob = 1 + .07 * math.sin(math.atan2(dy, dx) * 5 + cx); q /= wob; rim = r * (.005 + .17 * (s * .5 + .5) ** 1.3); h += (-1.5 - h) * k * max(0, -s) ** .5 * ss(2.2, 1.25, q)
            f = -dp + 2.6 * math.exp(-(q / .16) ** 2) if q < .60 else (-dp + (dp + rim) * ss(.58, 1.0, q) if q < 1 else rim * math.exp(-((q - 1) / .38) ** 2)); h = h * ss(.7, 1.5, q) + f
    h -= 7 * math.exp(-((math.hypot(x, (y - MY)) - 40) / 26) ** 2) * ss(210, 235, y) + 4 * ss(23, 19, d2)
    return h - .10
def crater_tint(c):
    q = min(math.hypot(c.x - a, c.y - b) / r for a, b, r, _ in BIG); return 1 - .30 * ss(.80, .55, q) + .16 * math.exp(-((q - 1.02) / .16) ** 2)
p = Part(S, "Dunes", cd, uv=.16); xs = grid(-560, 560, 4.4, 60); ys = [v for v in grid(-420, 0, 4.6, 64)][:-1] + [4.6 * i for i in range(9)] + [43 + 7.6 * i for i in range(29)]; ys += [ys[-1] + v for v in (12, 30, 56, 94, 150, 230, 340)]
PT = [(x + (.0 if abs(x) > 500 else .35 * math.sin(y * 1.7)), y) for x in xs for y in ys if not any(math.hypot(x - a, y - b) < r * 1.62 for a, b, r, _ in BIG)]
for a, b, r, _ in BIG:
    for q, n in ((0, 1), (.13, 6), (.30, 9), (.56, 14), (.72, 18), (.87, 22), (.98, 26), (1.07, 24), (1.22, 20), (1.45, 16)): PT += [(a + r * q * math.cos(TAU * (i + .5 * (n % 4 > 1)) / n), b + r * q * math.sin(TAU * (i + .5 * (n % 4 > 1)) / n)) for i in range(n)]
sun = Vector((-.72, -.30, .45)).normalized(); cdt_terrain(p, H, PT, lambda c, n: mul(lerp((.64, .63, .67), (.50, .48, .56), ss(120, 420, math.hypot(c.x, c.y - 100))), (.90 + .16 * mn.noise(c * .05)) * crater_tint(c)), "Regolithe"); p.done(False); dunes = p; zt = sol(dunes, H)      # zt : le terrain tel qu'il est maille
p = Part(S, "Rochers", cd, uv=.3)
for i in range(46):
    a, r = R.uniform(0, TAU), R.uniform(11, 95) if i < 34 else R.uniform(6.5, 11); x, y = r * math.cos(a), r * math.sin(a) + (0 if i % 3 else 90)
    if abs(x) < 6 and -9.5 < y < 150 or math.hypot(x, y - PY) < 25: continue
    s = R.uniform(.25, .8) if r < 14 else R.uniform(.7, 3.4); p.rock(x, y, min(zt(x + u * s * .7, y + w * s * .7) for u in (-1, 0, 1) for w in (-1, 0, 1)) + s * .1, s, s * R.uniform(.7, 1.2), s * R.uniform(.5, .9), mul(GR, R.uniform(.7, .95)), "Regolithe", i)
p.done()

# ------------------------------------------------------------------ la machine : anneau immense, rompu vers la planete
M = T(0, MY, MZ, 0, math.radians(-6)); p = Part(S, "Machine_Anneau", cm, uv=.07); N = 60; GAPS = ((34, 100), (143, 163), (196, 208)); g0, g1 = GAPS[0]
for i in range(N):
    a = 360 * (i + .5) / N
    if any(u < a < v for u, v in GAPS): continue
    e = min(min(abs(a - u), abs(a - v)) for u, v in GAPS); big = min(abs(a - g0), abs(a - g1)) < 20; o = max(0, 1 - e / (20 if big else 9)) * (4.2 if big else 1.6)      # claveaux qui se disjoignent
    m = M @ T(o * math.cos(math.radians(a)), R.uniform(-.5, .5) * o, o * math.sin(math.radians(a))) @ T(0, 0, 0, 0, 0, R.uniform(-.012, .012) * o); a0, a1 = math.radians(a - 3), math.radians(a + 3); p.ring(MR, 9, 11, 1, BK if i % 3 else B2, "Monolithe", m, a0, a1, gap=.35 if o < .1 else 1.6)
    if i % 5 == 0: p.ring(MR, 10.4, 12.4, 1, GO, "Metal", m, a0 + .035, a1 - .035)
pd = Vector((.30, .86, .56)).normalized(); ex = pd.cross(Vector((0, 0, 1))).normalized(); ey = ex.cross(pd); IX, IY, PR = .06, -.16, .30      # meme point d'impact que dans ciels.py
hit = (ex * IX * PR + ey * IY * PR + pd * math.sqrt(1 - (IX * PR) ** 2 - (IY * PR) ** 2)).normalized(); q0 = M @ Vector((0, 0, 0)); far = Vector((0, 75, 2)) + hit * 3000; bd = (far - q0).normalized()      # le rai finit sur la fissure, vu des deux zones
s0 = M @ Vector((MR * math.cos(math.radians(66)), 0, MR * math.sin(math.radians(66))))
for i in range(30):      # fragments aspires vers la planete
    t = i / 29; q = s0.lerp(q0 + bd * 150, t ** 1.3 * .9) + Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))) * (15 + 6 * t); s = (6.4 - 4.4 * t) * R.uniform(.5, 1.1)
    p.box(0, 0, -s * .6, s * 1.4, s * 1.2, s * 1.2, BK if i % 4 else GO, "Monolithe" if i % 4 else "Metal", M=Matrix.Translation(q) @ Matrix.Rotation(R.uniform(0, 6), 4, (R.random(), R.random(), .5)), top=.75)
p.done()
p = Part(S, "Machine_Arcs_Tombes", cm, uv=.07)      # les pans manquants, fiches dans la plaine
for x, y, z, rz, rx, ry, n, w in ((74, 212, -44, .55, .20, .10, 7, 1), (-80, 196, -50, -.8, -.16, .0, 5, 1), (34, 186, -57.5, .2, .9, .4, 3, .9)):
    m = T(x, y, z, rz, rx, ry)
    for i in range(n): a = pi / 2 + (i - n / 2 + .5) * .105; o = R.uniform(0, .9); p.ring(MR, 9 * w, 11 * w, 1, BK if i % 3 else B2, "Monolithe", m @ T(o * math.cos(a), R.uniform(-.4, .4), o * math.sin(a)), a - .052, a + .052, gap=.8)
    p.ring(MR, 10.4 * w, 12.4 * w, 1, GO, "Metal", m, pi / 2 - .02, pi / 2 + .02)
p.done()
p = Part(S, "Machine_Cables_Arraches", cm)
for a, dx, dz in ((101, 9, -30), (103, 4, -44), (33, -6, -26), (31, -2, -40), (164, 10, -20), (142, 5, -24)): s = M @ Vector((MR * math.cos(math.radians(a)), 0, MR * math.sin(math.radians(a)))); p.tube([s, s + Vector((dx * .7, 1, dz * .3)), s + Vector((dx, 1.5, dz * .7)), s + Vector((dx * .8, 0, dz))], .55, 5, BR, "Metal", r1=.2)
p.done()
p = Part(S, "Machine_Anneau_Interieur", cm, uv=.1); m2 = M @ T(0, 0, 0, math.radians(34), 0, .3); p.ring(43, 2.6, 3.4, 22, GO, "Metal", m2, math.radians(112), math.radians(292)); p.ring(43, 2.6, 3.4, 11, GO, "Metal", m2 @ T(2.5, -3, -3, 0, 0, .10), math.radians(302), math.radians(392))
for s in (-1, 1): p.lathe([(2.6, -3), (2.6, 3)], 8, BR, "Metal", m2 @ T(s * 43, 0, 0))
for s in (-1, 1):         # berceaux : celui de l'est a cede
    m = T(s * 62, MY, 0) @ T(0, 0, 0, 0, 0, .10 if s > 0 else 0); p.box(0, 0, -8, 24, 30, 30, BK, "Monolithe", M=m, top=.7); p.box(0, 0, 21, 18.5, 22.5, 1.6, GO, "Metal", M=m)
    if s < 0: p.box(2, 0, 22.4, 15, 19, 26, B2, "Monolithe", M=m, top=.62)
    else: p.box(-1, 0, 22.4, 15, 19, 9, B2, "Monolithe", M=m, top=(.75, .9), ry=.12); p.box(24, -16, -3, 14, 12, 15, B2, "Monolithe", M=T(s * 62, MY, 0), rz=.5, ry=.55, top=.7)
p.box(0, MY, -12, 46, 22, 14, BK, "Monolithe", top=.8); p.done()
p = Part(S, "Machine_Lueur", cm)      # la lumiere ne circule plus que par troncons
for u, v in ((104, 139), (212, 262), (276, 300), (322, 388)): p.ring(MR - 4.7, .5, 2.4, max(3, (v - u) // 7), VIO, "Tech_Violet", M, math.radians(u), math.radians(v))
p.lathe([(0, -7), (3.4, 0), (0, 9)], 7, (.72, .50, 1.), "Tech_Violet", M, cap=False); p.done()
p = Part(S, "Machine_Rai", cm); a = bd.cross(Vector((0, 0, 1))).normalized(); b = a.cross(bd); n = 8; L = (far - q0).length
vs = [q0 + bd * l + (a * math.cos(TAU * i / n) + b * math.sin(TAU * i / n)) * r for l, r in ((0, 1.2), (L, 30)) for i in range(n)]; p.add(vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], (.55,) * 3, "Rai_Lumiere")
o = p.done(); ca = o.data.color_attributes["Col"]
for l in o.data.loops: ca.data[l.index].color_srgb = (.66, .66, .66, 1) if l.vertex_index < n else (.50, .50, .50, 1)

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
        x = s * (6.4 + .1 * i); z = H(x, y) - .4; t = R.uniform(-.05, .05) if i % 3 else .16 * s; M = T(x, y, z, 0, 0, t); h = 4.6 if (i, s) != (2, 1) else 1.7; p.box(0, 0, 0, 1.3, .8, h, BK, "Monolithe", M=M, top=.8); p.box(0, 0, -.05, 1.8, 1.3, .75, B2, "Monolithe", M=M, top=.9)
        if h > 2: pl.box(0, -.37, 3.3, .13, .06, .8, WH, "Lampe", M=M)
p.done(); pl.done()

# le chemin : chaussee de dalles, de l'esplanade au perron du palais
p = Part(S, "Chemin_Dalles", co, uv=.25); g = random.Random(12); y = 10.3; k = 0; bend = lambda y: 1.5 * math.sin((y - 10) / 118 * TAU) * ss(10, 24, y) * ss(122, 100, y)
while y < 121.5:
    d = 1.9 + .016 * (y - 10); n = 3 if y < 50 else 2; W = 4.6; sh = g.uniform(-.35, .35); cut = [-W / 2] + [-W / 2 + W * (i + 1) / n + sh for i in range(n - 1)] + [W / 2]
    for i in range(n):
        if g.random() < (.16 if 26 < y < 100 else .05): continue
        x0, x1 = cut[i] + .05, cut[i + 1] - .05; cx, cy = (x0 + x1) / 2 + bend(y), y + d / 2; w = (x1 - x0) / 2; z = max(zt(cx + u * w, cy + v * d / 2) for u in (-1, 0, 1) for v in (-1, 0, 1)) + .05; m = T(cx, cy, z, g.uniform(-.04, .04), g.uniform(-.025, .025), g.uniform(-.03, .03)); c_ = mul((.56, .54, .61), g.uniform(.86, 1.12)); a_, b_ = w, (d - .10) / 2; j_ = lambda: g.uniform(-.09, .09)
        if y < 46: p.dalle([(-a_ + j_(), -b_ + j_()), (a_ + j_(), -b_ + j_()), (a_ + j_(), b_ + j_()), (-a_ + j_(), b_ + j_())], 0, .45, c_, "Monolithe", m, g.uniform(.35, 1), g)
        else: p.box(0, 0, -.45, 2 * w, d - .10, .45, c_, "Monolithe", M=m, bottom=False)
    y += d; k += 1
p.done()
# la base : habitations de la civilisation, sur la levre du grand cratere ouest
p = Part(S, "Cite_Lunaire", co, uv=.12); pl = Part(S, "Cite_Lunaire_Lueurs", co); BX, BY = -112, 34; bz = H(BX, BY) - 3; B = T(BX, BY, bz, math.radians(80))      # +/-Y local vers l'esplanade
p.lathe([(34, -4), (32, 5), (30, 5.6), (30, 7), (27, 7.4)], 20, B2, "Monolithe", B)
p.lathe([(15.4, 7.2), (15.4, 10), (14.6, 10.4)], 16, P2_, "Pierre", B, cap=False)
for i in range(11):       # grande serre dont la coupole est ouverte : il ne reste que les nervures
    a = TAU * i / 16 + 2.0; n = 6 if i not in (4, 5, 9) else 3; p.tube([(14.6 * math.cos(t) * math.cos(a), 14.6 * math.cos(t) * math.sin(a), 10 + 15 * math.sin(t)) for t in [pi / 2 * k / 6 for k in range(n + 1)]], .5, 4, GO, "Metal", B, r1=.35)
p.ring(12.9, .5, .5, 16, GO, "Metal", B @ T(0, 0, 16.8, 0, pi / 2), 2.0, 5.6)
g = random.Random(5)
for i, (a, q, h, w) in enumerate(((-2.75, 25, 30, 9), (-2.15, 26, 18, 8), (-.95, 26, 24, 8.5), (-.35, 25, 42, 10), (.35, 24, 58, 12), (1.0, 23, 36, 10), (2.2, 23, 48, 11), (2.85, 25, 26, 9))):      # tours d'habitation en gradins, une rompue
    m = B @ T(q * math.cos(a), q * math.sin(a), 5.6, a + pi / 2); z = 0; s = 1
    for j, f in enumerate((.46, .32, .22)):
        hh = h * f; br = i == 6 and j == 2; p.box(0, 0, z, w * s, w * s * .8, hh * (.45 if br else 1), P2_ if j % 2 == 0 else (.56, .53, .60), "Pierre", M=m, top=(.94, .90), ry=.25 if br else 0, bottom=False)
        if not br: p.box(0, 0, z + hh - .4, w * s * 1.02, w * s * .84, .9, B2, "Monolithe", M=m)
        for f2 in (-1, 1):
            for u in range(3):
                zz = z + hh * (.22 + .26 * u); on = g.random() < .22 and not br and zz < z + hh - 1; X = g.uniform(-.1, .1) * w * s; a_ = w * s * .31; Y = f2 * (w * s * .4 + .06); (pl if on else p).add([(X - a_, Y, zz), (X + a_, Y, zz), (X + a_, Y, zz + .7), (X - a_, Y, zz + .7)], [(0, 1, 2, 3)[::-f2]], (1., .74, .42) if on else BK, "Lampe" if on else "Monolithe", m, keep=True)
        z += hh; s *= .76
    if i in (3, 4): p.box(0, 0, z, .7, .7, 9, GO, "Metal", M=m, top=.2)
for i in range(4):        # viaduc rompu vers l'esplanade
    q = B @ Vector((0, -33 - i * 9.5, 0)); zz = H(q.x, q.y); h = bz + 8.2 - zz
    m = T(q.x, q.y, zz - 2, math.radians(80)); p.box(0, 0, 0, 2.6, 1.6, h + 1.2, B2, "Monolithe", M=m, top=.7)
    if i != 3: p.box(0, -4.7, h + 1.2, 3.2, 9.3, .9, P2_, "Pierre", M=m); p.box(0, -4.7, h + 2.1, 1.0, 9.3, .3, GO, "Metal", M=m)
    elif i == 3: p.box(0, -4.4, h - 1.6, 3.2, 8.6, .9, P2_, "Pierre", M=m, rx=-.42)
p.done(); pl.done()

# ------------------------------------------------------------------ Z1 : esplanade
p = Part(S, "Esplanade_Dalles", ce, uv=.25); r2 = random.Random(4); gx = [-5.6, -3.4, -1.1, 1.2, 3.5, 5.7]; gy = [-9.4 + 2.1 * i for i in range(10)]; J = {(i, j): (gx[i] + r2.uniform(-.28, .28), gy[j] + r2.uniform(-.28, .28)) for i in range(6) for j in range(10)}
for i in range(5):
    for j in range(9):
        q = [J[i, j], J[i + 1, j], J[i + 1, j + 1], J[i, j + 1]]; c = (sum(v[0] for v in q) / 4, sum(v[1] for v in q) / 4); edge = i in (0, 4) or j in (0, 8)
        if edge and r2.random() < .24: continue
        q = [(c[0] + (x - c[0]) * .975, c[1] + (y - c[1]) * .975) for x, y in q]
        if edge: M = T(c[0], c[1], -.015 - r2.random() * .035, 0, r2.uniform(-.03, .03), r2.uniform(-.03, .03)) @ T(-c[0], -c[1], 0)
        else: M = None
        p.dalle(q, .002, .35, mul((.50, .48, .54), r2.uniform(.88, 1.1)), "Monolithe", M, r2.uniform(.55, 1.) if edge else r2.uniform(.12, .5), r2)
p.done(); pave = Part.__new__(Part); pave.V = dunes.V + p.V; pave.F = dunes.F + [tuple(i + len(dunes.V) for i in f) for f in p.F]; zs = sol(pave, H)      # sol complet : terrain et dalles
def Z(x, y, e=.1): return min(zs(x + e * a, y + e * b) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7)))
p = Part(S, "Esplanade_Mobilier", ce); p.bev = .012
M = T(3.35, 1.6, Z(3.35, 1.6, .4), -pi / 2 + .25)      # pupitre encore allume
p.box(0, 0, 0, .9, .55, .12, B2, "Monolithe", M=M); p.box(0, .05, .12, .34, .24, .85, BK, "Monolithe", M=M, top=.8); D = M @ T(0, 0, 1.0, 0, math.radians(35)); p.box(0, 0, 0, .95, .62, .07, BK, "Monolithe", M=D); p.box(0, -.32, 0, .95, .03, .09, GO, "Metal", M=D); p.quad(D @ T(0, 0, .074, 0, -pi / 2) @ T(0, 0, -.27), .56, .54, (.75, .75, 1, 1), "Ecrans")
def crate(x, y, rz, s, z=0, c=B2, rx=0): M = T(x, y, z + (Z(-3.5, -5.4, .5) if (x, y) == (-3.45, -5.35) else Z(x, y, .45 * s)), rz, rx); p.box(0, 0, 0, 1.0 * s, .72 * s, .62 * s, c, "Monolithe", M=M); p.box(-.3 * s, 0, -.01, .09 * s, .76 * s, .66 * s, GO, "Metal", M=M); p.box(.3 * s, 0, -.01, .09 * s, .76 * s, .66 * s, GO, "Metal", M=M)
crate(-3.5, -5.4, .3, 1.1); crate(-3.45, -5.35, .7, .85, .68); crate(-4.5, -4.5, 1.2, 1.0, 0); crate(-2.7, -6.7, -.5, .8, 0, B2, 0); crate(4.6, -1.2, .4, 1.0, .05, B2, .22)
for x, y in ((-3.9, -3.2), (-4.35, -2.85)): p.lathe([(.18, 0), (.21, .06), (.21, .85), (.12, 1.0), (.06, 1.02), (.06, 1.10)], 9, (.62, .60, .64), "Metal", T(x, y, Z(x, y, .18))); p.ring(.215, .02, .08, 9, GO, "Metal", T(x, y, Z(x, y, .18) + .62, 0, pi / 2))
p.done()
# astromobile abandonnee : quatre roues-anneaux sans moyeu, deux sieges, pupitre, antenne, benne chargee ; une roue s'est detachee
p = Part(S, "Astromobile", ce, uv=.6); pl = Part(S, "Astromobile_Lueurs", ce); p.bev = .008; M = T(-6.9, .5, zt(-6.9, .5) + .03, 2.45, -.05, .07)      # affaisse du cote de la roue perdue
RC = .54      # hauteur du moyeu : la bande enfonce ses crampons de 2,5 cm dans la poussiere
LG = (.74, .72, .78)
for s in (-1, 1): p.tube([(s * .62, -1.95, .74), (s * .66, -1.5, .56), (s * .66, 1.7, .56), (s * .62, 2.0, .74)], .055, 6, GO, "Metal", M)      # longerons
for y in (-1.9, -1.1, 0, 1.1, 1.9): p.tube([(-.64, y, .60 if abs(y) < 1.8 else .72), (.64, y, .60 if abs(y) < 1.8 else .72)], .04, 5, BR, "Metal", M)
p.box(0, -.35, .62, 1.24, 1.75, .06, BK, "Metal", M=M); p.box(0, 1.25, .62, 1.36, 1.35, .07, LG, "Metal", M=M)
for s in (-1, 1): p.box(s * .67, 1.25, .69, .05, 1.35, .24, LG, "Metal", M=M); p.box(s * .67, 1.25, .93, .08, 1.40, .05, GO, "Metal", M=M)
p.box(0, 1.94, .69, 1.36, .05, .24, LG, "Metal", M=M)
def wheel(m, r=.50, prop=True):
    p.ring(r, .07, .34, 16, GO, "Metal", m)
    for i in range(8): a = TAU * i / 8; p.box((r + .045) * math.cos(a), 0, (r + .045) * math.sin(a) - .02, .05, .33, .05, BK, "Metal", M=m)      # crampons
    if prop: p.box(0, 0, -r + .06, .24, .24, .16, BK, "Metal", M=m, top=.7)
for sx, sy in ((-1, -1), (1, -1), (-1, 1)):
    w_ = M @ Vector((sx * 1.02, sy * 1.38, .50)); dz = max(zt(w_.x + a, w_.y + b) for a in (-.12, 0, .12) for b in (-.12, 0, .12)) + RC - w_.z; m = M @ T(sx * 1.02, sy * 1.38, .50 + dz, pi / 2 + (.28 if sy < 0 else 0)); wheel(m);      # chaque roue suit le sol, la suspension fait le reste
    p.tube([(sx * .64, sy * 1.38, .58), (sx * .86, sy * 1.38, .30 + dz), (sx * 1.02, sy * 1.38, .14 + dz)], .05, 6, BR, "Metal", M); p.box(sx * 1.02, sy * 1.38, 1.13 + dz, .42, .86, .04, LG, "Metal", M=M, top=(1, .8)); p.tube([(sx * .64, sy * 1.38, .62), (sx * .80, sy * 1.38, 1.03 + dz), (sx * 1.02, sy * 1.38, 1.14 + dz)], .025, 4, BR, "Metal", M)
p.tube([(.64, 1.38, .58), (.86, 1.38, .30), (.98, 1.38, .12)], .05, 6, BR, "Metal", M); q = M @ Vector((2.0, 1.75, 0)); wheel(T(q.x, q.y, zt(q.x, q.y) + .22, .4, pi / 2 - .16), prop=False)
for s in (-1, 1):         # sieges
    m = M @ T(s * .31, .02, .68); p.box(0, 0, .12, .46, .46, .09, (.42, .26, .24), "Metal", M=m); p.box(0, .24, .20, .44, .08, .62, (.42, .26, .24), "Metal", M=m, rx=-.18, top=(.86, .8)); p.box(0, 0, 0, .22, .3, .12, BK, "Metal", M=m); p.box(0, .325, .795, .24, .07, .16, (.42, .26, .24), "Metal", M=m, rx=-.18)
m = M @ T(0, -.86, .68); p.box(0, 0, 0, .20, .20, .42, BK, "Metal", M=m, top=.8); D = m @ T(0, .02, .42, 0, .62); p.box(0, 0, 0, .72, .34, .05, BK, "Metal", M=D); p.box(0, -.18, 0, .72, .03, .07, GO, "Metal", M=D); p.quad(D @ T(-.14, .0, .053, 0, -pi / 2) @ T(0, 0, -.13), .34, .26, (.75, .78, 1, .97), "Ecrans"); [p.box(.12 + .10 * u, 0, .05, .06, .06, .03, GO, "Metal", M=D) for u in range(3)]
p.tube([(.30, .0, 0), (.30, .10, .30)], .02, 5, GO, "Metal", m); p.lathe([(0, -.04), (.04, 0), (0, .04)], 6, BK, "Metal", m @ T(.30, .11, .33), cap=False)
p.tube([(-.62, .52, .6), (-.62, .56, 1.62), (-.40, .57, 1.84), (.40, .57, 1.84), (.62, .56, 1.62), (.62, .52, .6)], .035, 6, GO, "Metal", M)      # arceau
p.tube([(.56, .57, 1.7), (.56, .60, 2.35)], .022, 5, LG, "Metal", M); p.lathe([(.05, -.02), (.05, .0), (.26, .09), (.38, .20), (.37, .215), (.24, .115), (0, .03)], 12, LG, "Metal", M @ T(.56, .60, 2.33, .6, .75), cap=False); p.tube([(0, 0, .03), (0, 0, .28)], .012, 4, GO, "Metal", M @ T(.56, .60, 2.33, .6, .75))      # antenne
for s in (-1, 1): p.lathe([(.05, 0), (.10, .06), (.10, .13)], 8, LG, "Metal", M @ T(s * .44, -1.92, .76, 0, pi / 2)); (pl if s < 0 else p).lathe([(.085, .132), (0, .135)], 8, (1., .82, .52) if s < 0 else BK, "Lampe" if s < 0 else "Metal", M @ T(s * .44, -1.92, .76, 0, pi / 2), cap=False)
p.box(-.32, 1.02, .70, .52, .60, .42, B2, "Monolithe", M=M); [p.box(-.32, 1.02 + u, .695, .54, .05, .44, GO, "Metal", M=M) for u in (-.18, .18)]; p.box(-.30, 1.62, .70, .50, .42, .30, B2, "Monolithe", M=M, rz=.1); p.box(-.30, 1.62, 1.0, .44, .36, .05, GO, "Metal", M=M, rz=.1)
for u in range(3): p.lathe([(.10, 0), (.10, .52), (.06, .60), (.03, .61), (.03, .66)], 8, (LG, GO, LG)[u], "Metal", M @ T(.18 + (u % 2) * .24, .84 + u * .22, .69))
for u in range(3): p.rock(.32 + .12 * (u % 2), 1.62 + .12 * u, .78, .11, .11, .10, (.62, .60, .66), "Regolithe", 40 + u, M=M)
p.done(); pl.done()
# le camp du dernier jour : lunette, table de releves, livre ouvert, siege renverse, lanternes
p = Part(S, "Esplanade_Camp", ce, uv=.6); M = T(-3.35, 2.2, Z(-3.35, 2.2, .6), .55)
p.box(0, 0, .74, 1.35, .72, .05, (.50, .37, .28), "Metal", M=M); [p.tube([(a * .58, b * .28, 0), (a * .50, b * .24, .75)], .025, 5, GO, "Metal", M) for a in (-1, 1) for b in (-1, 1)]
p.open_book(M @ T(-.30, -.02, .79, .15), .50, .34, (.34, .18, .30), "Pierre", (.75, 0, 1, .25), "Livre"); p.book(M @ T(.22, .16, .79, .5), .22, .30, .06, (.30, .34, .50), "Pierre"); p.book(M @ T(.21, .15, .85, .1), .20, .27, .05, (.58, .42, .26), "Pierre"); p.quad(M @ T(.36, -.14, .793, -.2, -pi / 2) @ T(0, 0, -.12), .30, .24, (0, .1875, .25, .5), "Livre")
p.lathe([(.07, .79), (.07, .81), (.02, .83), (.02, .96), (.05, .98)], 7, GO, "Metal", M @ T(.55, .18, 0))
m = M @ T(.15, -.85, .24, .9, pi / 2 - .1); p.box(0, 0, -.02, .42, .42, .05, (.42, .26, .24), "Metal", M=m); [p.tube([(a * .17, b * .17, 0), (a * .20, b * .20, -.42)], .018, 4, GO, "Metal", m) for a in (-1, 1) for b in (-1, 1)]
M = T(3.75, 5.9, Z(3.75, 5.9, .42)); [p.tube([(.42 * math.cos(TAU * i / 3 + .4), .42 * math.sin(TAU * i / 3 + .4), 0), (.04 * math.cos(TAU * i / 3 + .4), .04 * math.sin(TAU * i / 3 + .4), 1.26)], .028, 5, BR, "Metal", M) for i in range(3)]; p.lathe([(.07, 1.22), (.07, 1.36)], 8, GO, "Metal", M); q = Vector((0, 0, 1.46)); p.tube([q - hit * .62, q - hit * .30, q - hit * .29, q + hit * .35, q + hit * .36, q + hit * .9], .05, 9, GO, "Metal", M); p.tube([q - hit * .05, q + hit * .86], .078, 9, BK, "Metal", M)
for x, y, rz in ((4.35, 3.6, .4), (-4.5, -1.2, 1.1), (1.2, 7.9, .2)):      # caisses d'echantillons ouvertes
    m = T(x, y, Z(x, y, .4), rz); [p.box(0, s * .24, 0, .74, .04, .28, B2, "Monolithe", M=m) for s in (-1, 1)]; [p.box(s * .35, 0, 0, .04, .44, .28, B2, "Monolithe", M=m) for s in (-1, 1)]; p.box(0, 0, .004, .68, .44, .05, BK, "Monolithe", M=m); p.box(0, .262, .272, .74, .04, .46, B2, "Monolithe", M=m, rx=-.35); [p.lathe([(0, 0), (.055, .06), (.045, .24), (0, .32)], 5, (LG, (.60, .46, .78), GO)[u % 3], "Metal", m @ T(-.22 + .15 * u, .05 * (-1) ** u, .06, 0, .1 * (-1) ** u), cap=False) for u in range(4)]
p.done(); pl = Part(S, "Esplanade_Lanternes_Lueur", ce); p = Part(S, "Esplanade_Lanternes", ce)
for x, y in ((-2.9, 1.55), (4.3, -3.2), (-4.4, 6.9), (2.3, 8.3)): m = T(x, y, Z(x, y, .12)); p.lathe([(.13, 0), (.13, .05), (.10, .07)], 6, GO, "Metal", m); p.lathe([(.12, .30), (.06, .38), (0, .39)], 6, GO, "Metal", m); [p.tube([(.105 * math.cos(TAU * i / 3), .105 * math.sin(TAU * i / 3), .06), (.105 * math.cos(TAU * i / 3), .105 * math.sin(TAU * i / 3), .31)], .009, 3, GO, "Metal", m) for i in range(3)]; pl.lathe([(0, .10), (.055, .17), (0, .27)], 5, (1., .80, .50), "Lampe", m, cap=False)
p.done(); pl.done()
p = Part(S, "Fragment_Machine", ce, uv=.2); M = T(9.6, 2.6, -1.6, .5, .32, .45); p.ring(12, 3.1, 3.6, 3, None, "Monolithe", M @ T(-12, 0, 0), -.20, .30, gap=.12, cols=[BK, B2]); p.ring(12, 3.6, 4.1, 1, tuple(c * .42 for c in GO[:3]), "Metal", M @ T(-12, 0, 0), .02, .09); p.done()      # or sombre : face au soleil, le ton normal brule
p = Part(S, "Fragment_Machine_Lueur", ce); p.ring(12 - 1.60, .14, .3, 3, VIO, "Tech_Violet", M @ T(-12, 0, 0), -.19, .29); p.done()
p = Part(S, "Cable_Rompu", ce); p.tube([(16, -9, zt(16, -9) + .1), (11, -7.6, zt(11, -7.6) + .14), (7.4, -5.2, zs(7.4, -5.2) + .14), (6.2, -4.0, zs(6.2, -4.0) + .14), (5.4, -3.0, zs(5.4, -3.0) + .14), (5.0, -1.7, zs(5.0, -1.7) + .15), (4.9, -.4, zs(4.9, -.4) + .15), (5.5, 1.2, .55)], .17, 7, BK, "Metal"); [p.tube([(5.5, 1.2, .55), (5.6 + .15 * i, 1.6, .75 - .12 * i), (5.55 + .3 * i, 1.95, .62 - .26 * i)], .035, 4, GO, "Metal") for i in range(-1, 3)]; p.done()

# refuges : coupole nervuree en panneaux, hublots, sas avance sous portique, remblai de regolithe, mat d'antenne et reserves
p = Part(S, "Refuges", ce, uv=.35); pl = Part(S, "Refuges_Lueurs", ce); pb = Part(S, "Refuges_Remblais", ce, uv=.16)
def refuge(x, y, rz, r, k):
    M = T(x, y, min(H(x, y), H(x + r * math.sin(rz), y - r * math.cos(rz))) - .05, rz); n = 12; hz = lambda t: .9 + r * .62 * math.sin(t); rr = lambda t: r * math.cos(t) ** .8
    p.lathe([(r * 1.12, -1.4), (r * 1.10, .35), (r * 1.02, .35), (r * 1.02, .9)], n, B2, "Monolithe", M, cap=False); p.lathe([(r * 1.045, .72), (r * 1.045, .98), (r * .98, .98)], n, GO, "Metal", M, cap=False)
    ts = [0, .30, .62, .95, 1.22]; broke = {(2, 2), (3, 2), (3, 3), (2, 3)} if k == 1 else set()      # une coupole crevee
    for j in range(4):
        for i in range(n):
            if (i, j) in broke: continue
            a0, a1 = TAU * i / n, TAU * (i + 1) / n; c = [(rr(t) * math.cos(a), rr(t) * math.sin(a), hz(t)) for t, a in ((ts[j], a0), (ts[j], a1), (ts[j + 1], a1), (ts[j + 1], a0))]; p.add(c, [(0, 1, 2, 3)], mul(P2_ if (i + j) % 2 else (.74, .71, .76), .94 + .1 * ((i * 7 + j * 3) % 5) / 5), "Metal", M, keep=True)
    for i in range(0, n, 2): a = TAU * i / n; p.tube([((rr(t) + .04) * math.cos(a), (rr(t) + .04) * math.sin(a), hz(t) + .02) for t in ts], .11, 3, B2, "Metal", M, r1=.08)      # nervures
    if k == 1: p.lathe([(rr(1.2) * .99, .7), (rr(1.2) * .99, .9)], n, BK, "Monolithe", M, cap=False)
    p.lathe([(rr(1.22) + .12, hz(1.22) - .05), (rr(1.22) + .12, hz(1.22) + .22), (rr(1.22) * .7, hz(1.22) + .34), (rr(1.22) * .6, hz(1.22) + .75), (0, hz(1.22) + .95)], 10, GO, "Metal", M, cap=False)
    for i in (0, 4, 7, 10):      # hublots
        a = TAU * (i + .5) / n; t = .30; q = Vector(((r * .985) * math.cos(a), (r * .985) * math.sin(a), hz(t) + .05)); m = M @ Matrix.Translation(q) @ Matrix.Rotation(a + pi / 2, 4, 'Z') @ Matrix.Rotation(-.30, 4, 'X'); p.ring(.40, .13, .30, 8, GO, "Metal", m); on = (i + k) % 3 == 0; (pl if on else p).add([(.37 * math.cos(TAU * u / 8), -.06, .37 * math.sin(TAU * u / 8)) for u in range(8)], [tuple(range(8))], (1., .74, .42) if on else BK, "Lampe" if on else "Monolithe", m, keep=True)
    L = r * .55; y0 = -r * .92      # sas
    p.box(0, y0 - L / 2, -.8, 2.5, L + .6, 3.15, P2_, "Metal", M=M, top=(.80, 1), bottom=False)
    for u in (.12, .62): p.box(0, y0 - L * u, -.8, 2.74, .22, 3.27, B2, "Monolithe", M=M, top=(.80, 1), bottom=False)
    f = y0 - L - .32; [p.box(s * 1.22, f, -.8, .46, .55, 3.35, B2, "Monolithe", M=M, top=(.8, .9), bottom=False) for s in (-1, 1)]; p.box(0, f, 2.5, 3.2, .70, .40, B2, "Monolithe", M=M, top=(.92, .8)); p.box(0, f - .02, 2.36, 2.9, .74, .12, GO, "Metal", M=M)
    p.box(0, f + .12, .02, 2.0, .16, 2.36, BK, "Metal", M=M); p.box(0, f + .02, .02, .05, .06, 2.34, GO, "Metal", M=M); p.ring(.52, .09, .08, 14, GO, "Metal", M @ T(0, f + .0, 1.28)); pl.box(0, f - .37, 2.62, .9, .06, .10, WH, "Lampe", M=M)
    for u in range(3): p.box(0, f - .55 - .42 * u, -.9, 2.3 + .2 * u, .46, .88 - .20 * u, (.58, .56, .62), "Monolithe", M=M, bottom=False)
    m = M @ T(-r * 1.02, -r * .72, 0); p.tube([(0, 0, -.8), (0, 0, r * 1.25)], .07, 5, GO, "Metal", m, r1=.035); p.lathe([(.06, 0), (.45, .14), (.70, .36), (.68, .38), (.42, .18), (0, .06)], 10, (.74, .72, .78), "Metal", m @ T(0, 0, r * 1.25, .8, .9), cap=False)
    for u in range(3): p.lathe([(.30, -.5), (.32, .0), (.32, 1.15), (.20, 1.38), (.07, 1.40), (.07, 1.52)], 8, ((.74, .72, .78), GO, (.74, .72, .78))[u], "Metal", M @ T(r * .92 + .15 * u, -r * .92 + .70 * u, 0))
    p.tube([(r * .95, -r * .75, .9), (r * .80, -r * .72, 1.15), (r * .62, -r * .70, .8)], .06, 5, BR, "Metal", M)
    vs = []; fs = []; na, nq = 9, 4      # remblai a l'arriere
    for i in range(na):
        a = pi * (.04 + .92 * i / (na - 1)); e = math.sin(a) ** .6
        for j, (q, z) in enumerate(((.93, r * .36 * e), (1.12, r * .33 * e), (1.38, r * .13 * e), (1.75, -.5))): X = M @ Vector((q * r * math.cos(a), q * r * math.sin(a), 0)); vs.append((X.x, X.y, (H(X.x, X.y) - .4) if j == nq - 1 else M.translation.z + z + .25 * mn.noise(X * .9)))
    for i in range(na - 1):
        for j in range(nq - 1): q = i * nq + j; fs.append((q, q + 1, q + nq + 1, q + nq))
    pb.add(vs, fs, (.63, .62, .66), "Regolithe", keep=True)
for k, (x, y, rz, r) in enumerate(((-14.5, -16, 2.45, 4.0), (13, -20, -2.62, 4.6), (-17.5, 11.5, 2.1, 4.2), (1.5, -30, 3.1, 5.2))): refuge(x, y, rz, r, k)
p.done(); pl.done(); pb.done(False)
# silhouettes figees, tournees vers la planete : des images plates (passants.py, planche S3_Figes), dessinees par Unity. Ici, une empty par personne : nom S3_Figure_numero_rangee
RANG = dict(down=0, up=1, shade=2, pray=3, reach=4, coeur=5, genoux=6, console=7); nf = 0
def figure(col, x, y, z, pose, dr=0.):
    global nf
    nf += 1; S.empty(f"Figure_{nf:02d}_{RANG[pose]}", col, (x, y, z), -math.atan2(.30, .86) + dr)      # +Y : le regard
def ash(p, x, y, h, pose, dz=0, dr=0): R.uniform(.90, 1.08); figure(ce, x, y, Z(x, y, .16) + dz, {6: 'genoux', 8: 'coeur', 11: 'coeur', 12: 'genoux'}.get(nf + 1, pose), dr)
p = None
for q in ((-1.7, 9.6, 1.74, 'down'), (-.95, 9.45, 1.16, 'reach', 0, .7), (1.7, 10.4, 1.80, 'shade'), (-5.6, 5.0, 1.70, 'up'), (5.7, 7.2, 1.66, 'pray'), (-7.4, 11.5, 1.76, 'down'), (4.2, 15.0, 1.75, 'shade'), (-3.8, 17.5, 1.70, 'down'), (7.8, 19.5, 1.78, 'up'), (-9.5, 24, 1.72, 'down'), (2.6, 25, 1.70, 'pray'), (-6.8, -9.5, 1.74, 'down'), (6.2, -11.8, 1.68, 'shade'), (-1.2, -14.5, 1.76, 'up')): ash(p, *q[:4], *(q[4:] or (-.015,)))

# ------------------------------------------------------------------ Z2 : salle de controle, rotonde eventree au pied de la machine
O = T(PX, PY, PZ); NW = 14; RW = 16.; am = lambda i: -pi / 2 + TAU * i / NW      # i = 0 au sud
Hw = {0: 13, 1: 13, 2: 13, 3: 12, 4: 10.5, 5: 6.5, 6: 1.8, 7: .9, 8: 1.6, 9: 5.5, 10: 11.5, 11: 12, 12: 4.2, 13: 7}
p = Part(S, "Palais_Socle", cp, uv=.25); p.lathe([(24, -7), (23, -1.0), (21.5, -1.0), (21.5, -.5), (20, -.5), (20, 0)], 28, P2_, "Pierre", O, cap=False); p.add([(q * math.cos(TAU * i / 28), q * math.sin(TAU * i / 28), 0) for q in (16.4, 20) for i in range(28)], [(i, 28 + i, 28 + (i + 1) % 28, (i + 1) % 28) for i in range(28)], P2_, "Pierre", O, keep=True)
p.box(0, -21.2, -5.5, 9.4, 4.4, 5.54, PA, "Pierre", M=O, bottom=False)      # palier puis volee de marches, sans face commune avec les gradins
for i in range(11): p.box(0, -23.8 - i * .8, -7.5, 9.4, .8, 7.5 - .30 * (i + 1), PA if i % 2 else P2_, "Pierre", M=O, bottom=False)
for s in (-1, 1): p.box(s * 5.15, -27.6, -7.5, .9, 8.9, 7.42 - 1.4, P2_, "Pierre", M=O, bottom=False); p.box(s * 5.15, -23.0, -7.5, 1.3, 1.3, 8.6, PA, "Pierre", M=O, bottom=False); p.box(s * 5.15, -23.0, 1.1, 1.55, 1.55, .25, B2, "Monolithe", M=O); p.box(s * 5.15, -32.2, -7.5, 1.3, 1.3, 6.9, PA, "Pierre", M=O, bottom=False); p.box(s * 5.15, -32.2, -.6, 1.55, 1.55, .25, B2, "Monolithe", M=O)
p.lathe([(13.7, -5.2), (13.7, .16), (15.98, .16)], 28, PA, "Pierre", O, cap=False, flip=True)      # stylobate continu : il porte colonnes et murs
p.done()
p = Part(S, "Palais_Murs", cp)
for i in range(NW):
    a0, a1 = am(i) - pi / NW, am(i) + pi / NW; h = Hw[i]; h0 = min(13, (h + Hw[(i - 1) % NW]) / 2 + (0 if h > 11 else R.uniform(-.6, .8))); h1 = min(13, (h + Hw[(i + 1) % NW]) / 2 + (0 if h > 11 else R.uniform(-.6, .8))); tp = [h0, h if h > 11 else h + R.uniform(-.9, .9), h1]; aa = [a0, (a0 + a1) / 2, a1]
    sub = 2 if h > 11 else 5; ip = lambda t: tp[0] + (tp[1] - tp[0]) * t * 2 if t < .5 else tp[1] + (tp[2] - tp[1]) * (t - .5) * 2
    for k in range(sub):      # assises en gradins la ou le mur est rompu
        b0, b1 = a0 + (a1 - a0) * k / sub, a0 + (a1 - a0) * (k + 1) / sub; t = ip((k + .5) / sub) if h <= 11 else 13; t = max(.6, round((t + R.uniform(-.7, .7)) / .8) * .8) if h <= 11 else t
        t += .013 * ((i * 5 + k) % 7); vs = [(q * math.cos(a), q * math.sin(a), z) for z in (-.3, t) for q, a in ((RW, b0), (RW + 1.1, b0), (RW + 1.1, b1), (RW, b1))]; p.add(vs, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], P2_, "Pierre", O, keep=True)
    if h > 11: p.lathe([(RW - .35, 11.2), (RW - .75, 12.2), (RW - .75, 13.16), (RW + 1.7, 13.16), (RW + 1.7, 12)], 2, PA, "Pierre", O, a0, a1, cap=False, flip=True); p.lathe([(RW - .06, 9.7), (RW - .06, 10.9)], 2, (.50, .46, .52), "Pierre_Gravee", O, a0, a1, cap=False, u=5, flip=True)
    p.lathe([(RW - .2, 0), (RW - .2, 1.0), (RW, 1.0)], 2, BK, "Monolithe", O, a0, a1, cap=False, flip=True)
    hc = min(Hw[i], Hw[(i + 1) % NW]); hc = 11.3 if hc > 10 else max(1.2, hc * R.uniform(.8, 1.3)); pm = O @ T((RW - .95) * math.cos(a1), (RW - .95) * math.sin(a1), 0, a1); p.box(0, 0, .10, 2.05, 2.05, .42, B2, "Monolithe", M=pm); p.box(0, 0, .52, 1.8, 1.8, .16, PA, "Pierre", M=pm); pr = [(.85, .68), (.85, .95), (.62, 1.2), (.52, hc)] + ([(.80, hc + .5), (.80, hc + .9)] if hc > 11 else []); p.lathe(pr, 8, PA, "Pierre", O @ T((RW - .95) * math.cos(a1), (RW - .95) * math.sin(a1), 0))
for i in range(NW):          # nervures de la coupole disparue
    if Hw[i] > 10 and Hw[(i + 1) % NW] > 10:
        a = am(i) + pi / NW; n = 5 if i % 2 else 3; p.tube([((RW - .3 - 12 * math.sin(t * 1.25) * t) * math.cos(a), (RW - .3 - 12 * math.sin(t * 1.25) * t) * math.sin(a), 12.8 + 8.4 * math.sin(t * 1.45)) for t in [k / 6 for k in range(n + 1)]], .42, 5, GO if i % 2 else BR, "Metal", O, r1=.26)
for i in (2, 5, 9, 12):      # contreforts exterieurs en fleche
    a = am(i) + pi / NW; m = O @ T(19.4 * math.cos(a), 19.4 * math.sin(a), 0, a); h = 27 if i in (2, 12) else (21 if i == 9 else 8.5); p.box(0, 0, -5, 2.4, 2.4, h, P2_, "Pierre", M=m, top=.6); p.box(0, 0, h - 5, 1.44, 1.44, 7 if h > 9 else 1.1, B2, "Monolithe", M=m, top=.03 if h > 9 else .5, ry=0 if h > 9 else .12)
p.done()
p = Part(S, "Palais_Porte", cp); m = O @ T(0, -15.75, 0, pi); p.box(0, 0, 0, 4.6, .7, 7.2, PA, "Pierre", M=m); p.box(0, -.28, 0, 3.4, .3, 6.2, BK, "Monolithe", M=m); p.box(0, -.45, 0, .07, .06, 6.2, GO, "Metal", M=m); p.ring(1.05, .20, .14, 20, GO, "Metal", m @ T(0, -.50, 3.5)); p.box(0, -.46, 1.3, 3.36, .06, .14, GO, "Metal", M=m)
# meme porte cote exterieur, en portail monumental visible depuis l'esplanade
m = O @ T(0, -16.7, 0); p.box(0, .1, 0, 5.4, .9, 9.2, BK, "Monolithe", M=m, bottom=False)
for s in (-1, 1): p.box(s * 3.35, -.35, 0, 1.5, 1.9, 10.4, PA, "Pierre", M=m, top=(.82, .85), bottom=False); p.box(s * 2.45, -.42, 0, .32, .5, 9.2, GO, "Metal", M=m); p.box(s * 1.2, -.40, .25, 2.0, .16, 8.5, (.34, .32, .41), "Monolithe", M=m)
p.box(0, -.45, 9.2, 8.6, 2.1, 1.5, PA, "Pierre", M=m, top=(.94, .9)); p.box(0, -.5, 10.7, 9.2, 2.4, .5, B2, "Monolithe", M=m); p.add([(-4.2, -1.4, 11.2), (4.2, -1.4, 11.2), (0, -1.4, 14.2), (-4.2, .2, 11.2), (4.2, .2, 11.2), (0, .2, 14.2)], [(0, 1, 2), (5, 4, 3), (1, 4, 5, 2), (0, 2, 5, 3)], P2_, "Pierre", m)
p.box(0, -.46, .25, .12, .10, 8.5, GO, "Metal", M=m); p.ring(1.65, .34, .24, 24, GO, "Metal", m @ T(0, -.56, 5.0)); [p.box(0, -.52, z, 4.4, .08, .22, GO, "Metal", M=m) for z in (1.9, 8.0)]; p.done()
p = Part(S, "Palais_Porte_Lueurs", cp); [p.box(s * 3.35, -1.32, 2.2, .24, .14, 4.6, (1., .78, .48), "Lampe", M=m) for s in (-1, 1)]; p.ring(1.38, .10, .10, 24, VIO, "Tech_Violet", m @ T(0, -.62, 5.0)); p.done()
p = Part(S, "Palais_Reliefs", cp)
for k, i in enumerate((3, 2, 11, 10)):     # la chute, en quatre tableaux
    a = am(i); m = O @ T((RW - 1.0) * math.cos(a), (RW - 1.0) * math.sin(a), 0, a - pi / 2); q = (0, 1, 2, 3)[k]; p.box(0, .28, 1.7, 5.0, .5, 6.2, (.40, .38, .44), "Pierre", M=m); p.quad(m @ T(0, 0, 1.95), 4.55, 5.68, (q * .25, .1875, q * .25 + .25, .5), "Details")
p.done()
# sol : ile centrale fissuree, dalles exterieures affaissees, faille
p = Part(S, "Salle_Sol", cp, uv=.25); IS = [(-5.2, -8.7), (-2.0, -9.3), (1.6, -8.9), (5.0, -8.8), (4.7, -5.6), (5.3, -3.0), (4.6, -.8), (5.1, 1.8), (4.5, 4.4), (5.2, 6.6), (4.4, 8.6), (1.4, 8.2), (-1.0, 9.0), (-3.6, 8.3), (-5.2, 8.8), (-4.8, 5.4), (-5.4, 2.6), (-4.7, .4), (-5.3, -2.6), (-4.8, -5.8)]
p.dalle(IS, .004, 1.3, (.52, .50, .56), "Monolithe", O, .45, random.Random(8)); n = 22
for i in range(n):
    a0, a1 = TAU * i / n + .015, TAU * (i + 1) / n - .015; a = (a0 + a1) / 2; ri = max(9.9, 0) + r2.uniform(-.2, .9); rm = ri + r2.uniform(1.8, 2.6)
    if abs(math.cos(a)) > .80: ri -= 2.6; rm -= 1.6
    for r0, r1, k in ((ri, rm - .06, 1), (rm, 13.55, .35)):
        if k == 1 and r2.random() < .25: continue
        q = [(r0 * math.cos(a0), r0 * math.sin(a0)), (r1 * math.cos(a0), r1 * math.sin(a0)), (r1 * math.cos(a1), r1 * math.sin(a1)), (r0 * math.cos(a1), r0 * math.sin(a1))]; c = (sum(v[0] for v in q) / 4, sum(v[1] for v in q) / 4); m = O @ T(c[0], c[1], -k * r2.uniform(.0, .5) - .02, 0, k * r2.uniform(-.12, .12), k * r2.uniform(-.12, .12)) @ T(-c[0], -c[1], 0); p.slab(q, -.7, .7, mul((.44, .42, .48), r2.uniform(.85, 1.1)), "Monolithe", m); zb = (m.translation if False else m @ Vector((c[0], c[1], 0))).z - PZ - .66; p.box(c[0], c[1], -5.2, .95, .95, zb + 5.2, B2, "Monolithe", M=O, rz=a, top=.72, bottom=False)      # pile : aucune dalle ne tient en l'air
p.add([(15.6 * math.cos(TAU * i / 20), 15.6 * math.sin(TAU * i / 20), -5.2) for i in range(20)], [tuple(range(20))], (.16, .12, .24), "Monolithe", O, keep=True); p.done()
p = Part(S, "Faille_Lueur", cp); p.add([(9.2 * math.cos(TAU * i / 26) * (1 + .1 * (i % 3)) * .82, 11.0 * math.sin(TAU * i / 26) * (1 - .06 * (i % 2)), -5.0) for i in range(26)] + [(7.6 * math.cos(TAU * i / 26) * (1 + .08 * (i % 2)) * .82, 10.0 * math.sin(TAU * i / 26), -5.0) for i in range(26)], [(26 + i, i, (i + 1) % 26, 26 + (i + 1) % 26) for i in range(26)], (.42, .18, .85), "Tech_Violet", O, keep=True); p.done(False)
p = Part(S, "Salle_Medaillon", cq); p.disc(O @ T(0, 0, .012), 3.5, (.25, .75, .2485), "Details"); p.done(False)

p = Part(S, "Salle_Consoles", cq); p.bev = .010; m0 = O @ T(1.9, 5.7, 0)
for k in (-1, 0, 1):
    m = m0 @ T(1.35 * math.sin(k * .62), 1.35 * (math.cos(k * .62) - 1), 0, -k * .62); p.box(0, .1, 0, .98, .55, .82, BK, "Monolithe", M=m, top=(1, .8)); D = m @ T(0, -.02, .82, 0, .30); p.box(0, 0, 0, 1.0, .74, .06, B2, "Monolithe", M=D); p.box(0, -.38, 0, 1.0, .03, .08, GO, "Metal", M=D)
    for u in range(4): p.box(-.33 + .22 * u, -.18, .06, .10, .07, .035, GO if (u + k) % 3 else (.60, .58, .66), "Metal", M=D)
    p.box(0, .33, .60, .34, .09, .50, B2, "Monolithe", M=m); e = m @ T(0, .34, .98, 0, -.14); p.box(0, .04, 0, .92, .07, .84, BK, "Monolithe", M=e); u, v = ((.5, .75), (.75, .75), (.5, .5))[k + 1]; p.quad(e @ T(0, -.002, .04), .78, .76, (u, v, u + .25, v + .25), "Ecrans")
p.done()
# grand planetaire : leur systeme a deux soleils ; chaque orbite est un objet a part, pivot au centre, a faire tourner dans Unity (axe Z local)
OC = O @ Vector((-8.0, -6.1, 0)); m = T(OC.x, OC.y, OC.z); HZ_ = 3.55; ctr = Vector((OC.x, OC.y, OC.z + HZ_)); TL = Matrix.Rotation(math.radians(27), 4, Vector((-.6, .8, 0))); TC = Matrix.Translation(ctr) @ TL      # plateau incline vers le joueur
p = Part(S, "Planetaire_Socle", cq, uv=.4); p.lathe([(2.5, -5.2), (2.3, -.9), (2.3, -.55), (1.7, -.55), (1.7, -.15), (1.15, -.15), (.75, .35), (.42, 1.5), (.62, 1.9), (.62, 2.02), (.16, 2.12), (.13, HZ_ - .5)], 14, BK, "Monolithe", m); p.lathe([(2.34, -.80), (2.34, -.66), (2.28, -.62)], 14, GO, "Metal", m, cap=False); p.lathe([(.66, 1.86), (.66, 2.0), (.6, 2.04)], 14, GO, "Metal", m, cap=False)
p.ring(4.4, .09, .09, 40, GO, "Metal", TC @ T(0, 0, 0, 0, pi / 2))
for i in range(4): a = TAU * i / 4 + .5; p.tube([(1.3 * math.cos(a), 1.3 * math.sin(a), -.4), (3.5 * math.cos(a), 3.5 * math.sin(a), .3), tuple(m.inverted() @ (TC @ Vector((4.4 * math.cos(a), 4.4 * math.sin(a), 0))))], .085, 6, BR, "Metal", m, r1=.05)
p.done()
def sph(p, M, r, col, seed=1, sub=2, amp=.0, mat="Metal"): p.rock(0, 0, 0, r, r, r, col, mat, seed, sub=sub, M=M, amp=amp)
p = Part(S, "Planetaire_Soleils", cq); sph(p, TC @ T(-.10, 0, 0), .42, (1., .86, .56), mat="Lampe"); sph(p, TC @ T(.62, 0, .05), .15, (.72, .50, 1.), mat="Tech_Violet"); pivot(p.done(), ctr)
def orbit(k, R0, tilt, az0, body, seg=40):
    """anneau d'orbite, bras et astre ; local : astre sur +X"""
    p = Part(S, f"Planetaire_Orbite_{k}", cq); b = Matrix.Rotation(az0, 4, 'Z'); p.ring(R0, .028, .045, seg, GO, "Metal", b @ T(0, 0, 0, 0, pi / 2)); p.tube([(.5, 0, -.20 - .05 * k), (R0 * .6, 0, -.22 - .05 * k), (R0, 0, -.16), (R0, 0, 0)], .022, 4, BR, "Metal", b); body(p, b @ T(R0, 0, 0, s=1.4)); o = p.done(); o.location = ctr; o.rotation_euler = (TL @ Matrix.Rotation(tilt, 4, 'X')).to_euler()
def b1(p, M): sph(p, M, .10, (.62, .34, .24), 3, 1, .1)                                   # monde brule
def b2(p, M): sph(p, M @ T(0, 0, .1), .13, (.80, .70, .52), 4, 1); sph(p, M @ T(.0, .24, -.04), .09, (.56, .50, .62), 5, 1)      # planetes jumelles
def b3(p, M):                                                                              # monde d'origine, sa lune et la machine
    p.rock(0, 0, 0, .25, .25, .25, lambda c, n: (.54, .50, .36) if mn.noise(c * 5.1) > .12 else (.26, .46, .66), "Metal", 3, sub=2, M=M, amp=0); p.ring(.47, .016, .02, 20, GO, "Metal", M @ T(0, 0, 0, .4, pi / 2 + .3)); q = M @ T(0, 0, 0, .4, pi / 2 + .3) @ T(.47, 0, 0); sph(p, q, .085, (.74, .72, .76), 4, 1, .06); p.ring(.15, .022, .03, 14, BK, "Metal", q, .5, 5.2)
def b4(p, M): sph(p, M, .09, (.44, .30, .30), 8, 1, .25); p.ring(.17, .018, .02, 5, BR, "Metal", M @ T(0, 0, 0, .3, 1.2), .3, 1.8); p.ring(.17, .018, .02, 5, BR, "Metal", M @ T(0, 0, 0, .3, 1.2), 2.4, 4.4)      # monde mort, premiere machine
def b5(p, M):                                                                              # geante annelee
    B5 = ((.40, .32, .50), (.80, .66, .62), (.62, .47, .54), (.90, .76, .60), (.58, .42, .50), (.84, .68, .52), (.66, .50, .54), (.40, .30, .46)); p.lathe([(.40 * math.sin(pi * u / 8), -.40 * math.cos(pi * u / 8)) if 0 < u < 8 else (0, -.40 if u == 0 else .40) for u in range(9)], 16, GO, "Metal", M @ T(0, 0, 0, .3, .30), cap=False, cols=B5)
    q = M @ T(0, 0, 0, .3, .42); [p.add([(r * math.cos(TAU * i / 24), r * math.sin(TAU * i / 24), z) for r in (r0, r1) for i in range(24)], [(i, 24 + i, 24 + (i + 1) % 24, (i + 1) % 24)[::d] for i in range(24)], c, "Metal", q, keep=True) for r0, r1, c in ((.54, .68, (.86, .72, .52)), (.71, .86, (.62, .50, .56))) for z, d in ((.006, 1), (-.006, -1))]; [sph(p, M @ T(1.02 * math.cos(a), 1.02 * math.sin(a), .1), .05, (.72, .70, .74), 6, 1) for a in (1.2, 3.4)]
for k, (R0, ti, az0, bd_) in enumerate(((1.15, .10, .6, b1), (1.70, -.07, 2.5, b2), (2.45, .05, .15, b3), (3.05, -.16, 4.4, b4), (3.75, .04, 1.55, b5))): orbit(k + 1, R0, ti, az0, bd_)

# traces des derniers travaux : sieges renverses, tablettes, livres, casier de cristaux
p = Part(S, "Salle_Desordre", cq, uv=.6); p.bev = .010
def chair(m, ok): m = m if ok else m @ T(0, .2, .26, 0, pi / 2 - .06); p.box(0, 0, .42, .46, .44, .06, (.42, .26, .24), "Metal", M=m); p.box(0, .21, .48, .44, .05, .52, (.42, .26, .24), "Metal", M=m, top=.86); p.lathe([(.05, .08), (.05, .42)], 6, GO, "Metal", m, cap=False); p.box(0, 0, 0, .42, .42, .08, BK, "Monolithe", M=m, top=.5)
chair(O @ T(.35, 5.0, 0, 2.2), False); chair(O @ T(3.7, 5.2, 0, .5), True); chair(O @ T(-3.6, 2.2, 0, 1.1), False)
for i, (x, y) in enumerate(((.6, 4.1), (3.2, 3.6), (-2.9, 1.6), (-3.9, -.6), (3.6, -1.5), (1.2, 7.4), (-3.4, -4.0))): p.box(x, y, .002, .30, .22, .03, B2, "Monolithe", M=O, rz=i * 1.7); p.box(x, y, .032, .25, .17, .006, ((.50, .36, .74), (.40, .38, .46))[i % 2], "Metal", M=O, rz=i * 1.7)
m = O @ T(-3.95, .75, 0, pi / 2); p.box(0, 0, 0, 1.5, .62, .72, B2, "Monolithe", M=m, top=.96); p.box(0, 0, .72, 1.56, .68, .05, GO, "Metal", M=m); p.open_book(m @ T(-.35, -.02, .77, .2), .50, .34, (.30, .18, .34), "Pierre", (.75, 0, 1, .25), "Livre"); p.book(m @ T(.18, .10, .77, .4), .22, .30, .06, (.52, .24, .22), "Pierre"); p.book(m @ T(.20, .10, .83, .05), .20, .28, .05, (.26, .36, .44), "Pierre"); p.book(m @ T(.52, -.10, .77, 1.2), .20, .27, .07, (.60, .46, .28), "Pierre")
m = O @ T(4.35, -1.0, 0, -pi / 2); p.box(0, .15, 0, 1.55, .05, 1.7, BK, "Monolithe", M=m); [p.box(s * .8, 0, 0, .07, .38, 1.75, B2, "Monolithe", M=m) for s in (-1, 1)]; [p.box(0, 0, z, 1.53, .36, .05, B2, "Monolithe", M=m) for z in (.06, .62, 1.16, 1.70)]
for j, z in enumerate((.11, .67, 1.21)):
    for i in range(6):
        if (i * 3 + j) % 5 == 1: continue
        p.lathe([(.05, 0), (.075, .05), (.06, .30), (0, .38)], 5, ((.60, .48, .82), (.74, .72, .78), GO)[(i + j) % 3], "Metal", m @ T(-.62 + .25 * i, -.02, z), cap=False)
p.done()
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
for x, y, h, pose, dr in ((1.15, 4.75, 1.75, 'console', .15), (2.9, 4.55, 1.70, 'console', -.2), (-1.4, 7.0, 1.78, 'down', 0), (-4.3, -7.9, 1.66, 'genoux', 2.4)): R.uniform(.90, 1.08); figure(cq, PX + x, PY + y, PZ, pose, dr)
p = Part(S, "Appliques", cq)
for i in (0, 2, 3, 10, 11, 13): a = am(i) + pi / NW if i not in (13,) else am(13) - pi / NW; m = O @ T((RW - 1.35) * math.cos(a), (RW - 1.35) * math.sin(a), 3.6, a - pi / 2); p.lathe([(0, -.55), (.16, -.2), (.16, .2), (0, .55)], 6, (1., .80, .52), "Lampe", m, cap=False)
p.done()

# ------------------------------------------------------------------ teleporteurs, lumieres, jeu
o = S.from_s1(["S1_TP_Mineur_Parvis_Pierre", "S1_TP_Mineur_Parvis_Lueur", "S1_TP_Majeur_Scene2_Pierre", "S1_TP_Majeur_Scene2_Lueur"], {"S1_Pierre": "Pierre", "S1_Pierre_Gravee": "Pierre_Gravee", "S1_Metal": "Metal", "S1_Tech_Violet": "Tech_Violet"})
P1 = (-2.5, 5.6, 0); P2 = (PX + 2.5, PY - 5.6, PZ); P3 = (PX - 2.4, PY + 4.9, PZ)
TT = {"Pierre": ((.20, .19, .25), (.52, .50, .60)), "Pierre_Gravee": ((.24, .22, .30), (.60, .57, .68)), "Metal": ((.52, .36, .16), (.90, .68, .34))}; [teinter(q, TT) for n, q in o.items() if n.endswith("Pierre")]      # pierre sombre et or, comme la machine
for k in ("Pierre", "Lueur"): S.place(o["S1_TP_Mineur_Parvis_" + k], "TP_Mineur_Esplanade_" + k, ct1, P1); S.place(o["S1_TP_Mineur_Parvis_" + k], "TP_Mineur_Salle_" + k, ct2, P2, pi); S.place(o["S1_TP_Majeur_Scene2_" + k], "TP_Majeur_Scene4_" + k, ct2, P3)
p = Part(S, "Dalle_Arrivee", ce); p.lathe([(1.0, 0), (1.0, .03), (.86, .04), (0, .04)], 20, (.60, .57, .62), "Pierre", T(2.3, -4.9, 0), cap=False); p.ring(.78, .05, .012, 28, GO, "Metal", T(2.3, -4.9, .041, 0, pi / 2)); p.done()
S.world(os.path.join(DIR, "360", "S3_ciel_360_v3.jpg"), (.34, .31, .52), .62); S.light("Soleil_TempsReel", C0, 'SUN', (-60, 40, 80), 4.2, (1, .95, .90), .006, to=tuple(Vector((-60, 40, 80)) - sun))
S.light("Machine_Precalcule", C0, 'POINT', (0, MY - 20, MZ), 90000, (.42, .20, 1), 8, False); S.light("Pupitre_Precalcule", cl1, 'POINT', (2.9, 1.5, 1.5), 9, (.55, .35, 1), .3, False); S.light("TP_Esplanade_Precalcule", cl1, 'POINT', (-2.5, 5.3, .7), 16, (.32, .11, 1), .4, False); S.light("Planete_Rebond_Precalcule", cl1, 'AREA', (6, 22, 16), 1500, (.45, .55, 1), 10, False, to=(0, 0, 0))
S.light("Salle_Nord_Precalcule", cl2, 'AREA', (PX + 4, PY + 19, PZ + 11), 2000, (.72, .70, 1), 10, False, to=(PX, PY - 2, PZ)); S.light("Consoles_Precalcule", cl2, 'POINT', (PX + 1.9, PY + 4.9, PZ + 1.7), 14, (.55, .35, 1), .4, False); S.light("TP_Majeur_Precalcule", cl2, 'POINT', (PX - 2.4, PY + 4.3, PZ + 1.6), 40, (.32, .11, 1), .5, False); S.light("TP_Salle_Precalcule", cl2, 'POINT', (PX + 2.5, PY - 5.4, PZ + .7), 14, (.32, .11, 1), .4, False); S.light("Faille_Precalcule", cl2, 'AREA', (PX, PY, PZ - 4), 180, (.42, .16, 1), 14, False, to=(PX, PY, PZ + 10))
for k, i in enumerate((2, 10, 0)): a = am(i) + pi / NW; S.light(f"Applique_{k + 1}_Precalcule", cl2, 'POINT', (PX + 13.6 * math.cos(a), PY + 13.6 * math.sin(a), PZ + 3.6), 260, (1, .62, .32), .4)
S.zone("Z1", "Esplanade", cg1, (0, 0, 0), 0); S.zone("Z2", "Salle", cg2, (PX, PY, PZ), pi)
S.empty("Arrivee_Scene2", cg1, (2.3, -4.9, 0), 0, 'CIRCLE', .9); S.empty("Declencheur_TP_Esplanade", cg1, P1, 0, 'CIRCLE', .9); S.empty("Arrivee_Salle", cg2, P2, pi, 'CIRCLE', .9); S.empty("Declencheur_TP_Sortie_Scene4", cg2, P3, 0, 'CIRCLE', .9)
S.cam("1_Arrivee", (2.3, -5.4, 1.7), (.2, 20, 5.2)); S.cam("2_Esplanade", (.4, 2.4, 1.7), (2.5, 30, 10.5)); S.cam("3_Est", (-2.4, -1.4, 1.7), (9, -.5, 1.7)); S.cam("4_Ouest", (.6, .2, 1.7), (-9, 1.8, 1.9)); S.cam("5_Sud", (-.6, 6.4, 1.7), (.6, -30, 4)); S.cam("11_Astromobile", (-3.6, -1.9, 1.7), (-7.1, .8, .7), 20); S.cam("12_Refuges", (-3.2, -5.2, 1.7), (-13.5, -13.5, 2.2), 20); S.cam("13_Camp", (-1.6, .2, 1.7), (-3.9, 4.2, .9), 18)
S.cam("6_Salle_Arrivee", (PX + 2.3, PY - 6.0, PZ + 1.7), (PX - .4, PY + 14, PZ + 6.0)); S.cam("7_Salle_Consoles", (PX + 1.2, PY + 2.2, PZ + 1.7), (PX + 2.0, PY + 6.4, PZ + 1.55), 18); S.cam("8_Salle_Est", (PX - 3.2, PY + .5, PZ + 1.7), (PX + 14, PY - 3.4, PZ + 4)); S.cam("9_Salle_Ouest", (PX + 3.2, PY + .2, PZ + 1.7), (PX - 14, PY - 4.2, PZ + 4)); S.cam("14_Planetaire", (PX - .8, PY + .6, PZ + 1.7), (PX - 8.0, PY - 6.6, PZ + 2.6), 16); S.cam("15_Piliers", (PX - 1.6, PY - 1.0, PZ + 1.7), (PX - 13, PY + 3, PZ + .4), 20); S.cam("16_Portail", (PX + 7, PY - 46, PZ + 2.0), (PX, PY - 18, PZ + 5), 22); S.cam("10_Salle_Sud", (PX - .4, PY + 5.4, PZ + 1.7), (PX, PY - 16, PZ + 4.2))
# ------------------------------------------------------------------ fusion des objets fixes (planetaire et rai a part : ils bougent)
S.merge("Esplanade_Fixe", ["Esplanade", "Teleporteur_Esplanade"], zone=1); S.merge("Salle_Fixe", ["Decor_Salle", "Teleporteurs_Salle"], skip=("Planetaire_Orbite", "Planetaire_Soleils"), zone=2); S.merge("Palais_Fixe", ["Palais"])
for o in S.cols["S3_Decor_Salle"].objects: o["zone"] = 2
S.merge("Lune_Secteur", ["Terrain", "Machine_Anneau", "Obelisques"], skip=("Machine_Rai",), key=lambda q: "_Nord" if q.y > 60 else "_Sud")
S.finish(os.path.join(DIR, "lune_v6.blend"))
