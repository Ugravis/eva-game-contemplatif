# Export d'une scene vers Unity : un FBX (maillages) et un JSON (reperes, lumieres, materiaux, ciel).
# Usage : blender -b scene.blend -P export_unity.py -- S1 dossier_sortie
# Le .blend n'est jamais enregistre. Dans Unity : x = x Blender, y = z Blender, z = y Blender.
import bpy, bmesh, json, os, re, sys
from mathutils import Matrix, Vector
PRE, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(OUT, exist_ok=True)
R = Matrix.Rotation(3.141592653589793, 4, 'Z')      # annule le demi-tour ajoute par l'import FBX de Unity

def reactiver(l):
    l.exclude = False; l.hide_viewport = False
    for k in l.children: reactiver(k)
reactiver(bpy.context.view_layer.layer_collection)
for c in bpy.data.collections: c.hide_viewport = False
for o in bpy.data.objects: o.hide_viewport = False; o.hide_set(False)      # un objet masque garde une position perimee
bpy.context.view_layer.update()

U = lambda v: [round(v[0], 5), round(v[2], 5), round(v[1], 5)]          # Blender -> Unity
parents = {k.name: c.name for c in bpy.data.collections for k in c.children}
def lignee(o):
    n = o.users_collection[0].name if o.users_collection else ""; r = []
    while n: r.append(n); n = parents.get(n, "")
    return r
def zone(o):
    if "zone" in o: return int(o["zone"])
    if PRE == "S1":
        l = " ".join(lignee(o))
        if "_Z1_" in l: return 1
        if "_Z2_" in l: return 2
    return 0

# Ce qui bouge ou sera manipule reste un objet a part ; le reste est fige.
MOBILE = re.compile(r"Bouton_Ejection|Porte_|Ecran_\d|Passant_|Geste_|Vaisseau_|Planetaire_Orbite|Anneau_Passage|Ames_|Flottant_|Miroir|Prise_|Fragment_Anneau_Lueur|Eclats_|Colosse_Anneau_Lueur|Colosse_Tete|Machine_Coeur|Barque$|_Tournant_|_Coulissant_")

# ---- Scene 1 : morceaux a detacher, pour les saisir ou les tourner. Le .blend les garde dans leur ensemble.
# nom : (objet d'origine, centre, rayon, taille maximale d'un morceau). Un morceau part si son centre est dans le rayon.
def console(s, x, y, z): return Matrix.Translation((s * 1.525, -6.995, 0)) @ Matrix.Rotation(-s * 1.87274, 4, 'Z') @ Vector((x, y, z))
PRISES = {
    "Tasse": ("Capsule_Amenagement", console(-1, .10, -.40, .88), .075, .2), "Fiche": ("Capsule_Amenagement", Vector((-1.1325, -6.6385, .8496)), .08, .38),
    "Plante": ("Capsule_Amenagement", console(1, -.57, -.02, 1.60), .11, .2), "Extincteur": ("Capsule_Amenagement", None, .33, .6),
    "Pierre_Sable_1": ("Capsule_Debris", Vector((1.3, -2.4, -.03)), .05, .4), "Pierre_Sable_2": ("Capsule_Debris", Vector((2.6, -.6, .04)), .05, .4), "Pierre_Sable_3": ("Capsule_Debris", Vector((1.5, .6, .03)), .05, .4),
    # Offrandes : detachees puis retirees, l'autel ne garde que ses coupes.
    "Offrande_1": ("Autel_Offrandes", Vector((3.55, 147.42, 1.)), .04, .4), "Offrande_2": ("Autel_Offrandes", Vector((3.37, 147.24, .97)), .04, .3), "Offrande_3": ("Autel_Offrandes", Vector((3.57, 147.1, .96)), .04, .3),
    "Coupe_1": ("Autel_Offrandes", Vector((3.5, 147.92, .97)), .05, .6), "Coupe_2": ("Autel_Offrandes", Vector((3.5, 146.7, .97)), .05, .5),
}
def morceaux(o):
    """indices des sommets de chaque morceau d'un seul tenant, avec son centre et sa taille"""
    me, p = o.data, list(range(len(o.data.vertices)))
    def f(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for e in me.edges: p[f(e.vertices[0])] = f(e.vertices[1])
    g = {}
    for v in me.vertices: g.setdefault(f(v.index), []).append(v.index)
    for l in g.values():
        c = [o.matrix_world @ me.vertices[i].co for i in l]; a, b = (Vector([k(q[i] for q in c) for i in range(3)]) for k in (min, max)); yield l, (a + b) / 2, (b - a).length
def detacher(o, choix, nom, pivot=None):
    """separe des sommets dans un nouvel objet, dont l'origine est au centre"""
    ici = set(choix); n = o.copy(); n.data = o.data.copy(); n.name = nom; o.users_collection[0].objects.link(n)
    for x, garder in ((o, False), (n, True)):
        bm = bmesh.new(); bm.from_mesh(x.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.index in ici) != garder], context='VERTS'); bm.to_mesh(x.data); bm.free()
    m = n.matrix_world.copy(); c = [m @ v.co for v in n.data.vertices]; q = pivot or (Vector([min(v[i] for v in c) for i in range(3)]) + Vector([max(v[i] for v in c) for i in range(3)])) / 2
    n.data.transform(Matrix.Translation(-q) @ m); n.matrix_world = Matrix.Translation(q); print("DETACHE", nom, len(n.data.polygons), "faces", [round(x, 2) for x in q], "taille", [round(max(v[i] for v in c) - min(v[i] for v in c), 2) for i in range(3)])
if PRE == "S1":
    for nom, (src, c, r, t) in PRISES.items():
        o = bpy.data.objects["S1_" + src]; o.data = o.data.copy(); l = list(morceaux(o))
        if c is None: c = min((x for x in l if .42 < x[2] < .6 and x[1].z < .45 and x[1].x < -1), key=lambda x: x[1].z)[1]      # le corps de l'extincteur
        pris = [i for m, q, d in l if (q - c).length < r and d < t for i in m]
        if pris and "Offrande" in nom: detacher(o, pris, "Retire"); bpy.data.objects.remove(bpy.data.objects["Retire"])
        elif pris: detacher(o, pris, "S1_Prise_" + nom)
        else: print("ABSENT", nom, sorted(((q - c).length, d) for m, q, d in l)[:3])
    for k in (1, 2, 3):      # la fourche tourne avec le miroir, le socle reste
        o = bpy.data.objects[f"S1_Miroir_0{k}_Pied"]; o.data = o.data.copy(); c = o.matrix_world.translation; detacher(o, [i for m, q, d in morceaux(o) if q.z > .6 for i in m], f"S1_Miroir_0{k}_Fourche", c.copy())
    # La tete du colosse suit le joueur : visage, crane et voile, tournes autour du cou.
    o = bpy.data.objects["S1_Colosse"]; o.data = o.data.copy(); detacher(o, [i for m, q, d in morceaux(o) if q.z > 19.5 for i in m], "S1_Colosse_Tete", Vector((0, 174.1, 19.6)))
    for k in (1, 2, 3): bpy.data.objects.remove(bpy.data.objects[f"S1_Faisceau_0{k}"])      # calcules dans Unity, selon les miroirs
    bpy.context.view_layer.update()
# ---- Scenes 2 et 3 : memes principes. nom : (objet d'origine, test sur le centre et la taille d'un morceau)
DETACHES = {
    "S2": {"Tournant_Globe": ("Piece_Fixe_Avant", lambda c, d: (c - Vector((5.55, -.7, .95))).length < .03 and 1.0 < d < 1.3),
           "Prise_Livre": ("Balcon_Details", lambda c, d: abs(c.x + 3.825) < .06 and abs(c.y - 4.07) < .08 and c.z > .912 and d < .6),
           "Coulissant_Livre": ("Piece_Fixe_Avant", lambda c, d: c.x > 6 and -.87 < c.y < -.80 and .7 < c.z < 1.3 and d < .6)},
    "S3": {f"Prise_Cristal_{k + 1}": ("Salle_Fixe", lambda c, d, y=150 - 1.0 + .62 - .25 * i, z=3 + zz: abs(c.y - y) < .06 and abs(c.x - 4.33) < .12 and 0 < c.z - z < .38 and d < .5) for k, (i, zz) in enumerate(((1, .67), (2, .67), (0, 1.21), (4, 1.21)))},
}
for nom, (src, test) in DETACHES.get(PRE, {}).items():
    o = bpy.data.objects[f"{PRE}_{src}"]; o.data = o.data.copy(); pris = [i for m, q, d in morceaux(o) if test(q, d) for i in m]
    if pris: detacher(o, pris, f"{PRE}_{nom}")
    else: print("ABSENT", nom)
bpy.context.view_layer.update()
data = dict(prefixe=PRE, reperes=[], cameras=[], lumieres=[], materiaux=[], objets=[], ciel={})
groupes, porte = {}, {}
dg = bpy.context.evaluated_depsgraph_get()
for o in list(bpy.data.objects):
    m = o.matrix_world.copy(); p = m.translation.copy()
    if not o.users_collection: continue
    if o.type == 'EMPTY': data["reperes"].append(dict(nom=o.name, pos=U(p), avant=U(m.to_3x3() @ Vector((0, 1, 0)))))
    elif o.type == 'CAMERA': data["cameras"].append(dict(nom=o.name, pos=U(p), avant=U(m.to_3x3() @ Vector((0, 0, -1))), haut=U(m.to_3x3() @ Vector((0, 1, 0))), fov=o.data.angle_y * 57.29578, loin=o.data.clip_end))
    elif o.type == 'LIGHT':
        l = o.data
        data["lumieres"].append(dict(nom=o.name, type=l.type, pos=U(p), avant=U(m.to_3x3() @ Vector((0, 0, -1))), haut=U(m.to_3x3() @ Vector((0, 1, 0))), couleur=list(l.color), energie=l.energy * 2 ** getattr(l, "exposure", 0), zone=zone(o),
            angle=getattr(l, "spot_size", 0) * 57.29578, fondu=getattr(l, "spot_blend", 0), taille=[getattr(l, "size", 0), getattr(l, "size_y", 0) if getattr(l, "shape", "") in ("RECTANGLE", "ELLIPSE") else getattr(l, "size", 0)]))
    elif o.type == 'MESH':
        if re.search(r"_Zone_Jeu_", o.name) or (o.hide_render and "Porte_FERMEE" not in o.name):
            print("IGNORE", o.name); continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        mob = bool(MOBILE.search(o.name)); q = p if mob else Vector((0, 0, 0))
        if o.name == "S1_Barque": pts = [m @ v.co for v in me.vertices]; q = Vector([(min(v[i] for v in pts) + max(v[i] for v in pts)) / 2 for i in range(3)])      # elle roule autour de son centre
        if "_Porte_" in o.name:     # une seule porte dans Unity : fermee, puis animee jusqu'a la pose ejectee
            pts = [m @ v.co for v in me.vertices]; porte[o.name] = pts
            if "Ejectee" in o.name: continue
            q = sum(pts, Vector()) / len(pts)
        me.transform(R @ Matrix.Translation(-q) @ m)
        if m.determinant() < 0: me.flip_normals()
        uv = me.uv_layers.active or (me.uv_layers.new(name="UVMap"))
        uv.name = "UVMap"
        for a in [a.name for a in me.color_attributes if a.name != "Col"]: me.color_attributes.remove(me.color_attributes[a])
        cle = o.name if mob or PRE != "S1" else o.users_collection[0].name + "_Fusion"
        # Les rais n'ont pas de matiere : a part, sinon ils bloqueraient la lumiere precalculee.
        if PRE == "S1" and not mob and all(x.material and "Rai_" in x.material.name for x in o.material_slots): cle += "_Rai"
        elif any(x.material and "Rai_" in x.material.name for x in o.material_slots) and len(o.material_slots) > 1: print("RAI MELANGE", o.name)
        groupes.setdefault(cle, []).append((me, q, zone(o), mob, m))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
if len(porte) == 2:     # transformation rigide (Kabsch) entre porte fermee et porte ejectee
    import numpy as np
    A, B = (np.array([[v.x, v.z, v.y] for v in next(x for n, x in porte.items() if k in n)]) for k in ("FERMEE", "Ejectee"))
    ca, cb = A.mean(0), B.mean(0); u, _, vt = np.linalg.svd((A - ca).T @ (B - cb)); d = np.sign(np.linalg.det(vt.T @ u.T)); rot = vt.T @ np.diag([1, 1, d]) @ u.T
    print("PORTE ecart max", np.abs((A - ca) @ rot.T + cb - B).max())
    data["porte"] = dict(pos=cb.tolist(), avant=rot[:, 2].tolist(), haut=rot[:, 1].tolist())
racine = bpy.context.scene.collection
for nom, g in groupes.items():
    obs = []
    for me, *_ in g:
        o = bpy.data.objects.new(nom, me); racine.objects.link(o); obs.append(o)
    if len(obs) > 1:
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs: o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join()
    o = obs[0]; o.name = nom; o.location = R @ g[0][1]
    n = Vector((g[0][4].to_3x3() @ Vector((0, 0, 1)))).normalized()
    o.data.calc_loop_triangles()
    pts = [R.inverted() @ o.matrix_basis @ v.co for v in o.data.vertices]
    data["objets"].append(dict(nom=nom, zone=g[0][2], mobile=g[0][3], pivot=U(g[0][1]), axe=U(n), avant=U((g[0][4].to_3x3() @ Vector((0, 1, 0))).normalized()), tris=len(o.data.loop_triangles), mats=[s.material.name if s.material else "" for s in o.material_slots],
        min=U([min(p[i] for p in pts) for i in range(3)]), max=U([max(p[i] for p in pts) for i in range(3)])))

def image(sock):
    """premiere image en amont d'une entree"""
    pile = [l.from_node for l in sock.links]
    while pile:
        n = pile.pop(0)
        if n.type == 'TEX_IMAGE' and n.image: return os.path.basename(bpy.path.abspath(n.image.filepath))
        pile += [l.from_node for i in n.inputs for l in i.links]
    return ""
def amont(sock, t):
    pile = [l.from_node for l in sock.links]
    while pile:
        n = pile.pop(0)
        if n.type == t: return n
        pile += [l.from_node for i in n.inputs for l in i.links]
for m in bpy.data.materials:
    if not m.node_tree: continue
    d = dict(nom=m.name, methode=m.surface_render_method, base="", normale="", emission="", alpha="", rugosite=.9, metal=0., relief=0., force=0., couleurBase=[1, 1, 1], couleurEmission=[1, 1, 1], teinte=False, teinteEmission=False, opacite=1., culling=m.use_backface_culling)
    p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if p:
        I = p.inputs; d.update(base=image(I['Base Color']), normale=image(I['Normal']), emission=image(I['Emission Color']), alpha=image(I['Alpha']), rugosite=I['Roughness'].default_value, metal=I['Metallic'].default_value, force=I['Emission Strength'].default_value, opacite=I['Alpha'].default_value,
            couleurBase=list(I['Base Color'].default_value)[:3], couleurEmission=list(I['Emission Color'].default_value)[:3], teinte=bool(amont(I['Base Color'], 'VERTEX_COLOR')), teinteEmission=bool(amont(I['Emission Color'], 'VERTEX_COLOR')))
        d["alphaLie"] = [l.from_node.type for l in I['Alpha'].links]; d["forceLiee"] = [l.from_node.type for l in I['Emission Strength'].links]
        q = amont(I['Normal'], 'NORMAL_MAP'); d["relief"] = q.inputs['Strength'].default_value if q else 0
    else:
        e = next((n for n in m.node_tree.nodes if n.type == 'EMISSION'), None)
        if e: d.update(force=e.inputs[1].default_value, couleurEmission=list(e.inputs[0].default_value)[:3], rai=True)
    d["echelles"] = [[round(x, 3) for x in n.inputs['Scale'].default_value] for n in m.node_tree.nodes if n.type == 'MAPPING']
    data["materiaux"].append(d)
w = bpy.context.scene.world
data["ciel"] = dict(image=next((os.path.basename(bpy.path.abspath(n.image.filepath)) for n in w.node_tree.nodes if n.type == 'TEX_ENVIRONMENT' and n.image), ""),
    fonds=[dict(couleur=list(n.inputs[0].default_value)[:3], force=n.inputs[1].default_value, image=bool(n.inputs[0].links)) for n in w.node_tree.nodes if n.type == 'BACKGROUND'],
    rotation=[list(n.inputs['Rotation'].default_value) for n in w.node_tree.nodes if n.type == 'MAPPING'], vue=bpy.context.scene.view_settings.view_transform, exposition=bpy.context.scene.view_settings.exposure)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, PRE + ".fbx"), use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', bake_space_transform=True, axis_forward='-Z', axis_up='Y',
    mesh_smooth_type='OFF', use_mesh_modifiers=False, colors_type='SRGB', prioritize_active_color=True, bake_anim=False, path_mode='STRIP', add_leaf_bones=False)
json.dump(data, open(os.path.join(OUT, PRE + ".json"), "w"), indent=1)
print("EXPORT", PRE, len(data["objets"]), "objets", sum(o["tris"] for o in data["objets"]), "tris")
