# Scene 2 : Amaurot. blender -b -P scene2.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
S = Scene("S2", "S2_Amaurot"); DIR = os.path.join(ROOT, "amaurot_scene-2"); R = random.Random(21)
S.mat("Pierre", "S1_Pierre.png", "S1_Pierre_N.png"); S.mat("Pierre_Gravee", "S1_Pierre_Gravee.png", "S1_Pierre_Gravee_N.png"); S.mat("Metal", "S1_Metal.png", "S1_Metal_N.png", .42, .45, .5)
S.mat("Bois", "S1_Bois.png", "S1_Bois_N.png", .7); S.mat("Facade", "S2_Facade.png", "S2_Facade_N.png", .8, emis="S2_Facade_E.png", estr=.95); S.mat("Dallage", "S2_Dallage.png", "S2_Dallage_N.png", .72)
S.mat("Details", "S2_Details.png", tint=False, rough=.85); S.mat("Tech_Violet", glow=1.35); S.mat("Lampe", glow=1.5); S.mat("Rai_Lumiere", blend=(1, .78, .45), estr=1.1)
e = S.mat("Eau", None, "S1_Eau_N.png", .06, nstr=.22)
G = -60.; CX, CY = 0., 150.
IV = (.90, .82, .70); SA = (.84, .72, .57); RO = (.80, .64, .57); TE = (.62, .50, .44); CU = (.34, .55, .50); BR = (.40, .31, .24); OR = (.80, .60, .32); DK = (.30, .27, .31); HZ = (.74, .60, .59); LA = (1., .70, .34); BO = (.46, .30, .19)
Z1 = S.col("Z1_Balcon"); cp = S.col("Piece", "Z1_Balcon"); cb = S.col("Balcon", "Z1_Balcon"); cl1 = S.col("Lumieres_Balcon", "Z1_Balcon"); ct1 = S.col("Teleporteur_Balcon", "Z1_Balcon"); cg1 = S.col("Gameplay_Z1", "Z1_Balcon")
CV = S.col("Ville"); cv = S.col("Batiments", "Ville"); cm = S.col("Monument_Anneau", "Ville"); cs = S.col("Sol_Canal", "Ville")
Z2 = S.col("Z2_Place"); cq = S.col("Decor_Place", "Z2_Place"); cl2 = S.col("Lumieres_Place", "Z2_Place"); ct2 = S.col("Teleporteurs_Place", "Z2_Place"); cg2 = S.col("Gameplay_Z2", "Z2_Place"); S.col("Gameplay")

# ------------------------------------------------------------------ plan de la ville
AV = [pi / 2, -pi / 2, math.atan2(-.35, -.8), math.radians(22), math.radians(158), math.radians(-28)]
def city():
    out = []
    for r, n, w, lod in ((56, 13, 20, 3), (92, 19, 23, 2), (136, 25, 26, 2), (186, 31, 28, 1), (246, 35, 32, 1), (318, 37, 38, 1), (400, 38, 44, 1), (500, 40, 50, 1)):
        for i in range(n):
            a = TAU * (i + .5 * (n % 2)) / n + R.uniform(-.02, .02); rr = r + (R.uniform(-4, 4) if lod < 3 else 0); x, y = CX + rr * math.cos(a), CY + rr * math.sin(a); ww = w * R.uniform(.72, 1.); dd = w * R.uniform(.6, .85)
            if any(math.cos(a - b) > 0 and abs(math.sin(a - b)) * rr < ww / 2 + 6.5 for b in AV): continue
            if math.hypot(x, y) < 34 or (abs(x) < 46 and 200 < y < 292): continue
            d = math.hypot(x, y - 8); off = abs(math.atan2(x, y - 8)); h = R.uniform(26, 40) if lod == 3 else R.uniform(30, 78) * (1 + .2 * (r > 180))
            if lod == 3 and math.cos(a - AV[2]) > .8: h = min(h, 23)
            if off < .75: h = min(h, 16 + d * .20)
            elif off < 1.1: h = min(h, 34 + d * .22)
            if y < 0 and abs(x) < 60: h = min(h, 48)
            out.append((x, y, a + pi / 2, ww, dd, h, lod, r))
    return out
CITY = city()
def fac(b, M, w, d, z, h, col, top=1., roof=(.62, .52, .47)):
    """corps de facade : travees de 4 m, etages de 4,5 m alignes sur la texture"""
    nu, nd, nv = max(1, round(w / 4)) / 4, max(1, round(d / 4)) / 4, max(1, round(h / 4.5)) / 4; o = R.randint(0, 3) / 4; q = R.randint(0, 3) / 4; a, c = w / 2, d / 2
    vs = [(-a, -c, z), (a, -c, z), (a, c, z), (-a, c, z)]; vs += [(x * top, y * top, z + h) for x, y, _ in vs]; uv = []
    for k in range(4): n = nu if k % 2 == 0 else nd; uv.append([(o + k / 4, q), (o + k / 4 + n, q), (o + k / 4 + n, q + nv), (o + k / 4, q + nv)])
    b.add(vs, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], col, "Facade", M, uv, keep=True); b.add(vs[4:], [(0, 1, 2, 3)], roof, "Pierre", M, keep=True)
def tower(b, x, y, rz, w, d, h, lod, r):
    M = T(x, y, G, rz); t = min(.5, max(0, (r - 120) / 700)); tint = lambda c: lerp(c, HZ, t); c = tint(R.choice([IV, SA, RO, IV])); st = tint(lerp(IV, SA, .4)); rf = tint(R.choice([CU, TE, CU])); z = 0; k = 0
    if lod == 3:          # rez-de-chaussee a arcades
        n = max(3, round(w / 5.2)); u = w / n
        for i in range(n): b.wall_arch(u, 6.4, 1.1, u * .66, 5.2, st, "Pierre", M @ T(-w / 2 + (i + .5) * u, -d / 2 - 2.2, 0), n=6)
        b.box(0, -d / 2 - 1.1, 6.4, w + .8, 3.6, .7, st, "Pierre", M=M); b.box(0, -d / 2 + .1, 0, w, .2, 6.4, tint((.34, .28, .28)), "Pierre", M=M, bottom=False); 
        for i in range(n): b.box(-w / 2 + (i + .5) * u, -d / 2 - .05, 1.6, .7, .2, 1.5, LA, "Lampe", M=M, bottom=False)
        z = 0
    tiers = 1 if h < 22 else (2 if h < 40 or lod == 1 else 3); hs = [h] if tiers == 1 else ([h * .62, h * .38] if tiers == 2 else [h * .5, h * .3, h * .2])
    for i, q in enumerate(hs):
        s = (1, .74, .5)[i]; fac(b, M, w * s, d * s, z, q, c); z += q
        if lod >= 2: b.box(0, 0, z - .5, w * s + 1.1, d * s + 1.1, 1.1, st, "Pierre", M=M, bottom=False)
        if lod >= 2:      # contreforts elances aux angles
            for sx in (-1, 1):
                for sy in (-1, 1): b.box(sx * w * s / 2, sy * d * s / 2, z - q, 1.5, 1.5, q + 3.2, st, "Pierre", M=M, top=.55, bottom=False)
    s = (1, .74, .5)[tiers - 1]; kind = R.random()
    if kind < .4: b.lathe([(min(w, d) * s * .40, z), (min(w, d) * s * .36, z + 3), (min(w, d) * s * .22, z + 6), (0, z + 7.5)], 8 if lod > 1 else 6, rf, "Metal" if lod > 1 else "Pierre", M, cap=False)
    elif kind < .75: b.box(0, 0, z, w * s * .8, d * s * .8, 6 + R.random() * 5, rf, "Metal" if lod > 1 else "Pierre", M=M, top=(.35, .12), bottom=False)
    else: b.box(0, 0, z, w * s * .55, d * s * .55, 4, c, "Pierre", M=M, bottom=False); b.box(0, 0, z + 4, 1.2, 1.2, 12, rf, "Metal" if lod > 1 else "Pierre", M=M, top=.1, bottom=False)
near = Part(S, "Immeubles_Place", cv); mid = Part(S, "Immeubles_Proches", cv); far = Part(S, "Immeubles_Lointains", cv)
for c in CITY: tower({3: near, 2: mid, 1: far}[c[6]], *c)
near.done(); mid.done(); far.done()

# ------------------------------------------------------------------ sol, canal, ponts
p = Part(S, "Sol_Ville", cs, uv=.10); hz = lambda c, n: lerp((.70, .60, .53), (.64, .53, .55), min(1, math.hypot(c.x - CX, c.y - CY) / 420))
prev = [(CX + 40 * math.cos(TAU * i / 48), CY + 40 * math.sin(TAU * i / 48), G) for i in range(48)]
for r in (75, 130, 220, 380, 700, 1400):
    cur = [(CX + r * math.cos(TAU * i / 48), CY + r * math.sin(TAU * i / 48), G) for i in range(48)]; p.add(prev + cur, [(i, (i + 1) % 48, 48 + (i + 1) % 48, 48 + i)[::-1] for i in range(48)], hz, "Dallage", keep=True); prev = cur
p.done(False)
p = Part(S, "Place_Sol", cs, uv=.25); ci = lambda r, z, n=48: [(CX + r * math.cos(TAU * i / n), CY + r * math.sin(TAU * i / n), z) for i in range(n)]
p.add(ci(30, G), [tuple(range(48))], (.80, .69, .58), "Dallage", keep=True)
p.lathe([(29.9, -2.2), (29.9, .55), (30.7, .55), (30.7, -2.2)], 48, SA, "Pierre", T(CX, CY, G), cap=False, flip=True); p.lathe([(39.3, -2.2), (39.3, .55), (40.1, .55), (40.1, -.2)], 48, SA, "Pierre", T(CX, CY, G), cap=False, flip=True); p.done()
p = Part(S, "Canal_Eau", cs, uv=.22); p.add(ci(30.5, G - 1.0) + ci(39.5, G - 1.0), [(i, 48 + i, 48 + (i + 1) % 48, (i + 1) % 48) for i in range(48)], (.10, .20, .27), "Eau", keep=True); p.done(False)
p = Part(S, "Ponts_Canal", cs)
for a in AV:
    M = T(CX, CY, G, a - pi / 2) @ T(0, 35, 0); n = 8; pr = [(-7 + 14 * i / n, .12 + 1.5 * math.sin(pi * i / n)) for i in range(n + 1)]
    for i in range(n):
        (y0, z0), (y1, z1) = pr[i], pr[i + 1]; b0, b1 = [max(-1.6, z - .5 - 1.4 * (abs(y) / 7) ** 2) for y, z in (pr[i], pr[i + 1])]
        p.add([(-3.6, y0, z0), (3.6, y0, z0), (3.6, y1, z1), (-3.6, y1, z1), (-3.6, y0, b0), (3.6, y0, b0), (3.6, y1, b1), (-3.6, y1, b1)], [(0, 1, 2, 3), (4, 7, 6, 5), (1, 5, 6, 2), (0, 3, 7, 4)], IV, "Pierre", M, keep=True)
        for x in (-3.4, 3.4): p.add([(x - .2, y0, z0), (x + .2, y0, z0), (x + .2, y1, z1), (x - .2, y1, z1), (x - .2, y0, z0 + .9), (x + .2, y0, z0 + .9), (x + .2, y1, z1 + .9), (x - .2, y1, z1 + .9)], [(4, 5, 6, 7), (1, 2, 6, 5), (0, 4, 7, 3)], SA, "Pierre", M, keep=True)
    for x in (-3.4, 3.4):
        for y in (-7.2, 7.2): p.box(x, y, 0, .9, .9, 1.7, IV, "Pierre", M=M, top=.85); p.lathe([(.0, 1.75), (.24, 2.05), (.0, 2.5)], 6, LA, "Lampe", M @ T(x, y, 0), cap=False)
p.done()
# passerelles hautes, dans l'esprit des ponts d'origine
p = Part(S, "Passerelles_Hautes", cv)
for a, r, z, w in ((AV[3], 74, 22, 34), (AV[4], 74, 22, 34)):
    n = 10; y = 0; Q = T(CX + r * math.cos(a), CY + r * math.sin(a), 0, a - pi / 2)
    for i in range(n):
        x0, x1 = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n; f = lambda x: 7 * (1 - (2 * x / w) ** 2)
        for (a, c, d) in ((0, 1.0, 3.2),): p.add([(x0, y - d, G + z), (x1, y - d, G + z), (x1, y + d, G + z), (x0, y + d, G + z), (x0, y - d, G + z - 9 + f(x0)), (x1, y - d, G + z - 9 + f(x1)), (x1, y + d, G + z - 9 + f(x1)), (x0, y + d, G + z - 9 + f(x0))], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (3, 2, 6, 7)], IV, "Pierre", Q, keep=True)
    for s in (-1, 1): p.box(0, y + s * 3, G + z, w, .5, 1.2, SA, "Pierre", M=Q); p.box(s * (w / 2 + 1), y, G, 5, 7, z + 6, IV, "Pierre", top=.8, M=Q)
p.done()

# ------------------------------------------------------------------ le grand anneau, entier
MY = 246; RZ = G + 101; RR = 41
p = Part(S, "Capitole", cm, uv=.25); M = T(0, MY, G)
for r, z, h, c in ((40, 0, 3, SA), (37, 3, 3, SA)): p.lathe([(r, z), (r, z + h)], 16, c, "Pierre", M, phase=pi / 16)
for (r, z, h) in ((31, 6, 20), (23, 26, 14)):
    n = 16
    for i in range(n):
        a0, a1 = TAU * (i - .5) / n, TAU * (i + .5) / n; P = [(r * math.cos(a), r * math.sin(a)) for a in (a0, a1)]; L = r * TAU / n; nu = max(1, round(L / 4)) / 4; nv = round(h / 4.5) / 4; o = (i % 4) / 4
        p.add([(*P[0], z), (*P[1], z), (*P[1], z + h), (*P[0], z + h)], [(0, 1, 2, 3)], IV, "Facade", M, [[(o, 0), (o + nu, 0), (o + nu, nv), (o, nv)]], keep=True); p.lathe([(1.0, z), (.8, z + h + 1)], 6, SA, "Pierre", M @ T(*P[0], 0), cap=False)
    p.lathe([(r + 1.6, z + h), (r + 1.6, z + h + 1.6), (r - 7, z + h + 2)], n, SA, "Pierre", M, phase=pi / n)
p.lathe([(17, 42), (15, 48), (8, 53), (5, 60), (5, 61)], 16, CU, "Metal", M); p.box(0, -36, 0, 18, 16, 6, SA, "Pierre", M=M, top=(1, .3))
p.done()
p = Part(S, "Grand_Anneau", cm, uv=.12); M = T(0, MY, RZ); p.ring(RR, 7, 6, 48, None, "Pierre_Gravee", M, u=24, cols=[IV, IV, lerp(IV, SA, .5)])
for i in range(12): p.ring(RR, 8.2, 7.2, 1, OR, "Metal", M, a0=TAU * i / 12 - .028, a1=TAU * i / 12 + .028)
for s in (-1, 1):     # pylones en corne
    p.tube([(s * 20, 0, -66), (s * 31, 0, -50), (s * 40, 0, -28), (s * 45.5, 0, -2), (s * 45, 0, 24), (s * 38, 0, 48), (s * 27, 0, 66)], 3.6, 7, CU, "Metal", M, r1=.35)
p.lathe([(4.6, -41), (3.6, -38)], 10, OR, "Metal", M); p.done()
p = Part(S, "Grand_Anneau_Lueur", cm); p.ring(RR - 3.62, .35, 1.3, 48, VIO, "Tech_Violet", M); p.done()

# ------------------------------------------------------------------ Z1 : cabinet de l'ingenieur
WA = (.96, .80, .60)
p = Part(S, "Piece_Murs", cp); p.box(0, -10.1, -.3, 14.4, .7, 7.1, WA, "Pierre")
p.box(6.85, -4.6, -.3, .7, 10.4, 7.1, WA, "Pierre")
for i in range(3): p.wall_arch(13.0 / 3 + .02, 6.8, .8, 3.2, 5.5, IV, "Pierre", T((i - 1) * 13.0 / 3, .6, 0), n=10, z0=-.2)
for y, w in ((-7.9, 3.7), (-4.55, 3.0), (-1.45, 3.2)): p.wall_arch(w, 6.8, .7, 1.7, 5.0, WA, "Pierre", T(-6.85, y, 0, pi / 2), n=8, z0=-.3)
for y in (-7.9, -4.55, -1.45): p.box(-6.85, y, -.3, .8, 1.7, 1.2, WA, "Pierre")
for x in (-13 / 6, 13 / 6, -6.6, 6.6):       # colonnes engagees de la baie
    p.lathe([(.42, 0), (.42, .3), (.30, .42), (.27, 4.0), (.40, 4.3), (.40, 4.5)], 10, IV, "Pierre", T(x, .05, 0)); p.lathe([(.42, 0), (.42, .3), (.30, .42), (.27, 4.0), (.40, 4.3), (.40, 4.5)], 10, IV, "Pierre", T(x, 1.15, 0))
p.done()
p = Part(S, "Piece_Sol_Plafond", cp); p.box(0, -4.6, -.35, 13.4, 10.6, .35, (.50, .35, .24), "Bois", bottom=False); p.add([(-6.6, -9.9, 6.5), (6.6, -9.9, 6.5), (6.6, 1, 6.5), (-6.6, 1, 6.5)], [(3, 2, 1, 0)], (.52, .38, .28), "Bois", keep=True)
for y in (-8.4, -6, -3.6, -1.2): p.box(0, y, 6.05, 13.2, .34, .5, BO, "Bois")
for x in (-3.4, 3.4): p.box(x, -4.6, 6.15, .3, 10.4, .4, BO, "Bois")
p.box(0, -9.7, 0, 13, .12, .5, BO, "Bois"); p.box(6.45, -4.6, 0, .12, 10, .5, BO, "Bois"); p.done()
def shelf(p, x, y, rz, w, h, rows, seed):
    M = T(x, y, 0, rz); g = random.Random(seed)
    for a in (-w / 2, w / 2): p.box(a, 0, 0, .09, .46, h, BO, "Bois", M=M)
    p.box(0, .20, 0, w, .06, h, mul(BO, .7), "Bois", M=M); p.box(0, 0, h, w + .25, .58, .12, BO, "Bois", M=M); p.box(0, 0, 0, w, .46, .22, BO, "Bois", M=M)
    H = (h - .22) / rows
    for i in range(rows):
        z = .22 + i * H; p.box(0, 0, z, w, .42, .05, BO, "Bois", M=M); bw = w * g.uniform(.62, .94); u0 = g.uniform(0, .22); u1 = min(.5, u0 + .5 * bw / 2.1); bh = H * .80; x0 = -w / 2 + .06; s = g.random() < .3; x0 = w / 2 - .06 - bw if s else x0
        p.quad(M @ T(x0 + bw / 2, -.13, z + .05), bw, bh, (u0, 0, u1, .178), "Details"); p.box(x0 + bw / 2, .03, z + .05, bw, .3, bh * .86, (.34, .24, .20), "Bois", M=M, bottom=False)
p = Part(S, "Bibliotheques", cp); shelf(p, -4.3, -9.45, pi, 3.4, 4.2, 6, 1); shelf(p, 4.5, -9.45, pi, 3.4, 4.2, 6, 2); shelf(p, 6.2, -6.2, pi / 2 * -1, 3.6, 4.2, 6, 3); shelf(p, 6.2, -2.2, -pi / 2, 3.2, 3.4, 5, 4)
p.tube([(5.55, -5.0, .02), (5.95, -5.0, 4.1)], .035, 5, OR, "Metal"); p.tube([(5.55, -5.5, .02), (5.95, -5.5, 4.1)], .035, 5, OR, "Metal")
for i in range(9): z = .4 + i * .42; p.box(5.55 + .4 * z / 4.1, -5.25, z, .07, .5, .035, BO, "Bois")
p.done()
p = Part(S, "Porte_Piece", cp); M = T(0, -9.75, 0, pi)
p.box(0, 0, 0, 2.7, .3, 3.9, SA, "Pierre", M=M); p.box(0, -.12, 0, 2.1, .16, 3.4, (.40, .26, .17), "Bois", M=M); p.box(0, -.21, 0, .05, .04, 3.4, OR, "Metal", M=M)
for z in (.5, 1.7, 2.9): p.box(0, -.21, z, 2.1, .05, .10, OR, "Metal", M=M)
p.ring(.34, .07, .08, 16, OR, "Metal", M @ T(0, -.24, 2.25)); p.quad(M @ T(-2.25, -.03, .8), .85, 1.7, (.5, 0, .75, .5), "Details"); p.quad(M @ T(2.25, -.03, .8), .85, 1.7, (.5, 0, .75, .5), "Details"); p.done()

# maquette de la ville : le vrai plan, au 1/245
K = 1 / 245.; MX, MYY = 1.55, -2.7; p = Part(S, "Maquette_Table", cp); M = T(MX, MYY, 0)
p.lathe([(.52, 0), (.56, .08), (.30, .18), (.22, .50), (.40, .74), (1.26, .80), (1.30, .84), (1.30, .92), (1.24, .92)], 24, BO, "Bois", M, cap=False); p.lathe([(1.305, .85), (1.325, .85), (1.325, .90), (1.305, .90)], 24, OR, "Metal", M, cap=False)
nd = 40; p.add([(1.25 * math.cos(TAU * i / nd), 1.25 * math.sin(TAU * i / nd), .915) for i in range(nd)], [tuple(range(nd))], (1, 1, 1), "Details", M, [[(.25 + .243 * math.cos(TAU * i / nd), .75 + .243 * math.sin(TAU * i / nd)) for i in range(nd)]], keep=True); p.done()
p = Part(S, "Maquette_Ville", cp); M = T(MX, MYY, .917)
for x, y, rz, w, d, h, lod, r in CITY:
    if r < 280:
        a, q = (x - CX) * K, (y - CY) * K; c = [IV, SA, RO][int(x * 7 + y) % 3]; hh = h * K; p.box(a, q, 0, w * K, d * K, hh * .65, c, "Pierre", rz, M=M, bottom=False); p.box(a, q, hh * .65, w * K * .66, d * K * .66, hh * .45, c, "Pierre", rz, M=M, top=.8, bottom=False)
p.box(0, -150 * K, 0, .075, .085, 82 * K, OR, "Metal", M=M, bottom=False); p.box(0, -142 * K, 58 * K, .06, .05, .012, OR, "Metal", M=M)
Mm = M @ T(0, (MY - CY) * K, 0); p.lathe([(.16, 0), (.15, .025), (.12, .03), (.11, .11), (.07, .17), (.02, .25)], 12, IV, "Pierre", Mm); p.ring(RR * K, .032, .028, 28, OR, "Metal", Mm @ T(0, 0, (RZ - G) * K), cols=None)
p.ring(35 * K, 9 * K, .006, 32, (.16, .32, .42), "Metal", M @ T(0, 0, .003, 0, pi / 2)); p.done()
p = Part(S, "Maquette_Lueur", cp); p.ring(RR * K - .020, .006, .02, 28, VIO, "Tech_Violet", Mm @ T(0, 0, (RZ - G) * K)); p.done()

# mobilier : table a dessin, bureau, tabouret, plans roules, coffre
p = Part(S, "Mobilier_Atelier", cp); M = T(-3.35, -1.75, 0, pi / 2 + .25)
for x in (-.75, .75): p.box(x, 0, 0, .10, .75, .08, BO, "Bois", M=M); p.box(x, .05, .08, .09, .12, .82, BO, "Bois", M=M)
p.box(0, .05, .35, 1.5, .07, .08, BO, "Bois", M=M); D = M @ T(0, 0, .95, 0, math.radians(32)); p.box(0, 0, 0, 1.75, 1.15, .06, (.60, .42, .27), "Bois", M=D); p.box(0, -.56, .06, 1.75, .05, .04, OR, "Metal", M=D)
Q = D @ T(0, 0, .066, 0, -pi / 2); p.quad(Q @ T(-.40, 0, -.47), .72, .90, (0, .1875, .25, .5), "Details"); p.quad(Q @ T(.40, -.003, -.45), .68, .85, (.25, .1875, .5, .5), "Details")
p.box(.1, .1, .07, 1.3, .06, .02, OR, "Metal", M=D, rz=.35)
p.lathe([(.20, .66), (.21, .72)], 10, BO, "Bois", M @ T(.2, -1.0, 0));
for i in range(3): p.tube([(.2 + .24 * math.cos(TAU * i / 3), -1.0 + .24 * math.sin(TAU * i / 3), 0), (.2 + .1 * math.cos(TAU * i / 3), -1.0 + .1 * math.sin(TAU * i / 3), .67)], .025, 5, BO, "Bois", M)
M = T(3.1, -6.9, 0, -.12); p.box(0, 0, .76, 2.0, .95, .07, (.52, .34, .22), "Bois", M=M)      # bureau
for x in (-.75, .75): p.box(x, 0, 0, .38, .82, .76, BO, "Bois", M=M)
p.quad(M @ T(-.25, .22, .835, .1 + pi, -pi / 2) @ T(0, 0, -.25), .62, .5, (.75, 0, 1, .25), "Details"); p.box(.72, .18, .83, .34, .26, .07, (.48, .20, .18), "Bois", M=M, rz=.3); p.box(.70, .19, .90, .30, .24, .06, (.24, .28, .40), "Bois", M=M, rz=.1); p.box(.71, .17, .96, .28, .22, .05, (.62, .46, .28), "Bois", M=M, rz=.5)
p.lathe([(.10, .83), (.09, .86), (.02, .88), (.02, 1.0)], 8, OR, "Metal", M @ T(.18, -.2, 0)); p.ring(.13, .022, .03, 18, OR, "Metal", M @ T(.18, -.2, 1.13, .5)); p.ring(.09, .012, .02, 14, BR, "Metal", M @ T(.18, -.2, 1.13, 1.4))
C = M @ T(-.1, .95, 0, .35); p.box(0, 0, .44, .5, .48, .06, BO, "Bois", M=C); p.box(0, .22, .5, .5, .06, .62, BO, "Bois", M=C, top=.85)
for x in (-.2, .2):
    for y in (-.2, .2): p.box(x, y, 0, .05, .05, .44, BO, "Bois", M=C)
U = T(-5.6, -8.4, 0); p.lathe([(.22, 0), (.30, .2), (.27, .55), (.33, .62)], 9, (.52, .34, .27), "Pierre", U, cap=False); p.add([(.25 * math.cos(TAU * i / 9), .25 * math.sin(TAU * i / 9), .5) for i in range(9)], [tuple(range(9))], (.16, .11, .10), "Pierre", U, keep=True)
for i in range(5): a = i * 1.3; p.tube([(.1 * math.cos(a), .1 * math.sin(a), .3), (.26 * math.cos(a), .26 * math.sin(a), 1.15 + .1 * (i % 3))], .045, 6, (.84, .77, .63), "Pierre", U)
p.box(-5.7, -6.2, 0, .7, 1.2, .5, BO, "Bois"); p.box(-5.7, -6.2, .5, .72, 1.22, .16, (.38, .25, .17), "Bois", top=(.7, .97)); p.box(-5.7, -5.9, 0, .74, .08, .54, OR, "Metal"); p.box(-5.7, -6.5, 0, .74, .08, .54, OR, "Metal"); p.done()
p = Part(S, "Lustre_Anneaux", cp); M = T(0, -4.8, 4.55); p.tube([(0, 0, .1), (0, 0, 1.6)], .025, 5, BR, "Metal", M); p.ring(1.0, .07, .10, 24, OR, "Metal", M @ T(0, 0, 0, 0, pi / 2)); p.ring(.72, .05, .06, 20, OR, "Metal", M @ T(0, 0, .15, .4, pi / 2 + .45)); 
for i in range(3): a = TAU * i / 3; p.tube([(math.cos(a), math.sin(a), 0), (0, 0, .9)], .015, 4, BR, "Metal", M)
p.done(); p = Part(S, "Lustre_Lampes", cp)
for i in range(6): a = TAU * i / 6; p.lathe([(0, -.20), (.09, -.05), (0, .14)], 6, LA, "Lampe", M @ T(math.cos(a), math.sin(a), 0), cap=False)
p.done()

# ------------------------------------------------------------------ balcon
def bal(p, pts, z=0, h=1.02):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0); M = T(x0, y0, z, a); p.box(L / 2, 0, 0, L, .34, .16, SA, "Pierre", M=M, bottom=False); p.box(L / 2, 0, h - .14, L + .04, .38, .14, IV, "Pierre", M=M); n = max(2, round(L / .42))
        for i in range(n): p.lathe([(.075, .16), (.10, .34), (.05, .62), (.075, h - .14)], 5, IV, "Pierre", M @ T(L * (i + .5) / n, 0, 0), cap=False)
EDGE = [(-5.2, 1.0), (-5.2, 5.9)] + [(5.2 * math.cos(pi - pi * i / 8), 5.9 + 2.35 * math.sin(pi * i / 8)) for i in range(1, 8)] + [(5.2, 5.9), (5.2, 1.0)]
p = Part(S, "Balcon_Dalle", cb); p.uv = .25; p.slab([(x * 1.06, y + (.3 if y > 2 else -.9)) for x, y in EDGE][::-1], -.5, .5, (.82, .71, .60), "Dallage"); p.slab([(x * .98, y - .15) for x, y in EDGE][::-1], -1.1, .62, SA, "Pierre", bottom=True)
for x in (-3.9, -1.3, 1.3, 3.9): p.add([(x - .4, 1, -1.1), (x + .4, 1, -1.1), (x + .4, 6.6, -1.1), (x - .4, 6.6, -1.1), (x - .4, 1, -6), (x + .4, 1, -6), (x + .4, 3.2, -3.4), (x - .4, 3.2, -3.4)], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7)], IV, "Pierre")
p.done(); p = Part(S, "Balcon_Balustrade", cb); bal(p, EDGE)
for i in (1, 3, 7, 9): x, y = EDGE[i]; p.box(x, y, 0, .55, .55, 1.25, IV, "Pierre"); p.box(x, y, 1.25, .66, .66, .12, SA, "Pierre")
p.done()
p = Part(S, "Balcon_Mobilier", cb)
def plant(p, x, y, s, seed, z=0):      # bac et arbuste taille en boules
    p.lathe([(.34 * s, 0), (.46 * s, .5 * s), (.50 * s, .55 * s), (.42 * s, .56 * s), (.41 * s, .50 * s)], 8, TE, "Pierre", T(x, y, z), cap=False); p.lathe([(.42 * s, .50 * s), (0, .50 * s)], 8, (.30, .22, .17), "Pierre", T(x, y, z), cap=False); g = random.Random(seed); p.tube([(0, 0, .4 * s), (.04, .02, 1.1 * s)], .05 * s, 5, BO, "Bois", T(x, y, z))
    for i, (a, q) in enumerate(((.42, 1.25), (.32, 1.72))): p.rock(x + g.uniform(-.05, .05), y, z + q * s, a * s, a * s, a * s * .9, ((.42, .46, .22), (.52, .52, .25))[i], "Pierre", seed + i)
plant(p, -4.55, 1.75, 1.1, 1); plant(p, 4.55, 1.75, 1.1, 5)
M = T(-2.7, 6.2, 0)                       # lunette pointee vers la lune
for i in range(3): a = TAU * i / 3 + .4; p.tube([(.5 * math.cos(a), .5 * math.sin(a), 0), (.05 * math.cos(a), .05 * math.sin(a), 1.22)], .035, 5, BO, "Bois", M)
p.lathe([(.09, 1.18), (.09, 1.34)], 8, OR, "Metal", M); mo = Vector((.34, .84, .52)).normalized(); q = Vector((0, 0, 1.45))
p.tube([q - mo * .75, q - mo * .55, q - mo * .54, q + mo * .3, q + mo * .31, q + mo * 1.0], .055, 10, OR, "Metal", M); p.tube([q - mo * .1, q + mo * .95], .085, 10, (.52, .24, .19), "Metal", M); p.tube([q + mo * .93, q + mo * 1.06], .10, 10, OR, "Metal", M)
M = T(3.95, 4.0, 0, pi / 2); p.box(0, 0, .42, 1.9, .5, .1, IV, "Pierre", M=M); [p.box(a, 0, 0, .3, .42, .42, SA, "Pierre", M=M) for a in (-.65, .65)]; p.box(.45, .05, .52, .3, .22, .05, (.24, .28, .40), "Bois", M=M, rz=.4)
p.done()
p = Part(S, "Tour_Ingenieur", cb); M = T(0, -4.6, 0)      # la tour elle-meme, visible depuis la place
fac(p, T(0, -4.6, 0), 14.2, 12, G, 59.4 - 0.0, IV); fac(p, T(0, -4.6, 0), 12.0, 10.2, 7.4, 18, SA); p.box(0, -4.6, 6.7, 15.2, 12.6, .8, IV, "Pierre"); p.box(0, -4.6, -.62, 15.0, 12.6, .3, IV, "Pierre"); p.box(0, -4.6, 25.4, 13, 11.2, 1, IV, "Pierre")
for sx in (-1, 1):
    for sy in (-1, 1): p.box(sx * 7.3, -4.6 + sy * 6, G, 1.6, 1.6, 71, SA, "Pierre", top=.7, bottom=False)
p.lathe([(5, 26.4), (4.4, 29.5), (2.4, 32.5), (.5, 34), (.1, 42)], 10, CU, "Metal", T(0, -4.6, 0), cap=False); p.done()

# ------------------------------------------------------------------ Z2 : la place
O2 = T(CX, CY, G); p = Part(S, "Place_Medaillon", cq); p.disc(O2 @ T(0, 0, .012), 3.6, (.75, .75, .2485), "Details"); p.done(False)
p = Part(S, "Place_Mobilier", cq)
def bench(x, y, rz, L=2.4):
    M = O2 @ T(x, y, 0, rz); p.box(0, 0, .40, L, .62, .12, IV, "Pierre", M=M); p.box(0, .26, .52, L, .12, .5, IV, "Pierre", M=M, top=(1, .7)); [p.box(s * L * .36, 0, 0, .34, .5, .40, SA, "Pierre", M=M) for s in (-1, 1)]
bench(4.5, 1.2, -pi / 2); bench(4.5, -2.2, -pi / 2); bench(-4.5, -.6, pi / 2)
def bac(x, y, rz, L, seed):           # jardinieres basses : limites de la zone
    M = O2 @ T(x, y, 0, rz); p.box(0, 0, 0, L, 1.1, .55, SA, "Pierre", M=M, bottom=False); p.box(0, 0, .55, L + .12, 1.22, .1, IV, "Pierre", M=M); g = random.Random(seed)
    for i in range(int(L / .62)): p.rock(-L / 2 + .4 + i * .62, g.uniform(-.1, .1), .82, .42, .46, .34 + g.random() * .16, g.choice([(.40, .45, .22), (.50, .50, .24), (.62, .46, .22)]), "Pierre", seed * 20 + i, M=M)
bac(4.9, 4.9, pi / 2, 3.4, 3); bac(-4.9, 3.0, pi / 2, 3.2, 4); bac(-4.9, -4.4, pi / 2, 3.4, 5); bac(4.9, -5.8, pi / 2, 3.0, 6); bac(-2.0, -8.6, 0, 4.4, 7); bac(2.9, 8.7, 0, 3.6, 8)
# etal abandonne, bassin, stele
M = O2 @ T(-6.6, -.6 + 6.2, 0, .5); M = O2 @ T(2.6, -5.2, 0, -.35)
p.box(0, 0, .82, 2.1, .95, .07, (.56, .38, .25), "Bois", M=M); [p.box(a, b, 0, .09, .09, 2.35 if b > 0 else 2.05, BO, "Bois", M=M) for a in (-.98, .98) for b in (-.42, .42)]
for i in range(6): a = -1.05 + i * .35; p.add([(a, -.75, 1.98), (a + .35, -.75, 1.98), (a + .35, .55, 2.42), (a, .55, 2.42), (a, -.78, 1.76), (a + .35, -.78, 1.76), (a, -.75, 1.95), (a + .35, -.75, 1.95), (a + .35, .55, 2.39), (a, .55, 2.39)], [(0, 1, 2, 3), (4, 5, 1, 0), (0, 1, 5, 4), (6, 9, 8, 7)], (.55, .22, .24) if i % 2 else (.88, .78, .62), "Pierre", M, keep=True)
for i in range(4): p.lathe([(.07, .89), (.11, .98), (.05, 1.08), (.07, 1.12)], 7, (TE, (.30, .42, .46), OR, RO)[i], "Pierre", M @ T(-.7 + i * .26, .12 * (-1) ** i, 0), cap=True)
p.box(.55, 0, .89, .5, .36, .16, BO, "Bois", M=M); [p.rock(.42 + .13 * (i % 3), -.08 + .15 * (i // 3), 1.08, .07, .07, .07, (.80, .42, .18), "Pierre", i, M=M) for i in range(6)]
M = O2 @ T(3.3, 5.6, 0, -.45); p.box(0, 0, 0, 1.0, .5, .3, SA, "Pierre", M=M); p.box(0, 0, .3, .8, .26, 1.5, IV, "Pierre", M=M, top=.94); p.quad(M @ T(0, -.137, .78, 0, .012), .66, .66, (0, .5, .5, 1), "Details"); p.quad(M @ T(0, -.137, .4, 0, .012), .6, .34, (.75, .30, 1, .48), "Details")
p.done()
def tree(p, x, y, s, seed):
    M = O2 @ T(x, y, 0, seed); g = random.Random(seed); p.lathe([(1.5, 0), (1.5, .45), (1.25, .45), (1.25, .3)], 10, SA, "Pierre", M, cap=False); p.lathe([(1.25, .3), (0, .3)], 10, (.34, .25, .19), "Pierre", M, cap=False); top = [(-1.0, .3, 3.6), (1.1, -.2, 3.9), (.1, .9, 4.6)]
    p.tube([(0, 0, .2), (.12, .05, 1.4), (0, 0, 2.6 * s)], .22, 6, BO, "Bois", M, r1=.13)
    for i, t in enumerate(top): p.tube([(0, 0, 2.2 * s), Vector(t) * s], .1, 5, BO, "Bois", M, r1=.04); p.rock(t[0] * s, t[1] * s, t[2] * s, 1.35 * s, 1.35 * s, .95 * s, [(.80, .46, .22), (.86, .56, .27), (.74, .38, .21)][i], "Pierre", seed * 7 + i, sub=2 if s > 1.1 else 1, M=M, amp=.35)
p = Part(S, "Arbres_Place", cq)
for i, (x, y) in enumerate(((-9.5, 8), (10, 9.5), (-10.5, -7), (10.5, -8.5), (-20, 1), (20, 2), (-15, 17), (15, 18), (-15, -18), (15, -17))): tree(p, x, y, 1.25 if i < 4 else 1.1, i + 1)
p.done()
p = Part(S, "Lampadaires", cq); pl = Part(S, "Lampadaires_Lueur", cq)      # calices, repris de la scene d'origine
def calice(x, y):
    M = O2 @ T(x, y, 0); p.lathe([(.42, 0), (.42, .25), (.20, .45), (.13, 1.0), (.10, 3.3), (.16, 3.55), (.58, 4.05), (.80, 4.15), (.80, 4.22)], 8, BR, "Metal", M, cap=False); pl.lathe([(.78, 4.20), (.42, 4.36), (0, 4.42)], 8, LA, "Lampe", M, cap=False)
for x, y in ((-6.2, 7.4), (6.2, 7.4), (-6.2, -7.6), (6.2, -7.6)) + tuple((s * 6, 16 + 12 * k) for k in (0,) for s in (-1, 1)) + tuple((s * 6, 50 + 18 * k) for k in range(3) for s in (-1, 1)) + ((-6, -16), (6, -16), (-6, -50), (6, -50)): calice(x, y)
p.done(); pl.done()
p = Part(S, "Statues_Place", cq)
for s in (-1, 1):
    M = O2 @ T(s * 11.5, 24, 0, -s * .3); p.box(0, 0, 0, 4.2, 4.2, .6, SA, "Pierre", M=M); p.box(0, 0, .6, 3.0, 3.0, 2.6, IV, "Pierre", M=M, top=.92); p.quad(M @ T(0, -1.48, .95, 0, .046), 1.9, 1.9, (.75, .25, 1, .5), "Details"); p.box(0, 0, 3.2, 3.2, 3.2, .3, SA, "Pierre", M=M)
    p.person(M @ T(0, 0, 3.5), 7.2, (.84, .76, .65), "Pierre", 'up' if s < 0 else 'pray', seg=10); 
    if s < 0: p.ring(.95, .24, .24, 16, OR, "Metal", M @ T(0, -.36, 3.5 + 8.0))
p.done()
p = Part(S, "Bannieres_Place", cq)
for a in (math.radians(63), math.radians(117), math.radians(-62), math.radians(-118)):
    M = O2 @ T(28 * math.cos(a), 28 * math.sin(a), 0, a - pi / 2); p.lathe([(.32, 0), (.32, .4), (.09, .6), (.07, 9.2), (.16, 9.3), (0, 9.7)], 7, BR, "Metal", M, cap=False); p.box(0, 0, 8.6, 2.3, .09, .09, BR, "Metal", M=M)
    p.quad(M @ T(0, -.07, 4.4), 2.0, 4.15, (.5, 0, .75, .5), "Details"); p.quad(M @ T(0, .07, 4.4, pi), 2.0, 4.15, (.5, 0, .75, .5), "Details")
p.done()

# ------------------------------------------------------------------ teleporteurs (modeles communs)
o = S.from_s1(["S1_TP_Mineur_Parvis_Pierre", "S1_TP_Mineur_Parvis_Lueur", "S1_TP_Majeur_Scene2_Pierre", "S1_TP_Majeur_Scene2_Lueur"], {"S1_Pierre": "Pierre", "S1_Pierre_Gravee": "Pierre_Gravee", "S1_Metal": "Metal", "S1_Tech_Violet": "Tech_Violet"})
mi = [(o["S1_TP_Mineur_Parvis_Pierre"], "Pierre"), (o["S1_TP_Mineur_Parvis_Lueur"], "Lueur")]; ma = [(o["S1_TP_Majeur_Scene2_Pierre"], "Pierre"), (o["S1_TP_Majeur_Scene2_Lueur"], "Lueur")]
P1 = (2.5, 5.6, 0); P2 = (CX - 2.5, CY - 5.6, G); P3 = (CX - 2.3, CY + 4.9, G)
for a, n in mi: S.place(a, "TP_Mineur_Balcon_" + n, ct1, P1); S.place(a, "TP_Mineur_Place_" + n, ct2, P2, pi)
for a, n in ma: S.place(a, "TP_Majeur_Scene3_" + n, ct2, P3)
p = Part(S, "Dalle_Arrivee", cp); p.lathe([(1.0, 0), (1.0, .025), (.86, .035), (0, .035)], 20, (.72, .62, .52), "Pierre", T(-2.4, -4.9, 0), cap=False); p.ring(.78, .05, .012, 28, OR, "Metal", T(-2.4, -4.9, .036, 0, pi / 2)); p.done()

# ------------------------------------------------------------------ lumieres, ciel, jeu
S.world(os.path.join(DIR, "360", "S2_ciel_360_v1.jpg"), (.50, .47, .60), .62); sun = Vector((-.8, -.35, .42)).normalized()
S.light("Soleil_TempsReel", CV, 'SUN', (-60, 60, 80), 4.0, (1, .78, .52), .012, to=tuple(Vector((-60, 60, 80)) - sun))
S.light("Lustre_Precalcule", cl1, 'POINT', (0, -4.8, 3.9), 330, (1, .66, .36), .6); S.light("Piece_Rebond_Precalcule", cl1, 'AREA', (0, -.4, 4.6), 190, (1, .80, .66), 5, False, to=(0, -8, 0)); S.light("Maquette_Precalcule", cl1, 'POINT', (MX, MYY, 2.2), 14, (1, .74, .46), .3, False)
S.light("TP_Balcon_Precalcule", cl1, 'POINT', (2.5, 5.2, .7), 14, (.32, .11, 1), .4, False); S.light("TP_Place_Precalcule", cl2, 'POINT', (CX - 2.5, CY - 5.4, G + .7), 14, (.32, .11, 1), .4, False); S.light("TP_Majeur_Precalcule", cl2, 'POINT', (CX - 2.3, CY + 4.4, G + 1.6), 40, (.32, .11, 1), .5, False)
for i, (x, y) in enumerate(((-6.2, 7.4), (6.2, 7.4), (-6.2, -7.6), (6.2, -7.6))): S.light(f"Calice_{i + 1}_Precalcule", cl2, 'POINT', (CX + x, CY + y, G + 4.9), 170, (1, .60, .28), .5, False)
S.light("Anneau_Precalcule", cl2, 'POINT', (0, MY - 10, RZ), 16000, (.36, .16, 1), 6, False)
S.zone("Z1", "Balcon", cg1, (0, 0, 0), 0); S.zone("Z2", "Place", cg2, (CX, CY, G), pi)
S.empty("Arrivee_Scene1", cg1, (-2.4, -4.9, 0), 0, 'CIRCLE', .9); S.empty("Declencheur_TP_Balcon", cg1, P1, 0, 'CIRCLE', .9); S.empty("Arrivee_Place", cg2, P2, pi, 'CIRCLE', .9); S.empty("Declencheur_TP_Sortie_Scene3", cg2, P3, 0, 'CIRCLE', .9)
S.cam("1_Arrivee", (-2.4, -5.6, 1.7), (.6, 6, 1.3)); S.cam("2_Maquette", (-.4, -4.2, 1.75), (2.0, -1.2, .8), 17); S.cam("3_Balcon", (-.5, 3.4, 1.7), (.3, 60, 2.0)); S.cam("4_Vers_Piece", (.4, 6.6, 1.7), (-.3, -4, 1.7)); S.cam("5_Atelier", (.8, -.6, 1.7), (-1.6, -9, 1.6)); S.cam("6_Balustrade", (.2, 7.4, 1.7), (.2, 90, -36), 18)
S.cam("7_Place_Arrivee", (CX - 2.2, CY - 5.9, G + 1.7), (CX + .5, CY + 30, G + 13)); S.cam("8_Place_Sud", (CX + .8, CY + 5.6, G + 1.7), (CX - .5, CY - 40, G + 8)); S.cam("9_Place_Est", (CX - 3.2, CY - 1.0, G + 1.7), (CX + 20, CY + 3, G + 5)); S.cam("10_Place_Ouest", (CX + 3.4, CY + .5, G + 1.7), (CX - 20, CY - 4, G + 5))
S.finish(os.path.join(DIR, "amaurot_v1.blend"))
