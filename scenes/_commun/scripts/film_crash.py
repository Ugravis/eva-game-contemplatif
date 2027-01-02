# Film du crash (50 s), maquette animee, version 2. Treize plans, une scene Blender par plan, numeros d'image communs (1 a 1500, 30 i/s).
# Image large 2,39:1, obscurite, brume et contre-jours, camera portee. Le film peut bouger : il passe sur un ecran fixe dans le noir.
# blender -b ../../temple-terre_scene-1/temple-terre_v8.blend -P film_crash.py -- sortie.blend dossier_images [plans] [largeur] [pas]
# La v8 n'est jamais modifiee. Montage, textes et sons provisoires : film_montage.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
A = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(A[0]); IMG = os.path.abspath(A[1]); FILTRE = A[2].split(",") if len(A) > 2 and A[2] != "tout" else None; LARG = int(A[3]) if len(A) > 3 else 1280; PAS = int(A[4]) if len(A) > 4 else 1
D = bpy.data; IPS = 30; g = random.Random(30); src = bpy.context.scene
CENTRE = Vector((0, -6.4, 1.9)); R_AN, N_AN = 5.0, 22
def im(t): return int(round(t * IPS)) + 1
def lisse(t, a, b): x = min(1, max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- materiaux
def nodal(nom):
    m = D.materials.new("Film_" + nom); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); return m, N, m.node_tree.links, N.new('ShaderNodeOutputMaterial')
def lumineux(nom, col, force):
    m, N, L, o = nodal(nom); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = force; L.new(e.outputs[0], o.inputs[0]); return m
BRUME = (.052, .017, .17)      # couleur vers laquelle tout se fond, au loin, dans le couloir
def math_(N, L, op, a, b=0.):
    q = N.new('ShaderNodeMath'); q.operation = op
    for i, v in enumerate((a, b)):
        if hasattr(v, 'links'): L.new(v, q.inputs[i])
        else: q.inputs[i].default_value = v
    return q.outputs[0]
def carte(N, L, v, a, b, c=0., d=1.):
    q = N.new('ShaderNodeMapRange'); L.new(v, q.inputs[0]); [setattr(q.inputs[i + 1], "default_value", x) for i, x in enumerate((a, b, c, d))]; q.interpolation_type = 'SMOOTHSTEP'; return q.outputs[0]
def fondu(N, L, a, b, k):
    q = N.new('ShaderNodeMix'); q.data_type = 'RGBA'; L.new(k, q.inputs[0])
    for i, v in ((6, a), (7, b)):
        if hasattr(v, 'links'): L.new(v, q.inputs[i])
        else: q.inputs[i].default_value = (*v, 1)
    return q.outputs[2]
def bruit_(N, L, ech, detail=5, vit=(0, 0, 0), dist=0.):
    """bruit 3D sur les coordonnees de l'objet, etire par ech et anime par vit (unites par seconde)"""
    c = N.new('ShaderNodeTexCoord'); m = N.new('ShaderNodeMapping'); L.new(c.outputs['Object'], m.inputs[0]); m.inputs['Scale'].default_value = ech
    for i, v in enumerate(vit):
        if v: d = m.inputs['Location'].driver_add("default_value", i).driver; d.type = 'SCRIPTED'; d.expression = f"frame*{v / IPS}"
    n = N.new('ShaderNodeTexNoise'); L.new(m.outputs[0], n.inputs['Vector']); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = detail; n.inputs['Distortion'].default_value = dist; return n.outputs[0]
def sortie(nom, m, N, L, o, col, force, alpha):
    m.surface_render_method = 'BLENDED'; e = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent'); x = N.new('ShaderNodeMixShader'); L.new(col, e.inputs[0])
    if hasattr(force, 'links'): L.new(force, e.inputs[1])
    else: e.inputs[1].default_value = force
    L.new(alpha, x.inputs[0]); L.new(tr.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); return m
def loin(N, L, d): c = N.new('ShaderNodeCameraData'); return math_(N, L, 'SUBTRACT', 1., math_(N, L, 'EXPONENT', math_(N, L, 'MULTIPLY', c.outputs['View Distance'], -1. / d))), c.outputs['View Distance']
def mat_energie():      # anneaux : lumiere irreguliere, mangee par la brume ; eteinte tout pres, contre les eclats
    m, N, L, o = nodal("Energie"); i = N.new('ShaderNodeObjectInfo'); k, d = loin(N, L, 420); n = carte(N, L, bruit_(N, L, (.09,) * 3, 3), .36, .62, .10, 1.)
    return sortie("Energie", m, N, L, o, fondu(N, L, i.outputs['Color'], mul(BRUME, 1.8), k), math_(N, L, 'MULTIPLY', n, 1.5), math_(N, L, 'MULTIPLY', i.outputs['Alpha'], carte(N, L, d, 40, 105)))
def mat_paroi():      # fumee violette etiree dans le sens de la marche
    m, N, L, o = nodal("Paroi"); m.use_backface_culling = False; k, d = loin(N, L, 520); n = bruit_(N, L, (.045, .0055, .045), 7, dist=.8); v = carte(N, L, n, .44, .74); c = fondu(N, L, (.0012, .0005, .005), (.085, .022, .27), v); c = fondu(N, L, c, BRUME, k); e = N.new('ShaderNodeEmission'); L.new(c, e.inputs[0]); L.new(e.outputs[0], o.inputs[0]); return m
def mat_fumee():      # voiles proches, transparents
    m, N, L, o = nodal("Voile"); k, d = loin(N, L, 300); n = carte(N, L, bruit_(N, L, (.075, .009, .075), 6, dist=1.2), .50, .80, 0, .55); c = N.new('ShaderNodeRGB'); c.outputs[0].default_value = (.24, .08, .75, 1); return sortie("Voile", m, N, L, o, c.outputs[0], .26, math_(N, L, 'MULTIPLY', n, carte(N, L, d, 12, 60)))
def mat_nappe():      # le couloir vu du dehors, au loin
    m, N, L, o = nodal("Nappe"); n = carte(N, L, bruit_(N, L, (.020, .0045, .020), 5, dist=.6), .40, .85, 0, .8); c = N.new('ShaderNodeRGB'); c.outputs[0].default_value = (.16, .05, .55, 1); return sortie("Nappe", m, N, L, o, c.outputs[0], .55, n)
def mat_ombre():      # geants : silhouettes noires, un lisere violet, fondues au loin
    m, N, L, o = nodal("Ombre"); k, d = loin(N, L, 900); f = N.new('ShaderNodeLayerWeight'); f.inputs[0].default_value = .22; c = fondu(N, L, (.0015, .0008, .004), (.34, .14, 1.), math_(N, L, 'POWER', f.outputs['Facing'], 2.2)); c = fondu(N, L, c, mul(BRUME, .8), k); e = N.new('ShaderNodeEmission'); L.new(c, e.inputs[0]); L.new(e.outputs[0], o.inputs[0]); return m
def mat_feu(nom, c0, c1, c2, force, seuil, ech, vit, lon, fin):
    """gaine de plasma le long de Z (0 : tete, lon : queue), bords doux, langues de feu qui remontent"""
    m, N, L, o = nodal(nom); c = N.new('ShaderNodeTexCoord'); x = N.new('ShaderNodeSeparateXYZ'); L.new(c.outputs['Object'], x.inputs[0]); q = carte(N, L, x.outputs[2], -8, lon); n = bruit_(N, L, ech, 6, (0, 0, -vit), 1.); u = math_(N, L, 'SUBTRACT', n, math_(N, L, 'MULTIPLY', q, .22)); a = carte(N, L, u, seuil, seuil + .20)
    f = N.new('ShaderNodeLayerWeight'); f.inputs[0].default_value = .5; b = math_(N, L, 'POWER', math_(N, L, 'SUBTRACT', 1., f.outputs['Facing']), 1.5); a = math_(N, L, 'MULTIPLY', math_(N, L, 'MULTIPLY', a, b), carte(N, L, x.outputs[2], lon * .35, lon, fin, 0.))
    k = fondu(N, L, fondu(N, L, c2, c1, carte(N, L, u, seuil, seuil + .16)), c0, carte(N, L, u, seuil + .12, seuil + .34)); return sortie(nom, m, N, L, o, k, force, a)
def mat_couleur(nom, rug=.95):
    m, N, L, o = nodal(nom); p = N.new('ShaderNodeBsdfPrincipled'); v = N.new('ShaderNodeVertexColor'); v.layer_name = "Col"; p.inputs['Roughness'].default_value = rug; L.new(v.outputs[0], p.inputs['Base Color']); L.new(p.outputs[0], o.inputs[0]); return m
ENERGIE, PAROI, VOILE, OMBRE = mat_energie(), mat_paroi(), mat_fumee(), mat_ombre(); NAPPE = mat_nappe()
FEU1 = mat_feu("Feu_Coeur", (1., .80, .42), (1., .36, .07), (.42, .05, .01), 1.9, .40, (.24, .24, .034), 1.7, 46, .60); FEU2 = mat_feu("Feu_Gaine", (1., .42, .12), (.70, .13, .02), (.13, .02, .01), .95, .46, (.15, .15, .024), 1.1, 90, .55); SUIE = mat_feu("Suie", (.075, .055, .050), (.050, .038, .036), (.03, .024, .024), 1., .40, (.10, .10, .020), 1.8, 230, .85)
ETIN = lumineux("Etincelle", (1., .42, .10), 6.)
ECRAN = lumineux("Ecran_Calme", (.95, .50, .16), .5); NOIR = lumineux("Noir", (0, 0, 0), 0); SOL = mat_couleur("Sol", .38)
def mat_desert():
    m = mat_couleur("Desert"); N, L = m.node_tree.nodes, m.node_tree.links; p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); v = next(n for n in N if n.type == 'VERTEX_COLOR'); o = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    n1, n2 = bruit_(N, L, (.035,) * 3, 9), bruit_(N, L, (.35, .35, .9), 6); h = math_(N, L, 'ADD', math_(N, L, 'MULTIPLY', n1, 9.), n2); b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .75; b.inputs['Distance'].default_value = 2.2; L.new(h, b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal'])
    c = fondu(N, L, (.26, .17, .12), v.outputs[0], carte(N, L, n1, .36, .60)); L.new(c, p.inputs['Base Color']); k, d = loin(N, L, 5200); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (.66, .43, .29, 1); e.inputs[1].default_value = .62; x = N.new('ShaderNodeMixShader'); L.new(k, x.inputs[0]); L.new(p.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); return m
PIERRE = mat_desert()

# ---------------------------------------------------------------- maillages communs
def montrer(l):
    l.exclude = False; l.hide_viewport = False
    for k in l.children: montrer(k)
montrer(bpy.context.view_layer.layer_collection); bpy.context.view_layer.update()
sc = Scene.__new__(Scene); sc.pre = "Film"; sc.sc = src; sc.cols = {}; sc.mats = {m.name[3:]: m for m in D.materials if m.name.startswith("S1_")}
CAP = D.collections.new("Film_Capsule"); CAP.instance_offset = CENTRE
for o in list(D.objects):
    if o.type == 'MESH' and o.name.startswith("S1_Capsule") and not any(k in o.name for k in ("Sable", "Debris", "Fragment", "Anneau", "Ejectee")):
        q = o.copy(); q.data = o.data.copy(); q.matrix_world = o.matrix_basis; q.name = o.name.replace("S1_", "Film_"); q.hide_render = q.hide_viewport = False; CAP.objects.link(q)
        if "Amenagement" in o.name:      # la tasse, trop pres de la fiche, masquerait le gros plan
            c_ = T(-1.525, -6.995, 0, math.radians(107.3)) @ Vector((.115, -.40, .88)); b_ = bmesh.new(); b_.from_mesh(q.data); mw = o.matrix_basis; bmesh.ops.delete(b_, geom=[v for v in b_.verts if (mw @ v.co - c_).xy.length < .085 and abs((mw @ v.co).z - c_.z) < .055 and (mw @ v.co).z > .842], context='VERTS'); b_.to_mesh(q.data); b_.free()
        if "Ecran_" in o.name: q.data.materials.clear(); q.data.materials.append(ECRAN)
AT = D.collections.new("Film_Atelier")
def piece(nom, f, mats={}):
    sc.mats.update(mats); p = Part(sc, nom, AT, .7); f(p); o = p.done(); return o.data
def mat_lampe():      # chaque module porte sa propre intensite, dans l'opacite de sa couleur
    m, N, L, o = nodal("Lampe_Anneau"); i = N.new('ShaderNodeObjectInfo'); e = N.new('ShaderNodeEmission'); L.new(i.outputs['Color'], e.inputs[0]); L.new(math_(N, L, 'MULTIPLY', i.outputs['Alpha'], 4.5), e.inputs[1]); L.new(e.outputs[0], o.inputs[0]); return m
LAMPE = mat_lampe()
CL, SO, GR = (.72, .73, .76), (.13, .13, .15), (.30, .30, .33)
def module(clair):
    def f(p):
        p.box(0, 0, -.75, .34, .30, 1.50, GR, "Metal"); p.box(.02, 0, -.45, .74, .88, .90, CL if clair else SO, "Metal"); p.box(-.40, 0, -.28, .10, .52, .56, (.42, .24, .12), "Metal")
        p.box(.395, 0, -.34, .03, .60, .68, (1, 1, 1), "Lampe"); [p.box(.02, s * .45, -.30, .16, .03, .60, (1, 1, 1), "Lampe") for s in (-1, 1)]
    return f
MODS = [piece(f"Module_{i}", module(i == 0), {"Lampe": LAMPE}) for i in (0, 1)]
def bras(p):
    p.ring(4.28, .12, .26, 44, SO, "Metal")
    for a in (32, 148, 212, 328):
        u = Vector((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))
        for y in (-.35, .35): p.tube([u * 1.7 + Vector((0, y, 0)), u * 4.3 + Vector((0, y * .3, 0))], .07, 6, SO if y < 0 else (.85, .42, .16), "Metal")
BRAS = piece("Bras", bras)
def ouvert(R, e, seg, trou):      # anneau ouvert, comme les signes de la civilisation
    return piece(f"Anneau_Ouvert_{seg}_{R}", lambda p: p.ring(R, e, e * .8, seg, (1, 1, 1), "En", a0=trou / 2, a1=TAU - trou / 2), {"En": ENERGIE})
AN1, AN2 = ouvert(34, .9, 40, .55), ouvert(38.5, .35, 40, 1.9)
TRAIT = piece("Trait", lambda p: p.box(0, 0, 0, .10, 26, .10, (1, 1, 1), "En"), {"En": ENERGIE})
def ico(nom, n, mat):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1); me = D.meshes.new("Film_" + nom); bm.to_mesh(me); bm.free(); me.materials.append(mat); return me
GRAIN = ico("Grain", 1, ETIN)
def lune():      # lune fendue : un quartier s'est detache
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    for v in bm.verts: v.co *= 1 + .035 * mn.noise(v.co * 3.1) + .015 * mn.noise(v.co * 9)
    n = Vector((.8, .35, .5)).normalized()
    for v in bm.verts:
        d = v.co.dot(n) - .42 + .10 * mn.noise(v.co * 4)
        v.co += n * (.24 if d > 0 else 0) + Vector((0, 0, -.10 if d > 0 else 0))
    X = [f for f in bm.faces if max((e.calc_length() for e in f.edges)) > .16]; bmesh.ops.delete(bm, geom=X, context='FACES'); me = D.meshes.new("Film_Lune"); bm.to_mesh(me); bm.free(); me.materials.append(OMBRE); return me
LUNE = lune()
def tour(p):      # cite verticale : tours a gradins serrees, la plus haute coiffee d'un anneau
    h = random.Random(8)
    for x, e in ((0, 1.), (-26, .62), (27, .74), (-48, .42), (50, .36), (12, .55)):
        z = 0
        for w, k in ((30, 46), (22, 40), (15, 34), (8, 26)): p.box(x, h.uniform(-6, 6), z, w * (.5 + .5 * e), w * .6, k * e, (1, 1, 1), "Om", top=.88); z += k * e
    p.ring(12, 1.8, 2, 28, (1, 1, 1), "Om", M=T(0, 0, 158), a0=.35 + pi / 2, a1=TAU - .35 + pi / 2)
TOUR = piece("Tour", tour, {"Om": OMBRE})
def corps(k, bras, tete):
    """silhouette humaine, hauteur 1 : squelette epaissi, puis drape a partir de la taille"""
    P = [(0, 0, .52, .068), (0, .005, .62, .060), (0, 0, .74, .078), (0, 0, .815, .050), (0, .006, .855, .026), (tete[0], tete[1], .905, .044), (tete[0] * 1.6, tete[1] * 1.8, .955, .042)]; E_ = [(i, i + 1) for i in range(6)]
    for s, B in zip((-1, 1), bras):
        b = len(P); P += [(s * .070, 0, .800, .038), (s * B[0][0], B[0][1], B[0][2], .023), (s * B[1][0], B[1][1], B[1][2], .017), (s * (B[1][0] * 1.06), B[1][1] * 1.12 + .004, B[1][2] - .045 * B[2], .014)]; E_ += [(3, b), (b, b + 1), (b + 1, b + 2), (b + 2, b + 3)]
        b = len(P); P += [(s * .045, 0, .47, .050), (s * .050, .008, .27, .034), (s * .052, 0, .05, .024), (s * .058, .05, .012, .020)]; E_ += [(0, b), (b, b + 1), (b + 1, b + 2), (b + 2, b + 3)]
    me = D.meshes.new("tmp"); me.from_pydata([q[:3] for q in P], E_, []); o = D.objects.new("tmp", me); src.collection.objects.link(o); m = o.modifiers.new("s", 'SKIN'); sk = me.skin_vertices[0].data
    for i, q in enumerate(P): sk[i].radius = (q[3], q[3] * .82)
    sk[0].use_root = True; m = o.modifiers.new("u", 'SUBSURF'); m.levels = 2; bpy.context.view_layer.update(); r = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o)
    q = Part(sc, "tmp2", AT, 1); n = 28; vs = [(rr * (1 + pl * math.cos(9 * a + z * 5) + pl * .6 * math.cos(5 * a + 1)) * math.cos(a), rr * .74 * (1 + pl * math.cos(9 * a + z * 5)) * math.sin(a), z) for z, rr, pl in ((.60, .068, .0), (.52, .082, .03), (.38, .098, .07), (.20, .122, .11), (.02, .150, .15)) for a in (TAU * i / n for i in range(n))]; q.add(vs, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(4) for i in range(n)], (1, 1, 1), "Om"); d = q.done()
    bm = bmesh.new(); bm.from_mesh(r); bm.from_mesh(d.data); r2 = D.meshes.new(f"Film_Figure_{k}"); bm.to_mesh(r2); bm.free(); r2.materials.append(OMBRE)
    for f in r2.polygons: f.use_smooth = True; f.material_index = 0
    return r2
PEND, LEVE, TEND = ((.105, 0, .64), (.118, .03, .48), 1), ((.125, .06, .72), (.120, .15, .84), -1), ((.110, .08, .70), (.090, .21, .73), 0)
FIGURES = [corps(0, (PEND, PEND), (0, .012)), corps(1, (PEND, LEVE), (.004, .02)), corps(2, (TEND, PEND), (-.006, .016)), corps(3, (TEND, TEND), (0, .02))]
def gaine(nom, prof, n, mat):
    v = [(rr * math.cos(TAU * i / n), rr * math.sin(TAU * i / n), z) for z, rr in prof for i in range(n)]; me = D.meshes.new("Film_" + nom); me.from_pydata(v, [], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]); me.materials.append(mat); [setattr(f, "use_smooth", True) for f in me.polygons]; return me
GAINES = [gaine("Suie", [(-3, 1.), (3, 7), (30, 11), (90, 15), (160, 19), (230, 22)], 28, SUIE), gaine("Gaine", [(-7.6, .3), (-6.4, 3.6), (-3, 6.4), (6, 8.2), (30, 8), (60, 6), (90, 3)], 32, FEU2), gaine("Coeur", [(-6.6, .3), (-5.4, 3.0), (-2, 5.3), (6, 6.4), (20, 5.4), (34, 3.4), (46, 1)], 32, FEU1)]
def tube_(nom, R, y0, y1, mat): v = [(R * math.cos(TAU * i / 48), y, R * math.sin(TAU * i / 48)) for y in np_(y0, y1, 60) for i in range(48)]; me = D.meshes.new("Film_" + nom); me.from_pydata(v, [], [(j * 48 + i, j * 48 + (i + 1) % 48, (j + 1) * 48 + (i + 1) % 48, (j + 1) * 48 + i) for j in range(59) for i in range(48)]); me.materials.append(mat); return me
def np_(a, b, n): return [a + (b - a) * i / (n - 1) for i in range(n)]
PAROIS = [tube_("Paroi", 118, -2600, 4200, PAROI), tube_("Voile", 47, -2600, 4200, VOILE)]

# ---------------------------------------------------------------- outils de plan
PLANS = {}
class Plan:
    def __init__(s, nom, t0, t1, ciel, k=1., focale=28):
        s.nom, s.t0, s.t1 = nom, t0, t1; s.s = D.scenes.new("Film_" + nom); r = s.s.render; r.engine = 'BLENDER_EEVEE'; s.s.view_settings.view_transform = 'AgX'; s.s.view_settings.look = 'AgX - Medium High Contrast'; r.fps = IPS
        s.s.eevee.taa_render_samples = 12; r.use_motion_blur = True; r.motion_blur_shutter = .55; s.s.eevee.use_raytracing = False; s.s.eevee.use_shadows = True; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 804, 100
        s.s.frame_start, s.s.frame_end = im(t0), im(t1) - 1; s.F = range(im(t0), im(t1)); s.c = s.s.collection
        w = D.worlds.new("Film_" + nom); s.s.world = w; w.use_nodes = True; N = w.node_tree.nodes; b = next(n for n in N if n.type == 'BACKGROUND'); b.inputs[1].default_value = k; s.fond = b
        if callable(ciel): ciel(w, b)
        else: b.inputs[0].default_value = (*ciel, 1)
        c = D.cameras.new("Film_Cam_" + nom); c.lens = focale; c.clip_start = .02; c.clip_end = 9000; s.cam = s.obj("Cam_" + nom, c); s.s.camera = s.cam; PLANS[nom] = s
    def obj(s, nom, data=None, loc=(0, 0, 0), parent=None, col=None, ech=1.):
        o = D.objects.new("Film_" + nom, data); o.location = loc; o.scale = (ech,) * 3 if not hasattr(ech, '__len__') else ech; o.parent = parent; s.c.objects.link(o)
        if col: o.color = col
        if data and hasattr(data, 'materials') and any(m in (ENERGIE, PAROI, VOILE, NAPPE, OMBRE, FEU1, FEU2, SUIE, ETIN) for m in data.materials): o.visible_shadow = False      # sinon 17 s par image au lieu de 0,5
        return o
    def temps(s): return ((f, (f - 1) / IPS) for f in s.F) if not FILTRE or 'aucun' in FILTRE or any(s.nom.startswith(k) for k in FILTRE) else ()      # rendu partiel : les autres plans ne sont pas animes
    def nette(s, f, d, ouv=2.8):      # mise au point : distance en metres, et ouverture
        c = s.cam.data; c.dof.use_dof = True; c.dof.aperture_fstop = ouv; c.dof.focus_distance = d; c.dof.keyframe_insert("focus_distance", frame=f)
    def vise(s, f, loc, cible, roulis=0., tr=0., vite=1.):
        """tr : tremblement de la camera portee, en radians ; vite : nervosite"""
        loc, cible = Vector(loc), Vector(cible); t = f / IPS * vite; b = lambda k: mn.noise(Vector((t * 1.6, k * 9.1, 0))) + .55 * mn.noise(Vector((t * 5.5, k * 9.1, 3)))
        if tr: e = (cible - loc).length * tr; cible = cible + Vector((b(1), b(2), b(3))) * e; roulis += b(4) * tr * .8
        q = (cible - loc).to_track_quat('-Z', 'Y') @ Matrix.Rotation(roulis, 3, 'Z').to_quaternion(); s.pose(s.cam, f, loc, q)
    def pose(s, o, f, loc=None, q=None, ech=None, col=None):
        if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
        if q is not None:
            o.rotation_mode = 'QUATERNION'; q = q.copy()
            if o.rotation_quaternion.dot(q) < 0: q.negate()
            o.rotation_quaternion = q; o.keyframe_insert("rotation_quaternion", frame=f)
        if ech is not None: o.scale = (ech,) * 3 if not hasattr(ech, '__len__') else ech; o.keyframe_insert("scale", frame=f)
        if col is not None: o.color = col; o.keyframe_insert("color", frame=f)
    def lampe(s, nom, genre, loc, e, col, cible=None, taille=1., ombre=True, parent=None):
        d = D.lights.new("Film_" + nom, genre); d.energy = e; d.color = col; d.use_shadow = ombre
        if genre == 'AREA': d.size = taille
        elif genre != 'SUN': d.shadow_soft_size = taille
        o = s.obj(nom, d, loc, parent)
        if cible: o.rotation_euler = (Vector(cible) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        return o
    def capsule(s, brise=False):
        """porteur > coque, bras et anneau. brise : etat retrouve sur le parvis, cinq modules manquants"""
        p = s.obj("Porteur"); c = s.obj("Coque", None, parent=p); c.instance_type = 'COLLECTION'; c.instance_collection = CAP; s.obj("Bras", BRAS, parent=p); a = s.obj("Anneau", None, parent=p)
        s.mods = []
        for i in range(N_AN):
            if brise and 3 <= i <= 7: continue
            t = TAU * i / N_AN; o = s.obj(f"Module_{i:02d}", MODS[i % 2], parent=a, col=(1., .42, .12, 0.)); o.rotation_mode = 'QUATERNION'; o.location = (R_AN * math.cos(t), 0, R_AN * math.sin(t)); o.rotation_quaternion = Matrix.Rotation(-t, 3, 'Y').to_quaternion(); s.mods.append((i, t, o))
        s.p, s.a = p, a; return p
    def eclat(s, f, v):
        """v : intensite, commune ou fonction du numero de module"""
        for i, a, o in s.mods: s.pose(o, f, col=(1., .42, .12, v(i) if callable(v) else v))
    def couloir(s, y0, y1, pas=40, graine=1, voiles=True):
        """couloir de l'espace-temps : parois de fumee, anneaux ouverts, filets ; le tout porte par un objet qui defile"""
        h = random.Random(graine); p = s.obj("Couloir"); y = y0; i = 0; s.obj("Paroi", PAROIS[0], parent=p)
        if voiles: s.obj("Voile", PAROIS[1], parent=p)
        while y < y1:
            c = lerp((.22, .05, 1.), (.46, .17, 1.), h.random()); o = s.obj(f"Couloir_{i:02d}", AN1, (h.uniform(-3, 3), y, h.uniform(-3, 3)), p, (*c, h.uniform(.35, .95))); o.rotation_euler = (h.uniform(-.07, .07), h.uniform(0, TAU), h.uniform(-.07, .07))
            if i % 2: o = s.obj(f"Couloir_{i:02d}b", AN2, (0, y + pas * .5, 0), p, (*mul(c, .8), .45)); o.rotation_euler.y = h.uniform(0, TAU)
            y += pas; i += 1
        for k in range(int((y1 - y0) * .14)):
            a, r = h.uniform(0, TAU), h.uniform(17, 60); o = s.obj(f"Filet_{k:03d}", TRAIT, (r * math.cos(a), h.uniform(y0, y1), r * math.sin(a)), p, (*lerp((.35, .15, 1.), (.75, .6, 1.), h.random()), h.uniform(.10, .45)), (1, h.uniform(.6, 2.4), 1))
        return p
    def geant(s, k, me, loc, ech, rz, parent): o = s.obj(f"Geant_{k}", me, loc, parent, None, ech); o.rotation_euler.z = rz; return o
    def gaines(s): s.feu = [s.obj(f"Feu_{i}", m) for i, m in enumerate(GAINES)]
    def brule(s, f, P, D_, e=1., suie=1.):
        """le feu enveloppe la capsule et s'etire a l'oppose de la chute D_"""
        q = (-D_).to_track_quat('Z', 'Y')
        for i, o in enumerate(s.feu): s.pose(o, f, loc=P, q=q, ech=(e, e, e * (suie if i == 0 else 1)))
def sec(t, a, b): return max(0., min(1., (t - a) / (b - a)))
def choc(t, t0, d=.5): return math.exp(-(t - t0) / d) if t >= t0 else 0.
def rot(a, x): return Matrix.Rotation(a, 3, Vector(x).normalized() if not isinstance(x, str) else x)

# ---------------------------------------------------------------- 1. dans la capsule : la photo, la fiche, l'anneau qui s'eveille
KG = T(-1.525, -6.995, 0, math.radians(107.3)); PG = KG @ T(0, -.285, .862, 0, math.atan2(.09, .43)); DEC = Matrix.Translation(-CENTRE); IMGS = os.path.join(ROOT, "temple-terre_scene-1", "film", "images")
def tirage(nom, w, h):      # photo ou fiche en haute definition, posee juste devant celle de la capsule
    m, N, L, o = nodal(nom); p = N.new('ShaderNodeBsdfPrincipled'); i = N.new('ShaderNodeTexImage'); i.image = D.images.load(os.path.join(IMGS, f"Film_{nom}.png")); L.new(i.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .42; L.new(p.outputs[0], o.inputs[0])
    me = D.meshes.new("Film_" + nom); me.from_pydata([(-w / 2, -.0025, 0), (w / 2, -.0025, 0), (w / 2, -.0025, h), (-w / 2, -.0025, h)], [], [(0, 1, 2, 3)]); me.materials.append(m); u = me.uv_layers.new(name="UVMap"); [setattr(u.data[k], "uv", q) for k, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; return me
def interieur(nom, a, b, foc, M, me):
    s = Plan(nom, a, b, (.10, .13, .22), .10, foc); c = s.obj("Coque"); c.instance_type = 'COLLECTION'; c.instance_collection = CAP; o = s.obj("Tirage", me); o.matrix_world = M; return s
def raie(s, f, x, n, h, e):      # un trait de lumiere glisse sur l'objet : le hublot, dehors
    P = x + n * .55 + h; s.ra.location = P; s.ra.rotation_euler = (x - P).to_track_quat('-Z', 'Y').to_euler(); s.ra.keyframe_insert("location", frame=f); s.ra.keyframe_insert("rotation_euler", frame=f); s.ra.data.energy = e; s.ra.data.keyframe_insert("energy", frame=f)
M = DEC @ KG @ T(-.02, -.055, .925, .12, -.35); R3 = M.to_3x3(); n, dr, ht = R3 @ Vector((0, -1, 0)), R3 @ Vector((1, 0, 0)), R3 @ Vector((0, 0, 1)); s = interieur("1A_Photo", 0, 5.2, 70, M, tirage("Photo", .11, .11)); c = M @ Vector((0, 0, .055))
s.ra = s.lampe("Raie", 'AREA', c + n, 1, (1., .74, .48), c, .10); s.lampe("Froide", 'AREA', c + n * .7 - dr * .9 + ht * .3, 4., (.42, .55, 1.), c, .5)
for f, t in s.temps():
    k = t / 5.2; raie(s, f, c, n, dr * (.62 - .30 * k) + ht * .30, 9. * lisse(t, .2, 1.9) * (1 + .12 * math.sin(t * 5.1) * math.sin(t * 1.9)))
    P = c + n * (.40 - .10 * k) + dr * (.13 - .16 * k) - ht * (.05 - .03 * k); s.vise(f, P, c - ht * (.004 + .016 * k) + dr * .012 * (1 - k), .05 - .06 * k, .004, .7); s.nette(f, (P - c).length + .07 * (1 - lisse(t, .6, 2.6)), 1.6)
M = DEC @ PG @ T(.24, -.275, .028, .2, -pi / 2); R3 = M.to_3x3(); n, dr, ht = R3 @ Vector((0, -1, 0)), R3 @ Vector((1, 0, 0)), R3 @ Vector((0, 0, 1)); s = interieur("1B_Fiche", 5.2, 10, 60, M, tirage("Fiche", .145, .165)); c = M @ Vector((0, 0, .08)); s.ra = s.lampe("Raie", 'AREA', c + n, 1, (1., .72, .45), c, .10); s.lampe("Froide", 'AREA', c + n * .5 + dr * .8 + ht * .5, 4., (.42, .55, 1.), c, .5)
for f, t in s.temps():
    k = lisse(t, 5.6, 9.2); x = M @ Vector((-.028 - .018 * k, 0, .112 - .083 * k)); raie(s, f, x, n, -dr * .55 + ht * .55, 9. * (1 + .12 * math.sin(t * 5.1)) * (1 - .75 * lisse(t, 9.3, 10)))
    P = x + n * (.20 - .055 * k) - ht * (.12 - .03 * k) + dr * (.09 - .05 * k); z = (P - x).normalized(); X = ht.cross(z).normalized(); Y = z.cross(X); q = Matrix((X, Y, z)).transposed().to_quaternion() @ Matrix.Rotation(.10 - .05 * k, 3, 'Z').to_quaternion(); s.pose(s.cam, f, P + X * .0012 * mn.noise(Vector((t, 0, 0))) + Y * .0012 * mn.noise(Vector((t, 5, 0))), q); s.nette(f, (P - x).length, 2.0)

ZS = -6.35
def quai(p):
    p.box(0, 0, -.5, 400, 400, .5, (.045, .045, .055), "So")
    for x in (-2.6, 2.6): p.box(x, 0, 0, .9, 2.4, 1.9, (.05, .05, .06), "So", top=.7)
    for i in range(9):      # nefs de poutres, a peine visibles
        for x in (-19, 19): p.box(x, -46 + i * 11, 0, 1.3, 1.3, 30, (.05, .05, .06), "So"); p.box(x * .5, -46 + i * 11, 27 + 0, 21, .9, 1.1, (.05, .05, .06), "So", ry=.34 * (1 if x > 0 else -1))
QUAI = piece("Quai", quai, {"So": SOL})
def hangar(nom, a, b, foc, dens):
    s = Plan(nom, a, b, (.03, .04, .08), .10, foc); s.capsule(); s.obj("Quai", QUAI, (0, 0, ZS)); m, N, L, o = nodal("Air_" + nom); v = N.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = dens; v.inputs['Anisotropy'].default_value = .45; L.new(v.outputs[0], o.inputs['Volume']); me = D.meshes.new("Film_Air"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free(); me.materials.append(m); s.obj("Air", me, (0, 0, 12), ech=(90, 130, 40)); e = s.s.eevee; e.volumetric_tile_size = '8'; e.volumetric_samples = 48; e.volumetric_end = 140; return s
s = hangar("1C_Eveil", 10, 12.6, 40, .012); s.lampe("Contre", 'AREA', (-9, -14, 9), 2600, (.45, .58, 1.), (0, 0, 1), 3)
for f, t in s.temps():
    s.eclat(f, lambda i: .9 * lisse(t, 10.45 + .085 * ((i + 2) % 22), 10.55 + .085 * ((i + 2) % 22)) * (1 + .5 * choc(t, 10.5 + .085 * ((i + 2) % 22), .12)))      # allumage module par module
    s.pose(s.a, f, q=rot(.10 * lisse(t, 12.0, 13) * (t - 12), 'Y').to_quaternion()); k = sec(t, 10, 12.6); P = Vector((7.4 - .5 * k, 5.6 - .4 * k, -.6 + .7 * k)); s.vise(f, P, (3.6 - .5 * k, 0, 2.9 + .5 * k), .20 - .07 * k, .006 + .010 * lisse(t, 11.6, 12.6), 1.3); s.nette(f, 7.4 - .4 * k, .8)

# ---------------------------------------------------------------- 2. le depart
def mat_breche():
    m, N, L, o = nodal("Breche"); c = N.new('ShaderNodeTexCoord'); g_ = N.new('ShaderNodeVectorMath'); g_.operation = 'LENGTH'; L.new(c.outputs['Object'], g_.inputs[0]); i = N.new('ShaderNodeObjectInfo'); r_ = g_.outputs['Value']; n = bruit_(N, L, (2.6, 2.6, 2.6), 6, (0, 1.6, 0), 2.); u = math_(N, L, 'SUBTRACT', math_(N, L, 'ADD', n, .30), r_)
    return sortie("Breche", m, N, L, o, fondu(N, L, (.18, .05, .60), (.72, .50, 1.), carte(N, L, u, .05, .55)), 3.2, math_(N, L, 'MULTIPLY', carte(N, L, u, -.12, .28), i.outputs['Alpha']))
BR = D.meshes.new("Film_Breche"); BR.from_pydata([(math.cos(TAU * i / 48) * 1.2, 0, math.sin(TAU * i / 48) * 1.2) for i in range(48)], [], [tuple(range(48))]); BR.materials.append(mat_breche())
s = hangar("2_Depart", 12.6, 17, 34, .016); co = s.lampe("Contre", 'AREA', (-5, -34, 15), 9000, (.42, .55, 1.), (0, 0, -1), 7); lu = s.lampe("Lueur_Anneau", 'POINT', (0, 1.2, 0), 0, (1., .48, .18), taille=3.5, ombre=False); vi = s.lampe("Lueur_Breche", 'POINT', (0, -3, 0), 0, (.45, .20, 1.), taille=2, ombre=True); br = s.obj("Breche", BR, (0, -.4, 0), col=(1, 1, 1, 0.))
for f, t in s.temps():
    m = lisse(t, 13.0, 15.8); w = 1.05 * max(0, t - 12.8) ** 2.05 * .5; asp = sec(t, 16.15, 16.62) ** 2.2; fin = 1 - lisse(t, 16.5, 16.72)
    s.pose(s.a, f, q=rot(w, 'Y').to_quaternion()); s.eclat(f, (.75 + .8 * m) * fin); lu.data.energy = (250 + 2400 * m) * (1 - asp) * fin; lu.data.keyframe_insert("energy", frame=f); b = lisse(t, 14.9, 16.2) * (1 - sec(t, 16.45, 16.75) ** 2); vi.data.energy = 9000 * b; vi.data.keyframe_insert("energy", frame=f); co.data.energy = 9000 * fin; co.data.keyframe_insert("energy", frame=f)
    v = .028 * lisse(t, 14, 16.1); s.pose(s.p, f, loc=(v * 2 * mn.noise(Vector((t * 9, 0, 0))), -.4 * asp, v * 2 * mn.noise(Vector((t * 9, 7, 0)))), q=rot(v * mn.noise(Vector((t * 7, 3, 0))), 'Y').to_quaternion(), ech=(max(.001, 1 - asp), max(.001, 1 - asp * .6), max(.001, 1 - asp))); s.pose(br, f, ech=.01 + 4.3 * b, col=(1, 1, 1, min(1, b * 1.4)))
    k = sec(t, 12.6, 16.7); s.vise(f, Vector((10.5, 23, -5.4)).lerp(Vector((6.2, 14.5, -5.0)), k ** 1.4), (0, 0, .9 - .9 * k), -.04, .0035 + .022 * lisse(t, 14.2, 16.3), 1 + 1.2 * k)

# ---------------------------------------------------------------- 3. le couloir
V = 96.      # 2,4 anneaux par seconde : sous 3 Hz
def passage(nom, a, b, foc, graine, y0=-300, y1=1900, voiles=True):
    s = Plan(nom, a, b, BRUME, .8, foc); s.s.view_settings.exposure = -.55; s.capsule(); s.k = s.couloir(y0, y1, graine=graine, voiles=voiles); s.lampe("Fond", 'SUN', (0, 0, 0), 2.0, (.45, .22, 1.), (.15, -1, -.12), ombre=False); s.lampe("Bord", 'SUN', (0, 0, 0), .55, (.55, .40, 1.), (-.9, .5, -.6), ombre=False); return s
s = passage("3A_Couloir", 17, 21.5, 24, 1)
for f, t in s.temps():
    u = t - 17; s.pose(s.k, f, loc=(0, -V * u, 0)); d = 7.5 + 165 * lisse(t, 17.2, 21.8) ** 1.25; sw = 1 - math.exp(-u); s.pose(s.p, f, loc=(3.5 * math.sin(u * 1.1) * sw, d, -1.2 + 5 * math.sin(u * .8) * sw), q=(rot(.22 * math.sin(u * 1.7), 'Z') @ rot(.16 * math.sin(u * 2.3), 'X')).to_quaternion()); s.pose(s.a, f, q=rot(t * 3.1, 'Y').to_quaternion()); s.eclat(f, 1.4); s.vise(f, (2.2, 0, 3.4), Vector((0, 90, 0)).lerp(s.p.location, .35), .16 * u / 4.5 - .05, .012 + .030 * choc(t, 17, .7), 1.7)
s = passage("3B_Geants", 21.5, 26, 32, 3); s.s.view_settings.exposure = .35; yc = lambda t0, x, y: (t0 - 21.5) * V + y
s.geant("Cite", TOUR, (-84, yc(22.7, 0, 60), -84), .92, .5, s.k); s.geant("Lune", LUNE, (-78, yc(24.9, 0, 66), 20), 27, .3, s.k)
for f, t in s.temps():
    u = t - 21.5; s.pose(s.k, f, loc=(0, -V * u, 0)); der = lisse(t, 23.3, 26); s.pose(s.p, f, loc=(-8 + 2 * math.sin(u * 1.5), 40 + 6 * u, -1 + 3 * math.sin(u * 1.2) - 4 * der), q=(rot(der * .7 * math.sin(u * 2.1), 'Z') @ rot(der * .9 * math.sin(u * 1.7 + .5), 'X')).to_quaternion()); s.pose(s.a, f, q=rot(t * 3.1, 'Y').to_quaternion()); s.eclat(f, 1.5 - .8 * der); s.vise(f, (24, -6, -9), s.p.location.lerp(Vector((-60, 70, 14)), .42), .10 - .22 * u / 4.5, .010 + .012 * der, 1.5)
s = passage("3C_Regards", 26, 30, 28, 5, -1900, 300); h = random.Random(12); al = s.lampe("Alarme", 'POINT', (2, 6, 3), 0, (1., .08, .03), taille=1, ombre=False); s.lampe("Face", 'SUN', (0, 0, 0), .10, (.8, .7, 1.), (-.4, -1, -.5), ombre=False)
for k in range(16): c_ = -1 if k % 2 else 1; y = -46 * (k // 2) + h.uniform(-9, 9); s.geant(f"F{k}", FIGURES[h.randrange(4)], (c_ * (33 + h.uniform(0, 12)), y + 40, -48), h.uniform(74, 88), (-pi / 2 if c_ < 0 else pi / 2) + c_ * h.uniform(-.9, -.4) * -1, s.k)
for f, t in s.temps():
    u = t - 26; s.pose(s.k, f, loc=(0, -34 * u, 0)); a_ = .5 + .6 * u / 4; s.pose(s.p, f, loc=(1.2 * mn.noise(Vector((t * 2.2, 0, 0))), 0, -1 + 1.4 * mn.noise(Vector((t * 2.2, 5, 0)))), q=(rot(a_ * .38 * math.sin(u * 2.6), 'Y') @ rot(a_ * .30 * math.sin(u * 3.3 + 1), 'X') @ rot(a_ * .3 * math.sin(u * 1.9), 'Z')).to_quaternion()); s.pose(s.a, f, q=rot(t * 3.1, 'Y').to_quaternion()); s.eclat(f, 1.3 - .5 * u / 4); al.data.energy = 520 * (.5 - .5 * math.cos(TAU * .9 * u)); al.data.keyframe_insert("energy", frame=f)
    P = Vector((-7, 27 - 7 * u / 4, -9)); s.vise(f, P, (2.5, 0, 1.2), .09, .012 + .010 * u / 4, 2.); s.nette(f, 29 - 7 * u / 4, .9)

# ---------------------------------------------------------------- 4. la rupture, puis l'ejection
def debris(s, t, tb, f, k=1., vers=(0, -1, 0)):
    """modules 3 a 7 arraches un a un a partir de tb : ce sont ceux qui manquent sur le parvis"""
    for i, a, o in s.mods:
        if not 3 <= i <= 7: continue
        u = max(0, t - tb - (i - 3) * .16); h = random.Random(i + 40); d = Vector((math.cos(a), 0, math.sin(a))); ax = (h.uniform(-1, 1), h.uniform(-1, 1), h.uniform(-1, 1)); v = Vector(vers) + Vector((h.uniform(-.35, .35), h.uniform(-.2, .2), h.uniform(-.35, .35)))
        s.pose(o, f, loc=d * (R_AN + 5.5 * u * k) + v * (7 * u + 9 * u * u) * k, q=(rot(u * h.uniform(3, 6), ax) @ rot(-a, 'Y')).to_quaternion())
def etincelles(s, n, t0, ou, graine, parent=None):
    h = random.Random(graine); return [(s.obj(f"Etincelle_{graine}_{k:03d}", GRAIN, parent=parent, ech=.001), Vector(ou), Vector((h.gauss(0, 1), h.gauss(0, 1), h.gauss(0, 1))).normalized() * h.uniform(2, 15), t0 + h.random() ** 2 * .7, h.uniform(.35, 1.0)) for k in range(n)]
def jaillir(s, E_, f, t, vent=(0, -9, 0), r=.007):
    for o, x, v, t0, d in E_:
        u = t - t0
        if u < 0 or u > d: s.pose(o, f, ech=.0001); continue
        w = v + Vector(vent) * u; s.pose(o, f, loc=x + v * u + Vector(vent) * u * u * .5, q=w.to_track_quat('Z', 'Y'), ech=(r, r, r * 22 * (1 - u / d) + r))
s = passage("4A_Fissure", 30, 32.6, 50, 4); al = s.lampe("Alarme", 'POINT', (0, 3.5, 2), 0, (1., .08, .03), taille=.6, ombre=False); s.lampe("Face", 'AREA', (6, 9, 9), 80, (.60, .50, 1.), (1, 0, 5), 2); E1, E2 = etincelles(s, 60, 31.1, (1.4, .2, 4.9), 1), etincelles(s, 90, 32.0, (1.6, .2, 4.8), 2)
for f, t in s.temps():
    u = t - 30; s.pose(s.k, f, loc=(0, -(V * u) % 40 - 40, 0)); q = .012 + .05 * lisse(t, 30.6, 32); s.pose(s.p, f, q=(rot(.10 * math.sin(u * 3), 'Y') @ rot(.06 * math.sin(u * 4.1), 'X')).to_quaternion())
    for i, a, o in s.mods:      # les modules jouent dans leur logement, puis le premier cede
        if 2 <= i <= 8: d = Vector((math.cos(a), 0, math.sin(a))); w = max(0, t - 32.0) if i == 5 else 0; s.pose(o, f, loc=d * (R_AN + q * (1 + mn.noise(Vector((t * 13, i, 0)))) + 3.2 * w + 3 * w * w) + Vector((0, -7 * w * w - 1.5 * w, 0)), q=(rot(q * 1.6 * mn.noise(Vector((t * 11, i, 4))) + 2.4 * w, (.3, 1, .5)) @ rot(-a, 'Y')).to_quaternion())
    s.eclat(f, lambda i: 1.2 if not 3 <= i <= 7 else 1.2 * (1 - lisse(t, 31.1 + .15 * (i - 3), 31.2 + .15 * (i - 3)))); jaillir(s, E1, f, t); jaillir(s, E2, f, t); al.data.energy = 60 * (.5 - .5 * math.cos(TAU * .9 * (t - 26))); al.data.keyframe_insert("energy", frame=f)
    s.vise(f, (4.6 - .5 * u, 5.0, 6.6), (1.1, 0, 4.75), -.18, .010 + .020 * lisse(t, 30.8, 32) + .05 * choc(t, 32.0, .3), 2.4); s.nette(f, 6.0, 1.2)
s = passage("4B_Rupture", 32.6, 36.2, 30, 9, -1900, 400); al = s.lampe("Alarme", 'POINT', (1.5, 6, 2), 0, (1., .08, .03), taille=1, ombre=False); s.lampe("Face", 'SUN', (0, 0, 0), .16, (.7, .6, 1.), (-.5, -1, -.4), ombre=False); E1 = etincelles(s, 150, 32.75, (2.0, 0, 4.6), 3, s.p)
for f, t in s.temps():
    u = t - 32.6; s.pose(s.k, f, loc=(0, -(V * u) % 40, 0)); debris(s, t, 32.55, f, 1.1, (.25, .9, .1)); k = u / 3.6; s.pose(s.p, f, loc=(3 * k * k + .5 * mn.noise(Vector((t * 5, 0, 0))), 2 * k, -4 * k * k), q=(rot(-2.6 * k ** 1.6, 'Y') @ rot(2.1 * k ** 1.4, 'X')).to_quaternion()); w = 1 - math.exp(-u / .7); s.pose(s.a, f, q=rot(2.2 * w, 'Y').to_quaternion())
    s.eclat(f, 1.2 * math.exp(-u * 1.3) * (.7 + .3 * math.sin(u * 14 * math.exp(-u)))); jaillir(s, E1, f, t, (0, -14, 0), .022); al.data.energy = 620 * (.5 - .5 * math.cos(TAU * .9 * (t - 26))) * (1 - lisse(t, 35.4, 36.2)); al.data.keyframe_insert("energy", frame=f)
    P = Vector((7, 24 + 5 * k, -5)); s.vise(f, P, s.p.location * .8, -.14 + .35 * k, .020 + .055 * choc(t, 32.65, .5), 2.6); s.nette(f, (P - s.p.location).length, 1.4)
s = Plan("4C_Silence", 36.2, 40, (.0006, .0004, .002), 1., 38); s.capsule(); c = s.obj("Couloir"); s.obj("Voile", tube_("Voile_Dehors", 60, -2600, 4200, NAPPE), parent=c); s.obj("Voile2", tube_("Voile_Dedans", 38, -2600, 4200, NAPPE), parent=c); s.lampe("Couloir_Lumiere", 'AREA', (-20, -60, 50), 900000, (.42, .20, 1.), (125, 14, 3), 50, ombre=False); s.lampe("Aube", 'SUN', (0, 0, 0), .10, (1., .7, .5), (-.6, -1, -.2), ombre=False)
al = s.lampe("Alarme", 'POINT', (1.2, 4.6, 1.5), 0, (1., .07, .03), taille=.4, ombre=False); al.parent = s.p
for f, t in s.temps():      # plus aucun bruit : la capsule sort du couloir et derive, eteinte
    u = t - 36.2; k = u / 3.8; s.s.view_settings.exposure = -.1 - 1.0 * lisse(t, 37.2, 39.9); s.s.view_settings.keyframe_insert("exposure", frame=f); s.pose(c, f, loc=(-40 * k, -30 * u, 0), q=rot(.25, 'Z').to_quaternion()); debris(s, t, 34.0, f, .30, (-.3, .5, .2)); s.eclat(f, .16 * max(0, math.sin(u * 9) * math.sin(u * 3.1)) * (1 - lisse(t, 37.2, 38))); s.pose(s.p, f, loc=Vector((96, 8, 2)).lerp(Vector((146, 20, 5)), 1 - (1 - k) ** 1.7), q=(rot(.55 + .85 * u * .55, (.5, .25, .8)) @ rot(.4, 'X')).to_quaternion()); al.data.energy = 900 * (.5 - .5 * math.cos(TAU * .9 * (t - 26))) ** 2; al.data.keyframe_insert("energy", frame=f)
    s.vise(f, (186, 46, 0), Vector((104, 12, 3)).lerp(s.p.location, .35 + .5 * k), .13 - .05 * k, .0025, .5)

# ---------------------------------------------------------------- 5. le ciel, le desert, l'ouverture
def ciel(w, b):
    N, L = w.node_tree.nodes, w.node_tree.links; c = N.new('ShaderNodeTexCoord'); x = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB'); L.new(c.outputs['Generated'], x.inputs[0]); L.new(x.outputs[2], r.inputs[0]); e = r.color_ramp.elements
    e[0].position = 0; e[0].color = (.80, .47, .27, 1); e[1].position = .85; e[1].color = (.045, .10, .20, 1); q = e.new(.10); q.color = (.60, .47, .40, 1); q = e.new(.30); q.color = (.22, .30, .38, 1)
    d = N.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L.new(c.outputs['Generated'], d.inputs[0]); d.inputs[1].default_value = -SOLEIL; g_ = math_(N, L, 'POWER', math_(N, L, 'MAXIMUM', d.outputs['Value'], 0.), 22.); m = N.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'ADD'; L.new(g_, m.inputs[0]); L.new(r.outputs[0], m.inputs[6]); m.inputs[7].default_value = (.9, .50, .22, 1); L.new(m.outputs[2], b.inputs[0])
SOLEIL = Vector((.80, .52, -.30)).normalized(); R_TROU = 62.      # sens de la lumiere : soleil bas
def bord(a): return R_TROU * (1 + .22 * math.sin(2 * a + .6) + .07 * math.sin(3 * a + 1) + .05 * math.sin(7 * a) + .04 * math.sin(11 * a + 2))
def relief(x, y):
    r = math.hypot(x, y); p = Vector((x, y, 0)); cr = 1 - abs(mn.noise(p / 230 + Vector((2, 5, 0)))) * 2; h = 26 * max(0, cr) ** 3 * min(1, max(0, (r - 80) / 130)) + 7 * mn.noise(p / 55 + Vector((7, 0, 0))) + 2.5 * mn.noise(p / 17); m = mn.noise(p / 300 + Vector((3, 9, 1))); m = min(1, max(0, (m - .06) / .07)) * min(1, max(0, (r - 230) / 90)); m2 = min(1, max(0, (mn.noise(p / 420 + Vector((8, 1, 2))) - .16) / .06)) * min(1, max(0, (r - 420) / 200))
    return h + m * (48 + 34 * mn.noise(p / 90 + Vector((0, 4, 8)))) + m2 * (120 + 60 * mn.noise(p / 140)) - 11 * math.exp(-max(0, r - bord(math.atan2(y, x))) / 24)
def desert(p):
    N, K = 200, 116; vs = []; h = random.Random(5)
    for j in range(K):
        for i in range(N):
            a = TAU * (i + (.5 if j % 2 else 0)) / N; r = bord(a) * (1 - .97 * j / K) + 5200 * ((j / (K - 1)) ** 2.9); q = 0 if j < 1 else .55 * r / N * 6 * .35; x, y = r * math.cos(a) + h.uniform(-q, q), r * math.sin(a) + h.uniform(-q, q); vs.append((x, y, relief(x, y)))
    fs = []
    for j in range(K - 1):
        for i in range(N):
            a, b, c, d = j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i; fs += [(a, d, b), (b, d, c)] if j % 2 == 0 else [(a, d, c), (a, c, b)]
    def cou(c, n): return mul(lerp((.40, .25, .17), (.70, .47, .30), min(1, max(0, (n.normalized().z - .60) / .28))), .90 + .22 * mn.noise(c / 70))
    p.add(vs, fs, cou, "De", jit=0, keep=True); P = [(bord(TAU * i / N), TAU * i / N) for i in range(N)]
    for z0, z1, c0 in ((0, -10, (.16, .10, .07)), (-10, -26, (.05, .032, .024)), (-26, -60, (.008, .006, .006))): H = lambda i, z: relief(P[i][0] * math.cos(P[i][1]), P[i][0] * math.sin(P[i][1])) + z; q = lambda i, z: ((P[i][0] - z * .10) * math.cos(P[i][1]), (P[i][0] - z * .10) * math.sin(P[i][1]), H(i, z)); p.add([q(i, z0) for i in range(N)] + [q(i, z1) for i in range(N)], [(i, N + i, N + (i + 1) % N, (i + 1) % N) for i in range(N)], c0, "De", keep=True)
    p.add([(140 * math.cos(TAU * i / 24), 140 * math.sin(TAU * i / 24), -48) for i in range(24)], [tuple(range(24))], (0, 0, 0), "No", keep=True)
    for k in range(700):      # eboulis
        a, r = h.uniform(0, TAU), 80 + 1100 * h.random() ** 1.7; x, y, e = r * math.cos(a), r * math.sin(a), h.uniform(1., 3.2) * (1 + 2.2 * (h.random() ** 6)); n = 7; v = [(Vector((math.cos(TAU * i / n), math.sin(TAU * i / n), z)) * h.uniform(.7, 1.15) * w) for z, w in ((-.4, 1.), (.35, .85)) for i in range(n)] + [Vector((h.uniform(-.2, .2), h.uniform(-.2, .2), .75))]; M = T(x, y, relief(x, y), h.uniform(0, 6), h.uniform(-.3, .3), h.uniform(-.3, .3), e); p.add(v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)], (.36, .23, .16), "De", M)
DESERT = piece("Desert", desert, {"De": PIERRE, "No": NOIR})
def dehors(nom, a, b, foc, amb=.62, sol=4.2):
    s = Plan(nom, a, b, ciel, amb, foc); s.capsule(True); s.obj("Desert", DESERT); l = s.lampe("Soleil", 'SUN', (0, 0, 0), sol, (1., .72, .46)); l.rotation_euler = SOLEIL.to_track_quat('-Z', 'Y').to_euler(); l.data.angle = .02; s.gaines(); s.fe = s.lampe("Feu_Lumiere", 'POINT', (0, 0, 0), 0, (1., .38, .10), taille=4, ombre=False); return s
def tangage(t): return (rot(t * 2.6, (.6, .7, .3)) @ rot(.5 * math.sin(t * 1.7), 'X')).to_quaternion()
def braise(s, f, t, P, d, e): s.pose(s.fe, f, loc=P + d * 9); s.fe.data.energy = e * (1 + .35 * mn.noise(Vector((t * 7, 0, 0)))); s.fe.data.keyframe_insert("energy", frame=f)
s = dehors("5A_Entree", 40, 43.4, 34); E1 = etincelles(s, 90, 40.0, (0, 0, 0), 6)
for f, t in s.temps():      # au plus pres : la capsule arrive dans l'air et s'embrase
    u = t - 40; k = u / 3.4; d = Vector((.62, -.30, -.72)).normalized(); P = Vector((-1500, 900, 2300)) + d * 230 * u; em = lisse(t, 40.0, 40.9); s.pose(s.p, f, loc=P, q=tangage(t * .8)); s.pose(s.a, f, q=rot(.7, 'Y').to_quaternion()); s.eclat(f, 0.); s.brule(f, P, d, .25 + .80 * em, .6); braise(s, f, t, P, d, 12000 * em)
    for j, (o, x, v, t0, du) in enumerate(E1): w = ((t - 40) * 1.6 + j / 90 * du * 3) % du; y = Vector((v.x, v.y, v.z)) * .5; s.pose(o, f, loc=P + y - d * (w / du * 60), q=d.to_track_quat('Z', 'Y'), ech=(.045, .045, .8 * min(1, (1 - w / du) * 3, w / du * 8) + .0001))
    L_ = d.cross(Vector((0, 0, 1))).normalized(); C = P + d * (30 - 16 * k) + L_ * (25 - 3 * k) + Vector((0, 0, 1)) * (4 + 8 * k); s.vise(f, C, P - d * (3 + 5 * k), .32 - .16 * k, .030 + .03 * choc(t, 40, .5), 3.0); e = .10 + .52 * lisse(t, 40.0, 41.2); s.fond.inputs[1].default_value = e; s.fond.inputs[1].keyframe_insert("default_value", frame=f)      # pas d'eclat brutal
s = dehors("5B_Etoile", 43.4, 46, 30)
for f, t in s.temps():      # tres loin : une etincelle au-dessus d'un monde vide
    k = (t - 43.4) / 2.6; a, b = Vector((-900, 610, 900)), Vector((-230, 120, 215)); d = (b - a).normalized(); P = a.lerp(b, k ** 1.15); s.pose(s.p, f, loc=P, q=tangage(t)); s.pose(s.a, f, q=rot(.7, 'Y').to_quaternion()); s.eclat(f, 0.); s.brule(f, P, d, 1.25, 2.2); braise(s, f, t, P, d, 90000); C = Vector((420, 860, 0)); C.z = relief(C.x, C.y) + 42; s.vise(f, C, Vector((-690, 440, 660)).lerp(Vector((-300, 150, 250)), k), .02, .004, 1.)
s = dehors("5C_Chute", 46, 50, 24); E1 = etincelles(s, 70, 46, (0, 0, 0), 8); X = Vector((-.62, .42, 1.)); d = -X.normalized()
for f, t in s.temps():      # on tombe avec elle, de plus en plus vite
    k = (t - 46) / 4; P = X * (900 * (1 - k ** 1.35) + 6); s.pose(s.p, f, loc=P, q=tangage(t)); s.pose(s.a, f, q=rot(.7, 'Y').to_quaternion()); s.eclat(f, 0.); s.brule(f, P, d, .62, .35); braise(s, f, t, P, d, 20000)
    for j, (o, x, v, t0, du) in enumerate(E1): w = ((t - 46) * 1.6 + j / 70 * du * 3) % du; s.pose(o, f, loc=P + v * .4 - d * (w / du * 34), q=d.to_track_quat('Z', 'Y'), ech=(.03, .03, .5 * min(1, (1 - w / du) * 3, w / du * 8) + .0001))
    Lx = d.cross(Vector((0, 0, 1))).normalized(); Ly = Lx.cross(d).normalized(); C = P - d * (25 + 6 * k) + Lx * (7 - 3 * k) + Ly * (9 - 3 * k); s.vise(f, C, P.lerp(Vector((0, 0, 0)), .06 + .94 * lisse(k, 0, .8)), -.35 + .85 * k, .014 + .040 * k * k, 2.6 + k)

# ---------------------------------------------------------------- enregistrement et rendu
bpy.context.window.scene = PLANS["1A_Photo"].s if bpy.context.window else src
for q in list(D.scenes):
    if not q.name.startswith("Film_"): D.scenes.remove(q)
for q in PLANS.values(): q.s.timeline_markers.clear()
bpy.ops.outliner.orphans_purge(do_recursive=True); os.makedirs(os.path.dirname(OUT), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=True, copy=False)
os.makedirs(IMG, exist_ok=True)
for nom, q in PLANS.items():
    if FILTRE and not any(nom.startswith(k) for k in FILTRE): continue
    r = q.s.render; r.resolution_x, r.resolution_y = LARG, round(LARG / 2.388 / 8) * 8; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; r.filepath = os.path.join(IMG, "f_####"); q.s.frame_step = PAS
    bpy.ops.render.render(animation=True, scene=q.s.name); print("PLAN", nom, flush=True)
