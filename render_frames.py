# Render 5 frame preview untuk scene Otak dan Magical Thinking.
# Dipakai GitHub Actions (workflow "Render 3D") dan bisa juga lokal.
# Frame: 1, 75, 150, 225, 300 — mewakili orbit kamera -16 ke +16 derajat.
import os
import bpy

D = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(D, "frames")
os.makedirs(FR, exist_ok=True)

# Buka scene yang sudah dibangun (Cycles CPU). Tanpa ini Blender memakai
# scene default (EEVEE) yang gagal di GitHub tanpa GPU.
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, "scene.blend"))

S = bpy.context.scene
for f in (1, 75, 150, 225, 300):
    S.frame_set(f)
    S.render.filepath = os.path.join(FR, f"frame_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"Frame {f} selesai")

print("Preview 5 frame selesai.")
