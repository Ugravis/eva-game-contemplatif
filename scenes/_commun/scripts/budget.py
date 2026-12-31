# Triangles et draw calls reellement affiches par camera (champ 100 x 96 degres du Quest 2, objets entiers comme dans Unity). blender -b scene.blend -P budget.py
import bpy, math
from mathutils import Vector
O = []
for o in bpy.context.scene.objects:
    if o.type == 'MESH' and not o.hide_render: O.append((o.get('zone', 0), o.data.name, sum(len(p.vertices) - 2 for p in o.data.polygons), len({p.material_index for p in o.data.polygons}), [o.matrix_world @ Vector(c) for c in o.bound_box]))
tx, ty = math.tan(math.radians(50)), math.tan(math.radians(48)); worst = 0
for m in bpy.context.scene.timeline_markers:
    M = m.camera.matrix_world.inverted(); t = d = 0; vu = set()
    for zn, nm, n, k, bb in O:
        if zn and zn != (2 if m.camera.matrix_world.translation.y > 60 else 1): continue      # masque par espace
        v = [M @ q for q in bb]
        if all(q.z > 0 for q in v) or all(q.x > -q.z * tx for q in v) or all(q.x < q.z * tx for q in v) or all(q.y > -q.z * ty for q in v) or all(q.y < q.z * ty for q in v): continue
        t += n; d += 0 if nm in vu else k; vu.add(nm)      # copies d'un meme modele : un seul appel (GPU instancing actif dans Unity)
    print("BUDGET %-24s %6d triangles %4d draw calls" % (m.camera.name, t, d))
