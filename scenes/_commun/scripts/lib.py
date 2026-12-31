# Outils communs de construction des scenes (Blender en arriere-plan)
import bpy, bmesh, math, random, os
from mathutils import Matrix, Vector, noise as mn
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TEX = os.path.join(ROOT, "_commun", "textures"); S1 = os.path.join(ROOT, "temple-terre_scene-1", "temple-terre_v8.blend")
pi = math.pi; TAU = 2 * pi
VIO = (.55, .25, 1.0)
def T(x=0, y=0, z=0, rz=0, rx=0, ry=0, s=1):
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(ry, 4, 'Y')
    return m @ (Matrix.Diagonal((s, s, s, 1)) if not hasattr(s, '__len__') else Matrix.Diagonal((*s, 1)))
def mul(c, k): return tuple(min(1, max(0, v * k)) for v in c)
def lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))

class Scene:
    def __init__(s, pre, name):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.pre = pre; s.sc = bpy.context.scene; s.sc.name = name; s.mats = {}; s.cols = {}
        s.sc.render.engine = 'BLENDER_EEVEE'; s.sc.view_settings.view_transform = 'Standard'
        s.sc.eevee.taa_render_samples = 32; s.sc.eevee.use_raytracing = True; s.sc.eevee.use_shadows = True
        s.sc.render.resolution_x = 1280; s.sc.render.resolution_y = 720; s.sc.unit_settings.system = 'METRIC'
    def col(s, name, parent=None):
        n = s.pre + "_" + name
        if n not in s.cols:
            c = bpy.data.collections.new(n); (s.cols[s.pre + "_" + parent] if parent else s.sc.collection).children.link(c); s.cols[n] = c
        return s.cols[n]
    def img(s, f, data=False):
        i = bpy.data.images.load(os.path.join(TEX, f), check_existing=True)
        if data: i.colorspace_settings.name = 'Non-Color'
        return i
    def mat(s, key, tex=None, nor=None, rough=.88, metal=0., nstr=.6, emis=None, estr=1., tint=True, glow=0., blend=None, alpha=False):
        m = bpy.data.materials.new(s.pre + "_" + key); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; s.mats[key] = m
        if blend:   # rai de lumiere : transparent melange a une emission
            N.clear(); o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); t = N.new('ShaderNodeBsdfTransparent'); x = N.new('ShaderNodeMixShader'); v = N.new('ShaderNodeVertexColor'); v.layer_name = 'Col'
            e.inputs[0].default_value = (*blend, 1); e.inputs[1].default_value = estr; L.new(v.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); m.surface_render_method = 'BLENDED'; return m
        p = N['Principled BSDF']; p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal; v = N.new('ShaderNodeVertexColor'); v.layer_name = 'Col'
        if glow:
            p.inputs['Base Color'].default_value = (0, 0, 0, 1); L.new(v.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow; return m
        out = v.outputs[0]
        if tex:
            t = N.new('ShaderNodeTexImage'); t.image = s.img(tex); out = t.outputs[0]
            if tint:
                x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L.new(v.outputs[0], x.inputs[6]); L.new(t.outputs[0], x.inputs[7]); out = x.outputs[2]
        L.new(out, p.inputs['Base Color'])
        if alpha: L.new(t.outputs[1], p.inputs['Alpha'])
        if nor:
            t = N.new('ShaderNodeTexImage'); t.image = s.img(nor, True); q = N.new('ShaderNodeNormalMap'); q.inputs['Strength'].default_value = nstr; L.new(t.outputs[0], q.inputs['Color']); L.new(q.outputs[0], p.inputs['Normal'])
        if emis:
            t = N.new('ShaderNodeTexImage'); t.image = s.img(emis); L.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = estr
        return m
    def world(s, jpg, amb, k):
        w = bpy.data.worlds.new(s.pre + "_Ciel_360"); s.sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links; N.clear()
        o = N.new('ShaderNodeOutputWorld'); a = N.new('ShaderNodeBackground'); b = N.new('ShaderNodeBackground'); e = N.new('ShaderNodeTexEnvironment'); p = N.new('ShaderNodeLightPath'); x = N.new('ShaderNodeMixShader')
        e.image = bpy.data.images.load(jpg); L.new(e.outputs[0], b.inputs[0]); a.inputs[0].default_value = (*amb, 1); a.inputs[1].default_value = k
        L.new(p.outputs['Is Camera Ray'], x.inputs[0]); L.new(a.outputs[0], x.inputs[1]); L.new(b.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0])
    def light(s, name, col, kind, loc, energy, color, size=.4, shadow=True, to=None, **k):
        d = bpy.data.lights.new(s.pre + "_" + name, kind); d.energy = energy; d.color = color; d.use_shadow = shadow
        if kind == 'SUN': d.angle = size
        elif kind == 'AREA': d.size = size
        else: d.shadow_soft_size = size
        for a, b in k.items(): setattr(d, a, b)
        o = bpy.data.objects.new(d.name, d); o.location = loc; col.objects.link(o)
        if to: o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        return o
    def empty(s, name, col, loc, rz=0, kind='PLAIN_AXES', size=.3):
        o = bpy.data.objects.new(s.pre + "_" + name, None); o.location = loc; o.rotation_euler.z = rz; o.empty_display_type = kind; o.empty_display_size = size; col.objects.link(o); return o
    def zone(s, tag, nom, col, c, rz):
        """origine de la salle reelle, zone 8 x 15 m, collisions, light probes, sonde de reflexion"""
        x, y, z = c; s.empty("Origine_Salle_Reelle_" + tag, col, c, rz, 'ARROWS', 1)
        def hid(n, sx, sy, sz, ox, oy):
            b = Part(s, n, col); b.box(x + ox, y + oy, z, sx, sy, sz, (1, 1, 1), None); o = b.done(); o.hide_render = True; o.display_type = 'WIRE'
        m = bpy.data.meshes.new(s.pre + "_Zone_Jeu_" + nom); m.from_pydata([(-4, -7.5, 0), (4, -7.5, 0), (4, 7.5, 0), (-4, 7.5, 0)], [(0, 1), (1, 2), (2, 3), (3, 0)], []); o = bpy.data.objects.new(m.name, m); o.location = c; o.hide_render = True; col.objects.link(o)
        for n, a in (("Est", (.1, 15, 3, 4.05, 0)), ("Ouest", (.1, 15, 3, -4.05, 0)), ("Nord", (8.2, .1, 3, 0, 7.55)), ("Sud", (8.2, .1, 3, 0, -7.55))): hid(f"Zone_Jeu_{nom}_Collision_{n}", *a)
        i = 0
        for px in (-3.3, 0, 3.3):
            for py in (-6, -2, 2, 6):
                for pz in (.4, 2.2): i += 1; s.empty(f"LP_{tag}_{i:02d}", col, (x + px, y + py, z + pz), 0, 'SPHERE', .1)
        s.empty("SondeReflexion_" + tag, col, (x, y, z + 1.7), 0, 'CUBE', .5)
    def cam(s, name, loc, to, lens=14):
        c = s.col("Cameras", "Gameplay"); d = bpy.data.cameras.new(f"{s.pre}_Cam_{name}"); d.lens = lens; d.clip_end = 4000; d.clip_start = .05; o = bpy.data.objects.new(d.name, d); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.objects.link(o)
        i = len(c.objects); m = s.sc.timeline_markers.new("Cam_" + name, frame=i); m.camera = o; s.sc.frame_start = 1; s.sc.frame_end = i; s.sc.camera = s.sc.camera or o; return o
    def from_s1(s, names, remap):
        with bpy.data.libraries.load(S1, link=False) as (a, b): b.objects = [n for n in names if n in a.objects]
        r = {}
        for o in b.objects:
            for sl in o.data.materials: pass
            for i, m in enumerate(o.data.materials):
                k = remap.get(m.name.split('.')[0]); o.data.materials[i] = s.mats[k] if k else m
            r[o.name.split('.')[0]] = o
        for m in list(bpy.data.materials):
            if m.name.startswith("S1_") and not m.users: bpy.data.materials.remove(m)
        for im in list(bpy.data.images):
            if not im.users: bpy.data.images.remove(im)
        return r
    def place(s, src, name, col, loc, rz=0, sc=1):
        o = bpy.data.objects.new(s.pre + "_" + name, src.data); o.location = loc; o.rotation_euler.z = rz; o.scale = (sc,) * 3; col.objects.link(o); return o
    def merge(s, name, cols, skip=(), key=None, zone=0, only=()):
        """fusionne les objets fixes des collections cols : un objet par secteur, un draw call par materiau. skip : prefixes a garder a part (animes)"""
        bpy.context.view_layer.update(); src = [o for c in cols for o in s.cols[s.pre + "_" + c].objects if o.type == 'MESH' and not o.hide_render and not any(o.name.startswith(s.pre + "_" + k) for k in skip) and (not only or any(o.name.startswith(s.pre + "_" + k) for k in only))]; G = {}
        for o in src:
            me = o.data; M = o.matrix_world; R3 = M.to_3x3(); flip = R3.determinant() < 0; V = [M @ v.co for v in me.vertices]; uv = me.uv_layers.active.data; ca = me.color_attributes["Col"].data
            for p in me.polygons:
                li = list(p.loop_indices); li = li[::-1] if flip else li; vi = [me.loops[l].vertex_index for l in li]; k = key(sum((V[i] for i in vi), Vector()) / len(vi)) if key else ""
                g = G.setdefault(k, dict(V=[], F=[], U=[], C=[], M=[], ix={})); f = []
                for i in vi:
                    q = (o.name, i)
                    if q not in g['ix']: g['ix'][q] = len(g['V']); g['V'].append(V[i])
                    f.append(g['ix'][q])
                g['F'].append(f); g['U'] += [tuple(uv[l].uv) for l in li]; g['C'] += [tuple(ca[l].color_srgb) for l in li]; g['M'].append(me.materials[p.material_index])
        col = s.cols[s.pre + "_" + cols[0]]
        for k, g in G.items():
            me = bpy.data.meshes.new(f"{s.pre}_{name}{k}"); me.from_pydata(g['V'], [], g['F']); used = list(dict.fromkeys(g['M'])); [me.materials.append(m) for m in used]; uv = me.uv_layers.new(name="UVMap"); ca = me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
            me.polygons.foreach_set("material_index", [used.index(m) for m in g['M']]); uv.data.foreach_set("uv", [x for u in g['U'] for x in u]); ca.data.foreach_set("color_srgb", [x for u in g['C'] for x in u]); me.color_attributes.active_color = me.color_attributes["Col"]; me.update(); o = bpy.data.objects.new(me.name, me); col.objects.link(o)
            if zone: o["zone"] = zone      # a n'afficher que si le joueur est dans cet espace
        for o in src: bpy.data.objects.remove(o)
    def finish(s, path):
        bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=path, relative_remap=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_as_mainfile(filepath=path)
        b = path + "1"
        if os.path.exists(b): os.remove(b)
        dg = bpy.context.evaluated_depsgraph_get(); t = 0; dc = 0; per = {}
        for o in s.sc.objects:
            if o.type == 'MESH' and not o.hide_render:
                n = sum(len(p.vertices) - 2 for p in o.data.polygons); t += n; dc += len({p.material_index for p in o.data.polygons}); per[o.users_collection[0].name] = per.get(o.users_collection[0].name, 0) + n
        print("STATS tris", t, "drawcalls", dc, "mats", len(bpy.data.materials), per)

class Part:
    """accumule de la geometrie (couleur, materiau, UV par face) puis cree un objet"""
    def __init__(s, sc, name, col, uv=.5): s.sc = sc; s.name = sc.pre + "_" + name; s.colr = col; s.uv = uv; s.V = []; s.F = []; s.C = []; s.M = []; s.U = []; s.K = []; s.jit = 0; s.bev = 0; s.rnd = random.Random(name)
    def add(s, vs, fs, col, mat, M=None, uv=None, keep=False, jit=None):
        """col : couleur, ou fonction (centre, normale) -> couleur ; uv : liste par face, ou None = projection cubique"""
        b = len(s.V); vs = [Vector(v) for v in vs]; vs = [M @ v for v in vs] if M else vs; s.V += vs; j = s.jit if jit is None else jit
        k0 = 1 + s.rnd.uniform(-j, j)
        for i, f in enumerate(fs):
            p = [vs[a] for a in f]; n = Vector()
            for a in range(len(p)): q, r = p[a], p[(a + 1) % len(p)]; n += Vector(((q.y - r.y) * (q.z + r.z), (q.z - r.z) * (q.x + r.x), (q.x - r.x) * (q.y + r.y)))
            n = n.normalized() if n.length > 1e-9 else Vector((0, 0, 1)); s.F.append([b + a for a in f]); s.M.append(mat); s.K.append(keep)
            s.C.append(mul(col(sum(p, Vector()) / len(p), n) if callable(col) else col, k0))
            if uv: s.U.append(uv[i])
            else:
                ax = max(range(3), key=lambda a: abs(n[a])); g = [(1, 2), (0, 2), (0, 1)][ax]; s.U.append([(q[g[0]] * s.uv, q[g[1]] * s.uv) for q in p])
        return s
    def box(s, x, y, z, sx, sy, sz, col, mat, rz=0, top=1., M=None, bottom=True, rx=0, ry=0, jit=None):
        """pose sur z ; top : retrecissement du sommet (nombre ou couple)"""
        a, b = sx / 2, sy / 2; tx, ty = top if hasattr(top, '__len__') else (top, top)
        if s.bev and bottom and min(sx, sy, sz) > 2.6 * s.bev: return s.chanfrein(T(x, y, z, rz, rx, ry) if M is None else M @ T(x, y, z, rz, rx, ry), sx, sy, sz, tx, ty, col, mat, jit)
        vs = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a * tx, -b * ty, sz), (a * tx, -b * ty, sz), (a * tx, b * ty, sz), (-a * tx, b * ty, sz)]
        fs = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)] + ([(3, 2, 1, 0)] if bottom else [])
        m = T(x, y, z, rz, rx, ry); return s.add(vs, fs, col, mat, M @ m if M else m, jit=jit, keep=True)
    def chanfrein(s, m, sx, sy, sz, tx, ty, col, mat, jit=None):
        """boite aux aretes abattues (44 triangles) : pour ce que le joueur voit de pres. s.bev = largeur du chanfrein"""
        e = s.bev; vs = []; ix = {}
        for i, X in enumerate((-1, 1)):
            for j, Y in enumerate((-1, 1)):
                for k in (0, 1):
                    f, g = (tx, ty) if k else (1, 1); x, y, z = X * sx / 2 * f, Y * sy / 2 * g, sz * k; a, b, c = X * e, Y * e, e if k == 0 else -e
                    for ax, q in enumerate(((x, y - b, z + c), (x - a, y, z + c), (x - a, y - b, z))): ix[i, j, k, ax] = len(vs); vs.append(q)
        def face(ids):      # sens de rotation vers l'exterieur
            p = [Vector(vs[i]) for i in ids]; c = sum(p, Vector()) / len(p) - Vector((0, 0, sz / 2)); return tuple(ids) if (p[1] - p[0]).cross(p[2] - p[0]).dot(c) > 0 else tuple(ids[::-1])
        Q = ((0, 0), (1, 0), (1, 1), (0, 1)); fs = []
        for v in (0, 1): fs += [face([ix[v, a, b, 0] for a, b in Q]), face([ix[a, v, b, 1] for a, b in Q]), face([ix[a, b, v, 2] for a, b in Q])]
        for a in (0, 1):
            for b in (0, 1): fs += [face([ix[a, b, 0, 0], ix[a, b, 1, 0], ix[a, b, 1, 1], ix[a, b, 0, 1]]), face([ix[a, 0, b, 0], ix[a, 1, b, 0], ix[a, 1, b, 2], ix[a, 0, b, 2]]), face([ix[0, a, b, 1], ix[1, a, b, 1], ix[1, a, b, 2], ix[0, a, b, 2]])]
        fs += [face([ix[a, b, c, q] for q in range(3)]) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
        return s.add(vs, fs, col, mat, m, keep=True, jit=jit)
    def dalle(s, poly, z, h, col, mat, M=None, wear=.5, g=None):
        """dalle usee : contour irregulier, coins ebreches, arete emoussee, dessus legerement creuse. z = dessus. wear : corrosion, 0 a 1"""
        g = g or s.rnd; P = [Vector((x, y)) for x, y in poly]; n = len(P)
        if sum(P[i].x * P[(i + 1) % n].y - P[(i + 1) % n].x * P[i].y for i in range(n)) < 0: P = P[::-1]
        c = sum(P, Vector((0, 0))) / n; O = []; w = wear
        for i in range(n):
            a, b, d = P[i - 1], P[i], P[(i + 1) % n]; l0, l1 = (a - b).length, (d - b).length
            if g.random() < .15 + .75 * w: k = g.uniform(.05, .10 + .20 * w); O += [b.lerp(a, min(.35, k / l0 * g.uniform(.6, 1.4))), b.lerp(d, min(.35, k / l1 * g.uniform(.6, 1.4)))]      # coin ebreche
            else: O.append(b.lerp(c, .02 * w))
            if l1 > .55: m = b.lerp(d, g.uniform(.38, .62)); O.append(m + (c - m).normalized() * g.uniform(.0, .02 + .07 * w))
        k = len(O); e = .012 + .022 * w; vs = [(*q, z - h) for q in O] + [(*q, z - e * g.uniform(.6, 1.5)) for q in O] + [(*(q + (c - q).normalized() * e * g.uniform(.8, 1.8)), z - g.uniform(0, .012) * w) for q in O] + [(*c, z - .010 * w)]
        b = len(s.F); s.add(vs, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [(k + i, k + (i + 1) % k, 2 * k + (i + 1) % k, 2 * k + i) for i in range(k)] + [(2 * k + i, 2 * k + (i + 1) % k, 3 * k) for i in range(k)], col, mat, M, keep=True)
        for i in range(k): s.C[b + k + i] = mul(s.C[b + k + i], 1.10)      # arete usee, plus claire
        return s
    def coussin(s, M, w, l, h, col, mat, n=8, gonfle=1.):
        """coussin ou piece moulee aux bords ronds, pose sur z = 0, longueur selon Y"""
        S_ = [(-.5, .80, .55), (-.44, .97, .90), (0, 1, gonfle), (.44, .97, .90), (.5, .80, .55)]
        return s.loft([((0, t * l, h / 2), (a * w / 2 / math.cos(pi / n), 0, 0), (0, 0, b * h / 2 / math.cos(pi / n))) for t, a, b in S_], n, col, mat, M)
    def lathe(s, prof, n, col, mat, M=None, a0=0, a1=TAU, cap=True, u=None, phase=0, cols=None, flip=False):
        """profil [(r, z)] : monte par l'exterieur puis rentre ; flip pour une paroi vue de l'interieur"""
        full = abs(a1 - a0 - TAU) < 1e-6; k = n if full else n + 1; vs = []; fs = []; uv = []; cc = []; L = 0; rm = max(p[0] for p in prof); per = u if u else max(1, round(rm * (a1 - a0) * s.uv))
        ls = [0]
        for a, b in zip(prof, prof[1:]): ls.append(ls[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        for r, z in prof: vs += [(r * math.cos(a0 + phase + (a1 - a0) * i / n), r * math.sin(a0 + phase + (a1 - a0) * i / n), z) for i in range(k)]
        for j in range(len(prof) - 1):
            for i in range(n):
                q = [j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i]; w = [(i / n * per, ls[j] * s.uv), ((i + 1) / n * per, ls[j] * s.uv), ((i + 1) / n * per, ls[j + 1] * s.uv), (i / n * per, ls[j + 1] * s.uv)]
                if prof[j][0] < 1e-6: q = q[1:]; w = w[1:]; q = [q[1], q[2], j * k] ; w = [w[1], w[2], w[0]]
                elif prof[j + 1][0] < 1e-6: q = q[:3]; w = w[:3]
                fs.append(q); uv.append(w); cc.append(j)
        base = len(s.C); fs, uv = ([f[::-1] for f in fs], [w[::-1] for w in uv]) if flip else (fs, uv); s.add(vs, fs, col, mat, M, uv, keep=True)
        if cols:
            for i, j in enumerate(cc): s.C[base + i] = cols[j]
        if cap and full:
            for j, rev in ((0, 1), (len(prof) - 1, 0)):
                if prof[j][0] > 1e-6: p = list(range(k)); s.add([vs[j * k + i] for i in p], [p[::-1] if rev else p], cols[min(j, len(cols) - 1)] if cols else col, mat, M, keep=True)
        return s
    def ring(s, R, w, d, n, col, mat, M=None, a0=0, a1=TAU, u=None, gap=0, cols=None):
        """anneau vertical (axe Y), section w (radiale) x d ; gap : claveaux separes"""
        def quad(a): return [((R + e * w / 2) * math.cos(a), f * d / 2, (R + e * w / 2) * math.sin(a)) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        per = u if u else (a1 - a0) * R * s.uv; full = abs(a1 - a0 - TAU) < 1e-6 and not gap
        for i in range(n):
            a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; g = gap / R / 2; p, q = quad(a + g), quad(b - g); c = cols[i % len(cols)] if cols else col; ua, ub = i / n * per, (i + 1) / n * per; wv, dv = (w * s.uv, d * s.uv) if u is None else (1, d / w)
            fs = [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]; uv = [[(ua, 0), (ub, 0), (ub, wv), (ua, wv)], [(ua, 0), (ub, 0), (ub, dv), (ua, dv)], [(ua, wv), (ub, wv), (ub, 0), (ua, 0)], [(ua, dv), (ub, dv), (ub, 0), (ua, 0)]]
            if not full and (gap or i == 0): fs.append((0, 1, 2, 3)); uv.append([(0, 0), (wv, 0), (wv, dv), (0, dv)])
            if not full and (gap or i == n - 1): fs.append((7, 6, 5, 4)); uv.append([(0, 0), (wv, 0), (wv, dv), (0, dv)])
            s.add(p + q, fs, c, mat, M, uv)
        return s
    def tube(s, pts, r, n, col, mat, M=None, r1=None, flat=1.):
        pts = [Vector(p) for p in pts]; vs = []; fs = []; m = len(pts); up = Vector((0, 0, 1))
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized(); a = t.cross(up); a = a.normalized() if a.length > 1e-3 else Vector((1, 0, 0)); b = a.cross(t); rr = r if r1 is None else r + (r1 - r) * i / (m - 1)
            vs += [p + a * rr * math.cos(TAU * k / n) + b * rr * flat * math.sin(TAU * k / n) for k in range(n)]
        for i in range(m - 1): fs += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
        fs += [tuple(range(n))[::-1], tuple((m - 1) * n + k for k in range(n))]; return s.add(vs, fs, col, mat, M)
    def slab(s, poly, z, h, col, mat, M=None, bottom=False, jit=None):
        n = len(poly); vs = [(x, y, z) for x, y in poly] + [(x, y, z + h) for x, y in poly]; fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))] + ([tuple(range(n))[::-1]] if bottom else []); return s.add(vs, fs, col, mat, M, jit=jit, keep=True)
    def wall_arch(s, w, h, t, ow, oh, col, mat, M=None, n=8, z0=0):
        """mur (plan XZ, epaisseur t selon Y) perce d'une baie en plein cintre ; ow, oh : ouverture totale"""
        r = ow / 2; hs = oh - r; arc = [(-r * math.cos(pi * i / n), hs + r * math.sin(pi * i / n)) for i in range(n + 1)]; q = w / 2
        P = [(-q, z0), (-r, z0)] + arc + [(r, z0), (q, z0), (q, h), (-q, h)] + [(x, h) for x, z in arc]; k = len(P); vs = [(x, -t / 2, z) for x, z in P] + [(x, t / 2, z) for x, z in P]
        A = 2; Z = A + n + 1; H = Z + 4; faces = [(0, 1, A, H, Z + 3), (Z, Z + 1, Z + 2, H + n, A + n)] + [(A + i, A + i + 1, H + i + 1, H + i) for i in range(n)]
        fs = faces + [tuple(k + i for i in f[::-1]) for f in faces]
        for e in [(1, A)] + [(A + i, A + i + 1) for i in range(n)] + [(A + n, Z)] + [(Z + 1, Z + 2), (Z + 3, 0), (0, 1), (Z, Z + 1), (Z + 2, H + n), (H, Z + 3)] + [(H + i + 1, H + i) for i in range(n)]: fs.append((e[1], e[0], k + e[0], k + e[1]))
        return s.add(vs, fs, col, mat, M)
    def quad(s, M, w, h, uv, mat, col=(1, 1, 1)):
        """panneau texture (plan XZ local, face vers -Y), uv = (u0, v0, u1, v1)"""
        a, b, c, d = uv; return s.add([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [(0, 1, 2, 3)], col, mat, M, [[(a, b), (c, b), (c, d), (a, d)]], keep=True)
    def disc(s, M, R, uv, mat, n=40, col=(1, 1, 1)):
        """disque texture pose a plat, uv = (u, v, rayon)"""
        P = [(math.cos(TAU * i / n), math.sin(TAU * i / n)) for i in range(n)]; return s.add([(R * x, R * y, 0) for x, y in P], [tuple(range(n))], col, mat, M, [[(uv[0] + uv[2] * x, uv[1] + uv[2] * y) for x, y in P]], keep=True)
    def rock(s, x, y, z, sx, sy, sz, col, mat, seed=0, sub=1, M=None, amp=.28):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); r = random.Random(seed); o = Vector((r.random() * 50, r.random() * 50, r.random() * 50))
        vs = [(v.co * (1 + amp * mn.noise(v.co * 1.3 + o) * 2)) for v in bm.verts]; fs = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); m = T(x, y, z, r.random() * TAU, s=(sx, sy, sz)); return s.add(vs, fs, col, mat, M @ m if M else m)
    def person(s, M, h, col, mat, arms='down', head=None, seg=7):
        """silhouette drapee, proportions humaines (hauteur h, regard vers -Y)"""
        E = lambda prof, c: s.lathe(prof, seg, c, mat, M @ T(0, 0, 0, s=(h, h * .72, h)), cap=True, phase=.2)
        E([(.155, 0), (.135, .10), (.105, .36), (.085, .56), (.118, .74), (.112, .80), (.045, .845)], col)
        s.lathe([(.030, .82), (.046, .86), (.060, .92), (.052, .97), (0, 1.0)], seg, head or col, mat, M @ T(0, -.008 * h, 0, s=(h, h * 1.12, h)), cap=False)
        for g in (-1, 1):
            P = {'down': [(.115, 0, .77), (.140, .0, .60), (.128, -.03, .44)], 'up': [(.11, 0, .77), (.19, -.03, .88), (.20, -.05, 1.05)], 'pray': [(.115, 0, .77), (.135, -.05, .62), (.02, -.13, .68)], 'shade': [(.115, 0, .77), (.17, -.07, .74), (.06, -.10, .93)] if g > 0 else [(.115, 0, .77), (.140, .0, .60), (.128, -.03, .44)], 'reach': [(.11, 0, .77), (.13, -.12, .76), (.10, -.27, .80)]}[arms]
            s.tube([Vector((g * a, b, c)) * h for a, b, c in P], .034 * h, 5, col, mat, M, r1=.022 * h)
        return s
    def loft(s, secs, n, col, mat, M=None, caps=True):
        """volume tendu entre des sections horizontales ou inclinees : [(centre, axe1, axe2)]"""
        vs = []; fs = []; m = len(secs)
        for c, a, b in secs: vs += [Vector(c) + Vector(a) * math.cos(TAU * (k + .5) / n) + Vector(b) * math.sin(TAU * (k + .5) / n) for k in range(n)]
        for i in range(m - 1): fs += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
        if caps: fs += [tuple(range(n))[::-1], tuple((m - 1) * n + k for k in range(n))]
        return s.add(vs, fs, col, mat, M)
    def head(s, M, h, col, mat, c, seg=6, tilt=0):
        s.lathe([(.032, -.085), (.054, -.045), (.060, .01), (.045, .06), (0, .085)], seg, col, mat, M @ T(*[v * h for v in c], 0, tilt, s=(h, h * 1.12, h)), cap=False)
    def walker(s, M, h, col, mat, arms='walk', seg=7, step=1, lod=False):
        """silhouette en marche vers -Y : buste penche, jambe avancee, drape qui traine"""
        X = lambda r: (r * h, 0, 0); Y = lambda r, z=0: (0, r * h, z * h); P = lambda x, y, z: (x * h, y * h, z * h)
        A = {'walk': ([(.115, -.045, .77), (.150, -.12, .62), (.125, -.22, .55)], [(.115, -.045, .77), (.155, .05, .62), (.140, .10, .48)]), 'lantern': ([(.11, -.045, .77), (.13, -.17, .72), (.09, -.31, .80)], [(.115, -.045, .77), (.155, .05, .62), (.140, .08, .48)]), 'offer': ([(.11, -.045, .77), (.13, -.15, .68), (.07, -.29, .74)],) * 2, 'raise': ([(.11, -.045, .77), (.17, -.14, .90), (.15, -.25, 1.06)],) * 2}[arms]
        if lod:      # version lointaine : environ 80 triangles
            s.loft([(P(0, .06, 0), X(.150), Y(.225)), (P(0, .01, .36), X(.106), Y(.112)), (P(0, -.02, .56), X(.086), Y(.072)), (P(0, -.05, .77), X(.118), Y(.074)), (P(0, -.062, .85), X(.034), Y(.032))], 5, col, mat, M, caps=False); s.lathe([(0, -.085), (.056, -.02), (.048, .05), (0, .085)], 4, col, mat, M @ T(0, -.078 * h, .915 * h, s=(h, h * 1.12, h)), cap=False)
            for g, a in zip((step * -1, step), A): s.tube([P(g * a[0][0], *a[0][1:]), P(g * a[2][0], *a[2][1:])], .036 * h, 3, col, mat, M, r1=.022 * h)
            return P(-step * .09, -.33, .80)
        s.loft([(P(0, .07, 0), X(.150), Y(.235)), (P(0, .055, .12), X(.130), Y(.175)), (P(0, .01, .36), X(.106), Y(.112)), (P(0, -.02, .56), X(.086), Y(.072)), (P(0, -.045, .74), X(.120), Y(.078)), (P(0, -.055, .805), X(.108), Y(.064)), (P(0, -.062, .85), X(.040), Y(.038))], seg, col, mat, M)
        s.loft([(P(step * .055, -.20, 0), X(.050), Y(.075)), (P(step * .055, -.17, .10), X(.050), Y(.060)), (P(step * .05, -.05, .42), X(.062), Y(.060))], 5, col, mat, M)      # jambe avancee sous le drape
        s.head(M, h, col, mat, (0, -.078, .915), max(5, seg - 1), .10)
        for g, a in zip((step * -1, step), A): s.tube([P(g * x, y, z) for x, y, z in a], .034 * h, 5, col, mat, M, r1=.021 * h)
        return P(-step * .09, -.33, .80)      # main porteuse, repere local
    def prostrate(s, M, h, col, mat, seg=7):
        """silhouette prosternee, front au sol, tournee vers -Y"""
        P = lambda x, y, z: (x * h, y * h, z * h); X = lambda r: (r * h, 0, 0)
        s.loft([(P(0, .30, .035), X(.075), (0, 0, .032 * h)), (P(0, .22, .115), X(.130), (0, 0, .112 * h)), (P(0, .10, .150), X(.148), (0, 0, .148 * h)), (P(0, -.08, .160), X(.112), (0, 0, .100 * h)), (P(0, -.24, .125), X(.128), (0, 0, .070 * h)), (P(0, -.31, .10), X(.070), (0, 0, .050 * h))], seg, col, mat, M)
        s.head(M, h, col, mat, (0, -.375, .068), max(5, seg - 1), 1.15)
        for g in (-1, 1): s.tube([P(g * .115, -.24, .12), P(g * .165, -.38, .055), P(g * .075, -.54, .022)], .032 * h, 5, col, mat, M, r1=.022 * h)
        return s
    def kneeler(s, M, h, col, mat, seg=7, bow=.06):
        """silhouette a genoux, mains jointes, tournee vers -Y"""
        P = lambda x, y, z: (x * h, y * h, z * h); X = lambda r: (r * h, 0, 0); Y = lambda r: (0, r * h, 0)
        s.loft([(P(0, .10, 0), X(.150), Y(.235)), (P(0, .09, .09), X(.140), Y(.200)), (P(0, .03, .22), X(.105), Y(.115)), (P(0, .0, .31), X(.086), Y(.074)), (P(0, -.02 - bow * .6, .49), X(.120), Y(.076)), (P(0, -.03 - bow * .8, .555), X(.106), Y(.062)), (P(0, -.04 - bow, .60), X(.040), Y(.038))], seg, col, mat, M)
        s.head(M, h, col, mat, (0, -.065 - bow * 1.3, .66), max(5, seg - 1), .25 + bow * 3)
        for g in (-1, 1): s.tube([P(g * .112, -.03 - bow * .6, .52), P(g * .125, -.11 - bow, .39), P(g * .012, -.20 - bow, .47)], .033 * h, 5, col, mat, M, r1=.021 * h)
        return s
    def book(s, M, w, d, h, col, mat, page=(.86, .80, .68)):
        """livre ferme pose a plat : dos vers -X"""
        e = h * .14; s.box(0, 0, 0, w, d, e, col, mat, M=M); s.box(0, 0, h - e, w, d, e, col, mat, M=M); s.box(-w / 2 + e / 2, 0, e, e, d, h - 2 * e, col, mat, M=M, bottom=False); s.box(-.01 * w, 0, e, w * .94, d * .93, h - 2 * e, page, mat, M=M, bottom=False); return s
    def open_book(s, M, w, d, col, mat, uv, pmat, page=(.86, .80, .68)):
        """livre ouvert : deux pages bombees, uv = double page de l'atlas"""
        s.box(0, 0, 0, w * 1.04, d * 1.05, .012, col, mat, M=M); u0, v0, u1, v1 = uv; pr = [(-.5, .016), (-.40, .040), (-.22, .046), (-.06, .036), (0, .018), (.06, .036), (.22, .046), (.40, .040), (.5, .016)]
        for (a, za), (b, zb) in zip(pr, pr[1:]):
            s.add([(a * w, -d / 2, za), (b * w, -d / 2, zb), (b * w, d / 2, zb), (a * w, d / 2, za)], [(0, 1, 2, 3)], (1, 1, 1), pmat, M, [[(u0 + (u1 - u0) * (a + .5), v0), (u0 + (u1 - u0) * (b + .5), v0), (u0 + (u1 - u0) * (b + .5), v1), (u0 + (u1 - u0) * (a + .5), v1)]], keep=True)
            for q in (-1, 1): f = [(a * w, q * d / 2, .012), (b * w, q * d / 2, .012), (b * w, q * d / 2, zb), (a * w, q * d / 2, za)]; s.add(f if q < 0 else f[::-1], [(0, 1, 2, 3)], page, mat, M, keep=True)
        return s
    def fall(s, pts, w, col, mat, side, w1=None, bulge=.12, tile=6.):
        """nappe de cascade : ruban bombe le long de pts ; side = direction horizontale de la largeur. V suit la chute (defilement dans Unity)"""
        side = Vector(side).normalized(); L = 0; rows = []; m = len(pts); pts = [Vector(p) for p in pts]; w1 = w1 or w
        for i, p in enumerate(pts):
            L += (p - pts[i - 1]).length if i else 0; ww = w + (w1 - w) * i / (m - 1); t = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized(); o = side.cross(t); o = -o if o.z < 0 and abs(o.z) > .5 else o; rows.append((p, ww, o, L))
        for (p, a, o, l0), (q, b, r, l1) in zip(rows, rows[1:]):
            for x0, x1 in ((-.5, -.17), (-.17, .17), (.17, .5)):
                g = lambda x: 0 if abs(x) > .4 else 1; c = lambda P, W, O, x: P + side * (x * W) + O * (g(x) * bulge * W)
                s.add([c(q, b, r, x0), c(q, b, r, x1), c(p, a, o, x1), c(p, a, o, x0)], [(0, 1, 2, 3)], col, mat, None, [[((x0 + .5) * max(1, round(w / tile)), -l1 / tile), ((x1 + .5) * max(1, round(w / tile)), -l1 / tile), ((x1 + .5) * max(1, round(w / tile)), -l0 / tile), ((x0 + .5) * max(1, round(w / tile)), -l0 / tile)]], keep=True)
        return s
    def done(s, recalc=True):
        if os.environ.get("TRIS"): print("TRIS", s.name, sum(len(f) - 2 for f in s.F))
        me = bpy.data.meshes.new(s.name); me.from_pydata(s.V, [], s.F); used = [m for m in dict.fromkeys(s.M) if m]
        for k in used: me.materials.append(s.sc.mats[k])
        uv = me.uv_layers.new(name="UVMap"); ca = me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
        for p in me.polygons:
            i = p.index; p.material_index = used.index(s.M[i]) if s.M[i] else 0; c = (*s.C[i], 1)
            for k, l in enumerate(p.loop_indices): uv.data[l].uv = s.U[i][k]; ca.data[l].color_srgb = c
        if recalc:
            bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); fs = [f for f in bm.faces if not s.K[f.index]]; bmesh.ops.recalc_face_normals(bm, faces=fs); bm.to_mesh(me); bm.free()
        me.color_attributes.active_color = me.color_attributes["Col"]
        o = bpy.data.objects.new(s.name, me); s.colr.objects.link(o); return o

def terrain(p, f, xs, ys, col, mat):
    """grille de hauteur f(x, y) sur des abscisses irregulieres"""
    n = len(xs); vs = [(x, y, f(x, y)) for y in ys for x in xs]; fs = []
    for j in range(len(ys) - 1):
        for i in range(n - 1):
            a = j * n + i; q = (a, a + 1, a + n + 1, a + n); fs += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if (i + j) % 2 else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
    p.add([v for v in vs], fs, col, mat, keep=True)
def grid(lo, hi, near, far, c=0):
    """pas fin pres de c, large au loin"""
    r = [c]; 
    while r[-1] < hi: r.append(min(hi, r[-1] + near + (far - near) * min(1, (r[-1] - c) / 90)))
    l = [c]
    while l[-1] > lo: l.append(max(lo, l[-1] - near - (far - near) * min(1, (c - l[-1]) / 90)))
    return l[::-1][:-1] + r

def cdt_terrain(p, f, pts, col, mat):
    """terrain d'un seul tenant sur un nuage de points de densite libre (Delaunay)"""
    from mathutils.geometry import delaunay_2d_cdt
    r = delaunay_2d_cdt([Vector(q) for q in pts], [], [], 0, 1e-4); vs = [(v.x, v.y, f(v.x, v.y)) for v in r[0]]
    fs = [tuple(t) if (r[0][t[1]] - r[0][t[0]]).cross(r[0][t[2]] - r[0][t[0]]) > 0 else tuple(t)[::-1] for t in r[2]]; p.add(vs, fs, col, mat, keep=True)
def pivot(o, c):
    """place l'origine de l'objet en c (rotation dans Unity) sans bouger la geometrie"""
    c = Vector(c); o.data.transform(Matrix.Translation(-c)); o.location = c; return o

def sol(p, autre=None):
    """hauteur du maillage reel (et non de la formule qui l'a genere) : sans quoi les objets flottent ou s'enfoncent"""
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons(p.V, p.F)
    def z(x, y):
        h = t.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1)))[0]; return h.z if h else (autre(x, y) if autre else 0.)
    return z
def pose(z, pts, rz=0):
    """assise d'un objet sur un sol z(x, y) : (hauteur, matrice) du plan moyen passant par les appuis pts (monde)"""
    import numpy as np
    A = np.array([[x, y, 1] for x, y in pts]); a, b, c = np.linalg.lstsq(A, np.array([z(x, y) for x, y in pts]), rcond=None)[0]; x, y = A[:, 0].mean(), A[:, 1].mean(); n = Vector((-a, -b, 1)).normalized()
    return Matrix.Translation((x, y, a * x + b * y + c)) @ Vector((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4() @ Matrix.Rotation(rz, 4, 'Z')
def ebrecher(o, prob=.3, taille=(.03, .12), seed=1, filtre=None):
    """eclats aux coins et aretes brisees d'un objet deja construit : chaque pierre devient differente. UV et couleurs conserves"""
    g = random.Random(seed); bm = bmesh.new(); bm.from_mesh(o.data); M = o.matrix_world
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); L = [e for e in bm.edges if e.calc_length() > .9 and len(e.link_faces) == 2 and e.calc_face_angle(0) > .8 and g.random() < prob and (not filtre or filtre(M @ e.verts[0].co))]
    for e in L:
        if not e.is_valid: continue
        c = sum((f.calc_center_median() for f in e.link_faces), Vector()) / 2; _, v = bmesh.utils.edge_split(e, e.verts[0], g.uniform(.25, .75)); v.co += (c - v.co).normalized() * g.uniform(*taille) * .5
    V = [v for v in bm.verts if len(v.link_edges) == 3 and g.random() < prob and min(e.calc_length() for e in v.link_edges) > taille[1] * 1.5 and (not filtre or filtre(M @ v.co))]
    for v in V:
        if v.is_valid: bmesh.ops.bevel(bm, geom=[v], offset=g.uniform(*taille), segments=1, affect='VERTICES', clamp_overlap=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free(); return o
def teinter(o, table, uv=1.):
    """adapte un modele commun a la matiere d'une scene : table = {materiau: (sombre, clair)}, selon la clarte d'origine"""
    me = o.data; ca = me.color_attributes["Col"].data; u = me.uv_layers.active.data
    for p in me.polygons:
        nm = me.materials[p.material_index].name.split('.')[0]; k = next((v for q, v in table.items() if nm.endswith(q)), None)
        if not k: continue
        for l in p.loop_indices:
            c = ca[l].color_srgb; t = min(1, max(0, (.3 * c[0] + .59 * c[1] + .11 * c[2] - .30) / .55)); ca[l].color_srgb = (*lerp(k[0], k[1], t), 1); u[l].uv *= uv
    return o
