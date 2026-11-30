# Scene 3D: Otak dan Magical Thinking
# Tema: gelap, dramatis, realistis. BUKAN kartun, BUKAN cozy.
# Otak merah muda di atas pedestal batu, awan badai di atas, gelembung pikiran
# berisi sosok bayangan, petir merah, gauge stres. Kamera orbit pelan.
# Dibuat baru dari nol (bukan adaptasi scene lama).
import bpy, math, os
from mathutils import Vector

# ---------- bersih ----------
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for b in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights, bpy.data.materials, bpy.data.textures):
    pass

# ---------- material ----------
def bahan(nama, warna, kasar=0.5, metal=0.0, emisi=None, ek=0.0):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*warna, 1.0)
    bs.inputs["Roughness"].default_value = kasar
    bs.inputs["Metallic"].default_value = metal
    if emisi is not None:
        bs.inputs["Emission Color"].default_value = (*emisi, 1.0)
        bs.inputs["Emission Strength"].default_value = ek
    return m

MAT_OTAK   = bahan("Otak",   (0.85, 0.45, 0.50), 0.35)
MAT_BATANG = bahan("Batang", (0.70, 0.32, 0.36), 0.45)
MAT_BATU   = bahan("Batu",   (0.32, 0.32, 0.35), 0.85)
MAT_LANTAI = bahan("Lantai", (0.05, 0.05, 0.06), 0.90)
MAT_AWAN   = bahan("Awan",   (0.07, 0.07, 0.10), 0.95)
MAT_PANAH  = bahan("Panah",  (1.00, 0.55, 0.15), 0.40, 0.0, (1.0, 0.45, 0.10), 2.0)
MAT_BUBLE  = bahan("Buble",  (0.95, 0.95, 0.92), 0.30, 0.0, (0.9, 0.9, 0.85), 0.6)
MAT_BAYANG = bahan("Bayang", (0.03, 0.03, 0.05), 0.60)
MAT_MATA   = bahan("Mata",   (1.00, 1.00, 1.00), 0.20, 0.0, (1.0, 1.0, 1.0), 5.0)
MAT_PETIR  = bahan("Petir",  (0.50, 0.02, 0.02), 0.30, 0.0, (1.0, 0.05, 0.05), 8.0)
MAT_GAUGE  = bahan("Gauge",  (0.10, 0.10, 0.11), 0.50, 0.6)
MAT_MERAH  = bahan("Merah",  (0.85, 0.10, 0.08), 0.35, 0.0, (0.8, 0.05, 0.05), 2.5)
MAT_PUTIH  = bahan("Putih",  (0.92, 0.92, 0.90), 0.40)

def kotak(nama, lokasi, ukuran, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=lokasi, rotation=rot)
    o = bpy.context.active_object; o.name = nama
    o.dimensions = ukuran
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    return o

def bola(nama, lokasi, radius, mat, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=radius, location=lokasi)
    o = bpy.context.active_object; o.name = nama
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    return o

def silinder(nama, lokasi, r1, r2, dalam, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r1, radius2=r2, depth=dalam, location=lokasi, rotation=rot)
    o = bpy.context.active_object; o.name = nama
    o.data.materials.append(mat)
    return o

# ---------- lantai ----------
kotak("Lantai", (0, 0, -0.05), (16, 16, 0.1), MAT_LANTAI)

# ---------- pedestal batu ----------
kotak("Pedestal", (0, 0, 0.6), (2.4, 1.4, 1.2), MAT_BATU)
kotak("PedestalAtas", (0, 0, 1.25), (2.6, 1.6, 0.12), MAT_BATU)

# ---------- otak (bola + subdivision + displacement lipatan) ----------
otak = bola("Otak", (0, 0, 2.7), 1.15, MAT_OTAK, scale=(1.25, 0.95, 0.85))
bpy.ops.object.shade_smooth()
sub = otak.modifiers.new("Halus", type='SUBSURF')
sub.subdivision_type = 'CATMULL_CLARK'; sub.levels = 2; sub.render_levels = 2
tex = bpy.data.textures.new("LipatanOtak", type='CLOUDS')
tex.noise_scale = 0.30; tex.noise_depth = 2
mod = otak.modifiers.new("Lipatan", type='DISPLACE')
mod.texture = tex; mod.strength = 0.08; mod.mid_level = 0.5
mod.texture_coords = 'LOCAL'
# batang otak
silinder("BatangOtak", (0, 0, 1.55), 0.28, 0.20, 0.9, MAT_BATANG)

# ---------- awan badai (gumpalan bola gelap) ----------
for i, (x, y, z, r) in enumerate([
    (-0.9, -0.2, 4.9, 0.62), (-0.3, -0.35, 5.15, 0.75), (0.4, -0.25, 5.05, 0.70),
    (1.0, -0.15, 4.85, 0.55), (-0.6, 0.15, 4.75, 0.55), (0.1, 0.1, 4.8, 0.60)]):
    bola(f"Awan{i}", (x, y, z, ), r, MAT_AWAN)

# panah oranye ke bawah (kerucut terbalik)
for i, x in enumerate([-0.7, 0.0, 0.7]):
    silinder(f"Panah{i}", (x, -0.25, 4.25), 0.16, 0.0, 0.55, MAT_PANAH, rot=(math.pi, 0, 0))

# ---------- gelembung pikiran + sosok bayangan ----------
# Sosok bayangan ditempel di permukaan DEPAN gelembung (sisi kamera, y negatif)
# agar tidak tersembunyi di dalam bola putih.
bola("BubleBesar", (1.5, -0.7, 4.3), 0.58, MAT_BUBLE)
bola("BubleKecil1", (1.1, -0.5, 3.75), 0.26, MAT_BUBLE)
bola("BubleKecil2", (0.75, -0.4, 3.35), 0.15, MAT_BUBLE)
bay = bola("Bayangan", (1.5, -1.22, 4.3), 0.30, MAT_BAYANG)
bay.scale = (1.0, 0.4, 1.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bola("MataKiri", (1.34, -1.38, 4.42), 0.06, MAT_MATA)
bola("MataKanan", (1.66, -1.38, 4.42), 0.06, MAT_MATA)

# ---------- petir merah (kurva zigzag) ----------
cu = bpy.data.curves.new("PetirKurva", type='CURVE')
cu.dimensions = '3D'; cu.bevel_depth = 0.05; cu.bevel_resolution = 2
sp = cu.splines.new('POLY')
pts = [(1.3, 0.0, 3.7), (1.6, 0.0, 3.3), (1.3, 0.0, 2.9), (1.65, 0.0, 2.5), (1.35, 0.0, 2.1), (1.6, 0.0, 1.7)]
sp.points.add(len(pts) - 1)
for p, co in zip(sp.points, pts):
    p.co = (*co, 1.0)
ob = bpy.data.objects.new("Petir", cu)
bpy.context.collection.objects.link(ob)
ob.data.materials.append(MAT_PETIR)

# ---------- gauge stres ----------
kotak("GaugeBingkai", (-1.4, 0.0, 1.0), (0.38, 0.16, 1.5), MAT_GAUGE)
kotak("GaugeIsi", (-1.4, -0.02, 0.85), (0.24, 0.18, 1.05), MAT_MERAH)
bola("GaugeBola", (-1.4, 0.0, 0.30), 0.19, MAT_MERAH)
# teks STRES
tc = bpy.data.curves.new("TeksStres", type='FONT')
tc.body = "STRES"; tc.align_x = 'CENTER'; tc.align_y = 'CENTER'
tc.size = 0.32; tc.extrude = 0.03
to = bpy.data.objects.new("TeksStres", tc)
bpy.context.collection.objects.link(to)
to.location = (-1.4, -0.85, 0.32); to.rotation_euler = (math.pi / 2, 0, 0)
to.data.materials.append(MAT_PUTIH)

# ---------- dunia & cahaya ----------
w = bpy.data.worlds["World"]
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.03, 0.04, 1.0)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.35

def lampu(nama, jenis, lokasi, warna, energi, rot=(0, 0, 0)):
    d = bpy.data.lights.new(nama, type=jenis)
    d.color = warna; d.energy = energi
    o = bpy.data.objects.new(nama, d)
    bpy.context.collection.objects.link(o)
    o.location = lokasi; o.rotation_euler = rot
    return o

lampu("KeyHangat", 'POINT', (4.5, -5.0, 6.5), (1.0, 0.55, 0.20), 1200)
lampu("RimBiru", 'POINT', (-5.0, 4.0, 5.0), (0.40, 0.60, 1.0), 800)
lampu("FillDepan", 'POINT', (0.0, -6.0, 2.5), (1.0, 1.0, 1.0), 150)
lampu("LampuBuble", 'POINT', (1.5, -2.0, 4.3), (0.9, 0.9, 1.0), 120)

# ---------- kamera orbit ----------
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 16
sc.cycles.use_denoising = True
sc.render.resolution_x = 1080
sc.render.resolution_y = 1920
sc.render.fps = 30
sc.frame_start = 1
sc.frame_end = 1860  # 62 detik @ 30fps — sama panjangnya dengan VO
sc.view_settings.look = 'AgX - Base Contrast'
sc.view_settings.exposure = 1.0

cam_data = bpy.data.cameras.new("Kamera")
cam_data.lens = 35
cam = bpy.data.objects.new("Kamera", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam

TARGET = Vector((0, 0, 2.8))
def pasang_kamera(sudut_deg, radius=11.0, tinggi=2.4):
    a = math.radians(sudut_deg)
    cam.location = (radius * math.sin(a), -radius * math.cos(a), tinggi)
    arah = TARGET - cam.location
    cam.rotation_euler = arah.to_track_quat('-Z', 'Y').to_euler()

# Kamera mengayun -16° -> +16° -> -16° -> +16° selama 62 detik
# (tetap di belahan depan supaya teks STRES dan wajah bayangan
# di gelembung pikiran selalu menghadap kamera).
for fr, sudut in ((1, -16), (620, 16), (1240, -16), (1860, 16)):
    pasang_kamera(sudut)
    cam.keyframe_insert(data_path="location", frame=fr)
    cam.keyframe_insert(data_path="rotation_euler", frame=fr)

# simpan blend di samping script ini
D = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "scene.blend"))
print("SCENE OK:", os.path.join(D, "scene.blend"))
