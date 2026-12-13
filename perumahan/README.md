# Render perumahan Blok C

"Lampu teras tidak pernah mati tapi tagihan paling murah" — 2381 frame
@24fps = 99,21 dtk, Blender Cycles CPU, karakter 3D visual 2.5D.

- `render_range.py` — render rentang frame dari `perumahan.blend`.
- `perumahan.blend` (29 MB, tekstur ter-pack mandiri) TIDAK ada di repo:
  diunggah sebagai release asset tag `perumahan-render` lewat browser.
  SHA256 `4457e60f57e14082e84b4525134a72725499d9ebac08a90497ad96f913e317dd`.
- Workflow `.github/workflows/render-perumahan.yml` di-commit lewat web
  editor browser (connector tidak punya izin workflows). Push ke branch
  ini hanya menjalankan job test (ukur dtk/frame 720 + 1440, 16 sampel).
  Render penuh hanya via workflow_dispatch `render_penuh=true`,
  `resolusi` 720 (upscale lanczos 1440x2560 saat assemble, pola
  Beringin) atau 1440 native.
- 24 chunk x 100 frame paralel, resume via release asset
  `chunk720_XXXX.mp4` / `chunk1440_XXXX.mp4`, assemble concat filter
  + verifikasi 2381 frame, hasil `perumahan-video.mp4` di release.
- Audio VO multi narator + subtitle mengalir digabung lokal sesudahnya.
  Tanpa rahasia/kredensial di repo publik ini.
