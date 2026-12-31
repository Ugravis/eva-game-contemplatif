# Vaisseaux de la cite : coques galbees, bandes de texture de S2_Vaisseaux (0 ivoire, 1 fenetres, 2 cuivre, 3 ventre, 4 or grave, 5 pont, 6 verriere, 7 grille violette).
# Nez vers -Y, longueur selon Y.
from lib import *
MA = "Vaisseau"
def v_(b, t): return 1 - (b + 1) / 8 + .006 + (1 / 8 - .012) * t
def coque(p, secs, bandes, L, M=None, cols=None):
    """secs : [(y, [(x, z), ...])] demi-profil de la quille au pont ; bandes : texture de chaque virure ; L : longueur d'un motif"""
    n = len(secs[0][1]); cols = cols or [(1, 1, 1)] * (n - 1)
    for (y0, A), (y1, B) in zip(secs, secs[1:]):
        for k in range(n - 1):
            for s in (-1, 1):
                q = [(s * A[k][0], y0, A[k][1]), (s * B[k][0], y1, B[k][1]), (s * B[k + 1][0], y1, B[k + 1][1]), (s * A[k + 1][0], y0, A[k + 1][1])]; b = bandes[k]; w = [(y0 / L, v_(b, 0)), (y1 / L, v_(b, 0)), (y1 / L, v_(b, 1)), (y0 / L, v_(b, 1))]
                q, w = (q, w) if s > 0 else (q[::-1], w[::-1]); keep = [i for i in range(4) if (Vector(q[i]) - Vector(q[i - 1])).length > 1e-4]
                if len(keep) > 2: p.add([q[i] for i in keep], [tuple(range(len(keep)))], cols[k], MA, M, [[w[i] for i in keep]], keep=True)
    for (y, A), sg in ((secs[0], 1), (secs[-1], -1)):      # extremites
        P = [(x, y, z) for x, z in A] + [(-x, y, z) for x, z in A[::-1] if x > 1e-4]
        if max(abs(a[0]) for a in P) > .05: p.add(P, [tuple(range(len(P)))[:: sg]], (1, 1, 1), MA, M, [[(a[0] / L, v_(4, .5)) for a in P][:: sg]], keep=True)
def bloc(p, M, w, l, h, cote, dessus, L, top=(1, 1), col=(1, 1, 1), cold=(1, 1, 1)):
    """corps droit pose sur z = 0"""
    a, b = w / 2, l / 2; tx, ty = top; vs = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a * tx, -b * ty, h), (a * tx, -b * ty, h), (a * tx, b * ty, h), (-a * tx, b * ty, h)]
    for f, d in (((0, 1, 5, 4), w), ((1, 2, 6, 5), l), ((2, 3, 7, 6), w), ((3, 0, 4, 7), l)): u = max(1, round(d / L * 16)) / 16; p.add([vs[i] for i in f], [(0, 1, 2, 3)], col, MA, M, [[(0, v_(cote, 0)), (u, v_(cote, 0)), (u, v_(cote, 1)), (0, v_(cote, 1))]], keep=True)
    p.add(vs[4:], [(0, 1, 2, 3)], cold, MA, M, [[(0, v_(dessus, 0)), (l / L, v_(dessus, 0)), (l / L, v_(dessus, 1)), (0, v_(dessus, 1))]], keep=True)
def anneau(p, M, R, w, d, n, L, ext=4, inte=7, fl=2):
    """anneau d'axe Y : exterieur grave, interieur lumineux"""
    r0, r1 = R - w / 2, R + w / 2; per = max(1, round(TAU * R / L * 4)) / 4
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n; P = lambda r, t, y: (r * math.cos(t), y, r * math.sin(t)); u, v = i / n * per, (i + 1) / n * per
        for q, bd in (([P(r1, a, -d / 2), P(r1, a, d / 2), P(r1, b, d / 2), P(r1, b, -d / 2)], ext), ([P(r0, a, d / 2), P(r0, a, -d / 2), P(r0, b, -d / 2), P(r0, b, d / 2)], inte), ([P(r0, a, -d / 2), P(r1, a, -d / 2), P(r1, b, -d / 2), P(r0, b, -d / 2)], fl), ([P(r1, a, d / 2), P(r0, a, d / 2), P(r0, b, d / 2), P(r1, b, d / 2)], fl)):
            p.add(q, [(0, 1, 2, 3)], (1, 1, 1), MA, M, [[(u, v_(bd, 0)), (u, v_(bd, 1)), (v, v_(bd, 1)), (v, v_(bd, 0))]], keep=True)
def aile(p, pts, e, band, col=(1, 1, 1), axe='x', M=None, L=4.):
    """plaque epaisse et effilee : pts dans le plan YZ (axe x) ou XY (axe z), epaisseur e"""
    f = (lambda a, b, t: (t, a, b)) if axe == 'x' else (lambda a, b, t: (a, b, t)); n = len(pts); vs = [f(a, b, -e / 2) for a, b in pts] + [f(a, b, e / 2) for a, b in pts]
    F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; lo = min(q[1] for q in pts); hi = max(q[1] for q in pts)
    U = [[((pts[i % n][0]) / L, v_(band, (pts[i % n][1] - lo) / (hi - lo + 1e-6))) for i in g] for g in F]; b = len(p.F); p.add(vs, F, col, MA, M, U)
def feu(p, x, y, z, r, col=(1., .70, .34)): p.lathe([(0, -r), (r, 0), (0, r)], 5, col, "Lampe", T(x, y, z), cap=False)
def construire(S, col):
    r = {}
    def faire(n, f): p = Part(S, "Modele_Vaisseau_" + n, col); f(p); o = p.done(); r[n] = o.data; bpy.data.objects.remove(o)
    def prof(w, zk, zt, ch=.62): h = zt - zk; return [(0, zk), (w * ch, zk + h * .10), (w, zk + h * .45), (w * .94, zk + h * .72), (w * .62, zt), (0, zt + h * .06)]
    def nacelle(p):      # voiture volante : 5 m, deux souffleries laterales, verriere
        coque(p, [(-2.75, prof(.16, .10, .26)), (-2.35, prof(.55, -.06, .40)), (-1.5, prof(.92, -.20, .58)), (-.3, prof(1.05, -.26, .70)), (1.0, prof(.98, -.22, .72)), (2.0, prof(.62, -.02, .66)), (2.65, prof(.22, .22, .52))], (3, 2, 4, 2, 0), 4.)
        C = lambda w, z0, z1: [(w, z0), (w * .80, z0 + (z1 - z0) * .62), (w * .34, z1), (0, z1 + .02)]
        coque(p, [(-1.35, C(.50, .56, .60)), (-.80, C(.66, .62, 1.02)), (.15, C(.68, .66, 1.24)), (1.0, C(.56, .66, 1.08)), (1.65, C(.30, .64, .74))], (6, 6, 2), 2.4)
        for s in (-1, 1):
            anneau(p, T(s * 1.55, .75, .16, 0, pi / 2 - .12, s * .16), .52, .16, .34, 12, 3.); p.lathe([(0, -.16), (.14, -.06), (.12, .12), (0, .20)], 6, (.80, .60, .32), "Metal", T(s * 1.55, .75, .16), cap=False)
            aile(p, [(.92, .55), (1.10, .55), (1.10, .95), (.92, .95)] if s > 0 else [(-1.10, .55), (-.92, .55), (-.92, .95), (-1.10, .95)], .09, 4, axe='z', M=T(0, 0, .16)); p.box(s * 1.55, .75, .12, .94, .07, .06, (.62, .46, .26), "Metal")
            aile(p, [(1.55, .50), (2.45, .50), (2.95, 1.18), (2.62, 1.22)], .06, 2, M=T(s * .42, 0, 0, 0, 0, s * .22)); feu(p, s * .46, -2.42, .16, .10); p.box(s * .30, 2.60, .32, .16, .10, .08, (.95, .22, .16), "Lampe")
        p.tube([(-.50, -2.50, .02), (0, -2.86, .06), (.50, -2.50, .02)], .035, 5, (.80, .60, .32), "Metal")
    def barge(p):      # navire de transport, 16 m : pont charge, cabine, voiles, grand anneau arriere
        P = lambda w, zk, zt, d=0.: [(0, zk), (w * .55, zk + (zt - zk) * .14), (w * .92, zk + (zt - zk) * .50), (w, zt - .42), (w * 1.02, zt), (w * .90, zt), (w * .90, zt - .38), (0, zt - .34)]
        coque(p, [(-8.2, P(.14, 1.3, 2.5)), (-7.2, P(.85, .40, 2.15)), (-5.2, P(1.75, -.35, 1.72)), (-2, P(2.35, -.90, 1.50)), (2, P(2.45, -.95, 1.48)), (5.2, P(2.10, -.50, 1.70)), (7.4, P(1.30, .35, 2.1))], (3, 0, 0, 4, 4, 0, 5), 8.)
        bloc(p, T(0, 4.3, 1.20), 2.9, 3.6, 1.5, 1, 2, 9., (.96, .97)); bloc(p, T(0, 4.7, 2.70), 2.2, 2.3, 1.15, 1, 2, 7., (.90, .90)); coque(p, [(3.4, [(1.25, 3.85), (.8, 4.15), (0, 4.25)]), (4.7, [(1.15, 3.85), (.75, 4.45), (0, 4.62)]), (6.0, [(1.0, 3.85), (.6, 4.1), (0, 4.2)])], (2, 2), 6.)
        for x, y, w, l, h, c, a in ((-.95, -3.4, 1.2, 1.7, 1.0, (.86, .50, .40), .05), (.75, -3.7, 1.3, 1.5, .8, (.62, .78, .84), -.08), (-.8, -1.2, 1.35, 1.9, 1.2, (.95, .82, .58), 0), (.95, -1.4, 1.1, 1.9, .9, (.72, .60, .80), .06), (.1, .9, 2.4, 1.3, .9, (.80, .62, .46), .02)): bloc(p, T(x, y, 1.15, a), w, l, h, 0, 5, 5., col=c, cold=c); p.box(x, y, 1.15, w * 1.03, .10, h * 1.02, (.42, .30, .22), "Metal", rz=a, bottom=False)
        for s in (-1, 1):
            aile(p, [(-2.4, 0), (1.9, 0), (3.4, 3.0), (1.5, 3.6), (-.4, 2.3)], .07, 0, (.78, .34, .36), M=T(s * 2.45, -1.0, .75, 0, 0, s * 1.02), L=9.); p.tube([(s * 2.35, -3.4, .72), (s * 4.55, -1.45, 2.0), (s * 5.45, .50, 2.62)], .08, 4, (.80, .60, .32), "Metal")      # voiles laterales
            for y in (-6.4, -3, 0): p.tube([(s * (1.24 if y < -6 else 2.02), y, 1.7), (s * (1.24 if y < -6 else 2.02), y, 2.55)], .035, 3, (.44, .32, .24), "Metal"); feu(p, s * (1.24 if y < -6 else 2.02), y, 2.66, .12)
            aile(p, [(6.2, 1.6), (7.9, 1.8), (9.0, 4.0), (8.2, 4.2)], .10, 2, M=T(s * .9, 0, 0, 0, 0, s * .30), L=6.)
        anneau(p, T(0, 5.4, 1.1), 3.9, .55, 1.0, 18, 8.)
        for a in (.45, pi - .45, pi + .75, -.75): p.tube([(1.5 * math.cos(a), 5.4, 1.1 + 1.1 * math.sin(a)), (3.7 * math.cos(a), 5.4, 1.1 + 3.7 * math.sin(a))], .14, 4, (.80, .60, .32), "Metal", r1=.09)
        p.tube([(0, -7.6, 2.1), (0, -8.6, 3.0), (0, -8.5, 3.6), (0, -8.05, 3.7)], .10, 5, (.80, .60, .32), "Metal", r1=.05); feu(p, 0, -8.0, 3.42, .17)      # figure de proue
    def paquebot(p):      # vaisseau de ligne, 54 m : trois ponts habites, jardins, deux anneaux
        P = lambda w, zk, zt: [(0, zk), (w * .60, zk + (zt - zk) * .12), (w * .95, zk + (zt - zk) * .40), (w * 1.0, zk + (zt - zk) * .62), (w * 1.02, zk + (zt - zk) * .84), (w * 1.02, zt), (0, zt + .05)]
        coque(p, [(-27, P(.3, 3.2, 6.2)), (-24, P(2.0, 1.2, 5.6)), (-17, P(4.4, -.9, 4.9)), (-6, P(5.6, -2.4, 4.6)), (8, P(5.7, -2.5, 4.6)), (18, P(4.6, -1.3, 4.9)), (25, P(2.4, 1.2, 5.6))], (3, 0, 1, 1, 4, 5), 26.)
        for i, (w, l, y, h) in enumerate(((8.6, 31, 2, 2.6), (6.8, 23, 3, 2.5), (4.4, 12, 4, 2.3))): bloc(p, T(0, y, 4.55 + 2.55 * i), w, l, h, 1, 5 if i < 2 else 2, 26., (.98, .98)); p.box(0, y, 4.55 + 2.55 * (i + 1) - .18, w + .5, l + .5, .22, (.80, .60, .32), "Metal", bottom=False)
        coque(p, [(-.5, [(2.0, 12.1), (1.4, 13.0), (0, 13.3)]), (4, [(2.0, 12.1), (1.5, 13.7), (0, 14.3)]), (8.5, [(1.8, 12.1), (1.2, 13.0), (0, 13.3)])], (6, 2), 12.)
        for i, (x, y) in enumerate(((-2.2, -16.5), (2.2, -16.8), (0, -19.6), (-2.7, -11.9 - 2.8), (2.7, -11.9 - 2.8))): p.lathe([(0, 5.0), (1.15, 6.2), (0, 8.0)], 5, ((.80, .46, .22), (.52, .54, .26))[i % 2], "Pierre", T(x, y, 0), cap=False)      # jardin de proue
        for y, R in ((14, 9.6), (-7, 8.8)): anneau(p, T(0, y, 2.2), R, 1.1, 2.4, 20, 18.); [p.tube([(5.2 * math.cos(a), y, 2.2 + 3.6 * math.sin(a)), (R * math.cos(a), y, 2.2 + R * math.sin(a))], .38, 4, (.80, .60, .32), "Metal", r1=.22) for a in ((.25, pi - .25, pi + .45, -.45))]
        for s in (-1, 1): aile(p, [(16, 3.6), (25, 4.4), (31, 11.5), (27, 12.3)], .34, 2, M=T(s * 2.6, 0, 0, 0, 0, s * .26), L=20.); aile(p, [(-14, 0), (6, 0), (13, 5.2), (6, 6.6)], .28, 0, (.78, .34, .36), M=T(s * 5.5, 2, -.2, 0, 0, s * 1.30), L=26.)
        p.tube([(0, -26, 5.6), (0, -29.6, 8.2), (0, -29.4, 10.4), (0, -27.8, 10.8)], .42, 5, (.80, .60, .32), "Metal", r1=.18); feu(p, 0, -27.6, 10.0, .55)
    faire("Nacelle", nacelle); faire("Barge", barge); faire("Paquebot", paquebot)
    print("VAISSEAUX", {k: sum(len(q.vertices) - 2 for q in m.polygons) for k, m in r.items()}); return r
