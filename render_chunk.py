# Render satu potong (chunk) dari video 62 detik.
# Dipakai GitHub Actions (workflow "Render Video 62s" + VO) dengan
# strategi matrix: 4 job paralel, masing-masing 465 frame.
# Chunk ditentukan env var CHUNK (1..4):
#   1 -> frame 1-465, 2 -> 466-930, 3 -> 931-1395, 4 -> 1396-1860
# Satu chunk ~465 frame x ~21 detik = ~2,7 jam, aman di bawah batas
# 360 menit per job GitHub. Render penuh 1860 frame dalam satu job
# butuh ~11 jam — TIDAK mungkin, makanya dipecah.
import os
import bpy

CHUNK = int(os.environ.get("CHUNK", "1"))
RANGES = {1: (1, 465), 2: (466, 930), 3: (931, 1395), 4: (1396, 1860)}
FS, FE = RANGES[CHUNK]

D = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(D, "frames")
os.makedirs(FR, exist_ok=True)

# Buka scene yang sudah dibangun (Cycles CPU). Tanpa ini Blender memakai
# scene default (EEVEE) yang gagal di GitHub tanpa GPU.
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, "scene.blend"))

S = bpy.context.scene
S.frame_start = FS
S.frame_end = FE
S.render.filepath = os.path.join(FR, "frame_")
S.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(animation=True)
print(f"Render chunk {CHUNK} frame {FS}-{FE} selesai.")
