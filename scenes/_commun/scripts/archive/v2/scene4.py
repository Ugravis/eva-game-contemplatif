# Scene 4 : Temple air. blender -b -P scene4.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
S = Scene("S4", "S4_Temple_Air"); DIR = os.path.join(ROOT, "temple-air-colonnes-lances-scene_4"); R = random.Random(44)
S.mat("Marbre", "S4_Marbre.png", "S4_Marbre_N.png", .62, nstr=.5); S.mat("Dallage", "S2_Dallage.png", "S2_Dallage_N.png", .75); S.mat("Cannelures", "S1_Cannelures.png", "S1_Cannelures_N.png", .8); S.mat("Pierre", "S1_Pierre.png", "S1_Pierre_N.png"); S.mat("Pierre_Gravee", "S1_Pierre_Gravee.png", "S1_Pierre_Gravee_N.png")
S.mat("Roche", "S1_Roche.png", "S1_Roche_N.png", .92); S.mat("Metal", "S1_Metal.png", "S1_Metal_N.png", .42, .45, .5); S.mat("Details", "S4_Details.png", tint=False, rough=.85); S.mat("Tech_Violet", glow=1.2); S.mat("Lampe", glow=1.35); S.mat("Nuage", glow=.94); S.mat("Cascade", "Commun_Cascade.png", rough=.5, emis="Commun_Cascade.png", estr=.42); S.mat("Portails", "S4_Portails.png", tint=False, rough=.6, emis="S4_Portails.png", estr=1.0)
IV = (.97, .89, .78); CR = (.93, .80, .66); WA = (.86, .70, .60); GO = (.92, .70, .34); BR = (.48, .36, .30); RK = (.92, .74, .66); RK2 = (.66, .53, .68); GRN = (.56, .54, .34); FA = (.94, .90, 1.)
Z1 = S.col("Z1_Promontoire"); ce = S.col("Promontoire", "Z1_Promontoire"); cl1 = S.col("Lumieres_Promontoire", "Z1_Promontoire"); ct1 = S.col("Teleporteur_Promontoire", "Z1_Promontoire"); cg1 = S.col("Gameplay_Z1", "Z1_Promontoire")
C0 = S.col("Ciel_Et_Pics"); cr = S.col("Pics", "Ciel_Et_Pics"); cn = S.col("Nuages", "Ciel_Et_Pics"); cm = S.col("Anneau_Et_Marches", "Ciel_Et_Pics")
Z2 = S.col("Z2_Temple"); cp = S.col("Temple", "Z2_Temple"); cq = S.col("Decor_Temple", "Z2_Temple"); cl2 = S.col("Lumieres_Temple", "Z2_Temple"); ct2 = S.col("Teleporteur_Temple", "Z2_Temple"); cg2 = S.col("Gameplay_Z2", "Z2_Temple"); S.col("Gameplay")
PY, PZ = 98., -40.; O = T(0, PY, PZ); AY, AZ, AR = PY + 92, PZ + 37., 34.      # le temple est en contrebas : le promontoire le surplombe
ZY = PY + 26.5      # centre de la salle reelle dans le temple : le tiers nord depasse sur le chemin suspendu
CLZ = PZ - 44      # mer de nuages

# ------------------------------------------------------------------ pics rocheux
def peak(p, x, y, z, rx, ry, depth, seed, n=30, tip=None):
    """falaises en facettes sous un plateau (demi-axes rx, ry), ou pic pointu si tip"""
    vs = []; g = random.Random(seed); o = Vector((seed * 3.1, seed * 1.7, 0)); pr = [(1.0, 0), (1.07, .04), (1.0, .13), (1.10, .24), (1.05, .36), (1.2, .52), (1.42, .74), (1.75, 1)] if not tip else [(.05, 0), (.20, .12), (.40, .24), (.52, .42), (.86, .62), (1.25, 1)]
    for j, (f, t) in enumerate(pr):
        for i in range(n):
            a = TAU * (i + .5 * (j % 2)) / n; c, q = math.cos(a), math.sin(a); rib = .10 * abs(mn.noise(Vector((c * 5, q * 5, j * .16)) + o)) * 2; k = f * (1 + (.04 if j == 0 else .30) * mn.noise(Vector((c * 1.5, q * 1.5, j * .42)) + o) - (0 if j == 0 else rib)); e = 1 if tip else (abs(c) ** 3 + abs(q) ** 3) ** (-1 / 3); lx = 0 if not tip else rx * .5 * (1 - t) * math.sin(seed * 2.3); ly = 0 if not tip else ry * .4 * (1 - t) * math.cos(seed * 1.9); k *= 1 if not tip else 1 + .45 * mn.noise(Vector((c * 2.4, q * 2.4, j * .9)) + o); vs.append((x + lx + rx * k * c * e, y + ly + ry * k * q * e, z - .15 - depth * t + (0 if j == 0 else g.uniform(-.03, .03) * depth)))
    fs = []
    for j in range(len(pr) - 1):
        for i in range(n): a, b, c, d = j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i; fs += [(a, d, b), (b, d, c)] if j % 2 == 0 else [(a, d, c), (a, c, b)]
    dist = math.hypot(x, y - 60); hz = min(.55, max(0, (dist - 60) / 260)); f = lambda c, nn: lerp(lerp(RK, RK2, max(0, min(1, .5 + 1.4 * mn.noise(c * .07 + o)))), (.90, .74, .78), max(hz, min(.92, max(0, (CLZ + 24 - c.z) / 34)))); p.add(vs, fs, f, "Roche", keep=True); p.add(vs[:n], [tuple(range(n))], (.88, .80, .68), "Pierre", keep=True)
from mathutils.bvhtree import BVHTree
RP = {}
def rock_part(name, uv, *peaks):
    p = Part(S, name, cr, uv=uv)
    for a, k in peaks: peak(p, *a, **k)
    RP[name] = BVHTree.FromPolygons(p.V, p.F); return p
rock_part("Pic_Promontoire", .11, ((0, -1.9, 0, 7.6, 10.4, 104, 1), {})).done()
rock_part("Pic_Temple", .11, ((0, PY + 3.5, PZ - 1.2, 19, 29.5, 84, 2), dict(n=40))).done()
MT = ((-120, 176, 62, 46, 176), (128, 206, 86, 54, 200), (-196, 268, 104, 66, 220), (214, 290, 70, 58, 190), (-128, 40, 18, 38, 130), (150, 62, 34, 44, 150), (-84, -96, 26, 34, 140), (92, -112, 44, 42, 160), (4, -190, 30, 44, 150), (-210, -20, 60, 54, 180), (226, -30, 48, 50, 170))      # hautes montagnes, en couronne ouverte vers l'anneau
def snow(p):      # sommets clairs
    for i, k in enumerate(p.K):
        if p.V[p.F[i][0]].z > 30 + 9 * mn.noise(p.V[p.F[i][0]] * .09): p.C[i] = lerp(p.C[i], (1., .93, .88), .6)
p = rock_part("Montagnes", .05, *[((x, y, z, r, r * R.uniform(.75, 1.1), d, 10 + i), dict(n=18, tip=True)) for i, (x, y, z, r, d) in enumerate(MT)]); snow(p); p.done()
p = Part(S, "Ilots", cr, uv=.08)
ISL = [(-46, PY + 40, PZ + 20, 7), (50, PY + 30, PZ + 12, 8), (-40, PY + 86, PZ + 46, 6), (46, PY + 96, PZ + 62, 6.5), (-62, 74, -8, 7), (58, 60, -14, 6)]
for i, (x, y, z, s) in enumerate(ISL):      # iles suspendues : plateau et racine de roche
    n = 11; pr = [(1, 0), (1.05, -.12), (.78, -.5), (.42, -1.0), (.12, -1.55)]; g = random.Random(i); vs = [(x + s * f * (1 + .22 * mn.noise(Vector((math.cos(TAU * k / n) * 1.6, math.sin(TAU * k / n) * 1.6, i * 3 + f)))) * math.cos(TAU * (k + j * .5) / n), y + s * f * math.sin(TAU * (k + j * .5) / n) * .85, z + s * h + (g.uniform(-.06, .06) * s if j else 0)) for j, (f, h) in enumerate(pr) for k in range(n)]
    p.add(vs, [(j * n + (k + 1) % n, j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n) for j in range(4) for k in range(n)], lambda c, nn: lerp(RK, RK2, max(0, min(1, .5 - nn.z))), "Roche", keep=True); p.add(vs[:n], [tuple(range(n))], (.72, .66, .46), "Pierre", keep=True)
    for k in range(3): a = k * 2.1 + i; q = s * .45; M = T(x + q * math.cos(a), y + q * math.sin(a) * .8, z, a); h = s * (.5 + .35 * ((k + i) % 3)); p.box(0, 0, -.2, s * .13, s * .13, h, CR, "Marbre", M=M, top=.85)
for i in range(12):
    a = R.uniform(.2, pi - .2); q = R.uniform(40, 58); s = R.uniform(1.0, 3.0); p.rock(q * math.cos(a), AY + R.uniform(-16, 26), AZ + q * math.sin(a), s, s * .9, s * .75, RK, "Roche", 60 + i, amp=.4)
p.done()

# ------------------------------------------------------------------ cascades : elles tombent des montagnes, du temple et des iles dans les nuages
p = Part(S, "Cascades", cr); pe = Part(S, "Cascades_Embruns", cr)
def pour(name, cx, cy, a, z0, z1, w, w1, n=9, off=.7):
    """suit la paroi : rayon horizontal vers l'axe du pic, la nappe ne rentre jamais dans la roche"""
    d = Vector((math.cos(a), math.sin(a), 0)); pts = []; far = 0
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n; h = RP[name].ray_cast(Vector((cx, cy, z)) + d * 160, -d, 170)[0]; r = (h - Vector((cx, cy, z))).length + off if h else far; far = max(far, r); pts.append(Vector((cx, cy, z)) + d * far)
    sd = Vector((-math.sin(a), math.cos(a), 0)); p.fall([pts[0] - d * w * .9 + Vector((0, 0, .15 * w))] + pts, w, FA, "Cascade", sd, w1, tile=9); e = pts[-1]
    for s, k0, f in ((-1, 2, .30), (1, 4, .22)): p.fall([q + sd * s * (w * .62 + (w1 - w) * .5 * u / n) - d * .5 for u, q in enumerate(pts)][k0:], w * f, FA, "Cascade", sd, w1 * f, tile=5)      # filets lateraux
    for k in range(3): pe.rock(e.x + (k - 1) * w1 * .4, e.y, e.z + w1 * .12, w1 * .42, w1 * .36, w1 * .26, (.98, .90, .92), "Nuage", 900 + k)
for x, y, a, z0, w in ((-120, 176, -.55, 22, 7), (-120, 176, -1.15, 6, 4.5), (128, 206, -2.35, 34, 8), (128, 206, -2.95, 8, 5), (-196, 268, -.75, 40, 9), (214, 290, -2.3, 24, 8), (150, 62, 2.9, 2, 5), (-128, 40, .35, -8, 5), (92, -112, 2.1, 6, 6), (-84, -96, .8, -2, 5)): pour("Montagnes", x, y, a, z0, CLZ + 4, w, w * 1.7, off=1.6)
for a, w in ((-pi / 2 - .42, 3.4), (-pi / 2 + .42, 3.4), (-.25, 4), (pi + .25, 4)): pour("Pic_Temple", 0, PY + 3.5, a, PZ - 1.7, CLZ + 2, w, w * 1.6, 7, .5)
for i, (x, y, z, s) in enumerate(ISL[:4]): a = -pi / 2 + (.5 if x < 0 else -.5); q = Vector((x + s * 1.05 * math.cos(a), y + s * .92 * math.sin(a), z + .1)); d = Vector((math.cos(a), math.sin(a), 0)); p.fall([q - d * 1.6, q + d * .5, q + d * 1.4 - Vector((0, 0, s)), q + d * 1.9 - Vector((0, 0, s * 2.0)), q + d * 2.0 - Vector((0, 0, s * 3.2))], s * .42, FA, "Cascade", (-d.y, d.x, 0), s * .60, tile=4); e = q + d * 2.0 - Vector((0, 0, s * 3.3)); [pe.rock(e.x + (k - 1) * s * .28, e.y, e.z + s * .1 * (k % 2), s * .36, s * .30, s * .20, (1., .90, .86), "Nuage", 950 + k + i * 3) for k in range(3)]
p.done(False); pe.done()

# ------------------------------------------------------------------ nuages : bourrelets a facettes au pied des pics
p = Part(S, "Nuages", cn); cc = lambda c, n: lerp((.60, .46, .74), (1., .86, .68), max(0, min(1, .42 + .40 * n.z - .20 * n.x + .34 * n.y)))
def puff(x, y, z, s, k, seed):
    g = random.Random(seed)
    for i in range(k): a = g.uniform(0, TAU); q = s * g.uniform(.2, 1.0) * (i > 0); u = s * g.uniform(.5, .95) * (1.15 if i == 0 else .8); p.rock(x + q * math.cos(a), y + q * math.sin(a) * .8, z + g.uniform(-.1, .14) * s, u, u * .9, u * g.uniform(.38, .52), cc, "Nuage", seed * 9 + i, sub=2 if i == 0 and s > 15 else 1, amp=.16)
for i in range(12): a = TAU * i / 12; puff(48 * math.cos(a), PY + 4 + 56 * math.sin(a), CLZ + R.uniform(-3, 5), R.uniform(14, 22), 4, 130 + i)
for i in range(8): a = TAU * i / 8 + .2; puff(26 * math.cos(a), 26 * math.sin(a), CLZ + R.uniform(-4, 2), R.uniform(12, 17), 3, 100 + i)
for i, (x, y, z, r, d) in enumerate(MT): puff(x * .84, y - (y - 60) * .14, CLZ + R.uniform(-2, 5), R.uniform(24, 36), 4, 160 + i)
for i, (x, y) in enumerate(((-44, 232), (48, 240), (0, 286), (-90, 120), (92, 128), (0, 60))): puff(x, y, CLZ + R.uniform(-4, 2), R.uniform(18, 28), 3, 200 + i)
p.done()

# ------------------------------------------------------------------ l'anneau apaise et l'escalier dans le vide
p = Part(S, "Anneau_Apaise", cm, uv=.12); M = T(0, AY, AZ); p.ring(AR, 4.6, 4.2, 36, None, "Pierre_Gravee", M, u=20, cols=[IV, CR, IV])
for i in range(12): p.ring(AR, 5.5, 5.1, 1, GO, "Metal", M, a0=TAU * i / 12 - .025, a1=TAU * i / 12 + .025)
p.done(); p = Part(S, "Anneau_Lueur", cm); p.ring(AR - 2.4, .22, .9, 48, (1., .88, .62), "Lampe", M); p.done()
for k, (r, y, w) in enumerate(((27, 9, .8), (21, 20, .65), (15.5, 33, .55), (10.5, 48, .45))): p = Part(S, f"Anneau_Passage_{k + 1}", cm); p.ring(r, w, .12, 40, lerp((.86, .52, .92), (.62, .34, 1.), k / 3), "Tech_Violet", T(0, 0, 0)); o = p.done(); o.location = (0, AY + y, AZ)      # cercles du passage, a faire tourner ou pulser dans Unity
LY = 29.       # bord nord du temple (local) : au-dela, le vide
stp = lambda t: (PY + 38.6 + t * 47, PZ + .1 + 7.5 * t ** 1.3, 6.4 - 2.4 * t)
p = Part(S, "Marches_Suspendues", cm, uv=.25); n = 26
for i in range(n):
    t = i / (n - 1); y, z, w = stp(t); m = T(R.uniform(-.2, .2) * (1 + 2 * t), y, z, R.uniform(-.05, .05), R.uniform(-.03, .03), R.uniform(-.04, .04)); p.box(0, 0, -.5, w, 1.5, .5, (IV, CR)[i % 2], "Marbre", M=m)
    if i % 3 == 0: p.box(0, 0, -1.6 - R.random() * .8, w * .8, 1.2, 1.1, WA, "Pierre", M=m, top=(1.12, 1.15))
for i in range(16): t = R.random(); s = R.uniform(.25, .8); p.box(R.choice([-1, 1]) * R.uniform(5, 10), PY + 34 + 48 * t, PZ + R.uniform(-3, 8), s * 1.5, s, s * .8, IV, "Marbre", rz=R.uniform(0, 3), rx=R.uniform(-.5, .5), top=.8)
p.done()
# chemin des ames, du promontoire au temple
p = Part(S, "Chemin_Descendant", cm, uv=.25); n = 30; way = lambda t: Vector((3.8 * (1 - t) + 13 * math.sin(t * pi) * (1 - .55 * t), 10.2 + (PY - 25.5 - 10.2) * t, -2.6 + (PZ - .2 + 2.6) * (t ** 1.1)))
for i in range(n):
    t = i / (n - 1); q = way(t); m = T(*q, -.55 * math.cos(t * pi) + R.uniform(-.08, .08), R.uniform(-.03, .03), R.uniform(-.05, .05)); p.box(0, 0, -.4, 3.6 + .8 * t, 1.55, .4, (IV, CR)[i % 2], "Marbre", M=m)
    if i % 4 == 1: p.box(0, 0, -1.3, 2.6, 1.2, .9, WA, "Pierre", M=m, top=1.15)
p.done()

# ------------------------------------------------------------------ temple : colonnes-lances, repris de la scene d'origine
def column(p, M, r, h, cut=.0, base=True, n=10):
    """fut cannele ; cut : sommet taille en biseau comme une lance"""
    if base: p.box(0, 0, 0, r * 3.1, r * 3.1, .35, CR, "Marbre", M=M); p.lathe([(r * 1.42, .35), (r * 1.42, .62), (r * 1.12, .85)], n, IV, "Marbre", M, cap=False)
    k = 3; vs = []; fs = []; uv = []; zz = [.8, .8 + (h - .8) * .5, h]
    for j, z in enumerate(zz):
        rr = r * (1 - .13 * j / 2); vs += [(rr * math.cos(TAU * i / n), rr * math.sin(TAU * i / n), z + (cut * rr * math.cos(TAU * i / n) if j == 2 else 0)) for i in range(n)]
    for j in range(k - 1):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; fs.append((a, b, b + n, a + n)); z0, z1 = zz[j] / 6, zz[j + 1] / 6; uv.append([(i / n * 5, z0), ((i + 1) / n * 5, z0), ((i + 1) / n * 5, z1), (i / n * 5, z1)])
    p.add(vs, fs, (1., .94, .84), "Cannelures", M, uv, keep=True); p.add(vs[2 * n:], [tuple(range(n))], CR, "Marbre", M, keep=True)
def capital(p, M, r, h): p.lathe([(r * .87, h), (r * 1.35, h + .55), (r * 1.35, h + .7)], 10, IV, "Marbre", M, cap=False); p.box(0, 0, h + .7, r * 3, r * 3, .35, CR, "Marbre", M=M)
p = Part(S, "Temple_Socle", cp, uv=.25); 
for (hx, y0, y1, z, h, c) in ((14.5, -22, 30.6, -1.6, .9, CR), (13.0, -20, 29.8, -1.0, .55, IV), (11.6, -18.5, LY, -.45, .45, CR)): p.box(0, (y0 + y1) / 2, z, 2 * hx, y1 - y0, h, c, "Dallage" if z > -.5 else "Marbre", M=O, bottom=False)
p.done()
p = Part(S, "Temple_Colonnes", cp); CO = []
for k, y in enumerate((-14.5, -8.6, -2.7, 3.2, 9.1, 15.0, 20.9)):
    for s in (-1, 1):
        x = s * 8.4; m = O @ T(x, y, 0); q = (k, s)
        if q in ((1, 1), (4, -1)): column(p, m, .95, 3.4, .7 * s); continue
        if q == (2, -1): column(p, m, .95, 7.6, 1.0); continue
        h = 15.5 + (1.6 * math.sin(k * 2.1 + s)); column(p, O @ T(x, y, 0, pi if s > 0 else 0), .95, h, 1.1)
for k, y in enumerate((-11.5, 0.3, 12.0, 24)):
    for s in (-1, 1):
        if (k, s) in ((1, -1),): continue
        column(p, O @ T(s * 12.2, y, -.45, pi if s > 0 else 0), .8, 9 + 2 * math.sin(k * 3 + s), 1.2)
for s in (-1, 1): m = O @ T(s * 5.6, 27.4, 0); column(p, m, .85, 12.5, 0); capital(p, m, .85, 12.5)
p.box(0, 27.4, 13.55, 14.6, 2.5, 1.0, IV, "Marbre", M=O); p.box(0, 27.4, 14.55, 15.2, 2.9, .5, CR, "Marbre", M=O); p.add([(-7.4, 26.3, 15.05), (7.4, 26.3, 15.05), (1.6, 26.3, 17.7), (-1.8, 26.3, 17.2), (-7.4, 28.5, 15.05), (7.4, 28.5, 15.05), (1.6, 28.5, 17.7), (-1.8, 28.5, 17.2)], [(0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (0, 4, 5, 1)], IV, "Marbre", O)
p.done()
p = Part(S, "Temple_Ruines", cq)
def drum(p, M, r, l): p.lathe([(r, 0), (r * .97, l)], 10, IV, "Cannelures", M @ T(0, 0, r * .95, 0, pi / 2), u=5)
drum(p, O @ T(5.6, 21.4, 0, .9), .80, 2.1); drum(p, O @ T(-10.4, 16.8, 0, 1.9), .88, 3.0); drum(p, O @ T(10.0, 6.4, 0, 1.2), .85, 3.6); drum(p, O @ T(-10.4, -4.2, 0, .1), .85, 3.0)
for i, (x, y, s) in enumerate(((4.7, 18.6, .6), (6.4, -3.2, .42), (-6.9, 4.9, .55), (-4.6, 19.6, .5), (-6.8, 9.6, .7), (6.9, 1.6, .35), (-6.6, -9.2, .6))): p.box(x, y, -.02, s * 1.6, s * 1.1, s * .8, (IV, CR, WA)[i % 3], "Marbre", M=O, rz=i * 1.3, top=.85, rx=.09 * (i % 3 - 1))
p.done()
p = Part(S, "Temple_Medaillon", cq); p.disc(O @ T(0, 23.7, .012), 2.5, (.25, .75, .2485), "Details"); p.done(False)
def brazier(p, pl, M, h=1.25): p.lathe([(.30, 0), (.30, .12), (.09, .25), (.08, h - .2), (.36, h), (.40, h + .1), (.32, h + .1), (0, h + .02)], 8, BR, "Metal", M, cap=False); pl.lathe([(0, h + .06), (.20, h + .22), (.0, h + .62)], 6, (1., .84, .56), "Lampe", M, cap=False)
p = Part(S, "Temple_Mobilier", cq); pl = Part(S, "Temple_Lueurs", cq)
for x, y in ((-4.5, 21.6), (4.4, 23.2), (-4.7, 12), (4.7, 12), (-4.7, 0), (4.7, 0), (-4.7, -13), (4.7, -13)): brazier(p, pl, O @ T(x, y, 0))
for x, y, rz, l in ((-4.7, 23.2, pi / 2, 1.3), (-2.4, 18.4, 0, 2.2)): m = O @ T(x, y, 0, rz); p.box(0, 0, .38, l, .55, .13, IV, "Marbre", M=m); [p.box(s * l * .34, 0, 0, .32, .42, .38, CR, "Marbre", M=m) for s in (-1, 1)]
m = O @ T(4.3, 25.0, 0, -pi / 2 - .1); p.box(0, 0, 0, 1.9, .5, .25, CR, "Marbre", M=m); p.box(0, 0, .25, 1.75, .22, 1.0, IV, "Marbre", M=m); p.quad(m @ T(0, -.114, .34), 1.6, .8, (.5, .75, 1, 1), "Details"); m = O @ T(-4.3, 25.2, 0, pi / 2 + .1); p.box(0, 0, 0, 1.9, .5, .25, CR, "Marbre", M=m); p.box(0, 0, .25, 1.75, .22, 1.0, IV, "Marbre", M=m); p.quad(m @ T(0, -.114, .34), 1.6, .8, (.5, .5, 1, .75), "Details"); p.done(); pl.done()

# le cortege : tout un peuple marche vers l'anneau, lanternes en main ; certains se prosternent
tone = lambda g: (IV, CR, WA, (.80, .66, .72))[g.randrange(4)]
def crowd(p, pl, q, h, g, kind, seg=7):
    """kind : walk, lantern, offer, raise, pray (a genoux), bow (prosterne). q regarde vers -Y local"""
    if kind == 'bow': p.prostrate(q, h, tone(g), "Marbre", seg); return
    if kind == 'pray': p.kneeler(q, h, tone(g), "Marbre", seg); return
    if kind == 'stand': p.person(q, h, tone(g), "Marbre", 'up', seg=seg); return
    hand = p.walker(q, h, tone(g), "Marbre", kind, seg, g.choice([-1, 1]))
    if kind == 'lantern': c = q @ T(0, -.33 * h, .80 * h); p.lathe([(.07, -.25), (.07, -.22)], 5, GO, "Metal", c); p.tube([(0, 0, -.02), (0, 0, -.10)], .008, 3, GO, "Metal", c); pl.lathe([(0, -.22), (.075, -.14), (0, -.04)], 5, (1., .84, .52), "Lampe", c, cap=False)
g = random.Random(6); p = Part(S, "Cortege_Nef", cq); pl = Part(S, "Cortege_Lanternes", cq)
for r in range(15):      # deux files serrees dans la nef
    y = -17.5 + r * 2.5
    for s in (-1, 1):
        for x in ((2.3, 3.5) if r % 2 else (2.9,)):
            if g.random() < .10: continue
            crowd(p, pl, O @ T(s * (x + g.uniform(-.25, .25)), y + g.uniform(-.5, .5), 0, pi + g.uniform(-.10, .10)), g.uniform(1.6, 1.85), g, g.choice(['walk', 'lantern', 'lantern', 'offer', 'walk']), 6 if y < 8 else 7)
for x, y, k in ((-4.9, 17.9, 'lantern'), (4.6, 19.7, 'walk'), (-5.5, 24.6, 'offer'), (5.5, 22.9, 'lantern'), (-1.0, 16.2, 'offer'), (-6.4, 22.4, 'lantern'), (6.7, 24.0, 'offer'), (-6.9, 26.6, 'walk'), (3.4, 16.9, 'lantern'), (.9, 17.2, 'walk')): crowd(p, pl, O @ T(x, y, 0, pi + (.12 if x < 0 else -.12)), g.uniform(1.65, 1.85), g, k)
for x, y, a in ((-7.2, 28.0, 0), (-8.6, 27.2, .1), (-10.0, 28.1, -.1), (7.3, 28.1, 0), (8.7, 27.3, -.1), (10.1, 28.0, .1), (-9.4, 25.2, 0), (9.3, 25.4, 0), (-6.6, 20.0, 0), (6.9, 18.2, 0)): crowd(p, pl, O @ T(x, y, 0, pi + a), 1.75, g, 'bow' if (int(abs(x) * 10) % 3) else 'pray')
p.done(); pl.done()
p = Part(S, "Cortege_Marches", cm); pl = Part(S, "Cortege_Marches_Lanternes", cm)
for i in range(13):      # ils montent vers l'anneau, de plus en plus clairsemes
    t = (.03 + .92 * (i / 12) ** .9); t = round(t * 25) / 25; y, z, w = stp(t); crowd(p, pl, T(((-1) ** i) * w * g.uniform(.10, .30), y, z + .02, pi + g.uniform(-.08, .08)), g.uniform(1.65, 1.9), g, 'raise' if i in (9, 11, 12) else g.choice(['lantern', 'walk', 'offer']), 6)
for i in range(11): t = round((.02 + .94 * i / 10) * 29) / 29; q = way(t); q2 = way(min(1, t + .03)); d = q2 - way(max(0, t - .03)); crowd(p, pl, T(q.x + ((-1) ** i) * g.uniform(.4, 1.0), q.y, q.z + .02, pi - math.atan2(d.x, d.y)), g.uniform(1.65, 1.85), g, g.choice(['lantern', 'walk', 'lantern', 'offer']), 6)
# deux volees laterales convergent vers l'escalier : on lit le mouvement depuis la salle
for s in (-1, 1):
    side = lambda t: Vector((s * (11.0 - 7.6 * t ** 1.4), PY + 30.6 + 15 * t, PZ - .3 + 2.0 * t))
    for i in range(9):
        q = side(i / 8); a = s * .5 * (1 - .3 * i / 8); p.box(0, 0, -.4, 3.0, 1.5, .4, (IV, CR)[i % 2], "Marbre", M=T(*q, a, g.uniform(-.03, .03), g.uniform(-.03, .03)))
        if i % 2 == 0 or i == 5: crowd(p, pl, T(q.x + g.uniform(-.5, .5), q.y, q.z + .02, pi + a * .8), g.uniform(1.65, 1.85), g, ('lantern', 'walk', 'lantern', 'offer', 'raise')[i % 5], 6)
p.done(); pl.done()
# ames : des lueurs s'elevent du temple et filent dans l'anneau
for k in range(3):
    p = Part(S, f"Ames_{k + 1}", cm)
    for i in range(34): t = g.random(); a = g.uniform(0, TAU) + t * 5; r = (12 * (1 - t) + 6 * math.sin(t * pi)) * g.uniform(.3, 1); s = g.uniform(.16, .42); c = Vector((r * math.cos(a), PY + 8 + (AY + 30 - PY - 8) * t, PZ + 3 + (AZ - PZ - 3) * t ** .8 + r * .7 * abs(math.sin(a)))); p.lathe([(0, -s), (s * .5, 0), (0, s * 1.5)], 4, (1., .86, .56) if i % 4 else (.80, .62, 1.), "Lampe", T(*c), cap=False)
    p.done()

# ------------------------------------------------------------------ le chemin suspendu et le choix final
p = Part(S, "Chemin_Suspendu", cq, uv=.25); g = random.Random(3)      # avancee praticable : 5 m au-dela du temple, moins du tiers de la zone
for i, (x0, x1, y0, y1) in enumerate(((-2.0, -.05, 29.08, 30.45), (.05, 2.0, 29.08, 30.45), (-2.05, -.65, 30.53, 31.75), (-.55, .75, 30.53, 31.75), (.85, 2.05, 30.53, 31.75))): p.box((x0 + x1) / 2, (y0 + y1) / 2, -.42, x1 - x0, y1 - y0, .42, mul(CR if i % 2 else IV, g.uniform(.94, 1.04)), "Marbre", M=O)
p.box(0, 30.3, -1.3, 3.2, 2.2, .86, WA, "Pierre", M=O, top=1.12)
for s in (-1, 1):      # deux paliers en fourche
    m = O @ T(s * 2.3, 32.5, .035); p.lathe([(.8, -2.0), (1.6, -.62), (1.92, -.42), (1.92, -.03), (1.86, .0), (0, .0)], 14, IV if s > 0 else CR, "Marbre", m, cap=False)
for x, y, z, s in ((-3.9, 30.4, -.6, .5), (4.0, 30.2, -.9, .6), (-4.6, 33.2, .5, .35), (4.7, 33.6, .3, .4), (5.2, 35.6, -1.2, .6)): p.box(x, y, z, s * 1.6, s * 1.1, s * .8, (IV, WA)[int(s * 10) % 2], "Marbre", M=O, rz=x, rx=.2, ry=.15, top=.8)
for y, w_ in ((35.2, 2.6), (36.9, 4.2)): p.box(0, y, -.52, w_, 1.45, .5, IV, "Marbre", M=O)
for x, y in ((-2.0, 29.35), (2.0, 29.35)): p.box(x + (.32 if x > 0 else -.32), y, -.3, .5, .5, 1.25, IV, "Marbre", M=O, top=.86); p.box(x + (.32 if x > 0 else -.32), y, .95, .6, .6, .12, GO, "Metal", M=O)
p.done()
# ------------------------------------------------------------------ Z1 : promontoire
p = Part(S, "Promontoire_Dalles", ce, uv=.25); r2 = random.Random(9); gx = [-5.8, -3.5, -1.2, 1.1, 3.4, 5.6]; gy = [-9.2 + 1.87 * i for i in range(10)]; J = {(i, j): (gx[i] + r2.uniform(-.25, .25), gy[j] + r2.uniform(-.25, .25)) for i in range(6) for j in range(10)}
for i in range(5):
    for j in range(9):
        q = [J[i, j], J[i + 1, j], J[i + 1, j + 1], J[i, j + 1]]; c = (sum(v[0] for v in q) / 4, sum(v[1] for v in q) / 4); ed = i in (0, 4) or j in (0, 8)
        if ed and r2.random() < .28: continue
        q = [(c[0] + (x - c[0]) * .972, c[1] + (y - c[1]) * .972) for x, y in q]; M = T(c[0], c[1], -.02 - r2.random() * .07, 0, r2.uniform(-.03, .03), r2.uniform(-.03, .03)) @ T(-c[0], -c[1], 0) if ed else None; p.slab(q, -.3, .3, mul(CR, r2.uniform(.9, 1.06)), "Marbre", M)
p.done()
p = Part(S, "Promontoire_Ruines", ce)
for x, y, h, c in ((-5.9, 5.6, 7.2, 1.1), (6.0, 5.9, 8.4, -1.1), (-5.7, -1.4, 2.2, .8), (5.9, .8, 5.4, -1.0), (-5.2, -8.4, 6.4, 1), (5.2, -8.8, 1.6, .5)): column(p, T(x, y, -.1), .62, h, c)
drum(p, T(-4.6, 3.6, 0, 1.2), .58, 2.2); drum(p, T(4.3, -6.8, 0, .4), .58, 1.3)
for i, (x, y, l, rz) in enumerate(((-2.9, 7.75, 1.9, .05), (3.0, 7.8, 2.0, -.06), (5.9, 3.6, 2.2, pi / 2), (-5.8, 1.6, 2.4, pi / 2 + .1), (-5.7, -5.0, 3.4, pi / 2), (5.7, -4.0, 3.2, pi / 2 - .06), (0, -9.7, 4.2, .03))): p.box(x, y, -.05, l, .6, .62, (IV, CR)[i % 2], "Marbre", rz=rz, top=(.98, .92))
for i, (x, y, s) in enumerate(((4.1, 6.4, .36), (-3.8, -7.4, .5), (4.4, 2.4, .36), (-5.3, 4.0, .3), (4.6, -2.4, .26))): p.box(x, y, 0, s * 1.5, s, s * .8, (IV, WA)[i % 2], "Marbre", rz=i * 1.4, top=.84)
m = T(-3.75, -.6, 0, pi / 2 + .1); p.box(0, 0, .38, 2.3, .55, .13, IV, "Marbre", M=m); [p.box(s * .78, 0, 0, .32, .42, .38, CR, "Marbre", M=m) for s in (-1, 1)]
m = T(3.5, 1.2, 0, -pi / 2 + .3); p.box(0, 0, 0, 1.7, .5, .22, CR, "Marbre", M=m); p.box(0, 0, .22, 1.55, .22, .92, IV, "Marbre", M=m); p.quad(m @ T(0, -.114, .3), 1.42, .71, (.5, .75, 1, 1), "Details"); p.done()
p = Part(S, "Promontoire_Statues", ce)
g = random.Random(8); pl = Part(S, "Promontoire_Statues_Lanternes", ce)      # ils regardent le temple, se prosternent ou s'engagent sur le chemin
for x, y, a, k in ((-4.6, 7.0, .0, 'pray'), (3.9, 7.0, -.05, 'bow'), (5.0, 7.0, -.15, 'bow'), (4.55, 4.5, -.2, 'lantern'), (-4.6, -5.9, .15, 'walk'), (-4.95, 1.0, .2, 'offer')): crowd(p, pl, T(x, y, 0, pi + a), 1.8, g, k, 9)
pl.done()
p.done()
p = Part(S, "Promontoire_Mobilier", ce); pl = Part(S, "Promontoire_Lueurs", ce); brazier(p, pl, T(-4.3, 5.3, 0)); brazier(p, pl, T(3.7, 5.6, 0)); brazier(p, pl, T(3.9, -4.9, 0)); p.done(); pl.done()
p = Part(S, "Herbes", ce); g = random.Random(2)
def tuft(x, y, z, s):
    for i in range(6): a = TAU * i / 6 + g.random(); c, sn = math.cos(a), math.sin(a); b = .07 * s; h = s * g.uniform(.6, 1); p.add([(x - sn * b, y + c * b, z), (x + sn * b, y - c * b, z), (x + c * .4 * h, y + sn * .4 * h, z + h), (x + c * .05, y + sn * .05, z)], [(0, 1, 2), (1, 3, 2), (3, 0, 2)], mul(GRN, g.uniform(.8, 1.25)), "Pierre")
for x, y in ((-5.0, 5.2), (-3.6, 7.2), (4.7, 6.0), (4.9, -.6), (-4.9, -3.0), (-4.7, -6.6), (2.4, -8.9), (4.9, -7.6), (-2.6, -9.0), (1.7, 7.9), (4.8, 3.4), (-6.4, 3.4)): tuft(x, y, -.02, g.uniform(.3, .55))
for x, y in ((-4.3, 19.2), (4.9, 20.4), (-5.2, 22.8), (5.0, 24.9), (-3.9, 27.6), (3.9, 28.4), (-7.2, 18.0), (7.3, 21.4), (3.6, 18.4), (-9.5, 24)): tuft(x, PY + y, PZ - .02, g.uniform(.3, .55))
p.done()

# ------------------------------------------------------------------ teleporteurs, lumieres, jeu
o = S.from_s1(["S1_TP_Mineur_Parvis_Pierre", "S1_TP_Mineur_Parvis_Lueur", "S1_TP_Majeur_Scene2_Pierre", "S1_TP_Majeur_Scene2_Lueur"], {"S1_Pierre": "Pierre", "S1_Pierre_Gravee": "Pierre_Gravee", "S1_Metal": "Metal", "S1_Tech_Violet": "Tech_Violet"}); P1 = (-2.5, 5.6, 0); P2 = (2.5, ZY - 5.6, PZ); P3 = (-2.3, ZY + 6.0, PZ + .055); P4 = (2.3, ZY + 6.0, PZ + .055)      # P3 : rentrer ; P4 : rester
for k in ("Pierre", "Lueur"): S.place(o["S1_TP_Mineur_Parvis_" + k], "TP_Mineur_Promontoire_" + k, ct1, P1); S.place(o["S1_TP_Mineur_Parvis_" + k], "TP_Mineur_Temple_" + k, ct2, P2, pi)
VUE = T(0, 1.32, 1.87); VR = 1.20      # plan du disque dans le modele commun
for n_, P, rz in (("Rentrer", P3, .10), ("Rester", P4, -.10)):
    for k in ("Pierre", "Lueur"): S.place(o["S1_TP_Majeur_Scene2_" + k], f"TP_Final_{n_}_{k}", ct2, P, rz)
    p = Part(S, f"TP_Final_{n_}_Vue", ct2); u = .25 if n_ == "Rentrer" else .75; nn = 28; m = T(*P, rz) @ VUE; P0 = [(math.cos(TAU * i / nn), math.sin(TAU * i / nn)) for i in range(nn)]
    for f in (1, -1): p.add([(VR * a, -.03 * f, VR * b) for a, b in P0], [tuple(range(nn))[::f]], (1, 1, 1), "Portails", m, [[(u + .246 * a, .5 + .492 * b) for a, b in P0][::f]], keep=True)
    p.done()
# indices au pied des portails : notre epoque a gauche, leur monde a droite
p = Part(S, "TP_Final_Indices", ct2, uv=.6); p.box(0, 0, 0, .95, .62, .10, CR, "Marbre", M=T(-3.35, ZY + 1.75, PZ), top=.96); m = T(-3.35, ZY + 1.75, PZ + .10, .5); p.rock(-.12, 0, .17, .19, .21, .19, (.90, .90, .92), "Metal", 1, sub=2, M=m, amp=0); p.lathe([(.17, 0), (.18, .05), (.15, .07)], 10, (.88, .46, .16), "Metal", m @ T(-.12, 0, 0)); p.box(-.12, -.17, .10, .24, .08, .14, (.12, .14, .20), "Metal", M=m, top=.85); p.box(.26, .02, 0, .22, .30, .05, (.88, .46, .16), "Metal", M=m, rz=.3)      # casque de la capsule
m = T(3.35, ZY + 1.75, PZ); p.lathe([(.55, 0), (.55, .10), (.42, .10), (.42, .26), (.38, .30)], 12, IV, "Marbre", m); p.ring(.27, .04, .012, 18, GO, "Metal", m @ T(0, 0, .306, 0, pi / 2))      # socle vide : la place qui attend le joueur
p.done()
p = Part(S, "Dalle_Arrivee", ce); p.lathe([(1.0, 0), (1.0, .03), (.86, .04), (0, .04)], 20, IV, "Marbre", T(2.4, -4.9, 0), cap=False); p.ring(.78, .05, .012, 28, GO, "Metal", T(2.4, -4.9, .041, 0, pi / 2)); p.done()
sun = Vector((-.62, .50, .46)).normalized(); S.world(os.path.join(DIR, "360", "S4_ciel_360_v2.jpg"), (.74, .56, .92), .78); S.light("Soleil_TempsReel", C0, 'SUN', (-60, 60, 70), 4.3, (1, .80, .50), .014, to=tuple(Vector((-60, 60, 70)) - sun))
S.light("Anneau_Precalcule", C0, 'POINT', (0, AY - 14, AZ - 4), 30000, (1, .78, .44), 8, False); S.light("Rebond_Nuages_Precalcule", cl1, 'AREA', (0, -16, 9), 800, (1, .78, .62), 12, False, to=(0, 2, 0)); S.light("Rebond_Temple_Precalcule", cl2, 'AREA', (4, PY + 2, PZ + 12), 2200, (1, .78, .62), 14, False, to=(0, PY + 28, PZ + 2)); S.light('TP_Rentrer_Precalcule', cl2, 'POINT', (P3[0], P3[1] - .9, PZ + 1.6), 40, (.35, .45, 1), .5, False); S.light('TP_Rester_Precalcule', cl2, 'POINT', (P4[0], P4[1] - .9, PZ + 1.6), 40, (1, .70, .30), .5, False)
S.light("TP_Promontoire_Precalcule", cl1, 'POINT', (-2.5, 5.3, .7), 12, (.32, .11, 1), .4, False); S.light("TP_Temple_Precalcule", cl2, 'POINT', (2.5, ZY - 5.4, PZ + .7), 12, (.32, .11, 1), .4, False)
S.zone("Z1", "Promontoire", cg1, (0, 0, 0), 0); S.zone("Z2", "Temple", cg2, (0, ZY, PZ), pi)
S.empty("Arrivee_Scene3", cg1, (2.4, -4.9, 0), 0, 'CIRCLE', .9); S.empty("Declencheur_TP_Promontoire", cg1, P1, 0, 'CIRCLE', .9); S.empty("Arrivee_Temple", cg2, P2, pi, 'CIRCLE', .9); S.empty("Declencheur_Fin_Rentrer", cg2, P3, 0, 'CIRCLE', 1.0); S.empty("Declencheur_Fin_Rester", cg2, P4, 0, 'CIRCLE', 1.0)
S.cam("1_Arrivee", (2.4, -5.4, 1.7), (-.4, 30, 1.5)); S.cam("2_Surplomb", (.3, 6.2, 1.7), (0, PY + 10, PZ + 12), 18); S.cam("3_Est", (-3.0, 1.2, 1.7), (20, -3, .5)); S.cam("4_Sud", (-.4, 5.6, 1.7), (.6, -20, 1.8)); S.cam("5_Ouest", (3.0, -1.0, 1.7), (-30, 14, 2))
S.cam("6_Temple_Arrivee", (2.4, ZY - 6.2, PZ + 1.7), (-.3, PY + 60, PZ + 9)); S.cam("7_Choix", (0, ZY + 1.6, PZ + 1.7), (0, PY + 40, PZ + 3.0), 15); S.cam("8_Temple_Est", (-3.0, ZY - 1.0, PZ + 1.7), (14, ZY + 2, PZ + 3)); S.cam("9_Vide", (.2, ZY + 4.6, PZ + 1.7), (-14, ZY + 20, PZ - 9), 16); S.cam("10_Cortege", (.4, ZY - .6, PZ + 1.7), (0, PY - 30, PZ + 3)); S.cam("11_Temple_Ouest", (3.0, ZY - 3.0, PZ + 1.7), (-14, ZY - 1, PZ + 3))
S.finish(os.path.join(DIR, "temple-air_v2.blend"))
