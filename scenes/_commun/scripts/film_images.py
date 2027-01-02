# Photo et fiche du film du crash, en gros plan. blender -b --factory-startup -P film_images.py -- dossier ; puis python3 film_images.py dossier
import sys, os, math, random
DOS = os.path.abspath(sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else sys.argv[1])
try: import bpy
except ImportError: bpy = None
if bpy:      # la maison au bord du lac, une fenetre allumee
    from mathutils import Vector, noise
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; g = random.Random(3)
    def mat(n, c, r=.9, e=0, me=0):
        m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = r; p.inputs['Metallic'].default_value = me; p.inputs['Emission Color'].default_value = (*c, 1); p.inputs['Emission Strength'].default_value = e; return m
    def mesh(n, v, f, m, lisse=False):
        me = bpy.data.meshes.new(n); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new(n, me); s.collection.objects.link(o); [setattr(p, "use_smooth", lisse) for p in me.polygons]; return o
    def sol(x, y): d = y - 6 + 3.5 * math.sin(x * .11) - x * .25; return max(-1, min(3.2, -.25 * d + .5)) + .35 * noise.noise(Vector((x * .3, y * .3, 0)))
    def grille(n, x0, x1, y0, y1, k, f, m): mesh(n, [(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * j / k, f(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * j / k)) for j in range(k + 1) for i in range(k + 1)], [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(k) for i in range(k)], m, True)
    grille("rive", -40, 40, -26, 30, 150, sol, mat("herbe", (.07, .085, .035))); mesh("lac", [(-900, -30, 0), (900, -30, 0), (900, 900, 0), (-900, 900, 0)], [(0, 1, 2, 3)], mat("eau", (.02, .035, .05), .09))
    def mont(k, y, h, c): grille(f"mont{k}", -900, 900, y, y + 260, 160, lambda X, Y: h * (.25 + 1.3 * abs(noise.fractal(Vector((X / 260, Y / 260, k)), 1., 2.1, 5))) * math.sin(min(1, max(0, (Y - y) / 260)) * math.pi) - 4, mat(f"mont{k}", c))
    mont(1, 420, 120, (.05, .06, .08)); mont(2, 760, 260, (.13, .15, .20))
    x, y = -4.2, -1; z = sol(x, y) - .25; mu = mat("mur", (.34, .28, .22)); to = mat("toit", (.10, .055, .045)); w, d, h, t = 2.1, 1.6, 2.1, 1.5
    mesh("murs", [(x + a * w, y + b * d, z + c) for a, b, c in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0), (-1, -1, h), (1, -1, h), (1, 1, h), (-1, 1, h), (-1, 0, h + t), (1, 0, h + t))], [(0, 1, 5, 4), (1, 2, 6, 9, 5), (2, 3, 7, 6), (3, 0, 4, 8, 7)], mu)
    mesh("toit", [(x + a * (w + .3), y + b, z + c) for a, b, c in ((-1, -d - .4, h - .3), (1, -d - .4, h - .3), (1, 0, h + t + .08), (-1, 0, h + t + .08), (-1, d + .4, h - .3), (1, d + .4, h - .3))], [(0, 1, 2, 3), (3, 2, 5, 4)], to)
    for i, (a, b, c, e, m) in enumerate(((-1.2, -.35, .85, 1.55, mat("fenetre", (1., .55, .20), .5, 1.6)), (.35, 1.05, .1, 1.75, mat("porte", (.05, .035, .03))))): mesh(f"b{i}", [(x + a, y - d - .02, z + c), (x + b, y - d - .02, z + c), (x + b, y - d - .02, z + e), (x + a, y - d - .02, z + e)], [(0, 1, 2, 3)], m)
    bois = mat("bois", (.10, .075, .055))
    for i in range(9): X = 3 + i * .1; Y = 6 + i * 1.; mesh(f"pl{i}", [(X - .7, Y, .45), (X + .7, Y, .45), (X + .7, Y + .85, .45), (X - .7, Y + .85, .45), (X - .7, Y, .33), (X + .7, Y, .33)], [(0, 1, 2, 3), (4, 5, 1, 0)], bois)      # ponton
    sap = mat("sapin", (.022, .038, .024))
    for i in range(70):
        X = g.choice((-1, 1)) * g.uniform(8.5, 34); Y = g.uniform(-9, 5); Z = sol(X, Y) - .2; H = g.uniform(4, 9)
        if Z < .1: continue
        for k in range(5): r = H * .2 * (1 - k * .17); mesh("s", [(X + r * math.cos(q * .698) * g.uniform(.8, 1.15), Y + r * math.sin(q * .698) * g.uniform(.8, 1.15), Z + H * (.1 + k * .17)) for q in range(9)] + [(X, Y, Z + H * (.42 + k * .17))], [(q, (q + 1) % 9, 9) for q in range(9)], sap)
    W = bpy.data.worlds.new("c"); s.world = W; W.use_nodes = True; N, L = W.node_tree.nodes, W.node_tree.links; b = N["Background"]; c = N.new('ShaderNodeTexCoord'); X = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB'); L.new(c.outputs['Generated'], X.inputs[0]); L.new(X.outputs[2], r.inputs[0]); L.new(r.outputs[0], b.inputs[0]); e = r.color_ramp.elements; e[0].color = (.95, .48, .24, 1); e[1].position = .5; e[1].color = (.10, .16, .30, 1); q = e.new(.14); q.color = (.62, .42, .38, 1); b.inputs[1].default_value = .8
    l = bpy.data.objects.new("sol", bpy.data.lights.new("sol", 'SUN')); l.data.energy = 1.6; l.data.color = (1., .6, .35); l.rotation_euler = (1.25, 0, -.9); s.collection.objects.link(l)
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); c.data.lens = 42; c.data.clip_end = 5000; c.location = (2.2, -21, 7.4); c.rotation_euler = (Vector((-1., 0, 4.9)) - c.location).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(c); s.camera = c
    s.render.engine = 'BLENDER_EEVEE'; s.eevee.use_raytracing = True; s.eevee.taa_render_samples = 48; s.render.resolution_x, s.render.resolution_y = 1000, 830; s.view_settings.view_transform = 'AgX'; s.render.image_settings.file_format = 'PNG'; s.render.filepath = os.path.join(DOS, "paysage.png"); bpy.ops.render.render(write_still=True); sys.exit(0)
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
r = np.random.default_rng(4); FS = "/System/Library/Fonts/Supplemental/"
def grain(im, k): a = np.asarray(im).astype(float) + r.normal(0, k, (im.height, im.width, 1)); return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def taches(n, k):
    a = sum(np.asarray(Image.fromarray(r.random((q, q)).astype(np.float32)).resize((n, n), Image.BICUBIC)) * (4 / q) ** .6 for q in (4, 9, 22, 60, 180)); a = (a - a.min()) / np.ptp(a); return 1 - k * a[..., None]
n = 1024; p = Image.new("RGB", (n, n), (232, 226, 210)); ph = Image.open(os.path.join(DOS, "paysage.png")).convert("RGB").resize((908, 754)); a = np.asarray(ph).astype(float) * np.array([1.42, 1.30, 1.18]) + np.array([14, 11, 12]); p.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)), (58, 58))
q = Image.new("L", (900, 200)); ImageDraw.Draw(q).text((450, 100), "à bientôt", font=ImageFont.truetype(FS + "Bradley Hand Bold.ttf", 104), fill=225, anchor="mm"); q = q.rotate(2.5, Image.BICUBIC); p.paste((38, 40, 66), (90, 812), q)
p = Image.fromarray((np.asarray(p) * taches(n, .20)).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(p, "RGBA"); d.line([(0, 905), (70, 935), (128, 1024)], fill=(120, 108, 92, 150), width=3); d.line([(3, 902), (73, 932), (131, 1021)], fill=(250, 246, 236, 120), width=3); grain(p, 5).save(os.path.join(DOS, "Film_Photo.png"))
W, H = 1160, 1320; p = Image.new("RGB", (W, H), (214, 205, 184)); d = ImageDraw.Draw(p); T = lambda k, b=False: ImageFont.truetype(FS + ("Courier New Bold.ttf" if b else "Courier New.ttf"), k); no = (44, 40, 38)
d.text((90, 90), "AVANT DÉPART", font=T(82, True), fill=(120, 40, 26)); d.line([(90, 196), (1070, 196)], fill=no, width=4)
for k, t in enumerate(("sas fermé", "air", "siège bloqué", "cap", "année", "retour")):
    y = 290 + k * 158; d.rectangle([96, y - 34, 164, y + 34], outline=no, width=5); d.text((226, y), t, font=T(74, True), fill=no, anchor="lm"); d.line([(226, y + 58), (1070, y + 58)], fill=(150, 140, 122), width=2)
    if k < 5: P = [(92 + r.integers(-8, 8), y - 6), (124 + r.integers(-6, 6), y + 28), (196 + r.integers(-10, 22), y - 66 + r.integers(-10, 10))]; [d.line([(a + o, b) for a, b in P], fill=(32, 48, 104), width=7, joint="curve") for o in (0, 2)]
im = np.asarray(p.filter(ImageFilter.GaussianBlur(.8))).astype(float) * np.asarray(Image.fromarray((taches(1320, .30)[..., 0] * 255).astype(np.uint8)).crop((0, 0, W, H)))[..., None] / 255.; yy, xx = np.mgrid[0:H, 0:W]; im = im * (1 - .10 * np.exp(-((yy - 655) / 5.) ** 2) - .22 * np.exp(-((np.hypot(xx - 905, yy - 330) - 150) / 7.) ** 2))[..., None]      # pli, trace de tasse
grain(Image.fromarray(im.clip(0, 255).astype(np.uint8)), 6).save(os.path.join(DOS, "Film_Fiche.png"))
