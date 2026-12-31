# Immeubles du fond en images plates : chaque immeuble 3D est photographie une fois, puis remplace par sa silhouette decoupee.
# La silhouette est en geometrie opaque (quelques triangles) : pas de transparence, donc pas de surcout sur le casque.
# Un seul atlas, un seul materiau, un seul draw call. Appele par scene2.py ; l'atlas est refait a chaque construction.
import bpy, math, os
import numpy as np
from mathutils import Vector
from lib import Part, TEX
PAD = 4

def profile(o, u):
    """demi-contour de l'immeuble vu de face : liste de trapezes (z0, z1, gauche0, droite0, gauche1, droite1)"""
    V = [(o.matrix_world @ v.co) for v in o.data.vertices]; P = [(v.dot(u), v.z) for v in V]; E = [(P[a], P[b]) for a, b in (e.vertices for e in o.data.edges)]
    zs = sorted({round(p[1], 2) for p in P}); out = []
    def span(z):
        X = []
        for (a, za), (b, zb) in E:
            if za > zb: a, za, b, zb = b, zb, a, za
            if za - 1e-4 <= z <= zb + 1e-4: X.append(a if zb - za < 1e-6 else a + (b - a) * (z - za) / (zb - za))
        return (min(X), max(X)) if X else None
    for z0, z1 in zip(zs, zs[1:]):
        if z1 - z0 < .05: continue
        a, b = span(z0 + .02), span(z1 - .02)
        if a and b: out.append([z0, z1, *a, *b])
    i = 0
    while i + 1 < len(out):      # regroupe les bandes presque alignees (corniches)
        a, b = out[i], out[i + 1]; w = lambda t: max(abs(a[4 + t] - a[2 + t]), abs(b[4 + t] - b[2 + t]), abs(a[4 + t] - b[2 + t]))
        if max(w(0), w(1)) < .75: out[i] = [a[0], b[1], min(a[2], b[2]), max(a[3], b[3]), min(a[4], b[4]), max(a[5], b[5])]; del out[i + 1]
        else: i += 1
    return out

def pack(sz, W, H):
    """rangement par etageres ; None si cela ne tient pas"""
    pos = [None] * len(sz); x = y = h = 0
    for i in sorted(range(len(sz)), key=lambda i: -sz[i][1]):
        w, k = sz[i][0] + 2 * PAD, sz[i][1] + 2 * PAD
        if x + w > W: x = 0; y += h; h = 0
        if y + k > H or w > W: return None
        pos[i] = (x + PAD, y + PAD); x += w; h = max(h, k)
    return pos

def flatten(S, L, col, eyes, W=2048, H=2048):
    """L : objets temporaires (un par immeuble) ; eyes : points de vue du joueur"""
    sc = S.sc; bpy.context.view_layer.update(); I = []
    for o in L:
        V = [o.matrix_world @ v.co for v in o.data.vertices]; c = sum(V, Vector()) / len(V); d = Vector()
        for e in eyes: q = e - c; q.z = 0; d += q.normalized()
        d.normalize(); u = Vector((-d.y, d.x, 0)); us = [v.dot(u) for v in V]; zs = [v.z for v in V]
        I.append(dict(o=o, d=d, u=u, k=c.dot(d), u0=min(us), u1=max(us), z0=min(zs), z1=max(zs), px=1 / min((e - c).length for e in eyes)))
    lo, hi = 10., 4000.
    for _ in range(24):      # la plus grande densite qui tient dans l'atlas
        m = (lo + hi) / 2; z = [(max(4, round((i['u1'] - i['u0']) * i['px'] * m)), max(4, round((i['z1'] - i['z0']) * i['px'] * m))) for i in I]
        if pack(z, W, H): lo, best = m, (z, pack(z, W, H))
        else: hi = m
    size, pos = best; atlas = np.zeros((H, W, 4), np.float32); atlas[..., :3] = (.45, .36, .36)
    # prise de vue : tout le reste est masque, eclairage de la scene conserve
    keep = [(o, o.hide_render) for o in sc.objects if o.type == 'MESH']
    for o, _ in keep: o.hide_render = True
    cd = bpy.data.cameras.new("Prise_De_Vue"); cd.type = 'ORTHO'; cd.clip_end = 2000; cam = bpy.data.objects.new("Prise_De_Vue", cd); sc.collection.objects.link(cam)
    r = sc.render; old = (sc.camera, r.resolution_x, r.resolution_y, r.film_transparent, sc.eevee.taa_render_samples, r.filepath, sc.eevee.use_raytracing); f = os.path.join(bpy.app.tempdir, "plat.png")
    mk = [(m, m.camera) for m in sc.timeline_markers]      # les marqueurs imposeraient leur camera
    for m, _ in mk: m.camera = None
    sc.camera = cam; r.film_transparent = True; sc.eevee.taa_render_samples = 8; sc.eevee.use_raytracing = False; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = f
    for i, (w, h), (x, y) in zip(I, size, pos):
        i['o'].hide_render = False; mw, mh = i['u1'] - i['u0'], i['z1'] - i['z0']; c = i['u'] * ((i['u0'] + i['u1']) / 2) + i['d'] * (i['k'] + 400); cam.location = (c.x, c.y, (i['z0'] + i['z1']) / 2); cam.rotation_euler = (-i['d']).to_track_quat('-Z', 'Y').to_euler()
        r.resolution_x, r.resolution_y = w, h; pa = (mw / w) / (mh / h); r.pixel_aspect_x = 1; r.pixel_aspect_y = 1; cd.ortho_scale = max(mw, mh); bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(f, check_existing=False); A = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(A); A = A.reshape(h, w, 4); bpy.data.images.remove(im); i['o'].hide_render = True
        A = np.pad(A, ((PAD, PAD), (PAD, PAD), (0, 0))); ok = A[..., 3] > .95      # etale les bords : aucun lisere au mipmap
        for _ in range(400):
            if ok.all(): break
            for ax, s in ((1, 1), (1, -1), (0, 1), (0, -1)): q = np.roll(ok, s, ax) & ~ok; A[q] = np.roll(A, s, ax)[q]; ok |= q
        A[..., 3] = 1; atlas[y - PAD:y + h + PAD, x - PAD:x + w + PAD] = A
    out = bpy.data.images.new("S2_Immeubles", W, H); out.pixels.foreach_set(atlas.ravel()); out.filepath_raw = os.path.join(TEX, "S2_Immeubles.png"); out.file_format = 'PNG'; out.save(); bpy.data.images.remove(out)
    sc.camera, r.resolution_x, r.resolution_y, r.film_transparent, sc.eevee.taa_render_samples, r.filepath, sc.eevee.use_raytracing = old; r.image_settings.color_mode = 'RGB'
    for m, q in mk: m.camera = q
    for o, h in keep: o.hide_render = h
    bpy.data.objects.remove(cam)
    m = S.mat("Immeubles_Plats", emis="S2_Immeubles.png", rough=1.); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
    p = Part(S, "Immeubles_Plats", col)
    for i, (w, h), (x, y) in zip(I, size, pos):
        at = lambda a, z: i['u'] * a + i['d'] * i['k'] + Vector((0, 0, z)); uv = lambda a, z: ((x + (a - i['u0']) / (i['u1'] - i['u0']) * w) / W, (y + (z - i['z0']) / (i['z1'] - i['z0']) * h) / H)
        for z0, z1, a0, b0, a1, b1 in profile(i['o'], i['u']):
            q = [(a0, z0), (b0, z0), (b1, z1), (a1, z1)]; q = q[:3] if b1 - a1 < .05 else q; p.add([at(*t) for t in q], [tuple(range(len(q)))], (0, 0, 0), "Immeubles_Plats", None, [[uv(*t) for t in q]], keep=True)
    for i in I: me = i['o'].data; bpy.data.objects.remove(i['o']); bpy.data.meshes.remove(me)
    o = p.done(False); o.visible_shadow = False; print("PLATS", len(I), "immeubles,", len(o.data.polygons), "faces, densite %.0f px/rad" % lo); return o
