# Controle des appuis : signale ce qui flotte autour du joueur. blender -b scene.blend -P appuis.py [-- rayon]
# Principe : chaque morceau de maillage qui en touche un autre (a 1,5 cm pres) lui est lie ; ce qui n'est lie a aucun grand morceau de sol ne repose sur rien.
import bpy, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
RAY = float(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else 9.; EPS = .015
def react(l):
    l.exclude = False; l.hide_viewport = False
    for k in l.children: react(k)
react(bpy.context.view_layer.layer_collection)
for o in bpy.data.objects: o.hide_viewport = False
bpy.context.view_layer.update()
Z = [o.matrix_world.translation.copy() for o in sorted(bpy.data.objects, key=lambda o: o.name) if "_Origine_Salle_Reelle_" in o.name]
MOB = ("Passant", "Vaisseau", "Oiseau", "Flottant", "Ames", "Rai_", "Faisceau", "Levitation", "Eclats", "Suspension", "Ejectee_", "Planetaire_Orbite", "Planetaire_Soleils")
I = []
for o in bpy.data.objects:
    if o.type != 'MESH' or o.hide_render or any(k in o.name for k in MOB): continue
    me = o.data; V = [o.matrix_world @ v.co for v in me.vertices]; par = list(range(len(V)))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    pos = {}
    for i, v in enumerate(V):
        k = (round(v.x, 4), round(v.y, 4), round(v.z, 4))
        if k in pos: par[f(i)] = f(pos[k])
        else: pos[k] = i
    for e in me.edges: par[f(e.vertices[0])] = f(e.vertices[1])
    G = {}
    for p in me.polygons: G.setdefault(f(p.vertices[0]), []).append(p)
    for r, ps in G.items():
        if all("Rai_" in me.materials[p.material_index].name for p in ps if me.materials): continue
        ids = sorted({i for p in ps for i in p.vertices}); q = {i: n for n, i in enumerate(ids)}; vs = [V[i] for i in ids]
        lo = Vector([min(v[a] for v in vs) for a in range(3)]); hi = Vector([max(v[a] for v in vs) for a in range(3)])
        if not any(max(lo.x - z.x, z.x - hi.x, 0) < RAY and max(lo.y - z.y, z.y - hi.y, 0) < RAY + 3 and lo.z - z.z < 7 and hi.z > z.z - 3 for z in Z): continue
        fs = []
        for p in ps:
            w = [q[i] for i in p.vertices]; fs += [(w[0], w[k], w[k + 1]) for k in range(1, len(w) - 1)]
        I.append([o.name, lo, hi, vs, fs, None])
n = len(I); par = list(range(n))
def f(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
def tree(i):
    if I[i][5] is None:      # legerement gonfle, pour lier ce qui se touche sans se couper
        c = (I[i][1] + I[i][2]) / 2; t = []; vs = list(I[i][3])
        I[i][5] = BVHTree.FromPolygons(vs, I[i][4], all_triangles=True, epsilon=EPS)
    return I[i][5]
RT = {}
def net(i):      # arbre exact, pour les rayons
    if i not in RT: RT[i] = BVHTree.FromPolygons(I[i][3], I[i][4], all_triangles=True, epsilon=0)
    return RT[i]
O = sorted(range(n), key=lambda i: I[i][1].x)
for a, i in enumerate(O):
    for j in O[a + 1:]:
        if I[j][1].x > I[i][2].x + EPS: break
        if f(i) == f(j) or any(I[i][1][k] > I[j][2][k] + EPS or I[j][1][k] > I[i][2][k] + EPS for k in (1, 2)): continue
        ok = bool(tree(i).overlap(tree(j)))
        if not ok:
            for u, v in ((i, j), (j, i)):
                if len(I[u][3]) < 400 and any(tree(v).find_nearest(p, EPS)[0] for p in I[u][3]): ok = True; break
                if len(I[u][3]) < 400:      # piece entierement dans un volume ferme
                    h = net(v).ray_cast(I[u][3][0], Vector((0, 0, 1)))
                    if h[0] and h[1].z > .2 and all(I[v][1][k] < I[u][1][k] and I[v][2][k] > I[u][2][k] for k in range(3)): ok = True; break
        if ok: par[f(i)] = f(j)
C = {}
for i in range(n): C.setdefault(f(i), []).append(i)
nb = 0
GR = {k for k, ids in C.items() if max(max(I[i][2][a] for i in ids) - min(I[i][1][a] for i in ids) for a in (0, 1)) > 7}      # sol, murs, terrain et ce qui y tient
for ids in sorted(C.values(), key=lambda c: -len(c)):
    lo = Vector([min(I[i][1][a] for i in ids) for a in range(3)]); hi = Vector([max(I[i][2][a] for i in ids) for a in range(3)])
    if max(hi.x - lo.x, hi.y - lo.y) > 7: continue      # sol, murs, terrain
    base = min(range(len(Z)), key=lambda k: (Z[k] - (lo + hi) / 2).length); vide = 9.
    for i in ids:
        for v in I[i][3]:
            if v.z > lo.z + .05: continue
            for j in range(n):
                if f(j) not in GR or v.x < I[j][1].x or v.x > I[j][2].x or v.y < I[j][1].y or v.y > I[j][2].y: continue
                h = net(j).ray_cast(v + Vector((0, 0, .002)), Vector((0, 0, -1)))[3]
                if h is not None: vide = min(vide, h)
    if vide < EPS: continue
    nb += 1; c = (lo + hi) / 2 - Z[base]; print("APPUI flotte : %-28s zone %d local (%.2f, %.2f) bas %.3f vide %.3f taille %s pieces %d" % (I[ids[0]][0], base + 1, c.x, c.y, lo.z - Z[base].z, vide, [round(v, 2) for v in hi - lo], len(ids)))
print("APPUI", nb, "ensemble(s) sans appui sur", n, "morceaux")
