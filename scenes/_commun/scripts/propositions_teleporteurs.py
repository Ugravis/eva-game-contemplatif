# Propositions de design des teleporteurs, en couleurs seules (textures apres validation).
# blender -b -P propositions_teleporteurs.py : ecrit _commun/propositions/teleporteurs_propositions_v1.blend et controle tailles et triangles
# Repere : le joueur se tient a l'origine, sur la dalle, et regarde vers +Y.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
PI_, PS, PC, BR, CU, NU, CL = (.76, .66, .54), (.56, .47, .40), (.86, .78, .66), (.62, .43, .20), (.27, .47, .43), (.27, .24, .33), (.80, .62, 1.0)
# enveloppes des modeles actuels (min, max) : a ne pas depasser
ENV = {"Majeur": ((-1.72, -1.37, -.12), (1.72, 1.70, 3.59)), "Mineur": ((-.99, -.99, -.06), (.99, 1.51, 1.26))}
P, L = "Pierre", "Lueur"

def strip(p, pairs, y0, y1, col, mat, M=None, closed=False):
    """bande plane (plan XZ) entre deux courbes [((x, z) interieur, (x, z) exterieur)], epaisse de y0 a y1"""
    n = len(pairs); vs = [(q[0], y, q[1]) for a, b in pairs for q, y in ((a, y0), (b, y0), (b, y1), (a, y1))]; fs = []
    for i in range(n if closed else n - 1): a, b = 4 * i, 4 * ((i + 1) % n); fs += [(a + k, a + (k + 1) % 4, b + (k + 1) % 4, b + k) for k in range(4)]
    if not closed: fs += [(0, 1, 2, 3), tuple(4 * (n - 1) + k for k in (3, 2, 1, 0))]
    p.add(vs, fs, col, mat, M)
def slab_xz(p, poly, y0, y1, col, M=None):
    n = len(poly); p.add([(x, y0, z) for x, z in poly] + [(x, y1, z) for x, z in poly], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], col, P, M)
def flat(p, R, w, z, col=VIO, n=24, a0=0, a1=TAU, mat=L):      # anneau pose a plat
    p.ring(R, w, .012, n, col, mat, T(0, 0, z, 0, pi / 2), a0, a1)
def base(p, l, big, n=16):
    if big: p.lathe([(1.37, -.12), (1.34, .02), (1.28, .04), (0, .04)], n, PI_, P)
    else: p.lathe([(.99, -.06), (.97, .02), (.92, .035), (0, .035)], n, PI_, P)
def gem(l, x, y, z, r, h, col=CL): l.lathe([(0, -h), (r, 0), (0, h)], 5, col, L, T(x, y, z), cap=False)

# 1. LA FAILLE : un monolithe fendu, la lumiere passe par la cassure
def faille(p, l, big):
    base(p, l, big)
    G = [(-.30, 0), (-.52, .6), (-.44, 1.05), (-.66, 1.55), (-.50, 2.1), (-.56, 2.45), (-.24, 2.9), (-.08, 3.22)]; D = [(.26, 0), (.44, .5), (.64, 1.15), (.52, 1.55), (.68, 2.0), (.42, 2.5), (.30, 2.95), (.06, 3.38)]
    OG = [(-.42, 3.26), (-.98, 2.72), (-1.30, 1.4), (-1.46, 0)]; OD = [(.62, 3.55), (1.08, 3.0), (1.34, 1.7), (1.50, 0)]
    k, kx, y0, y1 = (1, 1, 1.12, 1.62) if big else (.335, .30, 1.10, 1.34); f = lambda Q: [(x * kx, z * k) for x, z in Q]
    for I, O, s in ((f(G), f(OG), -1), (f(D), f(OD), 1)):
        slab_xz(p, I + O, y0, y1, PC if s > 0 else PI_); e = .03 * (1 if big else .4); m = (y0 + y1) / 2; d = (y1 - y0) * .22
        strip(l, [((x - s * e, z), (x + s * e, z)) for x, z in I[:-1]], m - d, m + d, VIO, L)      # veine dans la cassure
    if big:
        p.box(0, 1.37, -.1, 3.2, .62, .16, PS, P)
        for x, z, s, i in ((-.18, 2.42, .10, 1), (.16, 2.72, .07, 2), (.24, .62, .08, 3), (-.27, 1.0, .06, 4)): p.rock(x, 1.37, z, s, s * .8, s * 1.3, PS, P, i, sub=1)
        for i in range(5): a = pi / 2 + (i - 2) * .52; l.box(.72 * math.cos(a), .72 * math.sin(a), .036, .045, .62, .012, VIO, L, rz=a - pi / 2, bottom=False)      # la fissure se prolonge en eclats dans la dalle
        flat(l, .34, .05, .044)
    else:
        p.box(0, 1.22, -.05, .96, .42, .07, PS, P)
        for i in range(3): a = pi / 2 + (i - 1) * .6; l.box(.56 * math.cos(a), .56 * math.sin(a), .032, .035, .42, .01, VIO, L, rz=a - pi / 2, bottom=False)

# 2. LE METIER : deux bras de bronze face a face, tendus de fils de lumiere comme un metier a tisser ; ouvert en haut
def metier(p, l, big):
    base(p, l, big); H, W, z0, y, w, d, N, K = (3.30, 1.46, .16, 1.38, .15, .22, 14, 13) if big else (.92, .36, .30, 1.24, .05, .08, 9, 9)
    def pt(s, g, e=0): return (g * ((W + e) * math.sin(pi * (.05 + .80 * s)) ** .85), z0 + H * s)      # s : 0 au pied, 1 a la pointe
    for g in (-1, 1):
        c = lambda s: w * (1 - .75 * s) / 2; strip(p, [(pt(i / N, g, -c(i / N)), pt(i / N, g, c(i / N))) for i in range(N + 1)], y - d / 2, y + d / 2, CU, P)
        for i in range(K):      # fils : chaque point du bas du bras rejoint un point du haut, leur enveloppe dessine le bord du passage
            s0 = .03 + .33 * i / (K - 1); s1 = s0 + .62; a, b = pt(s0, g, -c(s0)), pt(s1, g, -c(s1)); o = (-.05 if i % 2 else .05) * (1 if big else .35); l.tube([(a[0], y + o, a[1]), (b[0], y + o, b[1])], .012 if big else .006, 3, VIO if i % 2 else CL, L)
        x, z = pt(1, g); gem(l, x, y, z + (.02 if big else .0), .06 if big else .025, .11 if big else .04)
    if big:
        p.box(0, y, -.1, 1.7, .56, .22, PS, P, top=(.86, .8)); p.box(0, y, .10, .86, .44, .26, PC, P, top=(.7, .8))
    else: p.box(0, y, -.05, .42, .34, .10, PS, P); p.box(0, y, .05, .24, .20, .31, PC, P, top=.7)
    R, n = (1.12, 9) if big else (.78, 7)      # au sol : les memes fils, deux nappes de part et d'autre du joueur
    for g in (-1, 1):
        for i in range(n): a = -pi / 2 * .85 + pi * .85 * .5 * i / (n - 1); b = a + pi * .85 * .5; l.tube([(g * R * math.cos(a), R * math.sin(a), .042 if big else .037), (g * R * math.cos(b), R * math.sin(b), .042 if big else .037)], .012 if big else .009, 3, VIO, L)

# 3. LES PASSEURS : deux figures drapees levent une voute de lumiere ; une seule, a genoux, pour le mineur
def passeurs(p, l, big):
    base(p, l, big)
    if big:
        h = 2.62; X = 1.20; Y = 1.12
        p.box(0, Y, -.11, 3.4, 1.06, .24, PS, P, top=(.97, .92))
        for s in (-1, 1):
            p.lathe([(.47, 0), (.44, .12)], 8, PC, P, T(s * X, Y, .12)); p.person(T(s * X, Y, .24, -s * pi / 2), h, PI_ if s > 0 else PC, P, arms='up', seg=8)
        zh = .24 + 1.05 * h; xh = X - .05 * h
        for dy in (-.20 * h, .20 * h):      # une bande de lumiere de main a main
            q = [(xh * math.cos(pi * i / 12), zh + .50 * math.sin(pi * i / 12)) for i in range(13)]; strip(l, [((x * .965, z - .035), (x, z + .02)) for x, z in q], Y + dy - .05, Y + dy + .05, VIO, L)
        for i in range(1, 6): a = pi * i / 6; l.tube([(xh * .98 * math.cos(a), Y - .48, zh + .49 * math.sin(a)), (xh * .98 * math.cos(a), Y + .48, zh + .49 * math.sin(a))], .014, 3, CL, L)
        flat(l, 1.10, .07, .044, a0=pi * .99, a1=TAU * 1.005); flat(l, .34, .05, .044)
    else:
        h = 1.32; Y = 1.05; p.box(0, Y - .02, -.05, .80, .88, .20, PS, P, top=.92); p.kneeler(T(0, Y, .15), h, PC, P, seg=8)
        gem(l, 0, Y - .285 * h, .15 + .55 * h, .06, .13); flat(l, .80, .055, .038, a0=pi * .92, a1=TAU * 1.04)

# 4. LA COROLLE : le joueur est a l'interieur, des petales de bronze se referment au-dessus de lui
def corolle(p, l, big):
    base(p, l, big)
    prof = [(1.24, .0), (1.52, .75), (1.58, 1.45), (1.36, 2.2), (.92, 2.9), (.50, 3.42)] if big else [(.84, 0), (.96, .36), (.95, .72), (.86, 1.12)]
    A = [-14, 38, 90, 142, 194] if big else [35, 90, 145]; ww = [.34, .30, .27, .22, .15, .05] if big else [.20, .17, .13, .05]; e = .10 if big else .06
    for a in A:
        m = T(0, 0, 0, math.radians(a)); vs = []; n = len(prof)
        for (r, z), w in zip(prof, ww): vs += [(r - e, -w / 2, z), (r, 0, z), (r - e, w / 2, z), (r - e * 1.25, 0, z)]
        p.add(vs, [(4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k) for i in range(n - 1) for k in range(4)] + [(3, 2, 1, 0), tuple(4 * (n - 1) + k for k in range(4))], CU, P, m)
        l.tube([m @ Vector((r - e * 1.25 - .012, 0, z)) for r, z in prof[:-1]], .016 if big else .010, 3, VIO, L)      # nervure interieure
        p.box(prof[0][0] - e / 2, 0, -.02, e * 2.6, ww[0] * 1.5, .16 if big else .09, BR, P, M=m, top=.8)
    if big:
        for R, z, g in ((1.02, 2.52, .5), (.74, 2.92, .35), (.42, 3.28, .2)): l.ring(R, .05, .035, 20, VIO if R > .5 else CL, L, T(0, 0, z, 0, pi / 2), -pi / 2 + g, 1.5 * pi - g)      # anneaux ouverts, comme leur ecriture
        flat(l, 1.02, .06, .044, a0=-pi / 2 + .5, a1=1.5 * pi - .5); flat(l, .42, .05, .044, a0=-pi / 2 + .5, a1=1.5 * pi - .5)
    else:
        l.ring(.80, .035, .03, 14, VIO, L, T(0, 0, 1.0, 0, pi / 2), math.radians(20), math.radians(160)); flat(l, .70, .05, .038, a0=-pi / 2 + .5, a1=1.5 * pi - .5)

# 5. L'ECLIPSE : un disque de pierre sombre flotte devant un croissant de bronze ; il glisse pour ouvrir le passage
def eclipse(p, l, big):
    base(p, l, big); R, r, ox, oz, rd, zc, y = (1.60, 1.36, .20, .26, 1.14, 1.96, 1.42) if big else (.40, .335, .055, .07, .27, .84, 1.24); th = math.atan2(oz, ox); D = math.hypot(ox, oz)
    a_o = math.acos((R * R + D * D - r * r) / (2 * R * D)); a_i = math.acos((R * R - D * D - r * r) / (2 * r * D)); n = 22 if big else 14; q = []
    for i in range(n + 1):
        t = i / n; ao = th + a_o + (TAU - 2 * a_o) * t; ai = th + a_i + (TAU - 2 * a_i) * t; q.append(((ox + (r - .004) * math.cos(ai), zc + oz + (r - .004) * math.sin(ai)), (R * math.cos(ao), zc + R * math.sin(ao))))
    d = .13 if big else .04; strip(p, q, y - d, y + d, BR, P)
    e = .035 if big else .012; strip(l, [((a[0] - (a[0] - ox) / r * e, a[1] - (a[1] - zc - oz) / r * e), (a[0] + (a[0] - ox) / r * .01, a[1] + (a[1] - zc - oz) / r * .01)) for a, _ in q[2:-2]], y - d * .5, y + d * .5, VIO, L)      # filet au bord interne du croissant
    m = T(ox, y - (.10 if big else .03), zc + oz, 0, pi / 2); t = .16 if big else .05; p.lathe([(rd * .90, -t * .5), (rd, 0), (rd * .90, t * .6), (rd * .45, t), (0, t * 1.1)], 20 if big else 12, NU, P, m)
    l.ring(rd * 1.03, rd * .07, t * .3, 24 if big else 12, CL, L, T(ox, y + (.0 if big else .0), zc + oz))      # couronne derriere le disque
    if big:
        p.box(0, y - .02, -.1, 1.9, .54, .26, PS, P, top=(.88, .8)); p.box(-.12, y, .16, .9, .40, .34, PC, P, top=(.8, .8))
        for k in (0, 1): strip(l, [((x * (1.04, .60)[k], z * (1.04, .60)[k]), (x * (1.10, .65)[k], z * (1.10, .65)[k])) for x, z in [(math.cos(a), math.sin(a)) for a in [pi * .80 + pi * 1.4 * i / 14 for i in range(15)]]], -.006, .006, VIO, L, T(0, 0, .044, 0, pi / 2) @ Matrix.Scale(-1, 4, (0, 0, 1)))
    else:
        p.box(0, y, -.05, .46, .36, .11, PS, P); p.box(0, y, .06, .20, .18, .44, PC, P, top=.7); flat(l, .74, .05, .038, a0=pi * .8, a1=pi * 2.2)

DESIGNS = [("1_Faille", faille), ("2_Metier", metier), ("3_Passeurs", passeurs), ("4_Corolle", corolle), ("5_Eclipse", eclipse)]
def build(S, name, f, big, col):
    """renvoie [pierre, lueur], poses a l'origine"""
    k = "Majeur" if big else "Mineur"; p, l = Part(S, f"{name}_{k}_Pierre", col), Part(S, f"{name}_{k}_Lueur", col); f(p, l, big); o = [p.done(), l.done()]
    V = [v.co for q in o for v in q.data.vertices]; lo, hi = ENV[k]; mi, ma = [min(v[i] for v in V) for i in range(3)], [max(v[i] for v in V) for i in range(3)]; ok = all(mi[i] >= lo[i] - .001 and ma[i] <= hi[i] + .001 for i in range(3))
    print("TP", name, k, "tris", sum(len(q.vertices) - 2 for x in o for q in x.data.polygons), "taille", [round(b - a, 2) for a, b in zip(mi, ma)], "DANS L'ENVELOPPE" if ok else f"DEPASSE {[round(v, 2) for v in mi]} {[round(v, 2) for v in ma]}"); return o
if __name__ == "__main__":
    S = Scene("TPP", "Teleporteurs_Propositions"); S.mat("Pierre", rough=.85); S.mat("Lueur", glow=1.25)
    out = os.path.join(ROOT, "_commun", "propositions"); os.makedirs(out, exist_ok=True)
    for i, (n, f) in enumerate(DESIGNS):
        c = S.col(n)
        for big in (True, False):
            for o in build(S, n, f, big, c): o.location = (i * 7 + (0 if big else 2.9), 0, 0)
    S.finish(os.path.join(out, "teleporteurs_propositions_v1.blend"))
