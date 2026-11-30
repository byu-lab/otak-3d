# Scene 3D: Otak dan Magical Thinking
# Tema: gelap, dramatis, realistis. BUKAN kartun, BUKAN cozy.
# Otak merah muda di atas pedestal batu, awan badai di atas, gelembung pikiran
# berisi sosok bayangan, petir merah, gauge stres. Kamera orbit pelan.
# Dibuat baru dari nol (bukan adaptasi scene lama).
import bpy, math, os
from mathutils import Vector, Matrix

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
# Detail ruangan (bukan komponen utama): karpet, buku, kolom jauh — bikin suasana hidup
MAT_KARPET = bahan("Karpet", (0.20, 0.07, 0.09), 0.95)
MAT_BUKU1  = bahan("Buku1",  (0.10, 0.12, 0.20), 0.80)
MAT_BUKU2  = bahan("Buku2",  (0.22, 0.10, 0.08), 0.80)
MAT_KOLOM  = bahan("Kolom",  (0.08, 0.08, 0.10), 0.95)
# Dekor tambahan: meja, lilin, rak buku, debu — bikin ruangan ramai & hidup
MAT_MEJA   = bahan("Meja",   (0.15, 0.10, 0.07), 0.85)
MAT_LILIN  = bahan("Lilin",  (0.90, 0.85, 0.75), 0.60)
MAT_API    = bahan("Api",    (1.0, 0.55, 0.15), 0.30, 0.0, (1.0, 0.45, 0.10), 6.0)
MAT_RAK    = bahan("Rak",    (0.12, 0.08, 0.06), 0.90)
MAT_DEBU   = bahan("Debu",   (0.90, 0.80, 0.60), 0.50, 0.0, (0.9, 0.75, 0.50), 1.5)
# Warna buku natural (muted jewel tones) untuk rak buku besar
MAT_BUKU_A = bahan("BukuA", (0.35, 0.10, 0.12), 0.80)
MAT_BUKU_B = bahan("BukuB", (0.10, 0.15, 0.30), 0.80)
MAT_BUKU_C = bahan("BukuC", (0.10, 0.25, 0.15), 0.80)
MAT_BUKU_D = bahan("BukuD", (0.45, 0.30, 0.10), 0.80)
MAT_BUKU_E = bahan("BukuE", (0.15, 0.25, 0.25), 0.80)
MAT_BUKU_F = bahan("BukuF", (0.40, 0.15, 0.08), 0.80)
WARNA_BUKU = (MAT_BUKU_A, MAT_BUKU_B, MAT_BUKU_C, MAT_BUKU_D, MAT_BUKU_E, MAT_BUKU_F)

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

def buat_rak(nama, cx, cy):
    # Rak buku besar yang BENAR-BENAR terlihat (bukan kotak gelap): rangka kayu +
    # 4 papan rak + 16 buku warna-warni natural. Menghadap -Y (ke kamera).
    kotak(f"{nama}Belakang", (cx, cy + 0.2, 2.5), (2.2, 0.1, 5.0), MAT_RAK)
    kotak(f"{nama}Kiri", (cx - 1.05, cy, 2.5), (0.1, 0.5, 5.0), MAT_RAK)
    kotak(f"{nama}Kanan", (cx + 1.05, cy, 2.5), (0.1, 0.5, 5.0), MAT_RAK)
    kotak(f"{nama}Atas", (cx, cy, 4.95), (2.2, 0.5, 0.1), MAT_RAK)
    kotak(f"{nama}Bawah", (cx, cy, 0.05), (2.2, 0.5, 0.1), MAT_RAK)
    for si, sz in enumerate((1.2, 2.3, 3.4, 4.5)):
        kotak(f"{nama}Papan{si}", (cx, cy, sz), (2.0, 0.45, 0.08), MAT_RAK)
        for bi in range(4):
            bx = cx - 0.75 + bi * 0.5
            h = 0.35 + (bi % 3) * 0.08
            m = WARNA_BUKU[(si * 4 + bi) % len(WARNA_BUKU)]
            kotak(f"{nama}Buku{si}{bi}", (bx, cy - 0.05, sz + 0.04 + h / 2), (0.18, 0.3, h), m)

# ---------- lantai (diperluas sampai ke horizon, memberi rasa dunia) ----------
kotak("Lantai", (0, 0, -0.05), (40, 40, 0.1), MAT_LANTAI)

# ---------- pedestal batu ----------
kotak("Pedestal", (0, 0, 0.6), (2.4, 1.4, 1.2), MAT_BATU)
kotak("PedestalAtas", (0, 0, 1.25), (2.6, 1.6, 0.12), MAT_BATU)

# ---------- detail ruangan (bikin suasana hidup, bukan komponen utama) ----------
# Karpet bundar di bawah pedestal — menghangatkan lantai
silinder("Karpet", (0, 0, 0.03), 3.2, 3.2, 0.06, MAT_KARPET)
# Dua buku di atas pedestal, di samping otak (tema pikiran / pengetahuan)
kotak("Buku1", (0.95, 0.35, 1.36), (0.55, 0.35, 0.09), MAT_BUKU1)
kotak("Buku2", (0.95, 0.35, 1.45), (0.48, 0.30, 0.08), MAT_BUKU2, rot=(0, 0, 0.15))
# Rak buku BESAR kiri & kanan (pengganti tiang beton — background jadi perpustakaan hidup,
# bukan tiang polos). Buku warna-warni natural, jelas terlihat.
buat_rak("RakKiri", -3.8, 4.5)
buat_rak("RakKanan", 3.8, 4.5)
# Meja samping + lilin menyala (api kecil = hidup, hangat) — kiri & kanan pedestal
for sx in (-1, 1):
    kotak(f"Meja{sx}", (sx * 2.8, 1.2, 0.45), (0.6, 0.6, 0.9), MAT_MEJA)
    silinder(f"Lilin{sx}", (sx * 2.8, 1.2, 1.02), 0.06, 0.06, 0.25, MAT_LILIN)
    bola(f"Api{sx}", (sx * 2.8, 1.2, 1.22), 0.05, MAT_API, scale=(1, 1, 1.6))
# (Debu partikel dihapus — supaya background terasa ringan; suasana hidup dari
#  benda mati/dekor + animasi utama, bukan dari efek partikel)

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

key_hangat = lampu("KeyHangat", 'POINT', (4.5, -5.0, 6.5), (1.0, 0.55, 0.20), 1200)
rim_biru = lampu("RimBiru", 'POINT', (-5.0, 4.0, 5.0), (0.40, 0.60, 1.0), 800)
fill_depan = lampu("FillDepan", 'POINT', (0.0, -6.0, 2.5), (1.0, 1.0, 1.0), 150)
lampu_buble = lampu("LampuBuble", 'POINT', (1.5, -2.0, 4.3), (0.9, 0.9, 1.0), 120)

# ---------- kubah langit (background DUNIA, bukan warna datar) ----------
# Bola besar mengelilingi scene; gradient vertikal (gelap di bawah, warna segmen di atas).
# Ini yang membuat video terasa seperti memasuki sebuah dunia, bukan latar polos.
import bmesh
bpy.ops.mesh.primitive_uv_sphere_add(radius=30, location=(0, 0, 0), segments=32, ring_count=16)
langit = bpy.context.active_object
langit.name = "Langit"
bm = bmesh.new()
bm.from_mesh(langit.data)
bmesh.ops.reverse_faces(bm, faces=bm.faces)
bm.to_mesh(langit.data)
bm.free()
mat_langit = bpy.data.materials.new("Langit")
mat_langit.use_nodes = True
nt = mat_langit.node_tree
nt.nodes.clear()
out_l = nt.nodes.new("ShaderNodeOutputMaterial")
emis_l = nt.nodes.new("ShaderNodeEmission")
emis_l.inputs["Strength"].default_value = 0.8
tex_l = nt.nodes.new("ShaderNodeTexCoord")
sep_l = nt.nodes.new("ShaderNodeSeparateXYZ")
ramp_langit = nt.nodes.new("ShaderNodeValToRGB")
ramp_langit.color_ramp.elements[0].position = 0.0
ramp_langit.color_ramp.elements[0].color = (0.01, 0.01, 0.02, 1.0)
ramp_langit.color_ramp.elements[1].position = 1.0
ramp_langit.color_ramp.elements[1].color = (0.02, 0.02, 0.05, 1.0)
nt.links.new(tex_l.outputs["Generated"], sep_l.inputs["Vector"])
nt.links.new(sep_l.outputs["Z"], ramp_langit.inputs["Fac"])
nt.links.new(ramp_langit.outputs["Color"], emis_l.inputs["Color"])
nt.links.new(emis_l.outputs["Emission"], out_l.inputs["Surface"])
langit.data.materials.append(mat_langit)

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
# Depth of field: fokus ke otak, background jadi lembut (sinematik, seperti masuk ke dunia)
cam_data.dof.use_dof = True
cam_data.dof.focus_object = otak
cam_data.dof.aperture_fstop = 4.0
cam = bpy.data.objects.new("Kamera", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam

TARGET = Vector((0, 0, 2.8))
def pasang_kamera(sudut_deg, radius=11.0, tinggi=2.4):
    a = math.radians(sudut_deg)
    cam.location = (radius * math.sin(a), -radius * math.cos(a), tinggi)
    arah = TARGET - cam.location
    cam.rotation_euler = arah.to_track_quat('-Z', 'Y').to_euler()

# Kamera ala motion graphics: 8 SHOT berbeda dengan CUT keras di jeda kalimat,
# bukan satu ayunan lambat. Tiap shot punya sudut & jarak sendiri.
# (shot N+1 mulai 1 frame setelah shot N berakhir = cut, bukan geser lambat)
for fr, sudut, radius in (
        (1, -14, 11.0), (206, -8, 10.5),      # Shot 1 (S1): wide, slow push-in
        (207, 10, 9.0), (412, 14, 8.5),       # Shot 2 (S2): kanan, medium
        (413, 16, 8.5), (635, 14, 8.0),       # Shot 3 (S3): kanan dekat (wajah)
        (636, 0, 8.5), (909, -4, 8.0),        # Shot 4 (S4): tengah dekat (otak)
        (910, -12, 9.0), (1184, -8, 9.0),     # Shot 5 (S5): kiri, medium
        (1185, -12, 9.0), (1366, -10, 8.5),   # Shot 6 (S6): kiri dekat (gauge)
        (1367, 0, 10.5), (1613, 0, 10.0),     # Shot 7 (S7): wide (lampu nyala)
        (1614, 0, 11.0), (1860, 0, 11.5)):    # Shot 8 (S8): wide tenang
    pasang_kamera(sudut, radius=radius)
    cam.keyframe_insert(data_path="location", frame=fr)
    cam.keyframe_insert(data_path="rotation_euler", frame=fr)

# ---------- ANIMASI MOTION GRAPHICS (sinkron VO 62 detik) ----------
# Model & tekstur TIDAK berubah — hanya properti animasi yang di-keyframe.
# Kalimat VO (30fps): S1 1-206, S2 226-412, S3 425-635, S4 647-909,
# S5 922-1184, S6 1201-1366, S7 1380-1613, S8 1627-1860.
def K(obj, path, frame, nilai):
    setattr(obj, path, nilai)
    obj.keyframe_insert(data_path=path, frame=frame)

def emisi(mat, nilai, frame):
    s = mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    K(s, "default_value", frame, nilai)

otak_obj = bpy.data.objects["Otak"]
gauge_isi = bpy.data.objects["GaugeIsi"]
gauge_bola = bpy.data.objects["GaugeBola"]
petir_obj = bpy.data.objects["Petir"]

# --- grup awan (6 bola + 3 panah) & grup wajah bayangan (bayangan + 2 mata)
def buat_kosong(nama, lokasi):
    e = bpy.data.objects.new(nama, None)
    sc.collection.objects.link(e)
    e.location = lokasi
    return e

def parent_jaga(anak, induk):
    # Parent standar: inverse = identitas, lokasi lokal = posisi dunia - posisi induk,
    # supaya anak mengikuti induk dan keyframe lokal bersifat relatif terhadap induk.
    bpy.context.view_layer.update()
    mw = anak.matrix_world.translation.copy()
    anak.parent = induk
    anak.matrix_parent_inverse = Matrix.Identity(4)
    anak.location = (mw.x - induk.location.x, mw.y - induk.location.y, mw.z - induk.location.z)

awan_grup = buat_kosong("AwanGrup", (0, 0, 5.0))
for i in range(6):
    parent_jaga(bpy.data.objects[f"Awan{i}"], awan_grup)
panah_objs = [bpy.data.objects[f"Panah{i}"] for i in range(3)]
for p in panah_objs:
    parent_jaga(p, awan_grup)

wajah_grup = buat_kosong("WajahGrup", (1.5, -1.22, 4.3))
for nm in ("Bayangan", "MataKiri", "MataKanan"):
    parent_jaga(bpy.data.objects[nm], wajah_grup)

# Grup pikiran (gelembung + wajah): supaya komposisi BERUBAH tiap segmen,
# bukan cuma kamera yang bergerak — gelembung bisa pindah ke tengah & membesar.
pikiran_grup = buat_kosong("PikiranGrup", (1.5, -0.7, 4.3))
for nm in ("BubleBesar", "BubleKecil1", "BubleKecil2"):
    parent_jaga(bpy.data.objects[nm], pikiran_grup)
parent_jaga(wajah_grup, pikiran_grup)

# --- teks animasi (kinetic typography): muncul & hilang sesuai kalimat
MAT_HIJAU = bahan("HijauTenang", (0.45, 0.85, 0.65), 0.40, 0.0, (0.4, 0.8, 0.6), 1.5)

def teks_anim(nama, isi, lokasi, ukuran, mat):
    c = bpy.data.curves.new(nama, type='FONT')
    c.body = isi; c.align_x = 'CENTER'; c.align_y = 'CENTER'
    c.size = ukuran; c.extrude = 0.03
    o = bpy.data.objects.new(nama, c)
    bpy.context.collection.objects.link(o)
    o.location = lokasi; o.rotation_euler = (math.pi / 2, 0, 0)
    o.data.materials.append(mat)
    o.scale = (0, 0, 0)
    return o

teks_magic = teks_anim("TeksMagic", "MAGICAL THINKING", (0, -1.0, 6.0), 0.32, MAT_PUTIH)
teks_tenang = teks_anim("TeksTenang", "TENANG", (0, -1.0, 6.0), 0.45, MAT_HIJAU)

# Satu frasa kunci per kalimat (kinetic typography ala motion graphics):
# muncul saat kata itu diucapkan, hilang saat kalimat berganti.
teks_sihir = teks_anim("TeksSihir", "SIHIR?", (0, -1.0, 6.0), 0.45, MAT_PUTIH)
teks_beban = teks_anim("TeksBeban", "BEBAN BERAT", (0, -1.0, 6.0), 0.35, MAT_PUTIH)
teks_gelap = teks_anim("TeksGelap", "KEKUATAN GELAP", (0, -1.0, 6.0), 0.32, MAT_PUTIH)
teks_bukan = teks_anim("TeksBukan", "BUKAN SIHIR", (0, -1.0, 6.0), 0.35, MAT_PUTIH)
teks_sakit = teks_anim("TeksSakit", "SAKIT NYATA", (0, -1.0, 6.0), 0.35, MAT_PUTIH)
teks_baju = teks_anim("TeksBaju", "CUMA BAJU KOTOR", (0, -1.0, 6.0), 0.28, MAT_PUTIH)
teks_kendali = teks_anim("TeksKendali", "KENDALI KEMBALI", (0, -1.0, 6.0), 0.30, MAT_HIJAU)

def teks_muncul(o, masuk, keluar):
    # pop-in dengan overshoot ala motion graphics (0 -> 1.15 -> 1.0), tahan, pop-out
    K(o, "scale", masuk - 1, (0, 0, 0))
    K(o, "scale", masuk + 10, (1.15, 1.15, 1.15))
    K(o, "scale", masuk + 22, (1, 1, 1))
    K(o, "scale", keluar - 17, (1, 1, 1))
    K(o, "scale", keluar, (0, 0, 0))

# --- 1. Otak berdenyut seperti detak jantung (cepat saat stres, lambat saat tenang)
def denyut(obj, awal, akhir, interval, amp, dasar=1.0):
    f = awal
    K(obj, "scale", f, (dasar, dasar, dasar))
    while f + interval <= akhir:
        K(obj, "scale", f + interval // 2, (dasar + amp, dasar + amp, dasar + amp))
        K(obj, "scale", f + interval, (dasar, dasar, dasar))
        f += interval
    K(obj, "scale", akhir, (dasar, dasar, dasar))

denyut(otak_obj, 1, 206, 30, 0.02, 1.00)
denyut(otak_obj, 226, 412, 22, 0.03, 0.95)   # S2: otak tertekan mengecil
denyut(otak_obj, 425, 635, 18, 0.035, 0.70)  # S3: otak kecil, wajah yang dominan
denyut(otak_obj, 647, 909, 16, 0.04, 1.30)   # S4: otak BESAR jadi bintang
denyut(otak_obj, 922, 1184, 16, 0.04, 1.10)  # S5: otak tetap bintang
denyut(otak_obj, 1201, 1366, 14, 0.05, 0.90)
denyut(otak_obj, 1380, 1613, 24, 0.025, 1.00)
denyut(otak_obj, 1627, 1860, 40, 0.015, 1.00)

# --- 2. Awan: S1 BELUM MUNCUL (scale 0), S2 masuk menekan, S3 besar mengancam,
# S4-S6 surut, S7-S8 kecil & jauh. Tiap langkah scenenya beda.
for fr, lok, sk in (
        (1, (0, 0, 5.0), 0.00), (206, (0, 0, 5.0), 0.00),
        (226, (0, 0, 5.0), 1.00), (412, (0, 0, 4.8), 1.00),
        (635, (0, 0, 4.8), 1.20), (909, (0, 0, 4.95), 0.80),
        (1184, (0, 0, 4.95), 0.90), (1366, (0, 0, 4.85), 0.80),
        (1490, (0, 0, 5.3), 0.70), (1613, (0, 0, 5.35), 0.60), (1860, (0, 0, 5.4), 0.50)):
    K(awan_grup, "location", fr, lok)
    K(awan_grup, "scale", fr, (sk, sk, sk))

# --- 2b. Gelembung pikiran: S1-S2 BELUM MUNCUL (scale 0), S3 BESAR 1.5x (monster),
# S4 minggir kecil, S5 normal, S6 kecil, S7-S8 tinggal titik. Elemen masuk & keluar.
for fr, lok, sk in (
        (1, (1.5, -0.7, 4.3), 0.00), (412, (1.5, -0.7, 4.3), 0.00),
        (432, (0.2, -0.9, 4.0), 1.50), (635, (0.2, -0.9, 4.0), 1.50),
        (909, (1.8, -0.5, 4.5), 0.30), (1184, (1.5, -0.7, 4.3), 1.00),
        (1366, (1.5, -0.7, 4.3), 0.50), (1490, (1.9, -0.3, 5.0), 0.30),
        (1613, (1.9, -0.3, 5.05), 0.20), (1860, (1.9, -0.3, 5.1), 0.15)):
    K(pikiran_grup, "location", fr, lok)
    K(pikiran_grup, "scale", fr, (sk, sk, sk))

# --- 3. Panah jatuh berulang (tekanan turun dari awan) selama S1-S6
# Jatuh hanya 0.2 (lokal -0.75 ke -0.95) supaya ujungnya tidak masuk ke otak.
for i, p in enumerate(panah_objs):
    lx, ly = p.location.x, p.location.y
    f = 1 + i * 7
    while f + 18 <= 1366:
        K(p, "location", f, (lx, ly, -0.75))
        K(p, "location", f + 18, (lx, ly, -0.95))
        f += 20
    K(p, "location", 1380, (lx, ly, -0.75))
    K(p, "location", 1860, (lx, ly, -0.75))
for fr, e in ((1, 2.0), (1366, 2.0), (1490, 0.6), (1860, 0.2)):
    emisi(MAT_PANAH, e, fr)

# --- 4. Petir menyambar di momen kunci VO
for fr in (300, 500, 1000, 1250):
    emisi(MAT_PETIR, 0.0, fr - 5)
    emisi(MAT_PETIR, 8.0, fr)
    emisi(MAT_PETIR, 0.0, fr + 8)
emisi(MAT_PETIR, 0.0, 1380)
emisi(MAT_PETIR, 0.0, 1860)

# --- 5. Wajah bayangan membesar saat menakutkan, mengecil saat terungkap
# S3: MENERJANG cepat. (puncak 1.1 saja karena PikiranGrup sudah 1.5x di S3)
for fr, sk in ((1, 1.0), (412, 1.0), (425, 1.0), (445, 1.10), (635, 1.10),
               (909, 1.0), (1184, 1.0), (1366, 1.0), (1490, 0.7), (1613, 0.3), (1860, 0.12)):
    K(wajah_grup, "scale", fr, (sk, sk, sk))
for fr, e in ((1, 5.0), (635, 6.0), (1366, 6.0), (1490, 3.0), (1860, 1.0)):
    emisi(MAT_MATA, e, fr)

# --- 6. Gauge stres naik sampai penuh, lalu turun saat tenang
def gauge(level, frame):
    K(gauge_isi, "scale", frame, (1.0, 1.0, level))
    K(gauge_isi, "location", frame, (-1.4, -0.02, 0.325 + 0.525 * level))
    K(gauge_bola, "location", frame, (-1.4, 0.0, 0.325 + 1.05 * level))

for fr, lv in ((1, 0.25), (206, 0.35), (412, 0.55), (635, 0.75), (909, 0.88),
               (1184, 0.93), (1201, 0.93), (1230, 1.0), (1366, 1.0), (1613, 0.55), (1860, 0.2)):
    gauge(lv, fr)

# --- 6b. Gauge & petir MASUK & KELUAR per segmen (scene beda):
# Gauge: S1 belum ada | S2 masuk | S3-S5 hilang | S6 muncul BESAR | S7-S8 ada (rendah)
# Petir: hanya S2-S3 & S6 (saat menakutkan), selebihnya hilang.
def sembunyi(nama, frame, hilang):
    o = bpy.data.objects[nama]
    o.hide_render = hilang
    o.keyframe_insert(data_path="hide_render", frame=frame)

for nm in ("GaugeBingkai", "GaugeIsi", "GaugeBola", "TeksStres"):
    sembunyi(nm, 1, True)
    sembunyi(nm, 207, False)
    sembunyi(nm, 413, True)
    sembunyi(nm, 1185, False)
    sembunyi(nm, 1860, False)
sembunyi("Petir", 1, True)
sembunyi("Petir", 207, False)
sembunyi("Petir", 636, True)
sembunyi("Petir", 1185, False)
sembunyi("Petir", 1367, True)

# --- 7. Lampu dinyalakan (S7): lampu-lampu jadi terang saat "lampu dinyalakan"
# (kekuatan background dunia diatur di bagian 10, menyatu dengan warna per segmen)
for fr, k, f in ((1380, 1200, 150), (1490, 2200, 420), (1860, 2200, 420)):
    K(key_hangat.data, "energy", fr, k)
    K(fill_depan.data, "energy", fr, f)

# --- 10. BACKGROUND MENYESUAIKAN YANG DIBAHAS (warna natural, muted — tidak mencolok)
# S1 sihir: hitam-biru | S2 beban: biru gelap | S3 kekuatan gelap: slate gelap netral
# S4 otak: cokelat hangat | S5 psikologis: slate netral | S6 sugesti/sakit: cokelat-merah redup
# S7 lampu nyala: terang hangat | S8 tenang: hijau lembut natural
w_col = w.node_tree.nodes["Background"].inputs[0]
w_bg = w.node_tree.nodes["Background"].inputs[1]
for fr, col, st in (
        (1, (0.02, 0.02, 0.05, 1.0), 0.30),
        (206, (0.02, 0.02, 0.05, 1.0), 0.30),
        (412, (0.03, 0.04, 0.08, 1.0), 0.35),
        (635, (0.04, 0.03, 0.06, 1.0), 0.30),
        (909, (0.06, 0.04, 0.03, 1.0), 0.40),
        (1184, (0.03, 0.05, 0.05, 1.0), 0.40),
        (1366, (0.07, 0.03, 0.03, 1.0), 0.40),
        (1490, (0.15, 0.12, 0.10, 1.0), 0.85),
        (1613, (0.15, 0.12, 0.10, 1.0), 0.85),
        (1860, (0.10, 0.14, 0.12, 1.0), 0.90)):
    K(w_col, "default_value", fr, col)
    K(w_bg, "default_value", fr, st)
    # kubah langit ikut berubah warnanya per segmen (dunia yang sama, bukan latar polos)
    ramp_langit.color_ramp.elements[1].color = col
    ramp_langit.color_ramp.elements[1].keyframe_insert(data_path="color", frame=fr)

# --- 8. Teks muncul & hilang (pop-in / pop-out), satu frasa kunci per kalimat
teks_muncul(teks_sihir, 170, 206)        # S1: "sihir?"
teks_muncul(teks_beban, 260, 412)        # S2: beban berat
teks_muncul(teks_gelap, 460, 635)        # S3: kekuatan gelap
teks_muncul(teks_bukan, 680, 909)        # S4: bukan sihir
teks_muncul(teks_magic, 922, 1184)       # S5: magical thinking
teks_muncul(teks_sakit, 1300, 1366)      # S6: sakit nyata
teks_muncul(teks_baju, 1520, 1613)       # S7: cuma baju kotor
teks_muncul(teks_tenang, 1627, 1750)     # S8: tenang...
teks_muncul(teks_kendali, 1780, 1860)    # ...kendali kembali

# --- 9. Otak bergerak: S1 menoleh penasaran, S4 berputar saat terungkap jadi bintang,
# S5 goyang pelan "berpikir" (bukan denyut saja)
for fr, rz in ((1, 0.0), (100, 0.05), (206, 0.0),
               (636, 0.0), (750, -0.10), (909, 0.0),
               (922, 0.0), (970, 0.06), (1020, -0.06), (1070, 0.06), (1120, -0.06), (1184, 0.0)):
    K(otak_obj, "rotation_euler", fr, (0.0, 0.0, rz))

# simpan blend di samping script ini
D = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "scene.blend"))
print("SCENE OK:", os.path.join(D, "scene.blend"))
