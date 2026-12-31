# Captures des cameras de jeu. blender -b scene.blend -P captures.py -- dossier [largeur] [filtre,filtre]
import bpy, sys, os
def montrer(l):      # certaines collections sont masquees dans la vue de travail : sans cela l'interieur du temple sort vide
    l.exclude = False; l.hide_viewport = False
    for k in l.children: montrer(k)
montrer(bpy.context.view_layer.layer_collection); bpy.context.view_layer.update()
a = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; w = int(a[1]) if len(a) > 1 else 1280; flt = a[2].split(",") if len(a) > 2 else None
sc.render.resolution_x = w; sc.render.resolution_y = w * 9 // 16; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
if w < 1000: sc.eevee.taa_render_samples = 8      # apercu rapide
os.makedirs(a[0], exist_ok=True)
for m in list(sc.timeline_markers):
    if flt and not any(("Cam_" + f + "_") in m.camera.name for f in flt): continue
    sc.frame_set(m.frame); sc.camera = m.camera; sc.render.filepath = os.path.join(a[0], m.camera.name + ".jpg"); bpy.ops.render.render(write_still=True)
