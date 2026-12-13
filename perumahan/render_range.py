# Render rentang frame perumahan Blok C dari perumahan.blend (ter-pack mandiri).
# Pakai: blender -b perumahan.blend --python render_range.py -- START END RES_X RES_Y SAMPLES OUTDIR
# Contoh: blender -b perumahan.blend --python render_range.py -- 1 100 720 1280 16 /tmp/frames
import bpy
import os
import sys
import time

argv = sys.argv[sys.argv.index("--") + 1:]
start, end = int(argv[0]), int(argv[1])
res_x, res_y, samples = int(argv[2]), int(argv[3]), int(argv[4])
outdir = argv[5]
os.makedirs(outdir, exist_ok=True)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = samples
scene.cycles.use_denoising = True
scene.cycles.device = "CPU"
scene.render.resolution_x = res_x
scene.render.resolution_y = res_y
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.join(outdir, "f_")
scene.frame_start = start
scene.frame_end = end

print(f"[PERUMAHAN] render frame {start}-{end} {res_x}x{res_y} {samples} sampel -> {outdir}", flush=True)
t0 = time.time()
bpy.ops.render.render(animation=True)
dt = time.time() - t0
n = end - start + 1
print(f"[PERUMAHAN] selesai {n} frame dalam {dt:.1f}s = {dt / n:.1f}s/frame", flush=True)
