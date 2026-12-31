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
MOBILE = re.compile(r"Bouton_Ejection|Porte_|Ecran_\d|Passant_|Geste_|Vaisseau_|Planetaire_Orbite|Anneau_Passage|Ames_|Flottant_|Miroir")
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
