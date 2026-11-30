# Render satu potong (chunk) dari video 62 detik.
# Dipakai GitHub Actions (workflow "Render Video 62s" + VO) dengan
# strategi matrix: 8 job paralel, masing-masing ~233 frame.
# Chunk ditentukan env var CHUNK (1..8):
#   1 -> 1-233, 2 -> 234-466, 3 -> 467-699, 4 -> 700-932,
#   5 -> 933-1165, 6 -> 1166-1398, 7 -> 1399-1631, 8 -> 1632-1860
# Satu chunk ~233 frame x ~21-45 detik = ~1,5-3 jam, aman di bawah batas
# 360 menit per job GitHub (pelajaran dari run 62s pertama: chunk 465 frame
# memakan 5 jam 48 menit — terlalu dekat dengan batas 6 jam).
import os
import bpy

CHUNK = int(os.environ.get("CHUNK", "1"))
RANGES = {1: (1, 233), 2: (234, 466), 3: (467, 699), 4: (700, 932),
          5: (933, 1165), 6: (1166, 1398), 7: (1399, 1631), 8: (1632, 1860)}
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
