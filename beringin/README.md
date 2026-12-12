# Render Beringin gaya baru di GitHub Actions

Jalur render disiapkan 12 Des 2026 (pola Benih Padi). Render penuh
BELUM boleh jalan sebelum still gaya baru disetujui pengguna.

## Isi branch ini
- `beringin/beringin_video_v3.py` — script animasi/render (salinan dari
  workspace lokal; path dibuat bisa diatur lewat env `BERINGIN_HOME`,
  `BERINGIN_BLEND`, `BERINGIN_FRAMES`; mode tambahan
  `render-range <start> <end>`). Snapshot 12 Des 2026 — bila script
  lokal berubah (mis. perbaikan kerudung Sari), salin ulang sebelum
  render penuh.
- `.github/workflows/render-beringin.yml` — workflow (di-commit lewat
  web editor browser sebagai adekharianto90-cell; aplikasi GitHub Muse
  tidak punya izin `workflows`).

## Paket scene (di luar repo)
`beringin-paket.tar.gz` (+-183 MB) diunggah sebagai release asset tag
`beringin-render`, berisi:
- `paket/desa-tetap/desa.blend` (406 MB, dunia desa-tetap)
- `paket/polyhaven-test/...` tekstur Poly Haven 1k yang dirujuk scene
  (53 berkas; layout relatif dipertahankan supaya path `//../` di
  dalam .blend tetap ketemu)
SHA256 paket snapshot ini dicatat di laporan lokal; buat ulang paket
bila desa.blend berubah sebelum render penuh.

## Cara jalan
1. Buat release tag `beringin-render`, unggah `beringin-paket.tar.gz`.
2. Commit workflow ke branch `beringin-render` -> push memicu job
   test saja: instal Blender 5.3.1 + ffmpeg, render 6 frame tes
   (60, 302, 692, 895, 1415, 1950), unggah `test-frames.zip` +
   `test-timing.txt` ke release.
3. Setelah still disetujui pengguna: jalankan workflow manual
   (workflow_dispatch) dengan `render_penuh=true`. Render 20 chunk x
   100 frame paralel (chunk terakhir 87 frame), chunk yang sudah ada
   di release dilewati (resume), assemble concat + upscale
   1440x2560, verifikasi 1987 frame, unggah `beringin-video.mp4` +
   `status.txt` ke release. Audio + caption digabung lokal sesudahnya.
