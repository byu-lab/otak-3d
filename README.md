# Otak dan Magical Thinking — 2D-in-3D

Scene 3D realistis (Blender + Cycles) tentang kenapa sihir terasa nyata di kepala:
otak merah muda berlipat di atas pedestal batu, awan badai dengan panah oranye,
gelembung pikiran berisi sosok bayangan bermata putih, petir merah, dan gauge stres.

- **Tema:** gelap, dramatis, realistis. Bukan kartun, bukan cozy.
- **Format:** vertikal 1080x1920 (9:16), 30fps, 300 frame (10 detik).
- **Kamera:** orbit pelan -16° ke +16°, lensa 35mm.
- **Render:** Cycles CPU, 16 sample + denoise.

## Cara render di GitHub Actions

- **Preview 5 frame:** otomatis jalan saat `scene.py` / `render_frames.py` berubah,
  atau manual dari tab **Actions → Render 3D → Run workflow**.
  Hasilnya diunduh dari artifact `frames`.
- **Video 10 detik:** manual dari tab **Actions → Render Video 10s → Run workflow**.
  Hasilnya MP4 `otak-10s.mp4` di artifact `video-10s` (frame cadangan di `frames-300`).

## Estimasi waktu

Waktu render penuh dihitung dari waktu per-frame pada preview 5 frame.
Batas satu job GitHub Actions adalah 360 menit — jika estimasi melebihi itu,
pecah render jadi beberapa job sebelum menjalankan workflow video.

## File

- `scene.py` — membangun scene (otak, awan, gelembung, petir, gauge, cahaya, kamera).
- `render_frames.py` — render 5 frame preview (1, 75, 150, 225, 300).
- `render_video.py` — render 300 frame penuh.
- `preview.gif` — preview lokal (5 frame, 540x960).
