# Controle d'une scene : faces coplanaires superposees (z-glitch) et budget. blender -b scene.blend -P controle.py
import bpy, math
from mathutils import Vector
from collections import defaultdict
EPS = .004
def clip(P, Q):      # aire de l'intersection de deux polygones convexes 2D
    area = lambda R: sum(R[i][0] * R[(i + 1) % len(R)][1] - R[(i + 1) % len(R)][0] * R[i][1] for i in range(len(R))) / 2
    if area(P) < 0: P = P[::-1]
    if area(Q) < 0: Q = Q[::-1]
    for i in range(len(Q)):
        a, b = Q[i], Q[(i + 1) % len(Q)]; s = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]); R = []
        for j in range(len(P)):
            p, q = P[j], P[(j + 1) % len(P)]; u, v = s(p), s(q)
            if u >= 0: R.append(p)
            if u * v < 0: t = u / (u - v); R.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        P = R
        if len(P) < 3: return 0
    return abs(area(P))
F = []; tot = 0
for o in bpy.context.scene.objects:
    if o.type != 'MESH' or o.hide_render: continue
    M = o.matrix_world; tot += sum(len(p.vertices) - 2 for p in o.data.polygons)
    for p in o.data.polygons:
        if p.area < .003: continue
        v = [M @ o.data.vertices[i].co for i in p.vertices]; n = (M.to_3x3() @ p.normal).normalized(); F.append((o.name, n, v, sum(v, Vector()) / len(v)))
grid = defaultdict(list)
def cells(n, v):
    d = n.dot(v[0]); return [(tuple(round(c * 20) for c in n), round(d / .02))]
for i, (nm, n, v, c) in enumerate(F):
    for k in cells(n, v): grid[k].append(i)
bad = defaultdict(lambda: [0, 0, None, {}])
for (nk, dk), L in list(grid.items()):
    C = [j for q in (0, 1) for j in grid.get((nk, dk + q), [])] if (nk, dk + 1) in grid else L
    if len(C) > 1:
        bb = {j: (min(q.x for q in F[j][2]), max(q.x for q in F[j][2]), min(q.y for q in F[j][2]), max(q.y for q in F[j][2]), min(q.z for q in F[j][2]), max(q.z for q in F[j][2])) for j in C}
        C = sorted(set(C), key=lambda j: bb[j][0])
        for a, i in enumerate(C):
            for j in C[a + 1:]:
                if bb[j][0] > bb[i][1]: break
                A, B = bb[i], bb[j]
                if A[2] > B[3] or B[2] > A[3] or A[4] > B[5] + EPS or B[4] > A[5] + EPS: continue
                n = F[i][1]
                if n.dot(F[j][1]) < .9998: continue
                d = max(abs(n.dot(q - F[i][2][0])) for q in F[j][2]); dist = (F[i][3]).length
                if d > EPS: continue
                ax = max(range(3), key=lambda t: abs(n[t])); u, w = [(1, 2), (0, 2), (0, 1)][ax]; s = clip([(q[u], q[w]) for q in F[i][2]], [(q[u], q[w]) for q in F[j][2]])
                if s > .004: k = tuple(sorted((F[i][0], F[j][0]))); bad[k][0] += 1; bad[k][1] += s; bad[k][3][str([round(t) for t in n])] = bad[k][3].get(str([round(t) for t in n]), 0) + s; bad[k][2] = bad[k][2] or [round(x, 2) for x in (F[i][3] + F[j][3]) / 2]
print("CTRL triangles", tot, "| couples coplanaires", len(bad))
for k, (n, s, c, nn) in sorted(bad.items(), key=lambda t: -t[1][1])[:40]: print("CTRL", k, "faces", n, "aire %.2f" % s, "vers", c, "normales", {q: round(a, 2) for q, a in nn.items()})
