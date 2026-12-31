# Scene 1, temple terre : version 8, construite a partir de la v7. blender -b ../../temple-terre_scene-1/archive/temple-terre_v7.blend -P scene1.py -- sortie.blend
# Refait : dalles du chemin, interieur de la capsule, puits de lumiere jusqu'au sol, objets reposes sur le sable, pierres ebrechees.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from mathutils.bvhtree import BVHTree
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1]); D = bpy.data; g = random.Random(8)
excl = {}
def montrer(l):
    excl[l.name] = (l.exclude, l.hide_viewport); l.exclude = False; l.hide_viewport = False
    for k in l.children: montrer(k)
montrer(bpy.context.view_layer.layer_collection); bpy.context.view_layer.update()
sc = Scene.__new__(Scene); sc.pre = "S1"; sc.sc = bpy.context.scene; sc.cols = {c.name: c for c in D.collections}; sc.mats = {m.name[3:]: m for m in D.materials}
for im in D.images:      # la v7 est rangee dans archive : ses chemins relatifs ont change
    f = os.path.basename(im.filepath)
    for d in (TEX, os.path.join(ROOT, "temple-terre_scene-1", "360")):
        if f and os.path.exists(os.path.join(d, f)): im.filepath = os.path.join(d, f)
O = D.objects; C = lambda n: D.collections["S1_" + n]
def bvh(*noms):
    V, F = [], []
    for n in noms:
        o = O[n]; b = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [[b + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V, F)
def z_de(t, x, y, h=60., d=0.):
    r = t.ray_cast(Vector((x, y, h)), Vector((0, 0, -1)))[0]; return r.z if r else d
def ilots(o):
    """morceaux d'un maillage : listes d'indices de sommets"""
    me = o.data; par = list(range(len(me.vertices))); pos = {}
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for v in me.vertices:
        k = tuple(round(c, 4) for c in v.co)
        if k in pos: par[f(v.index)] = f(pos[k])
        else: pos[k] = v.index
    for e in me.edges: par[f(e.vertices[0])] = f(e.vertices[1])
    G = {}
    for v in me.vertices: G.setdefault(f(v.index), []).append(v.index)
    return list(G.values())
def retirer(o, garder):
    """supprime les morceaux dont garder(min, max, nombre de sommets) est faux"""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); M = o.matrix_world; X = []
    for ids in ilots(o):
        P = [M @ o.data.vertices[i].co for i in ids]; lo = Vector([min(p[k] for p in P) for k in range(3)]); hi = Vector([max(p[k] for p in P) for k in range(3)])
        if not garder(lo, hi, len(ids)): X += [bm.verts[i] for i in ids]
    bmesh.ops.delete(bm, geom=X, context='VERTS'); bm.to_mesh(o.data); bm.free()
def baisser(obs, t, enfonce=.02, filtre=None, groupe=.02):
    """pose au contact du sol t les morceaux qui flottent, un paquet solidaire a la fois, du plus bas au plus haut"""
    if not isinstance(obs, (list, tuple)): obs = [obs]
    L = []
    for o in obs:
        for ids in ilots(o):
            P = [o.matrix_world @ o.data.vertices[i].co for i in ids]; L.append([[(o, ids, P)], Vector([min(p[k] for p in P) for k in range(3)]), Vector([max(p[k] for p in P) for k in range(3)])])
    ok = True
    while ok:      # paquets : morceaux dont les boites se touchent
        ok = False
        for i in range(len(L)):
            for j in range(i + 1, len(L)):
                if all(L[i][1][k] < L[j][2][k] + groupe and L[j][1][k] < L[i][2][k] + groupe for k in range(3)):
                    L[i] = [L[i][0] + L[j][0], Vector(map(min, L[i][1], L[j][1])), Vector(map(max, L[i][2], L[j][2]))]; L.pop(j); ok = True; break
            if ok: break
    for pq, lo, hi in sorted(L, key=lambda k: k[1].z):
        if filtre and not filtre(lo, hi): continue
        v = min((p.z - z_de(t, p.x, p.y, p.z + .6, -9) for _, _, P in pq for p in P), default=0)
        if .005 < v < 3:
            for o, ids, _ in pq:
                dz = o.matrix_world.to_3x3().inverted() @ Vector((0, 0, -v - enfonce))
                for i in ids: o.data.vertices[i].co += dz
            print("POSE %-26s de %.3f" % (pq[0][0].name, v), [round(c, 2) for c in (lo + hi) / 2])
sable = bvh("S1_Sable"); zs = lambda x, y: z_de(sable, x, y)

# ---------------------------------------------------------------- chemin : dalles toutes differentes, plus ou moins enfouies
vieux = O["S1_Chemin_Dalles"]; ctr = []
for ids in ilots(vieux): P = [vieux.data.vertices[i].co for i in ids]; ctr.append((sum(p.x for p in P) / len(P), sum(p.y for p in P) / len(P)))
D.objects.remove(vieux); p = Part(sc, "Chemin_Dalles", C("Decor_Parvis")); TONS = [(.97, .85, .62), (.92, .77, .53), (.80, .65, .44), (.71, .55, .36), (.86, .74, .55)]
def dalle_sable(x, y, r, n, wear, sort=.0, coul=None, asp=1.):
    """dalle posee sur le plan reel du sable. sort : hauteur moyenne hors du sable ; une dalle penchee disparait d'un cote"""
    a0 = g.uniform(0, TAU); pol = [(r * asp * g.uniform(.84, 1.12) * math.cos(a0 + TAU * (i + g.uniform(-.17, .17)) / n), r / asp * g.uniform(.84, 1.12) * math.sin(a0 + TAU * (i + g.uniform(-.17, .17)) / n)) for i in range(n)]
    M = pose(zs, [(x + a, y + b) for a, b in pol]); M = M @ T(0, 0, sort, 0, g.uniform(-.030, .030), g.uniform(-.030, .030)); c = mul(coul or g.choice(TONS), g.uniform(.90, 1.06))
    p.dalle(pol, 0, .12, c, "Pierre", M, wear, g); return M, pol, c
for i, (x, y) in enumerate(ctr):
    x += g.uniform(-.14, .14); y += g.uniform(-.10, .10); r = g.choice([.30, .36, .42, .48, .54]); n = g.choice([5, 6, 6, 7]); w = g.uniform(.35, 1.)
    if i % 6 == 4:      # dalle cassee en deux, morceaux ecartes
        a = g.uniform(0, TAU); d = Vector((math.cos(a), math.sin(a))) * r * .52; cc = g.choice(TONS)
        for s in (-1, 1): dalle_sable(x + s * d.x, y + s * d.y, r * .52, g.choice([4, 5]), 1., .022, cc, 1.12)
    else: dalle_sable(x, y, r, n, w, g.uniform(.008, .038), None, g.uniform(.90, 1.14))
for i in range(26):      # eclats au bord du chemin
    x, y = g.choice(ctr); a = g.uniform(0, TAU); d = g.uniform(.5, .95); x += d * math.cos(a); y += d * math.sin(a); q = g.uniform(.035, .10); p.rock(x, y, zs(x, y) + q * .18, q, q * .8, q * .5, mul(g.choice(TONS), .94), "Pierre", i, 0)
p.done()

# ---------------------------------------------------------------- tout ce qui doit reposer sur le sable
durs = [n for n in ("S1_Sable", "S1_Rochers", "S1_Capsule_Sable", "S1_Marches", "S1_Socles_Gardiens", "S1_Murets") if n in O]; tp = bvh(*durs)
for k in ("01", "02"):      # lanternes : pied, pierre et lumiere descendent ensemble
    o = O["S1_Lanterne_" + k]; pied = [v for v in (o.matrix_world @ w.co for w in o.data.vertices) if v.z < .03]; v = -min(z_de(tp, q.x, q.y, 1.2) for q in pied) + .025; print("LANTERNE", k, round(v, 3))
    for q in (o, O["S1_Pierre_Solaire_" + k], O["S1_Feu_Parvis_%d_Precalcule" % int(k)]): q.location.z -= v
bpy.context.view_layer.update()
baisser([O["S1_Fragment_Anneau"], O["S1_Fragment_Anneau_Lueur"]], tp, .09, groupe=.06)
baisser(O["S1_Capsule_Debris"], tp, .015, lambda lo, hi: hi.x - lo.x < 3 and hi.z < 1.5); baisser(O["S1_Herbes_Seches"], tp, .03, groupe=.10)
baisser(O["S1_Capsule_Porte_Ejectee"], tp, .02, groupe=.3)
retirer(O["S1_Capsule_Anneau_Temporel"], lambda lo, hi, n: not (lo.x < -4.1 and hi.x < -4.1 and lo.z > 4.2 and (hi - lo).length < .75))      # eclats suspendus dans le vide
for k in ("S1_Urne_01", "S1_Urne_02", "S1_Table_A_Texturer"):
    o = O[k]; B = [o.matrix_world @ q.co for q in o.data.vertices]; m = min(q.z for q in B); v = m - min(z_de(tp, q.x, q.y, 1.) for q in B if q.z < m + .03)
    if v > .004: o.location.z -= v + .012; print(k, round(v, 3))
bpy.context.view_layer.update()

# ---------------------------------------------------------------- interieur de la capsule
sc.mat("Capsule_Int", "S1_Capsule.png", rough=.62)
def U(x, y, w=1, h=1, m=.008): return (x / 4 + m, 1 - (y + h) / 4 + m, (x + w) / 4 - m, 1 - y / 4 - m)      # case de l'atlas
A_CLAVIER, A_COMM, A_BAR, A_AN, A_GRILLE, A_TOILE = U(0, 0, 2), U(2, 0, 2), U(0, 1, m=.004), U(1, 1, m=.004), U(2, 1), U(3, 1, m=.012); A_LISTE, A_PHOTO, A_SECOURS, A_EXT = (U(i, 2, m=.003) for i in range(4)); A_DANGER = U(0, 3, 2, .5, .003); A_O2 = U(0, 3.5, 2, .5, .003); A_VIVRES, A_OUTILS = U(2, 3, m=.002), U(3, 3, m=.002)
NO, GF, GM, BL, OR = (.17, .17, .19), (.27, .27, .30), (.46, .46, .49), (.88, .86, .81), (1., .56, .25)
coq = O["S1_Capsule_Cockpit"]; retirer(coq, lambda lo, hi, n: hi.z < .1 or hi.z - lo.z > 3.5)      # on garde le plancher et les membrures
mur_t = bvh("S1_Capsule_Structure"); AX = Vector((0, -6.4, 0))
def mur(a, z, c=AX):
    """paroi interieure dans la direction a, a la hauteur z : (point, normale vers l'interieur)"""
    d = Vector((math.cos(a), math.sin(a), 0)); h, n, _, _ = mur_t.ray_cast(Vector((c.x, c.y, z)), d); n = n if n.dot(d) < 0 else -n; return h, n
def sur_mur(a, z, e=0.):
    """repere pose sur la paroi : X le long du mur, Y vers la coque, Z en montant"""
    h, n = mur(a, z); y = -n; x = y.cross(Vector((0, 0, 1))).normalized(); zz = x.cross(y).normalized(); return Matrix.Translation(h + n * e) @ Matrix((x, y, zz)).transposed().to_4x4()
c = Part(sc, "Capsule_Amenagement", C("Capsule"), .7); c.bev = .012; Mx = "Metal"
def toile(M, w, l, h, col=(.78, .76, .72), n=8, gonfle=1.):
    """coussin en toile surpiquee : une seule case de l'atlas couvre toute la piece"""
    b = len(c.F); c.coussin(M, w, l, h, col, "Capsule_Int", n, gonfle); I_ = M.inverted(); u0, v0, u1, v1 = A_TOILE
    for i in range(b, len(c.F)): c.U[i] = [(u0 + (u1 - u0) * min(1, max(0, q.x / w + .5)), v0 + (v1 - v0) * min(1, max(0, q.y / l + .5))) for q in (I_ @ c.V[k] for k in c.F[i])]
def cyl(M, r, h, col, n=8, r1=None, mat=Mx): c.lathe([(r, 0), (r1 or r, h)], n, col, mat, M)
def cadre(M, w, h, e, d, col):
    """cadre rectangulaire (plan XZ, vers -Y) autour d'un panneau w x h"""
    for x, z, a, b in ((0, -e, w + 2 * e, e), (0, h, w + 2 * e, e), (-w / 2 - e / 2, 0, e, h), (w / 2 + e / 2, 0, e, h)): c.box(x, 0, z, a, d, b, col, Mx, M=M)
# --- siege, tourne vers la porte (+y)
S = T(0, -7.62, .06, pi)      # repere du siege : -Y vers l'avant
for x in (-.20, .20): c.box(x, -.05, 0, .07, .92, .035, GM, Mx, M=S); [c.box(x, y, .03, .11, .09, .03, NO, Mx, M=S) for y in (-.20, .22)]
c.loft([((0, .02, .05), (.27, 0, 0), (0, .24, 0)), ((0, .02, .09), (.25, 0, 0), (0, .22, 0)), ((0, .02, .15), (.12, 0, 0), (0, .12, 0)), ((0, .02, .27), (.11, 0, 0), (0, .11, 0)), ((0, 0, .33), (.27, 0, 0), (0, .24, 0))], 10, GF, Mx, S)
c.loft([((0, -.02, .32), (.30, 0, 0), (0, .29, 0)), ((0, -.02, .36), (.355, 0, 0), (0, .345, 0)), ((0, -.02, .41), (.36, 0, 0), (0, .35, 0))], 10, BL, Mx, S)      # coque de l'assise
toile(S @ T(0, -.05, .385, 0, -.06), .46, .54, .13); toile(S @ T(0, -.30, .37, pi / 2), .12, .46, .13, (.70, .68, .64))
for x in (-.255, .255): toile(S @ T(x, -.03, .38, 0, -.06), .11, .52, .17, (.62, .60, .57), 7)
DO = S @ T(0, .27, .47, 0, pi / 2 - .24)      # dossier incline : Y monte, Z vers l'avant
c.loft([((0, -.06, -.07), (.24, 0, 0), (0, 0, .06)), ((0, .20, -.09), (.33, 0, 0), (0, 0, .085)), ((0, .62, -.085), (.34, 0, 0), (0, 0, .085)), ((0, .84, -.075), (.27, 0, 0), (0, 0, .07)), ((0, .98, -.07), (.14, 0, 0), (0, 0, .055))], 10, BL, Mx, DO)      # coque arriere
toile(DO @ T(0, .14, -.02), .44, .30, .12); toile(DO @ T(0, .44, -.03), .46, .34, .10); toile(DO @ T(0, .72, -.03), .42, .24, .11)
for x in (-.265, .265): toile(DO @ T(x, .42, -.03, x * -.25), .12, .70, .17, (.62, .60, .57), 7)
for x in (-.07, .07): c.tube([(x, .86, -.05), (x, 1.02, -.04)], .013, 5, GM, Mx, DO)
toile(DO @ T(0, 1.05, -.05), .30, .20, .13, (.70, .68, .64)); [toile(DO @ T(x, 1.05, -.01, 0, 0, -x * 3.4), .07, .18, .11, (.62, .60, .57), 6) for x in (-.165, .165)]
for s in (-1, 1):      # harnais : bretelles plates jusqu'a la boucle, ceinture
    for q in ([(s * .12, .90, .075), (s * .125, .72, .095), (s * .11, .44, .088), (s * .06, .20, .120), (s * .03, .10, .135)], [(s * .27, .02, .05), (s * .20, .055, .130), (s * .04, .085, .140)]):
        r = []; 
        for u, w in zip(q, q[1:]): u, w = Vector(u), Vector(w); t = (w - u).normalized(); l = t.cross(Vector((0, 0, 1))).normalized() * .024; c.add([DO @ (u - l), DO @ (u + l), DO @ (w + l), DO @ (w - l), DO @ (u - l + Vector((0, 0, .008))), DO @ (u + l + Vector((0, 0, .008))), DO @ (w + l + Vector((0, 0, .008))), DO @ (w - l + Vector((0, 0, .008)))], [(4, 7, 6, 5), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2), (3, 7, 4, 0)], OR, Mx)
    c.box(s * .123, .585, .080, .062, .035, .022, GM, Mx, M=DO)
    # accoudoirs, manette a gauche, manche a droite
    c.loft([((s * .335, .10, .34), (.028, 0, 0), (0, .05, 0)), ((s * .385, .06, .50), (.028, 0, 0), (0, .05, 0)), ((s * .385, .03, .60), (.032, 0, 0), (0, .09, 0))], 6, GF, Mx, S); c.box(s * .385, -.10, .60, .10, .46, .035, GF, Mx, M=S); toile(S @ T(s * .385, .02, .625), .095, .26, .045, (.52, .50, .48), 6)
    c.box(s * .385, -.255, .635, .10, .13, .05, NO, Mx, M=S)
    if s < 0: c.tube([(s * .385, -.255, .68), (s * .385, -.275, .74)], .014, 6, GM, Mx, S); c.loft([((s * .385, -.275, .73), (.020, 0, 0), (0, .022, 0)), ((s * .385, -.285, .78), (.024, 0, 0), (0, .028, 0)), ((s * .385, -.300, .84), (.021, 0, 0), (0, .026, 0)), ((s * .385, -.315, .875), (.026, 0, 0), (0, .030, 0))], 7, NO, Mx, S); cyl(S @ T(s * .385, -.318, .873), .010, .012, OR, 6)
    else: c.box(s * .385, -.255, .684, .012, .10, .004, NO, Mx, M=S); c.tube([(s * .385, -.235, .68), (s * .385, -.215, .77)], .010, 5, GM, Mx, S); c.tube([(s * .335, -.213, .78), (s * .435, -.213, .78)], .021, 7, OR, Mx, S)
cyl(DO @ T(0, .10, .135), .040, .022, GM, 10); cyl(DO @ T(0, .10, .157), .024, .008, (.82, .20, .13), 8)
c.box(0, -.355, .33, .16, .03, .05, OR, Mx, M=S); c.quad(DO @ T(0, .34, -.182, pi, pi / 2), .34, .17, A_DANGER, "Capsule_Int")
# --- consoles laterales
for s in (-1, 1):
    K = T(s * 1.525, -6.995, 0, -s * math.radians(107.3))      # -Y vers le joueur ; les ecrans existants sont dans le plan y = 0
    pr = [(-.50, .775), (-.50, .815), (-.07, .905), (-.07, 1.535), (.17, 1.535), (.17, .10), (-.17, .10), (-.17, .70)]      # profil du meuble
    n = len(pr); w = 1.30; vs = [(-w / 2, y, z) for y, z in pr] + [(w / 2, y, z) for y, z in pr]
    fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; cc = [BL, GF, GF, BL, GF, GF, GF, GF]
    pr2 = [(-.50, .775), (-.50, .815), (-.07, .905), (.03, .905), (.03, 1.50), (.17, 1.50), (.17, .10), (-.17, .10), (-.17, .70)]; n = len(pr2); vs = [(-w / 2, y, z) for y, z in pr2] + [(w / 2, y, z) for y, z in pr2]
    for i, q in enumerate([BL, GF, GF, GF, GF, GF, NO, GF, GF]): c.add(vs, [(i, i + n, (i + 1) % n + n, (i + 1) % n)], q, Mx, K, keep=True)
    for sd, x in ((0, -1), (n, 1)):      # joues claires, en trois morceaux convexes
        for q in ((0, 1, 2, 8), (8, 2, 3, 6, 7), (3, 4, 5, 6)): f = [sd + k for k in q]; c.add(vs, [f if x < 0 else f[::-1]], BL, Mx, K, keep=True)
    c.box(0, -.10, .06, w - .10, .30, .05, NO, Mx, M=K)      # plinthe
    c.box(0, -.505, .770, w + .02, .035, .050, OR if s < 0 else BL, Mx, M=K)      # nez de plan arrondi
    for x in (-.32, .32):      # encadrement des ecrans, casquette
        cadre(K @ T(x, -.012, 1.06), .50, .38, .035, .05, NO)
        for u in (-.268, .268): cyl(K @ T(x + u, -.036, 1.045, 0, pi / 2), .008, .006, GM, 5)
    c.box(0, -.03, 1.475, w + .02, .20, .045, BL, Mx, M=K, rx=.10); c.quad(K @ T(0, -.141, 1.482, 0, .10), 1.0, .030, A_DANGER, "Capsule_Int")
    PL = K @ T(0, -.285, .862, 0, math.atan2(.09, .43))      # plan incline du pupitre
    P2 = PL @ T(0, 0, 0, 0, -pi / 2)      # panneaux textures poses dessus : Z local remonte vers l'ecran
    def pan(x, y, a, b, uv, e=.004): c.box(x, y, 0, a + .02, b + .02, e + .004, NO, Mx, M=PL, bottom=False); c.quad(PL @ T(x, y - b / 2, e + .010, 0, -pi / 2), a, b, uv, "Capsule_Int")
    pan(-.30 * s, -.03, .46, .20, A_CLAVIER); pan(.24 * s, .055, .50, .19, A_COMM)
    for k in range(6): c.box(.24 * s - .19 + k * .075, -.10, .0, .022, .022, .012, GM, Mx, M=PL); c.box(.24 * s - .19 + k * .075, -.10, .010, .010, .012, .032, BL if k % 3 else OR, Mx, M=PL, rx=(.45 if (k * 7 + s) % 3 else -.45))
    for k in range(3): M = PL @ T(.53 * s, -.12 + k * .09, 0, k * .9); cyl(M, .026, .024, NO, 9, .022); c.box(0, .012, .022, .006, .018, .006, BL, Mx, M=M, bottom=False)
    c.box(-.30 * s, -.165, .0, .44, .05, .018, NO, Mx, M=PL)      # repose-poignet
    c.box(-.60 * s, -.02, 0, .055, .20, .02, NO, Mx, M=PL); c.tube([(-.60 * s, .02, .01), (-.60 * s, -.02, .13)], .010, 6, GM, Mx, PL); c.tube([(-.60 * s - .035, -.022, .135), (-.60 * s + .035, -.022, .135)], .018, 7, OR, Mx, PL)      # levier
    for x, uv in ((-.42, A_GRILLE), (0, A_OUTILS if s > 0 else A_VIVRES), (.42, A_VIVRES if s > 0 else A_GRILLE)): c.box(x, -.175, .16, .37, .025, .46, GM, Mx, M=K); c.quad(K @ T(x, -.194, .175), .34, .43, uv, "Capsule_Int")
    for x in (-.45, .45):      # cadrans dans la tole, entre les ecrans et le plan
        pass
    Q = K @ T(0, .025, .925); [(cyl(K @ T(x, .028, .985, 0, pi / 2), .046, .020, GM, 12), c.disc(K @ T(x, .007, .985, 0, pi / 2), .040, ((uv[0] + uv[2]) / 2, (uv[1] + uv[3]) / 2, .115), "Capsule_Int", 12)) for x, uv in ((-.05, A_BAR), (.05, A_AN))] if s > 0 else None
    c.tube([(-.60 * s, .10, 1.50), (-.60 * s, .16, 1.75), (-.45 * s, .20, 2.05)], .022, 6, NO, Mx, K); c.tube([(-.53 * s, .10, 1.50), (-.53 * s, .17, 1.72), (-.38 * s, .22, 2.02)], .014, 5, OR, Mx, K)
# objets personnels
KG = T(-1.525, -6.995, 0, math.radians(107.3)); PG = KG @ T(0, -.285, .862, 0, math.atan2(.09, .43)); KD = T(1.525, -6.995, 0, -math.radians(107.3))
M = KG @ T(.10, -.40, .836); c.lathe([(.034, 0), (.038, .008), (.040, .085), (.034, .085), (.031, .030), (0, .026)], 10, OR, Mx, M); c.tube([(.037, 0, .070), (.066, 0, .066), (.066, 0, .028), (.038, 0, .020)], .006, 5, OR, Mx, M)      # tasse
c.quad(KG @ T(-.02, -.055, .925, .12, -.35), .11, .11, A_PHOTO, "Capsule_Int")
c.box(.26, -.195, 0, .16, .20, .008, GM, Mx, M=PG @ T(-.02, .0, .012, .2)); c.quad(PG @ T(.24, -.275, .028, .2, -pi / 2), .145, .165, A_LISTE, "Capsule_Int")
M = KD @ T(-.57, -.02, 1.52); c.lathe([(.032, 0), (.044, .07), (.036, .068), (0, .062)], 8, OR, Mx, M); c.loft([((0, 0, .06), (.026, 0, 0), (0, .026, 0)), ((0, 0, .10), (.034, 0, 0), (0, .034, 0)), ((0, 0, .15), (.026, 0, 0), (0, .026, 0)), ((0, 0, .17), (.008, 0, 0), (0, .008, 0))], 7, (.30, .46, .24), Mx, M)      # petite plante grasse
# --- casiers du haut, bouteilles, secours, extincteur, gaines
for k in range(6):
    a = pi * 1.5 + (k - 2.5) * math.radians(35.5); h, nn = mur(a, 2.62, Vector((.15, -6.38, 0))); d = Vector((math.cos(a), math.sin(a), 0)); M = Matrix.Translation(h - d * .30 - Vector((0, 0, .27))) @ T(0, 0, 0, a - pi / 2, .20)
    ouvert = k == 4; w = .56; cl = OR if k in (0, 5) else BL
    for x in (-w / 2 + .012, w / 2 - .012): c.box(x, .12, 0, .024, .26, .44, cl, Mx, M=M)
    c.box(0, .12, 0, w, .26, .024, cl, Mx, M=M); c.box(0, .12, .42, w, .26, .024, cl, Mx, M=M); c.box(0, .235, .02, w - .03, .02, .40, GF, Mx, M=M, bottom=False)
    if not ouvert: c.box(0, -.022, .012, w - .012, .028, .420, GM, Mx, M=M); c.quad(M @ T(0, -.042, .026), w - .045, .392, A_VIVRES if k % 2 else A_OUTILS, "Capsule_Int")
    else:      # casier reste ouvert : rations et rouleau, porte qui pend
        MP = M @ T(0, -.005, .015, 0, 2.05); c.box(0, 0, 0, w - .012, .028, .400, GM, Mx, M=MP); c.quad(MP @ T(0, -.020, .012), w - .045, .375, A_OUTILS, "Capsule_Int")
        for x, hh, cc in ((-.17, .17, OR), (-.06, .22, BL), (.04, .15, (.30, .46, .62))): c.box(x, .11, .026, .09, .13, hh, cc, Mx, M=M)
        cyl(M @ T(.10, .12, .075, 0, 0, pi / 2), .05, .12, (.62, .60, .56), 9)
for s in (-1, 1):      # bouteilles d'air derriere le siege, sanglees a la paroi
    h, nn = mur(pi * 1.5 + s * .30, .9); x, y = h.x + nn.x * .17, h.y + nn.y * .17; M = T(x, y, .10); c.lathe([(.07, 0), (.115, .03), (.120, .08), (.120, .86), (.09, .97), (.035, 1.02), (.035, 1.06)], 12, (.30, .46, .62) if s < 0 else BL, Mx, M); c.lathe([(.05, 1.06), (.055, 1.075), (.05, 1.10)], 7, OR, Mx, M)
    for z in (.25, .72): c.lathe([(.123, z), (.127, z + .015), (.127, z + .045), (.123, z + .06)], 12, NO, Mx, M, cap=False)
    c.quad(M @ T(0, .1215, .42, pi), .16, .12, A_O2, "Capsule_Int"); c.tube([(x, y, 1.17), (x + s * .05, y + .02, 1.32), (x + s * .22, y + .05, 1.42), (x + s * .30, y + .02, 1.8)], .014, 5, NO, Mx)
M = sur_mur(math.radians(18), 1.35, .004); c.box(0, -.06, -.14, .34, .11, .28, BL, Mx, M=M); c.quad(M @ T(0, -.121, -.13), .32, .26, A_SECOURS, "Capsule_Int"); c.box(0, -.06, .14, .10, .03, .03, GM, Mx, M=M)
h, nn = mur(math.radians(163), .5); x, y = h.x + nn.x * .14, h.y + nn.y * .14; M = T(x, y, .06, math.radians(163) - pi / 2); c.lathe([(.060, 0), (.075, .02), (.075, .40), (.050, .46), (.020, .48), (.020, .53)], 10, (.80, .20, .13), Mx, M); c.quad(M @ T(0, -.0765, .12), .115, .20, A_EXT, "Capsule_Int"); c.box(0, -.03, .525, .022, .11, .022, NO, Mx, M=M, rx=.25); c.tube([(.02, 0, .50), (.10, -.02, .46), (.10, -.03, .25), (.095, -.03, .14)], .010, 5, NO, Mx, M); [c.lathe([(.078, z), (.082, z + .02), (.078, z + .04)], 10, GM, Mx, M, cap=False) for z in (.07, .36)]
for a, r, cc in ((205, .020, OR), (209, .020, GM), (213, .028, NO), (-33, .020, (.30, .46, .62)), (-29, .026, GM)):      # gaines le long de la coque
    q = [mur(math.radians(a), z)[0] + mur(math.radians(a), z)[1] * (r + .008) for z in (.12, .9, 1.7, 2.5, 3.3)]; c.tube(q, r, 6, cc, Mx)
for a in (196, -20): M = sur_mur(math.radians(a), 1.95, .0); c.box(0, -.025, -.11, .24, .05, .22, GF, Mx, M=M); c.quad(M @ T(0, -.056, -.10), .20, .20, A_GRILLE, "Capsule_Int")
LA = T(0, -7.15, 2.86, 0, .14); c.box(0, 0, 0, 1.06, .34, .055, GF, Mx, M=LA); [c.box(x, 0, -.045, .05, .30, .05, NO, Mx, M=LA) for x in (-.46, .46)]; [c.tube([(-.45, y, -.035), (.45, y, -.035)], .007, 4, GM, Mx, LA) for y in (-.09, .0, .09)]      # plafonnier et sa grille
for q in ([(-.62, -6.98, 2.88), (-.60, -6.96, 2.45), (-.52, -7.02, 2.12), (-.56, -7.08, 1.93)], [(-.46, -7.0, 2.88), (-.50, -7.05, 2.55), (-.42, -7.02, 2.2)], [(.58, -7.0, 2.88), (.78, -6.92, 2.62), (.98, -6.70, 2.70), (1.14, -6.50, 2.92)]): c.tube(q, .013, 5, NO if q[0][0] < 0 else OR, Mx)
M = T(.62, -7.95, .06, .5); c.loft([((0, 0, 0), (.20, 0, 0), (0, .13, 0)), ((0, 0, .06), (.25, 0, 0), (0, .16, 0)), ((0, 0, .20), (.24, 0, 0), (0, .15, 0)), ((0, .02, .27), (.15, 0, 0), (0, .07, 0))], 9, (.42, .45, .34), "Capsule_Int", M); [c.tube([(x, -.155, .05), (x, -.165, .18), (x, -.02, .285)], .012, 4, OR, Mx, M) for x in (-.10, .10)]      # sac de voyage
for i in range(len(c.F)):
    if c.M[i] == "Capsule_Int" and c.C[i][1] < .5: c.M[i] = Mx
c.done()
sb = O["S1_Capsule_Bouton_Socle"]; retirer(sb, lambda lo, hi, n: n < 0); b = Part(sc, "Capsule_Bouton_Boitier", C("Capsule"), .7); b.bev = .014      # boitier du bouton d'ejection
D.objects.remove(sb); bp = O["S1_Capsule_Bouton_Ejection"].matrix_world.translation; an = math.atan2(bp.y - AX.y, bp.x - AX.x); M = sur_mur(an, bp.z); q = M.inverted() @ bp; M = M @ T(q.x, 0, 0); e = -q.y; print("BOUTON a", round(e, 3), "m de la paroi")
b.box(0, -(e - .045) / 2, -.17, .36, e - .045, .50, GF, Mx, M=M); b.box(0, -(e - .045) - .006, -.12, .22, .016, .22, NO, Mx, M=M); b.quad(M @ T(0, -(e - .045) - .005, -.158), .30, .034, A_DANGER, "Capsule_Int")
b.lathe([(.098, 0), (.104, .012), (.094, .030), (.082, .030)], 16, BL, Mx, M @ T(0, -(e - .045) - .012, 0, 0, pi / 2), cap=False)      # collerette
for x in (-.135, .135): b.tube([(x, -(e - .05), -.13), (x, -(e + .035), -.10), (x, -(e + .035), .10), (x, -(e - .05), .13)], .011, 6, OR, Mx, M)      # arceaux de protection
b.tube([(-.10, -.05, -.17), (-.13, -.04, -.45), (-.10, -.03, -.90)], .014, 5, NO, Mx, M); b.done()

# ---------------------------------------------------------------- temple : le puits de lumiere touche le sol
nef = bvh("S1_Nef_Dalle", "S1_Nef_Eau"); MI = Vector((-2.6, 147.5, 0))
for n, r in (("S1_Faisceau_00_Soleil", 1.02), ("S1_Faisceau_00_Halo", 1.45)):
    o = O[n]; Mi = o.matrix_world.inverted()
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        if w.z < 2: d = Vector((w.x - MI.x, w.y - MI.y)).normalized() * r; x, y = MI.x + d.x, MI.y + d.y; v.co = Mi @ Vector((x, y, z_de(nef, x, y, 1.) - .01))
r_ = Part(sc, "Faisceau_00_Sol", C("Faisceaux"))      # tache claire au pied du puits, epousant les dalles
N = 20; R_ = [0, .55, 1.02, 1.5]; vs = [(MI.x + R_[k] * math.cos(TAU * i / N), MI.y + R_[k] * math.sin(TAU * i / N)) for k in range(1, 4) for i in range(N)] + [(MI.x, MI.y)]
vs = [(x, y, max(z_de(nef, x + a, y + b, 1.) for a in (-.06, 0, .06) for b in (-.06, 0, .06)) + .012) for x, y in vs]; A_ = [.34, .30, .24, 0.]
fs = [(3 * N, i, (i + 1) % N) for i in range(N)] + [(k * N + i, k * N + (N + i), k * N + N + (i + 1) % N, k * N + (i + 1) % N) for k in (0, 1) for i in range(N)]; r_.add(vs, fs, (0, 0, 0), "Rai_Lumiere", keep=True); o = r_.done(False)
for q in o.data.polygons:
    for l in q.loop_indices: i = o.data.loops[l].vertex_index; k = 0 if i == 3 * N else i // N + 1; o.data.color_attributes["Col"].data[l].color = (A_[k],) * 3 + (1,)

# ---------------------------------------------------------------- pierres ebrechees : la geometrie existante sert de base
for n, pr, t in (("S1_Marches", .55, (.05, .20)), ("S1_Murets", .8, (.08, .30)), ("S1_Socles_Gardiens", .6, (.06, .22)), ("S1_Table_A_Texturer", .4, (.02, .06)), ("S1_Nef_Dalle", .30, (.04, .14)), ("S1_Bancs_Gravats", .5, (.02, .07)), ("S1_Pupitre_A_Texturer", .4, (.02, .05)), ("S1_Colosse_Socle", .5, (.05, .20)), ("S1_Entablement", .25, (.06, .22))):
    if n not in O: print("ABSENT", n); continue
    o = O[n]; a = sum(len(q.vertices) - 2 for q in o.data.polygons); ebrecher(o, pr, t, len(n), (lambda w: (w.xy - Vector((0, 150))).length < 13) if n == "S1_Nef_Dalle" else None); print("EBRECHE", n, a, sum(len(q.vertices) - 2 for q in o.data.polygons))
ti = bvh("S1_Nef_Dalle"); baisser(O["S1_Bancs_Gravats"], ti, .015, lambda lo, hi: hi.z < .8)

def remettre(l):
    if l.name in excl: l.exclude, l.hide_viewport = excl[l.name]
    for k in l.children: remettre(k)
remettre(bpy.context.view_layer.layer_collection)
sc.finish(OUT)
