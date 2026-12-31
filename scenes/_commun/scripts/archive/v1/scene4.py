# Scene 4 : Temple air. blender -b -P scene4.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
S = Scene("S4", "S4_Temple_Air"); DIR = os.path.join(ROOT, "temple-air-colonnes-lances-scene_4"); R = random.Random(44)
S.mat("Marbre", "S4_Marbre.png", "S4_Marbre_N.png", .62, nstr=.5); S.mat("Dallage", "S2_Dallage.png", "S2_Dallage_N.png", .75); S.mat("Cannelures", "S1_Cannelures.png", "S1_Cannelures_N.png", .8); S.mat("Pierre", "S1_Pierre.png", "S1_Pierre_N.png"); S.mat("Pierre_Gravee", "S1_Pierre_Gravee.png", "S1_Pierre_Gravee_N.png")
S.mat("Roche", "S1_Roche.png", "S1_Roche_N.png", .92); S.mat("Metal", "S1_Metal.png", "S1_Metal_N.png", .42, .45, .5); S.mat("Details", "S4_Details.png", tint=False, rough=.85); S.mat("Tech_Violet", glow=1.2); S.mat("Lampe", glow=1.35); S.mat("Nuage", glow=.94)
IV = (.95, .90, .82); CR = (.90, .83, .73); WA = (.84, .75, .65); GO = (.84, .66, .38); BR = (.48, .38, .29); RK = (.93, .80, .68); RK2 = (.78, .68, .64); GRN = (.52, .56, .34); CL = (.97, .96, .97); CL2 = (.78, .83, .93)
Z1 = S.col("Z1_Promontoire"); ce = S.col("Promontoire", "Z1_Promontoire"); cl1 = S.col("Lumieres_Promontoire", "Z1_Promontoire"); ct1 = S.col("Teleporteur_Promontoire", "Z1_Promontoire"); cg1 = S.col("Gameplay_Z1", "Z1_Promontoire")
C0 = S.col("Ciel_Et_Pics"); cr = S.col("Pics", "Ciel_Et_Pics"); cn = S.col("Nuages", "Ciel_Et_Pics"); cm = S.col("Anneau_Et_Marches", "Ciel_Et_Pics")
Z2 = S.col("Z2_Temple"); cp = S.col("Temple", "Z2_Temple"); cq = S.col("Decor_Temple", "Z2_Temple"); cl2 = S.col("Lumieres_Temple", "Z2_Temple"); ct2 = S.col("Teleporteur_Temple", "Z2_Temple"); cg2 = S.col("Gameplay_Z2", "Z2_Temple"); S.col("Gameplay")
PY, PZ = 118., 13.; O = T(0, PY, PZ); AY, AZ, AR = PY + 90, 50., 34.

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
    dist = math.hypot(x, y - 60); hz = min(.55, max(0, (dist - 60) / 260)); f = lambda c, nn: lerp(lerp(RK, RK2, max(0, min(1, .5 + 1.4 * mn.noise(c * .07 + o)))), (.80, .84, .93), max(hz, min(.92, max(0, (2 - c.z) / 30)))); p.add(vs, fs, f, "Roche", keep=True); p.add(vs[:n], [tuple(range(n))], (.88, .80, .68), "Pierre", keep=True)
p = Part(S, "Pics_Proches", cr, uv=.11); peak(p, 0, .6, 0, 7.6, 11.2, 58, 1); peak(p, 0, PY + 4, PZ - 1.2, 19, 30, 74, 2, n=40); p.done()
p = Part(S, "Pics_Lointains", cr, uv=.06)
for i, (x, y, z, r, d) in enumerate(((-78, 70, 14, 26, 64), (86, 96, 30, 32, 84), (-128, 190, 40, 46, 100), (132, 240, 22, 44, 84), (-66, -76, 8, 26, 60), (76, -58, 18, 28, 66), (0, -140, 14, 34, 70), (-160, 30, 10, 36, 66), (178, 40, 26, 40, 84))): peak(p, x, y, z, r, r * R.uniform(.7, 1.1), d, 10 + i, n=14, tip=True)
for i in range(16):       # ilots qui flottent autour de l'anneau
    a = R.uniform(0, TAU); q = R.uniform(34, 70); x, z = q * math.cos(a), AZ + q * math.sin(a) * .8; 
    if z < 0 or (abs(x) < 34 and z < AZ + 26): continue
    s = R.uniform(1.4, 4.6); p.rock(x, AY + R.uniform(-22, 26), z, s, s * .9, s * .75, RK, "Roche", 60 + i, amp=.4)
p.done()

# ------------------------------------------------------------------ nuages : bourrelets a facettes au pied des pics
p = Part(S, "Nuages", cn); cc = lambda c, n: lerp((.72, .79, .91), (1., .96, .90), max(0, min(1, .42 + .42 * n.z - .38 * n.x + .22 * n.y)))
def puff(x, y, z, s, k, seed):
    g = random.Random(seed)
    for i in range(k): a = g.uniform(0, TAU); q = s * g.uniform(.2, 1.0) * (i > 0); u = s * g.uniform(.5, .95) * (1.15 if i == 0 else .8); p.rock(x + q * math.cos(a), y + q * math.sin(a) * .8, z + g.uniform(-.1, .14) * s, u, u * .9, u * g.uniform(.38, .52), cc, "Nuage", seed * 9 + i, sub=2 if s > 12 and k > 3 else 1, amp=.16)
for i in range(11): a = TAU * i / 11 + .2; puff(20 * math.cos(a), 20 * math.sin(a) * 1.15, -27 + R.uniform(-4, 3), R.uniform(8, 13), 4, 100 + i)
for i in range(13): a = TAU * i / 13; puff(46 * math.cos(a), PY + 4 + 56 * math.sin(a), -26 + R.uniform(-5, 4), R.uniform(13, 21), 4, 130 + i)
for i, (x, y) in enumerate(((-74, 96), (84, 128), (-120, 210), (128, 250), (-60, -70), (70, -52), (0, -130), (-150, 40), (170, 60), (-36, 48), (36, 52), (0, 46), (-90, 150), (96, 170), (-40, 215), (44, 226), (0, 262), (-190, 130), (200, 150))): puff(x + 6, y - 9, -28 + R.uniform(-4, 3), R.uniform(14, 28), 4, 160 + i)
p.done()
p = Part(S, "Nuages_Hauts", cn)
for i, (x, y, z, s) in enumerate(((-58, 150, 24, 9), (62, 176, 30, 11), (-60, 250, 66, 12), (74, 262, 80, 10), (-120, 110, 48, 10), (130, 60, 52, 9), (-96, -20, 46, 9))): puff(x, y, z, s, 3, 300 + i)
p.done()

# ------------------------------------------------------------------ l'anneau apaise et l'escalier dans le vide
p = Part(S, "Anneau_Apaise", cm, uv=.12); M = T(0, AY, AZ); p.ring(AR, 4.6, 4.2, 36, None, "Pierre_Gravee", M, u=20, cols=[IV, CR, IV])
for i in range(12): p.ring(AR, 5.5, 5.1, 1, GO, "Metal", M, a0=TAU * i / 12 - .025, a1=TAU * i / 12 + .025)
p.done(); p = Part(S, "Anneau_Lueur", cm); p.ring(AR - 2.4, .22, .9, 48, (1., .93, .80), "Lampe", M); p.done()
p = Part(S, "Marches_Suspendues", cm, uv=.25); n = 24
for i in range(n):
    t = i / (n - 1); y = PY + 31.5 + t * 50; z = PZ + .2 + 4.6 * t ** 1.2; w = 7.4 - 2.6 * t; dx = R.uniform(-.25, .25) * (1 + 2 * t); m = T(dx, y, z, R.uniform(-.05, .05), R.uniform(-.03, .03), R.uniform(-.04, .04)); p.box(0, 0, -.5, w, 1.65, .5, (IV, CR)[i % 2], "Marbre", M=m); p.box(0, 0, -1.5 - R.random() * .8, w * .8, 1.3, 1.2 + R.random() * .5, WA, "Pierre", M=T(0, 0, -.2) @ m, top=(1.12, 1.15)) if i % 3 == 0 else None
for i in range(14): t = R.random(); s = R.uniform(.25, .8); p.box(R.choice([-1, 1]) * R.uniform(5, 9), PY + 32 + 48 * t, PZ + R.uniform(-3, 7), s * 1.5, s, s * .8, IV, "Marbre", rz=R.uniform(0, 3), rx=R.uniform(-.5, .5), top=.8)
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
for (hx, y0, y1, z, h, c) in ((14.5, -22, 31, -1.6, .9, CR), (13.0, -20, 30, -1.0, .55, IV), (11.6, -18.5, 29, -.45, .45, CR)): p.box(0, (y0 + y1) / 2, z, 2 * hx, y1 - y0, h, c, "Dallage" if z > -.5 else "Marbre", M=O, bottom=False)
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
for s in (-1, 1): m = O @ T(s * 4.3, 27.2, 0); column(p, m, .85, 12.5, 0); capital(p, m, .85, 12.5)
p.box(0, 27.2, 13.55, 12.6, 2.5, 1.0, IV, "Marbre", M=O); p.box(0, 27.2, 14.55, 13.2, 2.9, .5, CR, "Marbre", M=O); p.add([(-6.4, 26.1, 15.05), (6.4, 26.1, 15.05), (1.4, 26.1, 17.4), (-1.6, 26.1, 17.0), (-6.4, 28.3, 15.05), (6.4, 28.3, 15.05), (1.4, 28.3, 17.4), (-1.6, 28.3, 17.0)], [(0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (0, 4, 5, 1)], IV, "Marbre", O)
p.done()
p = Part(S, "Temple_Ruines", cq)
def drum(p, M, r, l): p.lathe([(r, 0), (r * .97, l)], 10, IV, "Cannelures", M @ T(0, 0, r * .95, 0, pi / 2), u=5)
drum(p, O @ T(5.2, -5.6, 0, .35), .88, 2.3); drum(p, O @ T(-6.0, 6.8, 0, 1.9), .88, 3.0); drum(p, O @ T(10.0, 6.4, 0, 1.2), .85, 3.6); drum(p, O @ T(-10.4, -4.2, 0, .1), .85, 3.0)
for i, (x, y, s) in enumerate(((4.7, -7.8, .6), (5.4, -3.2, .42), (-4.9, 4.9, .55), (-4.6, -1.9, .3), (4.6, 7.6, .5), (-5.0, 9.6, .7), (5.9, 1.6, .35), (-5.6, -9.2, .6), (3.6, -9.4, .4))): p.box(x, y, -.02, s * 1.6, s * 1.1, s * .8, (IV, CR, WA)[i % 3], "Marbre", M=O, rz=i * 1.3, top=.85, rx=.09 * (i % 3 - 1))
p.done()
p = Part(S, "Temple_Medaillon", cq); p.disc(O @ T(0, 0, .012), 3.4, (.25, .75, .2485), "Details"); p.done(False)
def brazier(p, pl, M, h=1.25): p.lathe([(.30, 0), (.30, .12), (.09, .25), (.08, h - .2), (.36, h), (.40, h + .1), (.32, h + .1), (0, h + .02)], 8, BR, "Metal", M, cap=False); pl.lathe([(0, h + .06), (.20, h + .22), (.0, h + .62)], 6, (1., .84, .56), "Lampe", M, cap=False)
p = Part(S, "Temple_Mobilier", cq); pl = Part(S, "Temple_Lueurs", cq)
for x, y in ((-4.7, -6.6), (4.6, 4.2), (-4.7, 7.4), (4.5, -1.2)): brazier(p, pl, O @ T(x, y, 0))
for x, y, rz, l in ((-4.6, 1.4, pi / 2, 2.4), (3.5, -8.6, 0, 2.2)): m = O @ T(x, y, 0, rz); p.box(0, 0, .38, l, .55, .13, IV, "Marbre", M=m); [p.box(s * l * .34, 0, 0, .32, .42, .38, CR, "Marbre", M=m) for s in (-1, 1)]
m = O @ T(3.6, 2.0, 0, -pi / 2 + .25); p.box(0, 0, 0, 1.9, .5, .25, CR, "Marbre", M=m); p.box(0, 0, .25, 1.75, .22, 1.0, IV, "Marbre", M=m); p.quad(m @ T(0, -.114, .34), 1.6, .8, (.5, .75, 1, 1), "Details"); m = O @ T(-3.5, -3.6, 0, pi / 2 - .25); p.box(0, 0, 0, 1.9, .5, .25, CR, "Marbre", M=m); p.box(0, 0, .25, 1.75, .22, 1.0, IV, "Marbre", M=m); p.quad(m @ T(0, -.114, .34), 1.6, .8, (.5, .5, 1, .75), "Details"); p.done(); pl.done()

# le cortege : statues en marche vers l'anneau ; le dernier socle est vide, il attend le joueur
p = Part(S, "Cortege", cq); g = random.Random(6)
for s in (-1, 1):
    for k, y in enumerate((-11.6, -5.7, .3, 6.2, 12.1, 18)):
        x = s * 5.75; q = O @ T(x, y, 0)
        if (s, k) in ((1, 1), (-1, 3)): continue
        p.box(0, 0, 0, 1.25, 1.25, .5, CR, "Marbre", M=q, top=.94); p.person(q @ T(0, 0, .5, pi + g.uniform(-.12, .12)), g.uniform(1.95, 2.2), (IV, CR, WA)[k % 3], "Marbre", ('down', 'pray', 'reach', 'down', 'up', 'shade')[k] if s < 0 else ('pray', 'down', 'shade', 'reach', 'down', 'pray')[k], seg=9)
q = O @ T(0, 11.4, 0); p.lathe([(1.5, 0), (1.5, .18), (1.15, .18), (1.15, .42), (1.0, .5)], 16, IV, "Marbre", q); p.ring(.82, .06, .015, 28, GO, "Metal", q @ T(0, 0, .505, 0, pi / 2)); p.done()

# ------------------------------------------------------------------ Z1 : promontoire
p = Part(S, "Promontoire_Dalles", ce, uv=.25); r2 = random.Random(9); gx = [-5.8, -3.5, -1.2, 1.1, 3.4, 5.6]; gy = [-9.2 + 2.05 * i for i in range(10)]; J = {(i, j): (gx[i] + r2.uniform(-.25, .25), gy[j] + r2.uniform(-.25, .25)) for i in range(6) for j in range(10)}
for i in range(5):
    for j in range(9):
        q = [J[i, j], J[i + 1, j], J[i + 1, j + 1], J[i, j + 1]]; c = (sum(v[0] for v in q) / 4, sum(v[1] for v in q) / 4); ed = i in (0, 4) or j in (0, 8)
        if ed and r2.random() < .28: continue
        q = [(c[0] + (x - c[0]) * .972, c[1] + (y - c[1]) * .972) for x, y in q]; M = T(c[0], c[1], -.02 - r2.random() * .07, 0, r2.uniform(-.03, .03), r2.uniform(-.03, .03)) @ T(-c[0], -c[1], 0) if ed else None; p.slab(q, -.3, .3, mul(CR, r2.uniform(.9, 1.06)), "Marbre", M)
p.done()
p = Part(S, "Promontoire_Ruines", ce)
for x, y, h, c in ((-5.4, 7.6, 7.2, 1.1), (5.6, 8.3, 8.4, -1.1), (-5.7, -1.4, 2.2, .8), (5.9, .8, 5.4, -1.0), (-5.2, -8.4, 6.4, 1), (5.2, -8.8, 1.6, .5)): column(p, T(x, y, -.1), .62, h, c)
drum(p, T(-4.6, 3.6, 0, 1.2), .58, 2.2); drum(p, T(4.3, -6.8, 0, .4), .58, 1.3)
for i, (x, y, l, rz) in enumerate(((-1.9, 9.6, 3.0, .05), (1.7, 9.8, 2.6, -.08), (5.7, 4.6, 3.0, pi / 2), (-5.8, 1.6, 2.4, pi / 2 + .1), (-5.7, -5.0, 3.4, pi / 2), (5.7, -4.0, 3.2, pi / 2 - .06), (0, -9.7, 4.2, .03))): p.box(x, y, -.05, l, .6, .62, (IV, CR)[i % 2], "Marbre", rz=rz, top=(.98, .92))
for i, (x, y, s) in enumerate(((3.6, 7.4, .42), (-3.8, -7.4, .5), (4.4, 2.4, .36), (-4.4, 6.0, .4), (4.6, -2.4, .26))): p.box(x, y, 0, s * 1.5, s, s * .8, (IV, WA)[i % 2], "Marbre", rz=i * 1.4, top=.84)
m = T(-3.75, -.6, 0, pi / 2 + .1); p.box(0, 0, .38, 2.3, .55, .13, IV, "Marbre", M=m); [p.box(s * .78, 0, 0, .32, .42, .38, CR, "Marbre", M=m) for s in (-1, 1)]
m = T(3.5, 1.2, 0, -pi / 2 + .3); p.box(0, 0, 0, 1.7, .5, .22, CR, "Marbre", M=m); p.box(0, 0, .22, 1.55, .22, .92, IV, "Marbre", M=m); p.quad(m @ T(0, -.114, .3), 1.42, .71, (.5, .75, 1, 1), "Details"); p.done()
p = Part(S, "Promontoire_Statues", ce)
for s in (-1, 1): q = T(s * 3.7, 9.0, 0); p.box(0, 0, 0, 1.3, 1.3, .7, CR, "Marbre", M=q, top=.92); p.person(q @ T(0, 0, .7, pi + s * .1), 2.25, IV, "Marbre", 'down' if s > 0 else 'reach', seg=9)
p.done()
p = Part(S, "Promontoire_Mobilier", ce); pl = Part(S, "Promontoire_Lueurs", ce); brazier(p, pl, T(-3.6, 4.9 + 2.4, 0)); brazier(p, pl, T(3.9, -4.9, 0)); p.done(); pl.done()
p = Part(S, "Herbes", ce); g = random.Random(2)
def tuft(x, y, z, s):
    for i in range(6): a = TAU * i / 6 + g.random(); c, sn = math.cos(a), math.sin(a); b = .07 * s; h = s * g.uniform(.6, 1); p.add([(x - sn * b, y + c * b, z), (x + sn * b, y - c * b, z), (x + c * .4 * h, y + sn * .4 * h, z + h), (x + c * .05, y + sn * .05, z)], [(0, 1, 2), (1, 3, 2), (3, 0, 2)], mul(GRN, g.uniform(.8, 1.25)), "Pierre")
for x, y in ((-5.0, 5.2), (-4.4, 8.6), (4.7, 6.4), (4.9, -.6), (-4.9, -3.0), (-4.7, -6.6), (2.4, -8.9), (4.9, -7.6), (-2.6, -9.0), (.2, 9.3), (4.8, 3.4), (-6.4, 3.4)): tuft(x, y, -.02, g.uniform(.3, .55))
for x, y in ((-4.9, -8.2), (4.9, -4.4), (-5.2, 3.0), (5.0, 5.9), (-4.9, 8.6), (4.8, 9.4), (-7.2, -2.0), (7.3, 1.4), (9.6, -7), (-9.5, 10)): tuft(x, PY + y, PZ - .02, g.uniform(.3, .55))
p.done()

# ------------------------------------------------------------------ teleporteurs, lumieres, jeu
o = S.from_s1(["S1_TP_Mineur_Parvis_Pierre", "S1_TP_Mineur_Parvis_Lueur"], {"S1_Pierre": "Pierre", "S1_Metal": "Metal", "S1_Tech_Violet": "Tech_Violet"}); P1 = (-2.5, 5.6, 0); P2 = (2.5, PY - 5.6, PZ)
for k in ("Pierre", "Lueur"): S.place(o["S1_TP_Mineur_Parvis_" + k], "TP_Mineur_Promontoire_" + k, ct1, P1); S.place(o["S1_TP_Mineur_Parvis_" + k], "TP_Mineur_Temple_" + k, ct2, P2, pi)
p = Part(S, "Dalle_Arrivee", ce); p.lathe([(1.0, 0), (1.0, .03), (.86, .04), (0, .04)], 20, IV, "Marbre", T(2.4, -4.9, 0), cap=False); p.ring(.78, .05, .012, 28, GO, "Metal", T(2.4, -4.9, .041, 0, pi / 2)); p.done()
sun = Vector((-.75, .45, .30)).normalized(); S.world(os.path.join(DIR, "360", "S4_ciel_360_v1.jpg"), (.66, .74, .92), .80); S.light("Soleil_TempsReel", C0, 'SUN', (-60, 60, 70), 3.7, (1, .87, .68), .014, to=tuple(Vector((-60, 60, 70)) - sun))
S.light("Anneau_Precalcule", C0, 'POINT', (0, AY - 14, AZ - 4), 16000, (1, .88, .68), 8, False); S.light("Rebond_Nuages_Precalcule", cl1, 'AREA', (0, -16, 9), 900, (1, .90, .82), 12, False, to=(0, 2, 0)); S.light("Rebond_Temple_Precalcule", cl2, 'AREA', (4, PY - 24, PZ + 12), 2600, (1, .90, .82), 14, False, to=(0, PY + 4, PZ + 2))
S.light("TP_Promontoire_Precalcule", cl1, 'POINT', (-2.5, 5.3, .7), 12, (.32, .11, 1), .4, False); S.light("TP_Temple_Precalcule", cl2, 'POINT', (2.5, PY - 5.4, PZ + .7), 12, (.32, .11, 1), .4, False)
S.zone("Z1", "Promontoire", cg1, (0, 0, 0), 0); S.zone("Z2", "Temple", cg2, (0, PY, PZ), pi)
S.empty("Arrivee_Scene3", cg1, (2.4, -4.9, 0), 0, 'CIRCLE', .9); S.empty("Declencheur_TP_Promontoire", cg1, P1, 0, 'CIRCLE', .9); S.empty("Arrivee_Temple", cg2, P2, pi, 'CIRCLE', .9); S.empty("Declencheur_Fin", cg2, (0, PY + 6.4, PZ), 0, 'CIRCLE', 1.0)
S.cam("1_Arrivee", (2.4, -5.4, 1.7), (-.4, 30, 5)); S.cam("2_Promontoire", (.2, 3.0, 1.7), (.2, 60, 9), 18); S.cam("3_Est", (-3.0, 1.2, 1.7), (20, -3, .5)); S.cam("4_Sud", (-.4, 6.2, 1.7), (.6, -20, 1.2)); S.cam("5_Vide", (-3.6, -3.2, 1.7), (-40, -12, -20))
S.cam("6_Temple_Arrivee", (2.4, PY - 6.2, PZ + 1.7), (-.3, PY + 24, PZ + 8.5)); S.cam("7_Socle_Vide", (.7, PY + 4.6, PZ + 1.7), (0, PY + 40, PZ + 9.5)); S.cam("8_Temple_Est", (-3.0, PY - 1.0, PZ + 1.7), (14, PY - 2, PZ + 4)); S.cam("9_Temple_Ouest", (3.0, PY + .4, PZ + 1.7), (-14, PY - 2, PZ + 4)); S.cam("10_Temple_Sud", (.4, PY + 6.6, PZ + 1.7), (0, PY - 30, PZ + 4))
S.finish(os.path.join(DIR, "temple-air_v1.blend"))
