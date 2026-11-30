# Render 300 frame penuh (10 detik @ 30fps, vertikal 1080x1920)
# untuk scene Otak dan Magical Thinking.
# Dipakai GitHub Actions (workflow "Render Video 10s").
# PERHATIAN: estimasi waktu render penuh dihitung dari waktu per-frame
# pada preview 5 frame. Jika estimasi melebihi 360 menit, pecah render
# jadi beberapa job sebelum menjalankan workflow ini.
import os
import bpy

D = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(D, "frames")
os.makedirs(FR, exist_ok=True)

# Buka scene yang sudah dibangun (Cycles CPU). Tanpa ini Blender memakai
# scene default (EEVEE) yang gagal di GitHub tanpa GPU.
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, "scene.blend"))

S = bpy.context.scene
S.frame_start = 1
S.frame_end = 300
S.render.filepath = os.path.join(FR, "frame_")
S.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(animation=True)
print("Render 300 frame selesai.")
