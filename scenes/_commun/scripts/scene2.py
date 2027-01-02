# Scene 2 : la cite. blender -b -P scene2.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from plats import flatten
import numpy as np, vaisseaux
S = Scene("S2", "S2_Cite"); DIR = os.path.join(ROOT, "cite_scene-2"); R = random.Random(21)
S.mat("Pierre", "S1_Pierre.png", "S1_Pierre_N.png"); S.mat("Pierre_Gravee", "S1_Pierre_Gravee.png", "S1_Pierre_Gravee_N.png"); S.mat("Metal", "S1_Metal.png", "S1_Metal_N.png", .42, .45, .5)
S.mat("Bois", "S1_Bois.png", "S1_Bois_N.png", .7); S.mat("Facade", "S2_Facade.png", "S2_Facade_N.png", .8, emis="S2_Facade_E.png", estr=.95); S.mat("Dallage", "S2_Dallage.png", "S2_Dallage_N.png", .72)
S.mat("Details", "S2_Details.png", tint=False, rough=.85); S.mat("Tech_Violet", glow=1.35); S.mat("Lampe", glow=1.5); S.mat("Rai_Lumiere", blend=(1, .78, .45), estr=1.1)
S.mat("Cascade", "Commun_Cascade.png", rough=.5, emis="Commun_Cascade.png", estr=.28); [S.mat(k, "Commun_" + k + ".png", tint=False, rough=.95, alpha=True, emis="Commun_" + k + ".png", estr=.30) for k in ("Marche_A", "Marche_B", "Gestes")]; S.mat("Vaisseau", "S2_Vaisseaux.png", rough=.55, metal=.2, emis="S2_Vaisseaux_E.png", estr=1.25)
e = S.mat("Eau", None, "S1_Eau_N.png", .06, nstr=.22)
G = -60.; CX, CY = 0., 150.
IV = (.90, .82, .70); SA = (.84, .72, .57); RO = (.80, .64, .57); TE = (.62, .50, .44); CU = (.34, .55, .50); BR = (.40, .31, .24); OR = (.80, .60, .32); DK = (.30, .27, .31); HZ = (.74, .60, .59); LA = (1., .70, .34); BO = (.46, .30, .19)
Z1 = S.col("Z1_Balcon"); cp = S.col("Piece", "Z1_Balcon"); cb = S.col("Balcon", "Z1_Balcon"); cl1 = S.col("Lumieres_Balcon", "Z1_Balcon"); ct1 = S.col("Teleporteur_Balcon", "Z1_Balcon"); cg1 = S.col("Gameplay_Z1", "Z1_Balcon")
CV = S.col("Ville"); cv = S.col("Batiments", "Ville"); cm = S.col("Monument_Anneau", "Ville"); cs = S.col("Sol_Canal", "Ville")
cw = S.col("Eaux_Cascades", "Ville"); cx = S.col("Vie_Animee", "Ville")
Z2 = S.col("Z2_Place"); cq = S.col("Decor_Place", "Z2_Place"); cl2 = S.col("Lumieres_Place", "Z2_Place"); ct2 = S.col("Teleporteurs_Place", "Z2_Place"); cg2 = S.col("Gameplay_Z2", "Z2_Place"); S.col("Gameplay")

# ------------------------------------------------------------------ plan de la ville
AV = [pi / 2, -pi / 2, math.atan2(-.35, -.8), math.radians(22), math.radians(158), math.radians(-28)]
LM = {"Eaux": (-70, 88, 21), "Observatoire": (94, 152, 19), "Jardins": (54, 62, 25), "Archives": (-64, 228, 17)}      # batiments singuliers : x, y, emprise
AQ = ((-70, 88), (-345, 52))      # aqueduc
def seg(x, y):
    (ax, ay), (bx, by) = AQ; dx, dy = bx - ax, by - ay; t = min(1, max(0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))); return math.hypot(x - ax - t * dx, y - ay - t * dy)
def city():
    out = []
    for r, n, w, lod in ((56, 13, 20, 3), (92, 19, 23, 2), (136, 25, 26, 2), (186, 31, 28, 1), (246, 35, 32, 1), (318, 37, 38, 1), (400, 38, 44, 1)):
        for i in range(n):
            a = TAU * (i + .5 * (n % 2)) / n + R.uniform(-.02, .02); rr = r + (R.uniform(-4, 4) if lod < 3 else 0); x, y = CX + rr * math.cos(a), CY + rr * math.sin(a); ww = w * R.uniform(.72, 1.); dd = w * R.uniform(.6, .85)
            if any(math.cos(a - b) > 0 and abs(math.sin(a - b)) * rr < ww / 2 + 6.5 for b in AV): continue
            if math.hypot(x, y) < 34 or (abs(x) < 46 and 200 < y < 292): continue
            if any(math.hypot(x - a_, y - b_) < e_ + ww * .55 for a_, b_, e_ in LM.values()) or seg(x, y) < ww * .55 + 4: continue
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
MODELE = []      # ce qui a vraiment ete construit, pour la maquette
def tower(b, x, y, rz, w, d, h, lod, r, tip=3.2):
    M = T(x, y, G, rz); t = min(.5, max(0, (r - 120) / 700)); tint = lambda c: lerp(c, HZ, t); c = tint(R.choice([IV, SA, RO, IV])); st = tint(lerp(IV, SA, .4)); rf = tint(R.choice([CU, TE, CU])); z = 0; k = 0
    if lod == 3:          # rez-de-chaussee a arcades
        n = max(3, round(w / 5.2)); u = w / n
        for i in range(n): b.wall_arch(u, 6.4, 1.1, u * .66, 5.2, st, "Pierre", M @ T(-w / 2 + (i + .5) * u, -d / 2 - 2.2, 0), n=6)
        b.box(0, -d / 2 - 1.1, 6.4, w + .8, 3.6, .7, st, "Pierre", M=M); b.box(0, -d / 2 + .04, 0, w - .1, .2, 6.36, tint((.34, .28, .28)), "Pierre", M=M, bottom=False); 
        for i in range(n): b.box(-w / 2 + (i + .5) * u, -d / 2 - .05, 1.6, .7, .2, 1.5, LA, "Lampe", M=M, bottom=False)
        z = 0
    tiers = 1 if h < 22 else (2 if h < 40 or lod == 1 else 3); hs = [h] if tiers == 1 else ([h * .62, h * .38] if tiers == 2 else [h * .5, h * .3, h * .2])
    for i, q in enumerate(hs):
        s = (1, .74, .5)[i]; fac(b, M, w * s, d * s, z, q, c); z += q
        if lod >= 2: b.box(0, 0, z - .5, w * s + 1.1, d * s + 1.1, 1.1, st, "Pierre", M=M, bottom=False)
        if lod >= 2:      # contreforts elances aux angles
            for sx in (-1, 1):
                for sy in (-1, 1): b.box(sx * w * s / 2, sy * d * s / 2, z - q, 1.5, 1.5, q + tip, st, "Pierre", M=M, top=.55, bottom=False)
    s = (1, .74, .5)[tiers - 1]; kind = R.random(); MODELE.append((x, y, rz, w, d, hs, c, st, rf, kind, r))
    if kind < .4: b.lathe([(min(w, d) * s * .40, z), (min(w, d) * s * .36, z + 3), (min(w, d) * s * .22, z + 6), (0, z + 7.5)], 8 if lod > 1 else 6, rf, "Metal" if lod > 1 else "Pierre", M, cap=False)
    elif kind < .75: b.box(0, 0, z, w * s * .8, d * s * .8, 6 + R.random() * 5, rf, "Metal" if lod > 1 else "Pierre", M=M, top=(.35, .12), bottom=False)
    else: b.box(0, 0, z, w * s * .55, d * s * .55, 4, c, "Pierre", M=M, bottom=False); b.box(0, 0, z + 4, 1.2, 1.2, 12, rf, "Metal" if lod > 1 else "Pierre", M=M, top=.1, bottom=False)
near = Part(S, "Immeubles_Place", cv); mid = Part(S, "Immeubles_Proches", cv); far = Part(S, "Immeubles_Lointains", cv)
EYES = [Vector((0, 3, 1.7)), Vector((CX, CY, G + 1.7))]; PLATS = []      # immeubles du fond : images plates tout au fond seulement (270 m et plus des deux espaces), le reste garde sa 3D
for i, c in enumerate(CITY):
    if c[6] < 3 and min(math.hypot(c[0] - e.x, c[1] - e.y) for e in EYES) > 270: q = Part(S, f"Plat_{i}", cv); tower(q, *c, tip=.4); PLATS.append(q.done())
    else: tower({3: near, 2: mid, 1: far}[c[6]], *c)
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
    M = T(CX, CY, G, a - pi / 2) @ T(0, 35, 0); n = 6; pr = [(-7 + 14 * i / n, .12 + 1.5 * math.sin(pi * i / n)) for i in range(n + 1)]
    for i in range(n):
        (y0, z0), (y1, z1) = pr[i], pr[i + 1]; b0, b1 = [max(-1.6, z - .5 - 1.4 * (abs(y) / 7) ** 2) for y, z in (pr[i], pr[i + 1])]
        p.add([(-3.6, y0, z0), (3.6, y0, z0), (3.6, y1, z1), (-3.6, y1, z1), (-3.6, y0, b0), (3.6, y0, b0), (3.6, y1, b1), (-3.6, y1, b1)], [(0, 1, 2, 3), (4, 7, 6, 5), (1, 5, 6, 2), (0, 3, 7, 4)], IV, "Pierre", M, keep=True)
        for x in (-3.4, 3.4): p.add([(x - .2, y0, z0), (x + .2, y0, z0), (x + .2, y1, z1), (x - .2, y1, z1), (x - .2, y0, z0 + .9), (x + .2, y0, z0 + .9), (x + .2, y1, z1 + .9), (x - .2, y1, z1 + .9)], [(4, 5, 6, 7), (1, 2, 6, 5), (0, 4, 7, 3)], SA, "Pierre", M, keep=True)
    for x in (-3.4, 3.4):
        for y in (-7.2, 7.2): p.box(x, y, 0, .9, .9, 1.7, IV, "Pierre", M=M, top=.85); p.lathe([(.0, 1.75), (.24, 2.05), (.0, 2.5)], 6, LA, "Lampe", M @ T(x, y, 0), cap=False)
p.done()
# voirie : avenues, rues en anneau, alignements d'arbres
p = Part(S, "Voirie", cs, uv=.14); pt = Part(S, "Arbres_Avenues", cs); RD = (1., .90, .76); ED = (.66, .52, .44); g = random.Random(31)
def strip(M, w, y0, y1, z, n):
    for i in range(n):
        a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        for x0, x1, h, col in ((-w / 2, w / 2, z, RD), (-w / 2 - 1.3, -w / 2, z + .16, ED), (w / 2, w / 2 + 1.3, z + .16, ED)): p.add([(x0, a, h), (x1, a, h), (x1, b, h), (x0, b, h)], [(0, 1, 2, 3)], lerp(col, HZ, min(.5, a / 900)), "Dallage", M, keep=True)
    for s in (-1, 1): x = s * (w / 2 + 1.3); f = [(x, y0, -.2), (x, y1, -.2), (x, y1, z + .16), (x, y0, z + .16)]; p.add(f if s > 0 else f[::-1], [(0, 1, 2, 3)], ED, "Pierre", M, keep=True)
    p.add([(-w / 2 - 1.3, y0, -.2), (w / 2 + 1.3, y0, -.2), (w / 2 + 1.3, y0, z), (-w / 2 - 1.3, y0, z)], [(0, 1, 2, 3)], ED, "Pierre", M, keep=True)
def ptree(x, y, s): c_ = g.choice([(.80, .46, .22), (.86, .56, .27), (.74, .38, .21), (.62, .52, .26)]); M = T(x, y, G, g.uniform(0, 6)); pt.lathe([(.24 * s, 0), (.16 * s, 2.4 * s)], 3, BO, "Pierre", M, cap=False); pt.lathe([(0, 1.9 * s), (1.75 * s, 3.5 * s), (0, 6.0 * s)], 5, c_, "Pierre", M, cap=False)
for i, a in enumerate(AV):
    r0, r1 = 42.4, {0: 53, 1: 133}.get(i, 470); M = T(CX, CY, G, a - pi / 2); strip(M, 7.4, r0, r1, .30, 2 if r1 < 60 else 4)
    r = 49
    while r < min(r1, 190):
        for s in (-1, 1):
            q = M @ Vector((s * 6.6, r, 0))
            if math.hypot(q.x, q.y - 246) > 46: ptree(q.x, q.y, g.uniform(.85, 1.15))
        r += 12
for r, w in ((74, 6), (114, 8), (161, 8), (216, 9)):
    n = 64 if r < 150 else 72
    for i in range(n):
        a0, a1 = TAU * i / n, TAU * (i + 1) / n; m = (a0 + a1) / 2; x, y = CX + r * math.cos(m), CY + r * math.sin(m)
        if math.hypot(x, y - 246) < 52 or math.hypot(x, y + 4.6) < 17 or any(math.cos(m - b) > 0 and abs(math.sin(m - b)) * r < 5.5 + r * pi / n * .5 for b in AV) or any(math.hypot(x - a_, y - b_) < e_ for a_, b_, e_ in LM.values()): continue
        p.add([(q * math.cos(a), q * math.sin(a), z) for q, z in ((r - w / 2, .14), (r + w / 2, .14)) for a in (a0, a1)], [(0, 2, 3, 1)], lerp(RD, HZ, min(.5, r / 700)), "Dallage", T(CX, CY, G), keep=True)
p.done(False); pt.done()

# ------------------------------------------------------------------ batiments singuliers et eaux
p = Part(S, "Chateau_Eau", cv, uv=.2); x, y, _ = LM["Eaux"]; M = T(x, y, G, .3); pw = Part(S, "Cascades", cw, uv=.2); po = Part(S, "Bassins_Eau", cw, uv=.2); fo = Part(S, "Embruns", cw)
WT = (.12, .24, .32); pool = lambda M, r, z, n=20: po.add([(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z) for i in range(n)], [tuple(range(n))], WT, "Eau", M, keep=True)
def foam(M, x, y, z, s): fo.rock(x, y, z, s * .85, s * .6, s * .32, (.96, .94, .95), "Pierre", 1, M=M)
p.lathe([(19, 0), (19, 1.6), (18, 1.6), (18, .4)], 20, SA, "Pierre", M, cap=False); pool(M, 18.1, 1.2)
p.lathe([(8.5, 0), (7, 3), (5.6, 8), (5.2, 24), (13.5, 28), (14.2, 28.2), (14.2, 30), (13.2, 30), (13.2, 29)], 16, IV, "Pierre", M, cap=False); pool(M, 13.3, 29.5)
p.lathe([(4.6, 29), (4.4, 46), (10, 50), (10.6, 50.2), (10.6, 52), (9.7, 52), (9.7, 51)], 16, IV, "Pierre", M, cap=False); pool(M, 9.8, 51.5); p.lathe([(3.4, 51), (3.2, 58), (4.4, 58.6), (4.2, 60), (2.6, 64), (0, 66)], 12, CU, "Metal", M, cap=False); p.lathe([(14.3, 28.8), (14.3, 29.4)], 16, OR, "Metal", M, cap=False); p.lathe([(10.7, 50.8), (10.7, 51.4)], 16, OR, "Metal", M, cap=False); p.ring(3.6, .5, .5, 20, OR, "Metal", M @ T(0, 0, 70, -.3))
for i in range(12): a = TAU * i / 12; p.box(13 * math.cos(a), 13 * math.sin(a), 0, 1.4, 1.4, 27.8, SA, "Pierre", M=M, rz=a, top=.7, bottom=False)
def spout(M, r, z0, r1, z1, a, w, w1=None): d = Vector((math.cos(a), math.sin(a), 0)); f = lambda q, z: M @ (d * q + Vector((0, 0, z))); s = M.to_3x3() @ Vector((-d.y, d.x, 0)); pw.fall([f(r - 1.2, z0), f(r + .5, z0 + .05), f(r + (r1 - r) * .7, z0 - (z0 - z1) * .22), f(r1, z0 - (z0 - z1) * .55), f(r1 + .3, z1)], w, (1, .95, .92), "Cascade", s, w1 or w * 1.25, tile=6); e = d * (r1 + .4); foam(M, e.x, e.y, z1, (w1 or w) * .8)
for i in range(5): spout(M, 10.6, 52.1, 12.0, 29.6, TAU * i / 5 + .2, 3.2, 2.6)
for i in range(6): spout(M, 14.2, 30.1, 16.2, 1.3, TAU * i / 6 + .55, 4.2)
p.done()
p = Part(S, "Aqueduc", cv, uv=.15); (ax, ay), (bx, by) = AQ; L = math.hypot(bx - ax, by - ay); an = math.atan2(by - ay, bx - ax); M = T(ax, ay, G, an); n = 19; u = (L - 13) / n      # l'eau arrive des montagnes
for i in range(n):
    m = M @ T(13 + (i + .5) * u, 0, 0); cc_ = lerp(IV, HZ, i / n * .6); p.wall_arch(u, 34, 3.0, u * .70, 31, cc_, "Pierre", m, n=4 if i < 6 else 2); p.box(0, 0, 34, u, 4.2, 1.0, lerp(SA, HZ, i / n * .6), "Pierre", M=m, bottom=False); [p.box(0, s * 1.9, 35, u, .4, 1.1, lerp(IV, HZ, i / n * .6), "Pierre", M=m, bottom=False) for s in (-1, 1)]
po.add([(5.0, -1.6, 35.5), (L, -1.6, 35.5), (L, 1.6, 35.5), (5.0, 1.6, 35.5)], [(0, 1, 2, 3)], WT, "Eau", M, keep=True); p.done()
p = Part(S, "Observatoire", cv, uv=.2); x, y, _ = LM["Observatoire"]; M = T(x, y, G)
def drum_fac(r, z, h, n=16):
    for i in range(n): a0, a1 = TAU * (i - .5) / n, TAU * (i + .5) / n; P = [(r * math.cos(a), r * math.sin(a)) for a in (a0, a1)]; nu = max(1, round(r * TAU / n / 4)) / 4; nv = max(1, round(h / 4.5)) / 4; o = (i % 4) / 4; p.add([(*P[0], z), (*P[1], z), (*P[1], z + h), (*P[0], z + h)], [(0, 1, 2, 3)], IV, "Facade", M, [[(o, 0), (o + nu, 0), (o + nu, nv), (o, nv)]], keep=True)
drum_fac(16, 0, 18); p.lathe([(17, 18), (17, 19.4), (11, 20)], 16, SA, "Pierre", M, cap=False); drum_fac(12.5, 19.8, 22.5); p.lathe([(13.6, 42.3), (13.6, 43.8), (11, 44.4)], 16, SA, "Pierre", M, cap=False)
for i in range(16): a = TAU * i / 16; p.box(15.4 * math.cos(a), 15.4 * math.sin(a), 19.5, .9, .9, 6.0, IV, "Pierre", M=M, rz=a, bottom=False)
p.lathe([(16.3, 25.5), (16.3, 26.5), (12.4, 27.4)], 16, CU, "Metal", M, cap=False); mo = Vector((.34, .84, .52)).normalized(); az_ = math.atan2(mo.y, mo.x); sl = .17
for a0, a1 in ((az_ + sl, az_ + TAU - sl),): p.lathe([(11.4 * math.cos(t), 44 + 11.4 * math.sin(t)) for t in (0, .35, .7, 1.05, 1.35, pi / 2 - .02)], 18, CU, "Metal", M, a0, a1, cap=False); p.lathe([(11.0 * math.cos(t), 44 + 11.0 * math.sin(t)) for t in (0, .6, 1.2, pi / 2 - .02)], 14, (.16, .14, .18), "Metal", M, a0, a1, cap=False, flip=True)
q = Vector((0, 0, 47)); p.tube([q - mo * 4, q + mo * 9, q + mo * 9.1, q + mo * 16], 1.35, 10, OR, "Metal", M); p.tube([q + mo * 15.6, q + mo * 17], 1.75, 10, BR, "Metal", M); p.ring(12.6, .5, .6, 24, OR, "Metal", M @ T(0, 0, 44.2, 0, pi / 2)); p.done()
p = Part(S, "Jardins_Suspendus", cv, uv=.2); pt = Part(S, "Jardins_Vegetation", cv); x, y, _ = LM["Jardins"]; M = T(x, y, G, math.atan2(-y, -x) + pi / 2); z = 0; g = random.Random(8)      # face -Y vers la tour
for k, (w, h) in enumerate(((38, 9), (29, 7.5), (20.5, 7), (12, 6.5))):
    n = max(2, round(w / 5)); u = (w - .06) / n
    for q in range(4):
        m = M @ T(0, 0, z, q * pi / 2)
        fc = IV if k % 2 == 0 else SA; e = w / 2; p.add([(-e, -e, 0), (e, -e, 0), (e, -e, h), (-e, -e, h)], [(0, 1, 2, 3)], fc, "Pierre", m, keep=True)
        for i in range(n): X = -e + (i + .5) * w / n; r_ = w / n * .30; p.add([(X - r_, -e - .05, .1), (X + r_, -e - .05, .1), (X + r_, -e - .05, h * .52), (X, -e - .05, h * .74), (X - r_, -e - .05, h * .52)], [(0, 1, 2, 3, 4)], (.30, .25, .25), "Pierre", m, keep=True)      # arcades en aplat
        p.box(0, -w / 2 + .1, h + .02, w + .4, .7, 1.0, SA, "Pierre", M=m, bottom=False)
        for i in range(n * 2 - 1):
            if g.random() < .30 or q == 2: continue
            s = g.uniform(.9, 1.8); vc = g.choice([(.40, .48, .24), (.52, .54, .26), (.72, .46, .22), (.36, .44, .28)]); X = -w / 2 + 1.6 + i * (w - 3.2) / (n * 2 - 2); pt.lathe([(s, h + .5), (s * .85, h + .5 + s), (0, h + .6 + s * 1.8)], 5, vc, "Pierre", m @ T(X, -w / 2 + 1.9 + g.uniform(0, .7), 0), cap=False)
            if i % 4 == 0: pt.box(X, -w / 2 - .30, h - 1.6 - s, 1.1, .16, 2.4 + s, mul(vc, .9), "Pierre", M=m, top=(1.3, 1))      # plantes retombantes
    p.add([(-w / 2 + .5, -w / 2 + .5, z + h + .04), (w / 2 - .5, -w / 2 + .5, z + h + .04), (w / 2 - .5, w / 2 - .5, z + h + .04), (-w / 2 + .5, w / 2 - .5, z + h + .04)], [(0, 1, 2, 3)], (.50, .50, .30), "Pierre", M, keep=True)
    pw.fall([M @ Vector(v) for v in ((0, -w / 2 + 2.6, z + h + .25), (0, -w / 2 - .35, z + h + 1.15), (0, -w / 2 - .9, z + h - .8), (0, -w / 2 - 1.05, z + (.3 if k == 0 else .4)))], 2.8, (1, .95, .92), "Cascade", M.to_3x3() @ Vector((1, 0, 0)), 3.1, tile=5); foam(M, 0, -w / 2 - 1.2, z + .4, 2.0); z += h
p.lathe([(4.6, z), (4.6, z + 4.5), (5.2, z + 5), (4.2, z + 7), (2, z + 9), (0, z + 10)], 10, CU, "Metal", M, cap=False); p.done(); pt.done()
p = Part(S, "Archives", cv, uv=.2); x, y, _ = LM["Archives"]; z = 0      # tour vrillee
for k in range(9): w = 21 - 1.35 * k; h = 13.5 - .5 * k; M = T(x, y, G, .4 + k * .20); fac(p, M, w, w, z, h, IV if k % 2 == 0 else SA); p.box(0, 0, z + h - .3, w + 1.4, w + 1.4, 1.1, SA, "Pierre", M=M); [p.box(a * w / 2, b * w / 2, z, 1.3, 1.3, h, OR if k == 8 else SA, "Pierre", M=M, bottom=False) for a in (-1, 1) for b in (-1, 1)]; z += h + .5
M = T(x, y, G); p.lathe([(4.4, z), (3.6, z + 6), (1, z + 9), (.3, z + 20), (0, z + 21)], 8, CU, "Metal", M, cap=False); p.ring(6.2, .7, .7, 24, OR, "Metal", M @ T(0, 0, z + 9, 0, pi / 2 - .3)); p.done()
# les eaux du Capitole : deux nappes tombent de la terrasse et rejoignent le canal
M = T(0, 246, G); pb = Part(S, "Capitole_Bassins", cw, uv=.25)
for s in (-1, 1):
    a = -pi / 2 + s * .56; d = Vector((math.cos(a), math.sin(a), 0)); f = lambda q, z: M @ (d * q + Vector((0, 0, z))); sd = Vector((-d.y, d.x, 0)); pw.fall([f(29, 27.75), f(32.9, 27.8), f(33.9, 24), f(34.6, 14), f(34.9, 6.3), f(37.4, 6.2), f(38.1, 3.2), f(40.4, 3.15), f(41.2, .5)], 7.0, (1, .95, .92), "Cascade", sd, 9.0, tile=6); foam(M, d.x * 35.6, d.y * 35.6, 6.4, 5.5); foam(M, d.x * 42, d.y * 42, .5, 6)
    m = M @ T(d.x * 46, d.y * 46, 0); pb.lathe([(7.2, 0), (7.2, .9), (6.5, .9), (6.5, .2)], 16, SA, "Pierre", m, cap=False); pool(m, 6.6, .6, 16)
    q0 = m.translation; e = Vector((CX, CY, G)); v = (e - q0).normalized(); l = (e - q0).length - 40.0 - 6.4; m = Matrix.Translation(q0 + v * 6.4) @ Matrix.Rotation(math.atan2(v.y, v.x), 4, 'Z')
    if l > 1: [pb.box(l / 2, t * 2.2, 0, l, .5, .8, SA, "Pierre", M=m, bottom=False) for t in (-1, 1)]; po.add([(-.6, -2, .5), (l, -2, .5), (l, 2, .5), (-.6, 2, .5)], [(0, 1, 2, 3)], WT, "Eau", m, keep=True)
pw.done(False); po.done(False); fo.done(); pb.done()
# barques sur le canal
p = Part(S, "Barques_Canal", cw)
for a in (-1.15, .75, 2.2, -2.75): m = T(CX + 35 * math.cos(a), CY + 35 * math.sin(a), G - 1.05, a); p.loft([((0, -2.6, .75), (.10, 0, 0), (0, 0, .10)), ((0, -1.6, .42), (.62, 0, 0), (0, 0, .42)), ((0, .4, .36), (.78, 0, 0), (0, 0, .40)), ((0, 1.9, .42), (.55, 0, 0), (0, 0, .38)), ((0, 2.5, .70), (.12, 0, 0), (0, 0, .12))], 6, (.44, .27, .22), "Bois", m); p.box(0, .3, .78, 1.1, 2.0, .06, (.62, .44, .28), "Bois", M=m); p.tube([(0, 1.9, .8), (0, 2.1, 1.9)], .04, 4, OR, "Metal", m); p.lathe([(0, 1.75), (.14, 1.95), (0, 2.15)], 5, LA, "Lampe", m @ T(0, 2.1, 0), cap=False)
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
    p.lathe([(.42, 0), (.42, .3), (.30, .42), (.27, 4.0), (.40, 4.3), (.40, 4.5)], 8, IV, "Pierre", T(x, .05, 0)); p.lathe([(.42, 0), (.42, .3), (.30, .42), (.27, 4.0), (.40, 4.3), (.40, 4.5)], 8, IV, "Pierre", T(x, 1.15, 0))
p.done()
p = Part(S, "Piece_Sol_Plafond", cp); p.box(0, -4.6, -.35, 13.4, 10.6, .35, (.50, .35, .24), "Bois", bottom=False); p.add([(-6.6, -9.9, 6.5), (6.6, -9.9, 6.5), (6.6, 1, 6.5), (-6.6, 1, 6.5)], [(3, 2, 1, 0)], (.52, .38, .28), "Bois", keep=True)
for y in (-8.4, -6, -3.6, -1.2): p.box(0, y, 6.05, 13.2, .34, .5, BO, "Bois")
for x in (-3.4, 3.4): p.box(x, -4.6, 6.15, .3, 10.4, .4, BO, "Bois")
p.box(0, -9.7, 0, 13, .12, .5, BO, "Bois"); p.box(6.45, -4.6, 0, .12, 10, .5, BO, "Bois"); p.done()
DOS = []; g_ = np.random.default_rng(12); x_ = 4      # memes tirages que textures.py : position, largeur et hauteur de chaque dos peint
while x_ < 1010: w_ = int(g_.integers(26, 62)); h_ = int(g_.integers(270, 372)); c_ = int(g_.integers(0, 7)); w_ = min(w_, 1020 - x_); DOS.append((x_, w_, h_, c_)); x_ += w_
COUV = [tuple(v / 255 for v in c) for c in ((122, 52, 44), (56, 66, 92), (150, 112, 66), (70, 84, 70), (92, 66, 96), (164, 142, 108), (64, 50, 44))]; PAGE = (.86, .80, .66); ECH = .00118
def livre(p, M, dos, y0, prof, haut, cg, cd):
    """un livre debout : dos peint, tranche de papier vue du dessus, couvertures seulement la ou elles se voient"""
    x, w, h, c = dos; a = (w - 3) * ECH; b = h * ECH; q = COUV[c]; p.add([(0, y0, 0), (a, y0, 0), (a, y0, b), (0, y0, b)], [(0, 1, 2, 3)], (1, 1, 1), "Details", M, [[(x / 2048, .001), ((x + w - 3) / 2048, .001), ((x + w - 3) / 2048, h / 2048), (x / 2048, h / 2048)]], keep=True)
    if haut: p.add([(0, y0, b), (a, y0, b), (a, y0 + .03, b), (0, y0 + .03, b), (0, y0 + .03, b - .008), (a, y0 + .03, b - .008), (a, y0 + prof, b - .008), (0, y0 + prof, b - .008)], [(0, 1, 2, 3)], q, "Bois", M, keep=True); p.add([(0, y0 + .03, b - .008), (a, y0 + .03, b - .008), (a, y0 + prof, b - .008), (0, y0 + prof, b - .008)], [(0, 1, 2, 3)], PAGE, "Pierre", M, keep=True)
    if cg: p.add([(0, y0, 0), (0, y0 + prof, 0), (0, y0 + prof, b), (0, y0, b)], [(0, 3, 2, 1)], mul(q, .8), "Bois", M, keep=True)
    if cd: p.add([(a, y0, 0), (a, y0 + prof, 0), (a, y0 + prof, b), (a, y0, b)], [(0, 1, 2, 3)], mul(q, .8), "Bois", M, keep=True)
    return a, b
def bibelot(p, M, k, e):
    if k == 0: p.lathe([(.05, 0), (.085, .05), (.10, .14), (.045, .22), (.055, .26)], 8, (TE, (.30, .42, .46), OR)[e % 3], "Pierre", M, cap=False)      # vase
    if k == 1: [p.tube([(-.05 + .035 * i, -.13, .035 + .062 * (i % 2)), (-.05 + .035 * i, .13, .035 + .062 * (i % 2))], .034, 6, (.84, .77, .62), "Pierre", M) for i in range(4)]      # rouleaux
    if k == 2: p.box(0, 0, 0, .30, .24, .17, (.44, .29, .19), "Bois", M=M, bottom=False); p.box(0, 0, .17, .31, .25, .05, (.52, .35, .23), "Bois", M=M, top=(.96, .8), bottom=False); p.box(0, -.125, .10, .05, .02, .07, OR, "Metal", M=M)      # coffret
    if k == 3: p.lathe([(.07, 0), (.03, .03), (.02, .09)], 7, OR, "Metal", M, cap=False); p.rock(0, 0, .19, .10, .10, .10, (.28, .34, .48), "Metal", 2, 1, M=M, amp=0)      # petit globe
    if k == 4: [p.book(M @ T(0, 0, .0515 * i, (.1, -.2, .35)[i]), .24, .30, .052, COUV[(e + i * 2) % 7], "Bois") for i in range(3)]      # pile a plat
def shelf(p, x, y, rz, w, h, rows, seed):
    M = T(x, y, 0, rz); g = random.Random(seed); bv = p.bev; p.bev = .012
    for a in (-w / 2, w / 2): p.box(a, 0, 0, .09, .46, h, BO, "Bois", M=M)
    p.bev = bv; p.box(0, .20, 0, w, .06, h, mul(BO, .55), "Bois", M=M, bottom=False); p.box(0, 0, h, w + .25, .58, .07, BO, "Bois", M=M); p.box(0, 0, h + .07, w + .33, .64, .06, mul(BO, 1.15), "Bois", M=M); p.box(0, -.01, 0, w, .46, .20, BO, "Bois", M=M); p.box(0, -.245, h - .14, w - .09, .03, .14, mul(BO, 1.1), "Bois", M=M)
    H = (h - .22) / rows
    for i in range(rows):
        z = .20 + i * H; p.box(0, 0, z, w - .08, .42, .035, BO, "Bois", M=M, bottom=z > 1.5); z += .036; X = -w / 2 + .06; fin = w / 2 - .06; k = g.randrange(len(DOS)); lib = 0
        while X < fin - .10:
            n = g.randint(6, 15); run = []; L = 0
            while len(run) < n and X + L + (DOS[k][1] - 3) * ECH < fin - .02: run.append(DOS[k]); L += (DOS[k][1] - 3) * ECH + .002; k = (k + g.choice([1, 1, 1, 2, 5])) % len(DOS)
            for j, d in enumerate(run):
                hz = d[2]; ec_ = 22 if z < 1.9 else 48; gc = j == 0 or run[j - 1][2] < hz - ec_; dr = j == len(run) - 1 or run[j + 1][2] < hz - ec_; a, b = livre(p, M @ T(X, 0, z), d, -.17 + g.uniform(-.018, .018), g.uniform(.26, .31), z + hz * ECH < 1.30, gc, dr); X += a + .002
            r_ = g.random()
            if X > fin - .30: break
            if r_ < .40:      # livre qui penche contre le rang
                d = DOS[(k * 3) % len(DOS)]; t = g.uniform(.16, .26); a = (d[1] - 3) * ECH; M2 = M @ T(X + d[2] * ECH * math.sin(t), 0, z, 0, 0, -t); livre(p, M2, d, -.16, .27, z < 1.5, True, True); X += d[2] * ECH * math.sin(t) + a + .05
            elif r_ < .78: bibelot(p, M @ T(X + .20, -.03, z, g.uniform(-.3, .3)), g.randrange(5), g.randrange(9)); X += .42
            else: X += g.uniform(.08, .28)
p = Part(S, "Bibliotheques", cp); shelf(p, -4.3, -9.45, pi, 3.4, 4.2, 7, 1); shelf(p, 4.5, -9.45, pi, 3.4, 4.2, 7, 2); shelf(p, 6.2, -6.2, pi / 2 * -1, 3.6, 4.2, 7, 3); shelf(p, 6.2, -2.2, -pi / 2, 3.2, 3.4, 6, 4)
p.tube([(5.55, -5.0, .0), (5.95, -5.0, 4.1)], .035, 6, OR, "Metal"); p.tube([(5.55, -5.5, .0), (5.95, -5.5, 4.1)], .035, 6, OR, "Metal")
for i in range(9): z = .4 + i * .42; p.box(5.55 + .4 * z / 4.1, -5.25, z, .07, .5, .035, BO, "Bois")
p.done()
p = Part(S, "Porte_Piece", cp); M = T(0, -9.75, 0, pi)
p.box(0, 0, 0, 2.7, .3, 3.9, SA, "Pierre", M=M); p.box(0, -.12, 0, 2.1, .16, 3.4, (.40, .26, .17), "Bois", M=M); p.box(0, -.21, 0, .05, .04, 3.4, OR, "Metal", M=M)
for z in (.5, 1.7, 2.9): p.box(0, -.21, z, 2.1, .05, .10, OR, "Metal", M=M)
p.ring(.34, .07, .08, 16, OR, "Metal", M @ T(0, -.24, 2.25)); p.quad(M @ T(-2.25, -.03, .8), .85, 1.7, (.5, 0, .75, .5), "Details"); p.quad(M @ T(2.25, -.03, .8), .85, 1.7, (.5, 0, .75, .5), "Details"); p.done()

# maquette de la ville : le vrai plan, au 1/245
K = 1 / 245.; MX, MYY = 1.55, -2.7; p = Part(S, "Maquette_Table", cp); M = T(MX, MYY, 0)
p.lathe([(.52, 0), (.56, .08), (.30, .18), (.22, .50), (.40, .74), (1.26, .80), (1.30, .84), (1.30, .92), (1.24, .92)], 24, BO, "Bois", M, cap=False); p.lathe([(1.305, .85), (1.325, .85), (1.325, .90), (1.305, .90)], 24, OR, "Metal", M, cap=False)
nd = 40; p.lathe([(1.25, .915), (1.075, .915)], nd, (1, 1, 1), "Details", M, cap=False)      # couronne de glyphes, prise dans l'atlas
for i in range(1, nd + 1):
    a = i - 1; q = [(1.25, a), (1.25, a + 1), (1.075, a + 1), (1.075, a)]; p.U[-i] = [(.25 + ra * .1944 * math.cos(TAU * t / nd), .75 + ra * .1944 * math.sin(TAU * t / nd)) for ra, t in ((1.25, nd - i), (1.25, nd - i + 1), (1.075, nd - i + 1), (1.075, nd - i))]
p.done()
p = Part(S, "Maquette_Ville", cp, uv=2.2); M = T(MX, MYY, .917); BM = M @ T(0, 0, 0)
def couronne(r0, r1, z, c, m, n=40): p.add([(r * K * math.cos(TAU * i / n), r * K * math.sin(TAU * i / n), z) for r in (r0, r1) for i in range(n)], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], c, m, M, keep=True)
couronne(39.5, 268, .000, (.72, .62, .53), "Dallage"); couronne(30, 39.5, -.0005, (.16, .34, .46), "Metal"); p.add([(30 * K * math.cos(TAU * i / 32), 30 * K * math.sin(TAU * i / 32), .003) for i in range(32)], [tuple(range(32))], (.90, .78, .64), "Dallage", M, keep=True)
p.lathe([(269 * K, -.004), (270 * K, .012), (266 * K, .012), (265 * K, 0)], nd, OR, "Metal", M, cap=False); p.lathe([(30.6 * K, 0), (30.6 * K, .006), (29.4 * K, .006), (29.4 * K, .003)], 32, SA, "Pierre", M, cap=False); p.lathe([(40.6 * K, 0), (40.6 * K, .006), (39.4 * K, .006), (39.4 * K, 0)], 32, SA, "Pierre", M, cap=False)
for r_, w_ in ((74, 6), (114, 8), (161, 8), (216, 9)):      # rues en anneau, interrompues la ou elles le sont vraiment
    n = 48
    for i in range(n):
        a0, a1 = TAU * i / n, TAU * (i + 1) / n; m = (a0 + a1) / 2; x, y = CX + r_ * math.cos(m), CY + r_ * math.sin(m)
        if math.hypot(x, y - 246) < 46 or math.hypot(x, y + 4.6) < 15 or any(math.hypot(x - a_, y - b_) < e_ for a_, b_, e_ in LM.values()): continue
        p.add([(q * K * math.cos(a), q * K * math.sin(a), .0045) for q in (r_ - w_ / 2, r_ + w_ / 2) for a in (a0, a1)], [(0, 2, 3, 1)], (.95, .86, .72), "Pierre", M, keep=True)
for i, a in enumerate(AV):      # avenues, ponts et alignements d'arbres
    r1 = {0: 53, 1: 133}.get(i, 264); Q = M @ T(0, 0, 0, a - pi / 2); w_ = 9 * K; p.add([(-w_ / 2, 40 * K, .009), (w_ / 2, 40 * K, .009), (w_ / 2, r1 * K, .009), (-w_ / 2, r1 * K, .009)], [(0, 1, 2, 3)], (.98, .90, .77), "Pierre", Q, keep=True); p.box(0, 35 * K, -.004, 7.6 * K, 12.6 * K, .016, IV, "Pierre", M=Q, bottom=False)
    for k in range(6):
        r_ = 52 + k * 38
        if r_ > min(r1, 262): break
        for s_ in (-1, 1): p.lathe([(3.4 * K, 0), (0, 10 * K)], 5, [(.80, .46, .22), (.52, .54, .26), (.86, .56, .27)][(k + i) % 3], "Pierre", Q @ T(s_ * 8 * K, r_ * K, 0, k), cap=False)
def mfac(m, w, d, z, h, c, toit):
    """meme trame de fenetres que les vrais immeubles, a l'echelle"""
    nv = max(1, round(h / 4.5)) / 4; a, b = w * K / 2, d * K / 2; z0, z1 = z * K, (z + h) * K; vs = [(-a, -b, z0), (a, -b, z0), (a, b, z0), (-a, b, z0), (-a, -b, z1), (a, -b, z1), (a, b, z1), (-a, b, z1)]; uv = [[(k / 4, 0), (k / 4 + n, 0), (k / 4 + n, nv), (k / 4, nv)] for k, n in ((0, max(1, round(w / 4)) / 4), (1, max(1, round(d / 4)) / 4)) * 2]
    p.add(vs, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], c, "Facade", m, uv, keep=True); p.add(vs[4:], [(0, 1, 2, 3)], toit, "Pierre", m, keep=True)
for x, y, rz, w, d, hs, c, st, rf, kind, r_ in MODELE:
    if r_ > 250: continue
    m = M @ T((x - CX) * K, (y - CY) * K, 0, rz); z = 0; q = (1, .74, .5)
    for i, h in enumerate(hs): mfac(m, w * q[i], d * q[i], z, h, c, st); z += h
    s_ = q[len(hs) - 1]; wa, da = w * s_ * K, d * s_ * K; z *= K
    if kind < .4: p.lathe([(min(wa, da) * .40, z), (min(wa, da) * .30, z + 4.5 * K), (0, z + 7.5 * K)], 5, rf, "Metal", m, cap=False)
    elif kind < .75: p.box(0, 0, z, wa * .8, da * .8, 8 * K, rf, "Metal", M=m, top=(.35, .12), bottom=False)
    else: p.box(0, 0, z, 1.4 * K, 1.4 * K, 13 * K, rf, "Metal", M=m, top=.1, bottom=False)
m = M @ T(0, (-4.6 - CY) * K, 0); mfac(m, 14.2, 12, 0, 59.4, IV, SA); mfac(m, 12, 10.2, 59.4, 25, SA, IV); p.lathe([(5 * K, 85 * K), (2.4 * K, 92 * K), (0, 102 * K)], 8, CU, "Metal", m, cap=False); p.box(0, 8.5 * K, 58 * K, 11 * K, 6 * K, 2 * K, IV, "Pierre", M=m); p.ring(.030, .004, .004, 16, OR, "Metal", m @ T(0, 0, 112 * K))      # la tour ou se trouve le joueur, balcon et repere dore
for n_, (x, y, _) in LM.items():
    m = M @ T((x - CX) * K, (y - CY) * K, 0)
    if n_ == "Eaux": p.lathe([(19 * K, 0), (18 * K, 2 * K), (6 * K, 4 * K), (5 * K, 24 * K), (14 * K, 28 * K), (14 * K, 30 * K), (4.6 * K, 30 * K), (4.4 * K, 46 * K), (10.4 * K, 50 * K), (10.4 * K, 52 * K), (3.3 * K, 52 * K), (4.4 * K, 59 * K), (0, 66 * K)], 12, IV, "Pierre", m, cap=False); [p.box(math.cos(t) * r_ * K, math.sin(t) * r_ * K, z0 * K, 1.2 * K, w_ * K, (z1 - z0) * K, (.80, .88, .96), "Pierre", M=m, rz=t, bottom=False) for k in range(5) for t, r_, z0, z1, w_ in ((TAU * k / 5, 14.8, 2, 30, 4.5), (TAU * k / 5 + .6, 11, 30, 52, 3))]
    elif n_ == "Observatoire": p.lathe([(16 * K, 0), (16 * K, 18 * K), (17 * K, 18.5 * K), (17 * K, 19.6 * K), (12.5 * K, 20 * K), (12.5 * K, 42 * K), (13.6 * K, 42.5 * K), (13.6 * K, 44 * K)], 12, IV, "Facade", m, cap=False, u=3); p.lathe([(12.6 * K, 44 * K), (9 * K, 52 * K), (0, 56 * K)], 12, CU, "Metal", m, cap=False); p.tube([(0, 0, 50 * K), (5 * K, 12 * K, 59 * K)], 1.6 * K, 6, OR, "Metal", m)
    elif n_ == "Jardins":
        t = math.atan2(-y, -x) + pi / 2; z = 0
        for k, (w_, h) in enumerate(((38, 9), (29, 7.5), (20.5, 7), (12, 6.5))): p.box(0, 0, z * K, w_ * K, w_ * K, h * K, IV if k % 2 == 0 else SA, "Pierre", M=m, rz=t, bottom=False); z += h; [p.lathe([(2.0 * K, 0), (1.8 * K, 2 * K), (0, 4.4 * K)], 4, [(.40, .48, .24), (.72, .46, .22), (.52, .54, .26)][(q_ + k) % 3], "Pierre", m @ T(0, 0, z * K, t + q_ * pi / 2 + o) @ T(0, -(w_ / 2 - 2.6) * K, 0), cap=False) for q_ in range(4) for o in ((-.35, .35) if k < 2 else (0,))]
        p.box(0, -19.6 * K, 0, 2.4 * K, .8 * K, 9 * K, (.80, .88, .96), "Pierre", M=m @ T(0, 0, 0, t), bottom=False); p.lathe([(4.6 * K, z * K), (4.2 * K, (z + 6) * K), (0, (z + 10) * K)], 8, CU, "Metal", m, cap=False)
    else:
        z = 0
        for k in range(9): w_ = 21 - 1.35 * k; h = 13.5 - .5 * k; mfac(m @ T(0, 0, 0, .4 + k * .20), w_, w_, z, h, IV if k % 2 == 0 else SA, SA); z += h + .5
        p.lathe([(4.4 * K, z * K), (1 * K, (z + 9) * K), (0, (z + 21) * K)], 6, CU, "Metal", m, cap=False); p.ring(6.2 * K, .9 * K, .9 * K, 14, OR, "Metal", m @ T(0, 0, (z + 9) * K, 0, pi / 2 - .3))
m = M @ T((AQ[0][0] - CX) * K, (AQ[0][1] - CY) * K, 0, math.atan2(AQ[1][1] - AQ[0][1], AQ[1][0] - AQ[0][0])); la = 186
for i in range(10): u = (la - 13) / 10; p.wall_arch(u * K, 34 * K, 3 * K, u * .70 * K, 31 * K, IV, "Pierre", m @ T((13 + (i + .5) * u) * K, 0, 0), n=1)
p.box((13 + (la - 13) / 2) * K, 0, 34 * K, (la - 13) * K, 4.2 * K, 2 * K, SA, "Pierre", M=m); p.add([(13 * K, -1.4 * K, 36.3 * K), (la * K, -1.4 * K, 36.3 * K), (la * K, 1.4 * K, 36.3 * K), (13 * K, 1.4 * K, 36.3 * K)], [(0, 1, 2, 3)], (.16, .34, .46), "Metal", m, keep=True)
Mm = M @ T(0, (MY - CY) * K, 0); [p.lathe([(r_ * K, z * K), (r_ * K, (z + h) * K), ((r_ - 7) * K, (z + h + 2) * K)], 12, c, mt, Mm, cap=False, u=u_) for r_, z, h, c, mt, u_ in ((40, 0, 3, SA, "Pierre", 1), (37, 3, 3, SA, "Pierre", 1), (31, 6, 20, IV, "Facade", 6), (23, 26, 14, IV, "Facade", 5))]; p.lathe([(17 * K, 42 * K), (8 * K, 53 * K), (4 * K, 60 * K), (0, 61 * K)], 12, CU, "Metal", Mm, cap=False)
p.ring(RR * K, .030, .026, 30, IV, "Pierre_Gravee", Mm @ T(0, 0, (RZ - G) * K), u=12); [p.ring(RR * K, .034, .031, 1, OR, "Metal", Mm @ T(0, 0, (RZ - G) * K), a0=TAU * i / 12 - .05, a1=TAU * i / 12 + .05) for i in range(12)]
for s_ in (-1, 1): p.tube([Vector(q) * K for q in ((s_ * 20, 0, 35), (s_ * 40, 0, 73), (s_ * 45.5, 0, 99), (s_ * 45, 0, 125), (s_ * 27, 0, 167))], 3.2 * K, 5, CU, "Metal", Mm, r1=.4 * K)
p.done()
p = Part(S, "Maquette_Lueur", cp); p.ring(RR * K - .0175, .004, .012, 30, VIO, "Tech_Violet", Mm @ T(0, 0, (RZ - G) * K)); p.done()

# mobilier : table a dessin, bureau, tabouret, plans roules, coffre
p = Part(S, "Mobilier_Atelier", cp); M = T(-3.35, -1.75, 0, pi / 2 + .25)
for x in (-.75, .75): p.box(x, 0, 0, .10, .75, .08, BO, "Bois", M=M); p.box(x, .05, .08, .09, .12, .90, BO, "Bois", M=M)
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
    for j_, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        z_ = z; z = z + .005 * (j_ % 2); L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0); M = T(x0, y0, z, a); p.box(L / 2, 0, 0, L, .34, .16, SA, "Pierre", M=M, bottom=False); p.box(L / 2, 0, h - .14, L + .04, .38, .14, IV, "Pierre", M=M); n = max(2, round(L / .42))
        for i in range(n): p.lathe([(.08, .16), (.11, .34), (.06, .62), (.08, h - .14)], 4, IV, "Pierre", M @ T(L * (i + .5) / n, 0, 0), cap=False)
        z = z_
EDGE = [(-5.2, 1.0), (-5.2, 5.9)] + [(5.2 * math.cos(pi - pi * i / 8), 5.9 + 2.35 * math.sin(pi * i / 8)) for i in range(1, 8)] + [(5.2, 5.9), (5.2, 1.0)]
p = Part(S, "Balcon_Dalle", cb); p.uv = .25; p.slab([(x * 1.06, y + (.3 if y > 2 else -.28)) for x, y in EDGE][::-1], -.5, .5, (.82, .71, .60), "Dallage"); p.slab([(x * .98, y - .15) for x, y in EDGE][::-1], -1.1, .62, SA, "Pierre", bottom=True)
for x in (-3.9, -1.3, 1.3, 3.9): p.add([(x - .4, 1, -1.1), (x + .4, 1, -1.1), (x + .4, 6.6, -1.1), (x - .4, 6.6, -1.1), (x - .4, 1, -6), (x + .4, 1, -6), (x + .4, 3.2, -3.4), (x - .4, 3.2, -3.4)], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7)], IV, "Pierre")
for i in range(3): p.box((i - 1) * 13.0 / 3, .60, -.14, 3.24, .86, .155, SA, "Pierre")      # seuils : raccord net entre parquet et dallage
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
# table de lecture du balcon : livres eparpilles, l'un ouvert, plans, lanterne, encrier, siege
p = Part(S, "Balcon_Table_Livres", cb, uv=.6); pl = Part(S, "Balcon_Table_Lueur", cb); M = T(-3.75, 3.55, 0, pi / 2 - .12); TZ = .79; WD = (.52, .34, .22)
p.box(0, 0, TZ - .06, 1.75, .92, .06, WD, "Bois", M=M); p.box(0, 0, TZ - .15, 1.5, .70, .09, BO, "Bois", M=M, bottom=False)
for a in (-.74, .74):
    for b in (-.34, .34): p.lathe([(.05, 0), (.05, .06), (.03, .12), (.045, .40), (.03, .60), (.05, .66)], 6, BO, "Bois", M @ T(a, b, 0), cap=False)
p.box(0, 0, .16, 1.42, .05, .05, BO, "Bois", M=M); [p.box(a, 0, .16, .05, .64, .05, BO, "Bois", M=M) for a in (-.74, .74)]
p.open_book(M @ T(-.12, -.16, TZ, .10), .56, .38, (.40, .18, .18), "Bois", (.75, 0, 1, .25), "Details")
for x, y, z, r, w, d, h, c_ in ((.52, .16, 0, .35, .25, .34, .07, (.48, .20, .18)), (.50, .17, .07, .05, .24, .31, .05, (.24, .28, .40)), (.53, .15, .12, .62, .20, .28, .06, (.62, .46, .28)), (-.62, .20, 0, -.4, .23, .31, .06, (.34, .22, .42)), (-.60, .21, .06, .15, .20, .27, .045, (.30, .42, .36)), (.14, .30, 0, 1.35, .22, .30, .055, (.58, .40, .24)), (.58, -.26, 0, -.25, .19, .26, .05, (.30, .20, .40))): p.book(M @ T(x, y, TZ + z, r), w, d, h, c_, "Bois")
p.box(0, 0, 0, .20, .28, .05, (.48, .30, .18), "Bois", M=M @ T(-.30, .34, TZ + .03, .5, 0, .0) @ T(0, 0, 0, 0, .28))      # livre appuye
p.quad(M @ T(-.60, -.22, TZ + .004, -.3, -pi / 2) @ T(0, 0, -.16), .26, .32, (0, .1875, .25, .5), "Details"); p.lathe([(.035, 0), (.045, .02), (.04, .06), (.015, .075)], 7, (.22, .20, .30), "Metal", M @ T(.27, -.12, TZ)); p.tube([(.27, -.12, TZ + .04), (.33, -.08, TZ + .28)], .008, 4, (.92, .88, .80), "Bois", M, r1=.018)
m = M @ T(.02, .14, TZ); p.lathe([(.08, 0), (.08, .02), (.05, .035)], 6, OR, "Metal", m); p.lathe([(.075, .24), (.03, .30), (0, .31)], 6, OR, "Metal", m); [p.tube([(.065 * math.cos(TAU * i / 3), .065 * math.sin(TAU * i / 3), .03), (.065 * math.cos(TAU * i / 3), .065 * math.sin(TAU * i / 3), .25)], .006, 3, OR, "Metal", m) for i in range(3)]; pl.lathe([(0, .06), (.035, .12), (0, .20)], 5, LA, "Lampe", m, cap=False)
C = M @ T(.05, -.86, 0, pi + .25); p.box(0, 0, .44, .46, .44, .05, BO, "Bois", M=C); p.box(0, .20, .49, .46, .05, .56, BO, "Bois", M=C, top=.86); p.box(0, -.01, .49, .40, .36, .04, (.42, .22, .30), "Pierre", M=C); [p.box(a, b, 0, .05, .05, .44, BO, "Bois", M=C, bottom=False) for a in (-.19, .19) for b in (-.18, .18)]
p.book(T(-2.75, 2.65, 0, .8), .24, .32, .06, (.26, .34, .44), "Bois"); p.book(T(-2.72, 2.68, .06, .2), .22, .29, .05, (.56, .26, .22), "Bois")      # livres tombes au sol
p.done(); pl.done()
# piece : tapis, globe celeste, fauteuil, chandeliers
p = Part(S, "Piece_Details", cp, uv=.6); pl = Part(S, "Piece_Details_Lueur", cp); p.box(0.4, -7.7, .002, 2.9, 2.1, .012, OR, "Bois", rz=.06, bottom=False); p.box(0.4, -7.7, .014, 2.74, 1.94, .006, (.36, .20, .38), "Bois", rz=.06, bottom=False); p.box(0.4, -7.7, .02, 2.1, 1.3, .005, (.46, .28, .44), "Bois", rz=.06, bottom=False); p.ring(.42, .06, .004, 20, OR, "Metal", T(0.4, -7.7, .029, 0, pi / 2))
m = T(5.55, -.7, 0); [p.tube([(.32 * math.cos(TAU * i / 3), .32 * math.sin(TAU * i / 3), 0), (.10 * math.cos(TAU * i / 3), .10 * math.sin(TAU * i / 3), .55)], .025, 5, BO, "Bois", m) for i in range(3)]; p.ring(.44, .03, .05, 20, OR, "Metal", m @ T(0, 0, .95, .5)); p.ring(.44, .03, .05, 20, OR, "Metal", m @ T(0, 0, .95, 0, pi / 2)); p.rock(0, 0, .95, .34, .34, .34, (.28, .32, .46), "Metal", 2, sub=2, M=m, amp=0); p.tube([(0, 0, .50), (0, 0, 1.42)], .018, 5, OR, "Metal", m)
m = T(-4.75, -4.55, 0, pi / 2 + .5); [p.lathe([(.035, 0), (.05, .10), (.04, .17)], 6, BO, "Bois", m @ T(u, v, 0)) for u in (-.38, .38) for v in (-.28, .30)]; p.box(0, .02, .16, .76, .70, .16, BO, "Bois", M=m); p.coussin(m @ T(0, -.05, .30), .72, .64, .18, (.48, .24, .26), "Pierre", 8); p.coussin(m @ T(0, .24, .36, 0, pi / 2 - .16) @ T(0, .36, -.10), .76, .82, .20, (.44, .22, .24), "Pierre", 8); [p.box(s * .42, -.02, .16, .11, .74, .46, BO, "Bois", M=m) for s in (-1, 1)]; p.book(m @ T(.05, -.1, .475, .5), .22, .30, .05, (.26, .34, .44), "Bois")
for x, y in ((-2.0, -9.2), (6.0, -8.7)): m = T(x, y, 0); p.lathe([(.20, 0), (.20, .05), (.04, .12), (.03, 1.45), (.12, 1.5), (.12, 1.54)], 7, OR, "Metal", m); p.lathe([(.04, 1.54), (.04, 1.70)], 6, (.90, .84, .70), "Pierre", m); pl.lathe([(0, 1.70), (.03, 1.76), (0, 1.86)], 5, LA, "Lampe", m, cap=False)
p.done(); pl.done()
p = Part(S, "Tour_Ingenieur", cb); M = T(0, -4.6, 0)      # la tour elle-meme, visible depuis la place
fac(p, T(0, -4.6, 0), 14.2, 12, G, 59.4 - 0.0, IV); fac(p, T(0, -4.6, 0), 12.0, 10.2, 7.4, 18, SA); p.box(0, -4.6, 6.7, 15.2, 12.6, .8, IV, "Pierre"); p.box(0, -4.6, -.62, 15.0, 12.6, .3, IV, "Pierre"); p.box(0, -4.6, 25.4, 13, 11.2, 1, IV, "Pierre")
for sx in (-1, 1):
    for sy in (-1, 1): p.box(sx * 7.3, -4.6 + sy * 6, G, 1.6, 1.6, 71, SA, "Pierre", top=.7, bottom=False)
p.lathe([(5, 26.4), (4.4, 29.5), (2.4, 32.5), (.5, 34), (.1, 42)], 10, CU, "Metal", T(0, -4.6, 0), cap=False); p.done()

# ------------------------------------------------------------------ Z2 : la place
O2 = T(CX, CY, G); p = Part(S, "Place_Medaillon", cq); p.disc(O2 @ T(0, 0, .012), 3.6, (.75, .75, .2485), "Details"); p.done(False)
p = Part(S, "Place_Mobilier", cq); p.bev = .014
def bench(x, y, rz, L=2.4):
    M = O2 @ T(x, y, 0, rz); p.box(0, 0, .40, L, .62, .12, IV, "Pierre", M=M); p.box(0, .26, .52, L, .12, .5, IV, "Pierre", M=M, top=(1, .7)); [p.box(s * L * .36, 0, 0, .34, .5, .40, SA, "Pierre", M=M) for s in (-1, 1)]
bench(4.5, 1.2, -pi / 2); bench(4.5, -2.2, -pi / 2); bench(-4.5, -.6, pi / 2)
def bac(x, y, rz, L, seed):           # jardinieres basses : limites de la zone
    M = O2 @ T(x, y, 0, rz); p.box(0, 0, 0, L, 1.1, .55, SA, "Pierre", M=M, bottom=False); p.box(0, 0, .55, L + .12, 1.22, .1, IV, "Pierre", M=M); g = random.Random(seed)
    for i in range(int(L / .62)): p.rock(-L / 2 + .4 + i * .62, g.uniform(-.1, .1), .82, .42, .46, .34 + g.random() * .16, g.choice([(.40, .45, .22), (.50, .50, .24), (.62, .46, .22)]), "Pierre", seed * 20 + i, M=M)
bac(4.9, 4.9, pi / 2, 3.4, 3); bac(-4.9, 3.0, pi / 2, 3.2, 4); bac(-4.9, -4.4, pi / 2, 3.4, 5); bac(4.9, -5.8, pi / 2, 3.0, 6); bac(-2.0, -8.6, 0, 4.4, 7); bac(2.9, 8.7, 0, 3.6, 8)
# stele
M = O2 @ T(3.3, 5.6, 0, -.45); p.box(0, 0, 0, 1.0, .5, .3, SA, "Pierre", M=M); p.box(0, 0, .3, .8, .26, 1.5, IV, "Pierre", M=M, top=.94); p.quad(M @ T(0, -.137, .78, 0, .012), .66, .66, (0, .5, .5, 1), "Details"); p.quad(M @ T(0, -.137, .4, 0, .012), .6, .34, (.75, .30, 1, .48), "Details")
p.done()
p = Part(S, "Place_Fontaine", cq, uv=.35); pw = Part(S, "Place_Fontaine_Eau", cq); po = Part(S, "Place_Fontaine_Bassin", cq); M = O2 @ T(-9.4, .4, 0)      # fontaine
p.lathe([(2.3, 0), (2.3, .55), (2.45, .6), (2.45, .72), (2.05, .72), (2.05, .3)], 16, IV, "Pierre", M, cap=False); p.lathe([(.55, .2), (.32, .6), (.26, 1.5), (1.05, 1.85), (1.10, 1.95), (.95, 1.95), (.9, 1.85)], 12, SA, "Pierre", M, cap=False); p.lathe([(.16, 1.8), (.12, 2.5), (.5, 2.7), (.42, 2.72), (0, 2.7)], 10, SA, "Pierre", M, cap=False); p.ring(.34, .07, .07, 16, OR, "Metal", M @ T(0, 0, 3.1, .9))
for r, z in ((2.08, .55), (.93, 1.9)): po.add([(r * math.cos(TAU * i / 16), r * math.sin(TAU * i / 16), z) for i in range(16)], [tuple(range(16))], (.14, .28, .36), "Eau", M, keep=True)
for i in range(6): a = TAU * i / 6; d = Vector((math.cos(a), math.sin(a), 0)); pw.fall([M @ (d * q + Vector((0, 0, z))) for q, z in ((.95, 1.96), (1.14, 1.97), (1.30, 1.5), (1.38, .56))], .42, (1, .97, .95), "Cascade", (-d.y, d.x, 0), .5, tile=1.2)
p.done(); pw.done(False); po.done(False)
p = Part(S, "Place_Terrasse", cq, uv=.6)      # terrasse de cafe, charrette, caisses : la vie quotidienne
face_c = lambda x, y: math.atan2(-x, y)      # oriente -Y vers le centre de la place
GENS = []      # (geste, x, y, regard) : habitants installes, animes dans Unity
def chaise(m): p.box(0, 0, .42, .40, .38, .05, BO, "Bois", M=m); p.box(0, .17, .47, .40, .04, .42, BO, "Bois", M=m, top=.85); [p.box(u, v, 0, .04, .04, .42, BO, "Bois", M=m, bottom=False) for u in (-.16, .16) for v in (-.15, .15)]
for i, (x, y, a) in enumerate(((8.3, .6, .3), (10.9, -1.9, 1.1), (10.6, 3.2, 2.2))):
    M = O2 @ T(x, y, 0, a); p.lathe([(.26, 0), (.26, .04), (.05, .10), (.04, .70), (.44, .73), (.44, .77)], 10, BR, "Metal", M); p.lathe([(.045, .77), (.055, .87), (.05, .87), (0, .79)], 6, (.86, .78, .66), "Pierre", M @ T(.15, .1, 0), cap=False); p.lathe([(.06, .77), (.09, .84), (.04, .94), (.05, .99)], 7, (.30, .42, .46), "Pierre", M @ T(-.12, -.08, 0))
    for k in range(3):
        b = TAU * k / 3 + .5; q = T(x, y, 0, a + b) @ T(0, .85, 0); chaise(O2 @ q)
        if k < 2: GENS.append(("assis_boit" if (k + i) % 2 else "assis_parle", *q.translation.xy, x, y))
M = O2 @ T(9.6, .6, 0, 0)      # pergola et lampions au-dessus des tables
for x in (-2.6, 2.6): [p.box(x, y, 0, .16, .16, 3.0, BO, "Bois", M=M, bottom=False) for y in (-3.6, 3.9)]; p.box(x, .15, 3.0, .14, 8.0, .16, BO, "Bois", M=M)
for i in range(7): p.box(0, -3.6 + 1.25 * i, 3.16, 5.9, .09, .12, (.56, .38, .25), "Bois", M=M)
M = O2 @ T(6.9, -4.6, 0, .7); p.box(0, 0, .55, 1.1, 1.9, .08, BO, "Bois", M=M); [p.box(s * .55, 0, .63, .05, 1.9, .32, (.56, .38, .25), "Bois", M=M) for s in (-1, 1)]; p.box(0, .93, .63, 1.1, .05, .32, (.56, .38, .25), "Bois", M=M); [p.ring(.44, .07, .07, 14, BR, "Metal", M @ T(s * .68, .2, .46, pi / 2)) for s in (-1, 1)]; [p.box(s * .68, .2, .425, .05, .90, .07, BO, "Bois", M=M) for s in (-1, 1)]; [p.box(s * .68, .2, .01, .05, .07, .90, BO, "Bois", M=M) for s in (-1, 1)]; p.tube([(-.72, .2, .46), (.72, .2, .46)], .04, 5, BO, "Bois", M); [p.tube([(s * .45, -.9, .6), (s * .40, -2.0, .02)], .035, 5, BO, "Bois", M) for s in (-1, 1)]
for i, (x, y) in enumerate(((-.25, .5), (.22, .45), (-.2, -.1), (.25, -.15), (0, -.6))): p.rock(x, y, .80, .24, .24, .20, ((.80, .42, .18), (.50, .54, .24), (.72, .30, .22))[i % 3], "Pierre", i, M=M)
p.done()
p = Part(S, "Place_Marche", cq, uv=.6); pl = Part(S, "Place_Marche_Lueur", cq)
TOILES = [((.62, .20, .22), (.92, .84, .68)), ((.22, .40, .46), (.92, .84, .68)), ((.80, .54, .20), (.40, .24, .36)), ((.44, .28, .52), (.90, .78, .54)), ((.34, .46, .28), (.94, .86, .70)), ((.70, .36, .22), (.92, .84, .68))]
def fruits(m, x, y, z, n, col, s=.07): [p.rock(x + s * 1.9 * (i % 3 - 1), y + s * 1.8 * (i // 3 - .5), z + s * (.7 + (1.2 if i > 5 else 0)), s, s, s, col, "Pierre", i, 0, M=m, amp=0) for i in range(n)]
def caisse(m, x, y, z, w, d, h, a=0., c=(.56, .38, .25)): p.box(x, y, z, w, d, h, c, "Bois", M=m, rz=a); p.box(x, y, z + h * .72, w * 1.04, d * 1.04, .05, BO, "Bois", M=m, rz=a, bottom=False); p.box(x, y, z + h * .14, w * 1.04, d * 1.04, .05, BO, "Bois", M=m, rz=a, bottom=False)
def tonneau(m, x, y, h=.85): p.lathe([(.26, 0), (.33, h * .5), (.26, h)], 9, (.50, .33, .22), "Bois", m @ T(x, y, 0)); [p.lathe([(r, z), (r, z + .05)], 9, BR, "Metal", m @ T(x, y, 0), cap=False) for r, z in ((.295, h * .20), (.297, h * .74))]
def etal(x, y, k, genre, L=2.6):
    """etal : comptoir, toile rayee, marchandises. Le marchand est derriere, face au centre"""
    m = O2 @ T(x, y, 0, face_c(x, y)); c1, c2 = TOILES[k]; p.box(0, 0, .82, L, 1.0, .07, (.56, .38, .25), "Bois", M=m); p.add([(-L / 2, -.46, .02), (L / 2, -.46, .02), (L / 2, -.46, .82), (-L / 2, -.46, .82)], [(0, 1, 2, 3)], mul(c1, .85), "Pierre", m, keep=True)
    [p.box(a, b, 0, .09, .09, 2.45 if b > 0 else 2.10, BO, "Bois", M=m, bottom=False) for a in (-L / 2 + .05, L / 2 - .05) for b in (-.46, .60)]; n = 7; u = (L + .3) / n
    for i in range(n):
        a = -(L + .3) / 2 + i * u; b = a + u; h = .07 if i % 2 else 0; p.add([(a, -.95, 1.98), (b, -.95, 1.98), (b, -.10, 2.36), (a, -.10, 2.36), (b, .75, 2.52), (a, .75, 2.52), (a, -.97, 1.78), ((a + b) / 2, -.97, 1.70), (b, -.97, 1.78)], [(0, 1, 2, 3), (3, 2, 4, 5), (6, 7, 8, 1, 0)], c1 if i % 2 else c2, "Pierre", m, keep=True); p.add([(a, -.95, 1.95), (b, -.95, 1.95), (b, .75, 2.49), (a, .75, 2.49)], [(3, 2, 1, 0)], mul(c1 if i % 2 else c2, .7), "Pierre", m, keep=True)
    if genre == "fruits":
        for i, c in enumerate(((.82, .42, .18), (.52, .56, .24), (.72, .24, .20), (.86, .70, .30))): X = -L / 2 + .42 + i * (L - .84) / 3; p.box(X, -.10, .89, .52, .62, .12, BO, "Bois", M=m, rx=.16, bottom=False); fruits(m, X, -.10, 1.02, 7, c)
    if genre == "pots":
        for i in range(7): s = (.9, 1.25, .8, 1.1)[i % 4]; p.lathe([(.06 * s, .89), (.12 * s, .89 + .10 * s), (.045 * s, .89 + .24 * s), (.07 * s, .89 + .29 * s)], 7, (TE, (.30, .42, .46), OR, RO, (.44, .28, .40))[i % 5], "Pierre", m @ T(-L / 2 + .3 + i * (L - .6) / 6, -.22 + .32 * (i % 2), 0), cap=False)
    if genre == "tissus":
        for i in range(6): p.tube([(-L / 2 + .3 + i * (L - .6) / 5, -.38, .97), (-L / 2 + .3 + i * (L - .6) / 5, .32, .97)], .09, 7, TOILES[(i + k) % 6][i % 2], "Pierre", m)
        for i in range(3): p.box(-L / 2 + .55 + i * .75, .62, 1.05, .56, .03, 1.15, TOILES[(i + 2) % 6][0], "Pierre", M=m)
    if genre == "lampes":
        for i in range(5): X = -L / 2 + .35 + i * (L - .7) / 4; Z = 1.62 + .10 * (i % 2); p.tube([(X, -.40, Z + .14), (X, -.40, 2.2)], .006, 3, BR, "Metal", m); p.lathe([(.075, Z + .07), (.02, Z + .15)], 6, OR, "Metal", m @ T(X, -.40, 0), cap=False); pl.lathe([(0, Z - .11), (.08, Z), (0, Z + .10)], 6, LA, "Lampe", m @ T(X, -.40, 0), cap=False)
        for i in range(4): X = -L / 2 + .4 + i * .58; p.lathe([(.08, .89), (.03, .93), (.03, 1.02), (.09, 1.08)], 7, OR, "Metal", m @ T(X, .05, 0), cap=False); pl.lathe([(.07, 1.08), (0, 1.22)], 6, LA, "Lampe", m @ T(X, .05, 0), cap=False)
    if genre == "pain":
        for i in range(9): p.rock(-L / 2 + .32 + (i % 5) * .48, -.22 + .32 * (i // 5), .96, .17, .10, .08, ((.78, .52, .26), (.68, .42, .20))[i % 2], "Pierre", i, 1 if i < 4 else 0, M=m, amp=.05)
    caisse(m, L / 2 + .45, .25, 0, .55, .5, .5, .3); caisse(m, L / 2 + .42, .28, .5, .42, .38, .36, .8); tonneau(m, -L / 2 - .45, .3)
    q = T(x, y, 0, face_c(x, y)) @ T(-.2, 1.02, 0); GENS.append(("vendeur", *q.translation.xy, 0, 0))
etal(-7.6, 12.8, 1, "tissus"); etal(7.8, 12.6, 0, "fruits"); etal(9.2, -11.6, 3, "lampes"); etal(-8.6, -11.8, 4, "pots"); etal(4.4, -12.4, 5, "pain", 2.2)
# petit comptoir au bord de la zone de marche : ses marchandises, creees dans Unity, se prennent en main
m = O2 @ T(-3.62, 2.3, 0, pi / 2); p.box(0, 0, .80, 1.5, .62, .05, (.56, .38, .25), "Bois", M=m); p.box(0, 0, .74, 1.56, .68, .06, BO, "Bois", M=m, bottom=False); [p.box(u, v, 0, .08, .08, .74, BO, "Bois", M=m, bottom=False) for u in (-.68, .68) for v in (-.26, .26)]; p.box(0, 0, .22, 1.36, .50, .04, BO, "Bois", M=m); caisse(m, -.34, 0, .26, .44, .38, .28); caisse(m, .30, .02, .26, .40, .36, .24, .2)
p.box(0, .0, .852, .62, .64, .004, (.62, .20, .22), "Pierre", M=m, bottom=False)
for x, y in ((-12.6, 5.4), (13.4, 5.8), (12.9, -5.4)): tonneau(O2, x, y); tonneau(O2, x + .55, y + .35, .7); caisse(O2, x - .5, y + .6, 0, .6, .55, .5, x)
# echoppes : six maisons d'un etage au bord du canal
def echoppe(deg, k, genre):
    a = math.radians(deg); m = O2 @ T(24.2 * math.cos(a), 24.2 * math.sin(a), 0, a - pi / 2 + pi) @ T(0, 0, 0, pi) if False else O2 @ T(24.2 * math.cos(a), 24.2 * math.sin(a), 0, face_c(math.cos(a), math.sin(a))); w, d = 9.0, 5.6; c = (IV, SA, RO)[k % 3]; c1, c2 = TOILES[k]; u = w / 3; F = -d / 2
    for i in range(3): p.wall_arch(u, 3.9, .4, 2.2, 3.15, c, "Pierre", m @ T((i - 1) * u, F, 0), n=6)
    b, f, h = w / 2, d / 2, 3.9; p.add([(-b, F, 0), (-b, f, 0), (-b, f, h), (-b, F, h), (b, F, 0), (b, f, 0), (b, f, h), (b, F, h)], [(0, 3, 2, 1), (4, 5, 6, 7), (1, 2, 6, 5)], c, "Pierre", m, keep=True); y1 = F + 1.9; p.add([(-b, y1, 0), (b, y1, 0), (b, y1, h), (-b, y1, h)], [(0, 1, 2, 3)], (.62, .44, .32), "Bois", m, keep=True); p.add([(-b, F, h - .02), (b, F, h - .02), (b, y1, h - .02), (-b, y1, h - .02)], [(3, 2, 1, 0)], (.40, .28, .22), "Bois", m, keep=True); p.add([(-b + .02, F, 0), (-b + .02, y1, 0), (-b + .02, y1, h), (-b + .02, F, h), (b - .02, F, 0), (b - .02, y1, 0), (b - .02, y1, h), (b - .02, F, h)], [(0, 1, 2, 3), (7, 6, 5, 4)], (.62, .44, .32), "Bois", m, keep=True)
    p.box(0, 0, h, w + .5, d + .5, .3, SA, "Pierre", M=m); fac(p, m, w, d - .3, h + .3, 4.5, c); z = h + 4.8; p.box(0, 0, z, w + .7, d + .5, .35, SA, "Pierre", M=m); p.box(0, 0, z + .35, w + .3, d + .1, 2.2, (TE, CU, (.52, .36, .32))[k % 3], "Metal" if k % 3 == 1 else "Pierre", M=m, top=(.72, .06), bottom=False); p.box(w * .30, .7, z + .35, .7, .7, 2.6, c, "Pierre", M=m, bottom=False)
    for i in range(3):      # etageres eclairees au fond, marchandises
        X = (i - 1) * u; pl.lathe([(0, 2.55), (.13, 2.72), (0, 2.92)], 5, LA, "Lampe", m @ T(X, F + 1.0, 0), cap=False)
        if i != 1:
            for z_ in (.95, 1.65): p.box(X, y1 - .16, z_, 2.0, .30, .05, BO, "Bois", M=m, bottom=False)
            if genre == "livres": [p.quad(m @ T(X, y1 - .30, z_), 1.9, .52, (.02 + .2 * i, .004, .30 + .2 * i, .13), "Details") for z_ in (1.0, 1.7)]
            else:
                for j in range(8): z_ = (1.0, 1.7)[j // 4]; X_ = X - .72 + (j % 4) * .48; cc = TOILES[(j + k) % 6][j % 2]; p.box(X_, y1 - .18, z_, .30, .2, .22 + .1 * (j % 3), cc, "Pierre", M=m, bottom=False) if genre in ("tissus", "pain") else p.lathe([(.07, z_), (.13, z_ + .12), (.05, z_ + .28)], 6, cc, "Pierre", m @ T(X_, y1 - .18, 0), cap=False)
            p.box(X, F + .10, .0, 2.15, .5, .85, (.50, .34, .23), "Bois", M=m, bottom=False)      # comptoir dans la baie
    for i in range(5):      # auvent
        X0 = -u * .62 + i * u * 1.24 / 5; X1 = X0 + u * 1.24 / 5; p.add([(X0, F - 1.35, 2.75), (X1, F - 1.35, 2.75), (X1, F - .22, 3.45), (X0, F - .22, 3.45), (X0, F - 1.35, 2.52), (X1, F - 1.35, 2.52)], [(0, 1, 2, 3), (4, 5, 1, 0), (3, 2, 1, 0)], c1 if i % 2 else c2, "Pierre", m, keep=True)
    M_ = m @ T(-w / 2 + .6, F - .2, 3.2); p.box(0, -.55, 0, .05, 1.1, .05, BR, "Metal", M=M_); p.box(0, -.72, -.72, .07, .62, .66, (.40, .26, .17), "Bois", M=M_); p.ring(.21, .05, .10, 12, OR, "Metal", M_ @ T(0, -.72, -.39, pi / 2))      # enseigne
    for i in (0, 2):      # balconnieres fleuries
        X = (i - 1) * 2.0; p.box(X, F - .12, h + .42, 1.5, .34, .26, (.50, .34, .23), "Bois", M=m); [p.rock(X - .5 + .5 * j, F - .14, h + .78, .28, .22, .20, ((.46, .50, .24), (.78, .36, .34), (.84, .62, .30))[(j + k) % 3], "Pierre", j + k, 0, M=m) for j in range(3)]
for k, (deg, ge) in enumerate(((47, "livres"), (133, "tissus"), (-3, "pain"), (180.5, "pots"), (-59, "tissus"), (-123, "pots"))): echoppe(deg, k, ge)
# guirlandes de lampions entre lampadaires et maisons
def guirlande(a, b, n=6, creux=.9):
    a, b = O2 @ Vector(a), O2 @ Vector(b); f = lambda t: a.lerp(b, t) - Vector((0, 0, creux * 4 * t * (1 - t))); p.tube([f(i / n) for i in range(n + 1)], .016, 3, BR, "Metal")
    for i in range(1, n): q = f(i / n); pl.lathe([(0, -.24), (.10, -.13), (0, -.02)], 5, (LA, (1., .52, .30), (1., .82, .50))[i % 3], "Lampe", T(*q), cap=False)
for a, b in (((-6.2, 7.4, 4.1), (-5.6, 14.4, 4.1)), ((6.2, 7.4, 4.1), (5.6, 14.4, 4.1)), ((-6.2, -7.6, 4.1), (-5.6, -14.4, 4.1)), ((6.2, -7.6, 4.1), (5.6, -14.4, 4.1)), ((6.2, 7.4, 4.1), (7.0, 4.5, 3.2)), ((6.2, -7.6, 4.1), (7.0, -3.0, 3.2)), ((-5.6, -14.4, 4.1), (5.6, -14.4, 4.1)), ((-6.2, 7.4, 4.1), (-6.2, -7.6, 4.1))): guirlande(a, b, 8 if abs(a[1] - b[1]) > 12 or abs(a[0] - b[0]) > 9 else 5)
p.done(); pl.done()
GENS += [("parle", -7.4, -4.6, -9.0, -4.4), ("ecoute", -8.9, -4.3, -7.4, -4.6), ("musicien", -7.6, 5.7, -4, 3), ("enfant", -9.0, 4.4, -7.6, 5.7), ("ecoute", -9.4, 6.0, -7.6, 5.7), ("enfant", -6.9, -2.2, -9.4, .4), ("graines", 1.9, -10.6, 3.5, -10.2), ("parle", 7.2, 10.8, 8.2, 12.6), ("parle", 12.6, 9.8 - 3, 14, 8), ("ecoute", 14.0, 7.8, 12.6, 6.8), ("ecoute", 9.8, -9.9, 9.2, -11.6), ("parle", -13.6, -3.2, -12.2, -4.2), ("ecoute", -12.3, -4.2, -13.6, -3.2), ("vendeur", -4.75, 2.3, -3.4, 2.3)]
def tree(p, x, y, s, seed):
    M = O2 @ T(x, y, 0, seed); g = random.Random(seed); p.lathe([(1.5, 0), (1.5, .45), (1.25, .45), (1.25, .3)], 10, SA, "Pierre", M, cap=False); p.lathe([(1.25, .3), (0, .3)], 10, (.34, .25, .19), "Pierre", M, cap=False); top = [(-1.0, .3, 3.6), (1.1, -.2, 3.9), (.1, .9, 4.6)]
    p.tube([(0, 0, .2), (.12, .05, 1.4), (0, 0, 2.6 * s)], .22, 6, BO, "Bois", M, r1=.13)
    for i, t in enumerate(top): p.tube([(0, 0, 2.2 * s), Vector(t) * s], .1, 5, BO, "Bois", M, r1=.04); p.rock(t[0] * s, t[1] * s, t[2] * s, 1.35 * s, 1.35 * s, .95 * s, [(.80, .46, .22), (.86, .56, .27), (.74, .38, .21)][i], "Pierre", seed * 7 + i, sub=2 if s > 1.2 and i == 2 else 1, M=M, amp=.35)
p = Part(S, "Arbres_Place", cq)
for i, (x, y) in enumerate(((-9.5, 8), (10, 9.5), (-10.5, -7), (10.5, -8.5))): tree(p, x, y, 1.25 if i < 4 else 1.1, i + 1)
p.done()
p = Part(S, "Lampadaires", cq); pl = Part(S, "Lampadaires_Lueur", cq)      # calices, repris de la scene d'origine
def calice(x, y):
    M = O2 @ T(x, y, 0); p.lathe([(.42, 0), (.40, .25), (.14, .9), (.12, 3.45), (.80, 4.15), (.80, 4.22)], 7, BR, "Metal", M, cap=False); pl.lathe([(.78, 4.20), (0, 4.42)], 7, LA, "Lampe", M, cap=False)
for x, y in ((-6.2, 7.4), (6.2, 7.4), (-6.2, -7.6), (6.2, -7.6)) + tuple((s * 5.6, 14.4) for s in (-1, 1)) + tuple((s * 6, 50 + 18 * k) for k in range(3) for s in (-1, 1)) + ((-5.6, -14.4), (5.6, -14.4), (-6, -50), (6, -50)): calice(x, y)
p.done(); pl.done()
p = Part(S, "Statues_Place", cq)
for s in (-1, 1):
    M = O2 @ T(s * 11.5, 24, 0, -s * .3); p.box(0, 0, 0, 4.2, 4.2, .6, SA, "Pierre", M=M); p.box(0, 0, .6, 3.0, 3.0, 2.6, IV, "Pierre", M=M, top=.92); p.quad(M @ T(0, -1.48, .95, 0, .046), 1.9, 1.9, (.75, .25, 1, .5), "Details"); p.box(0, 0, 3.2, 3.2, 3.2, .3, SA, "Pierre", M=M)
    p.person(M @ T(0, 0, 3.5), 7.2, (.84, .76, .65), "Pierre", 'up' if s < 0 else 'pray', seg=10); 
    if s < 0: p.ring(.95, .24, .24, 16, OR, "Metal", M @ T(0, -.36, 3.5 + 8.0))
p.done()
p = Part(S, "Bannieres_Place", cq)
for a in (math.radians(77), math.radians(103), math.radians(-76), math.radians(-104)):
    M = O2 @ T(28 * math.cos(a), 28 * math.sin(a), 0, a - pi / 2); p.lathe([(.32, 0), (.32, .4), (.09, .6), (.07, 9.2), (.16, 9.3), (0, 9.7)], 7, BR, "Metal", M, cap=False); p.box(0, 0, 8.6, 2.3, .09, .09, BR, "Metal", M=M)
    p.quad(M @ T(0, -.07, 4.4), 2.0, 4.15, (.5, 0, .75, .5), "Details"); p.quad(M @ T(0, .07, 4.4, pi), 2.0, 4.15, (.5, 0, .75, .5), "Details")
p.done()

# ------------------------------------------------------------------ vie de la ville : objets separes, places sur des trajets d'empties a suivre dans Unity
# habitants : images plates animees (passants.py). Ici une seule pose ; Unity choisit la pose, l'angle de vue et le sens de chacun.
GE = ["parle", "ecoute", "vendeur", "assis_boit", "assis_parle", "musicien", "enfant", "graines"]
def image_h(nom, mat, uv, q):
    p = Part(S, nom, cx); u0, v0, u1, v1 = uv; p.quad(T(0, 0, -.029), .97, 1.94, uv, mat); o = p.done(False); o.location = q; v = Vector((CX, CY, 0)) - Vector(q); o.rotation_euler.z = math.atan2(v.y, v.x) + pi / 2; return o
def path(name, pts): [S.empty(f"Trajet_{name}_{i + 1:02d}", cx, q, 0, 'SPHERE', .4) for i, q in enumerate(pts)]; return [Vector(q) for q in pts]
def along(P, t, loop):
    n = len(P) if loop else len(P) - 1; u = (t % 1) * n; i = int(u); a, b = P[i % len(P)], P[(i + 1) % len(P)]; return a.lerp(b, u - i), (b - a).normalized()
g = random.Random(15); k = 0
def walk(name, pts, m, loop=False, ec=(.4, 1.6)):
    global k
    P = path("Passants_" + name, pts)
    for i in range(m):
        q, d = along(P, (i + g.uniform(.1, .8)) / m, loop); q = q + Vector((-d.y, d.x, 0)) * g.choice([-1, 1]) * g.uniform(*ec); h = (k * 5 + i) % 8; k += 1; c = (h % 2) * 10 + g.randrange(10); r = (h % 4) // 2 * 5 + 2; image_h(f"Passant_{k:02d}_H{h}", "Marche_" + "AB"[h // 4], (c / 20, 1 - (r + 1) / 10, (c + 1) / 20, 1 - r / 10), q)
for i, a in enumerate(AV):
    c_, s_ = math.cos(a), math.sin(a); walk(f"Avenue_{i + 1}", [(CX + r * c_, CY + r * s_, G + .31) for r in ((43, 52) if i == 0 else (43, 60, 78, 96))], 2 if i == 0 else 3)
walk("Place", [(CX + 18.0 * math.cos(TAU * i / 16), CY + 18.0 * math.sin(TAU * i / 16), G) for i in range(16)], 12, True, (.1, 1.0))
walk("Quai", [(CX + 45.5 * math.cos(TAU * i / 12 + .1), CY + 45.5 * math.sin(TAU * i / 12 + .1), G + .01) for i in range(12)], 6, True)
walk("Traversee_Avenue_Nord", [(CX - 13, CY + 10.9, G), (CX - 4, CY + 11.0, G), (CX + 4, CY + 11.3, G), (CX + 13, CY + 12.2 - 1.0, G)], 4, False, (.0, .35)); walk("Traversee_Avenue_Sud", [(CX - 14, CY - 9.9, G), (CX - 4, CY - 10.0, G), (CX + 6, CY - 10.0, G), (CX + 14, CY - 9.6, G)], 4, False, (.0, .35))
for i, (nom, x, y, vx, vy) in enumerate(GENS):
    r = GE.index(nom); o = image_h(f"Geste_{i + 1:02d}_G{r}", "Gestes", (0, 1 - (r + 1) / 8, 1 / 16, 1 - r / 8), (CX + x, CY + y, G)); S.empty(f"Regard_{i + 1:02d}", cx, (CX + vx, CY + vy, G), 0, 'SPHERE', .1)
print("HABITANTS", k, "passants", len(GENS), "installes")
SH = vaisseaux.construire(S, cx); k2 = 0
for q_ in list(SH):      # versions allegees pour les trajets qui ne passent jamais a moins de 100 m
    o = bpy.data.objects.new("tmp", SH[q_].copy()); cx.objects.link(o); m = o.modifiers.new("d", 'DECIMATE'); m.ratio = .42; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.name = SH[q_].name + "_Loin"; SH[q_ + "_Loin"] = me; bpy.data.objects.remove(o)
def fly(name, pts, kinds, off=0.):
    global k2
    P = path("Vaisseaux_" + name, pts)
    for i, q_ in enumerate(kinds): q, d = along(P, (i + off) / len(kinds), True); k2 += 1; o = bpy.data.objects.new(f"S2_Vaisseau_{k2:02d}_{q_}", SH[q_]); o.location = q; o.rotation_euler = (0, 0, math.atan2(d.y, d.x) + pi / 2); cx.objects.link(o)
el = lambda cx_, cy_, a, b, z, dz, n=12: [(cx_ + a * math.cos(TAU * i / n), cy_ + b * math.sin(TAU * i / n), z + dz * math.sin(TAU * i / n * 2 + 1)) for i in range(n)]
fly("Proche", el(0, 118, 62, 62, -4, 5), ["Nacelle", "Barge", "Nacelle"], .33)
fly("Anneau", el(0, 246, 100, 60, 34, 12), ["Barge_Loin", "Nacelle_Loin", "Nacelle_Loin"], .15)
fly("Lointain", el(0, 300, 330, 190, 58, 16), ["Paquebot_Loin", "Barge_Loin", "Paquebot_Loin"], .55)

# ------------------------------------------------------------------ teleporteurs (modeles communs)
o = S.from_s1(["S1_TP_Mineur_Parvis_Pierre", "S1_TP_Mineur_Parvis_Lueur", "S1_TP_Majeur_Scene2_Pierre", "S1_TP_Majeur_Scene2_Lueur"], {"S1_Pierre": "Pierre", "S1_Pierre_Gravee": "Pierre_Gravee", "S1_Metal": "Metal", "S1_Tech_Violet": "Tech_Violet"})
TT = {"Pierre": ((.62, .52, .42), (.98, .90, .78)), "Pierre_Gravee": ((.62, .52, .42), (.98, .90, .78)), "Metal": ((.62, .44, .22), (.92, .70, .38))}; [teinter(q, TT) for n, q in o.items() if n.endswith("Pierre")]      # pierre ivoire et or de la cite
mi = [(o["S1_TP_Mineur_Parvis_Pierre"], "Pierre"), (o["S1_TP_Mineur_Parvis_Lueur"], "Lueur")]; ma = [(o["S1_TP_Majeur_Scene2_Pierre"], "Pierre"), (o["S1_TP_Majeur_Scene2_Lueur"], "Lueur")]
P1 = (2.5, 5.6, 0); P2 = (CX - 2.5, CY - 5.6, G); P3 = (CX - 2.3, CY + 4.9, G)
for a, n in mi: S.place(a, "TP_Mineur_Balcon_" + n, ct1, P1); S.place(a, "TP_Mineur_Place_" + n, ct2, P2, pi)
for a, n in ma: S.place(a, "TP_Majeur_Scene3_" + n, ct2, P3)
p = Part(S, "Dalle_Arrivee", cp); p.lathe([(1.0, 0), (1.0, .025), (.86, .035), (0, .035)], 20, (.72, .62, .52), "Pierre", T(-2.4, -4.9, 0), cap=False); p.ring(.78, .05, .012, 18, OR, "Metal", T(-2.4, -4.9, .036, 0, pi / 2)); p.done()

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
S.cam("11_Table_Livres", (-2.2, 2.2, 1.7), (-3.9, 3.8, .75), 20); S.cam("12_Ville_Ouest", (-3.6, 5.2, 1.7), (-60, 80, -24), 18); S.cam("13_Ville_Est", (3.6, 6.6, 1.7), (62, 78, -26), 18); S.cam("14_Seuil", (.6, 2.6, 1.6), (-.6, .3, 0), 20); S.cam("7_Place_Arrivee", (CX - 2.2, CY - 5.9, G + 1.7), (CX + .5, CY + 30, G + 13)); S.cam("8_Place_Sud", (CX + .8, CY + 5.6, G + 1.7), (CX - .5, CY - 40, G + 8)); S.cam("9_Place_Est", (CX - 3.2, CY - 1.0, G + 1.7), (CX + 20, CY + 3, G + 5)); S.cam("15_Marche", (CX - .5, CY - 5.6, G + 1.7), (CX + 9, CY - 13, G + 1.6), 20); S.cam("16_Cafe", (CX + 3.2, CY + 2.4, G + 1.7), (CX + 10, CY + 1, G + 1.2), 20); S.cam("17_Bibliotheque", (3.4, -4.6, 1.7), (6.2, -6.2, 1.5), 20); S.cam("10_Place_Ouest", (CX + 3.4, CY + .5, G + 1.7), (CX - 20, CY - 4, G + 5))
# ------------------------------------------------------------------ fusion des objets fixes : un objet par zone, la ville en quatre secteurs (elimination hors champ)
flatten(S, PLATS, cv, EYES)
S.merge("Piece_Fixe", ["Piece"], key=lambda q: ("_Fond_Est" if q.x > 0 else "_Fond_Ouest") if q.y < -7 else "_Avant", zone=1)      # en morceaux : le fond n'est pas dessine quand on regarde la ville
S.merge("Balcon_Details", ["Balcon", "Teleporteur_Balcon"], skip=("Balcon_Dalle", "Tour_Ingenieur"), zone=1); S.merge("Tour_Fixe", ["Balcon"], skip=("Balcon_Details",))
S.merge("Place_Details", ["Decor_Place", "Teleporteurs_Place"], only=("Place_Mobilier", "Place_Terrasse", "Place_Marche", "Place_Fontaine", "Statues_Place", "Bannieres_Place", "Lampadaires", "TP_"), skip=("Lampadaires_Lueur",), zone=2); S.merge("Place_Fixe", ["Decor_Place"], skip=("Place_Details",))
S.merge("Ville_Secteur", ["Batiments", "Sol_Canal", "Monument_Anneau", "Eaux_Cascades"], skip=("Immeubles_Plats",), key=lambda q: "_" + ("Est" if q.x > CX else "Ouest") + ("_Nord" if q.y > CY + 45 else "_Sud"))
S.finish(os.path.join(DIR, "cite_v7.blend"))
