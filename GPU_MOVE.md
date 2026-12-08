# RianShort — pindah render ke mesin GPU

Video narasi "Rian — Larangan Mandi Setelah Pukul 5 Sore": 108,76 detik,
1080x1920 (9:16), 30 fps, 3263 frame, 15 shot. Proyek Remotion + three.js
(skill `cartoon-3d-short`). Narasi dari VO pengguna, sudah jadi satu mix
final — tidak ada yang perlu direkam ulang.

## Yang sudah selesai (ikut dalam arsip ini)

- `remotion/out/rian/chunks/shot01.mp4` — shot 1, 147 frame, 1440x2560
  native 2K, selesai 10:11 WIB 2026-11-24. Video saja (tanpa audio).
- `remotion/out/rian/chunks/shot02.p147.mp4` — shot 2 bagian 1, 35 frame
  (frame 147-181), 1080x1920. Sisanya shot 2 belum dirender.
- `remotion/out/rian/proof_hook_final.mp4` — bukti 5 detik pertama
  (1440x2560 + audio), pipeline terbukti jalan end-to-end.

## Cara tercepat di mesin GPU: render sekali jalan, 2K native

Di mesin GPU, JANGAN pakai driver chunked dan JANGAN pakai `--gl=swangle`
(itu software GL untuk mesin tanpa GPU). Satu perintah ini merender
semuanya dari frame 0 sampai 3262 dalam 2K native:

```bash
cd remotion
npm install
npx remotion render src/index.ts RianShort out/rian/video.mp4 \
  --codec h264 --crf 16 --scale 1.3333333333333333 \
  --concurrency 1 --timeout 120000
```

Lalu gabungkan audio mix final (VO + musik + SFX, 108,76 detik):

```bash
ffmpeg -i out/rian/video.mp4 -i ../../rian-short/audio/mix.wav \
  -map 0:v:0 -map 1:a:0 -c:v copy -shortest out/rian/final.mp4
```

Catatan penting:

- `--scale 1.3333333333333333` harus persis 4/3. `--scale 1.3333` SALAH:
  tingginya jadi 2559,936 (bukan bilangan bulat) dan Remotion menolak.
- Kalau GPU-nya kencang, `--concurrency` boleh dinaikkan (mis. 2 atau 4),
  tapi awasi memori. `--concurrency 2` pernah gagal di mesin lama karena
  halaman tidak pernah siap (timeout) — di mesin GPU mestinya aman.
- Butuh: Node.js + npm, dan ffmpeg di PATH.
- `npx tsc --noEmit` di dalam `remotion/` harus lolos sebelum render
  (terakhir lolos).

## Alternatif: driver chunked (kalau mau lanjut dari yang sudah ada)

`remotion/out/rian/chunks/render_chunks.sh` merender per shot, melewati
yang sudah selesai (progress.json), dan kalau mati bisa diulang — dia
melanjutkan dari bagian yang belum selesai. Tapi driver ini merender
sisa shot di 1080p lalu upscale ke 1440x2560 dengan ffmpeg lanczos,
jadi hasilnya bukan 2K native penuh (shot 1 tetap 2K native). Di mesin
GPU, perintah sekali jalan di atas lebih sederhana dan hasilnya
2K native semua. Pakai driver ini hanya kalau render sekali jalan
terputus di tengah jalan.

## Isi arsip

- `remotion/src/` — kode Remotion + three.js (komposisi `RianShort`).
- `remotion/package.json`, `package-lock.json` — dependensi (npm install).
- `remotion/public/`, `remotion/scripts/`, `remotion/remotion.config.ts`.
- `rian-short/SCRIPT.md` — naskah (200 kata, bahasa Indonesia).
- `rian-short/NOTES.md` — catatan lengkap: daftar shot, perbaikan,
  verifikasi, status render, dan perintah GPU (sama seperti di atas).
- `rian-short/voice/voice.wav` — VO pengguna (108,76 detik).
- `rian-short/voice/words.json` — timing 207 kata (STT).
- `rian-short/audio/mix.wav` — mix final (VO + musik + SFX, -15 LUFS).
- `remotion/out/rian/chunks/` — shot 1 + shot 2 bagian 1 (di atas),
  `render_chunks.sh`, `progress.json`.

Yang TIDAK ikut (sengaja): `node_modules/` (npm install lagi di mesin
GPU) dan `.remotion-tmp/` (cache sementara).

## Keterbatasan yang sudah diketahui (bukan kerusakan)

- Properti Kenney GLB (lentera, gerobak, warung, kincir, bunga, rumput)
  tidak ada karena unduhan resminya diblokir 403 — log akan menampilkan
  banyak 404, itu normal dan ditangani. Sumur, gubuk kamar mandi, dan
  ember dibuat dari geometri sendiri.
- Penduduk desa memakai pakaian kota Eropa (top hat, bonnet) dari proyek
  bridge — bukan pakaian desa Indonesia. Rian dan kepala desa sudah
  pakaian baru.
- Karakter memakai sistem bean-head dari skill, bukan kepala bulat besar
  seperti klip motion-graphic Rian sebelumnya.
- Tidak ada caption, tidak ada gerakan bibir (mulut tertutup) — sesuai
  aturan video narasi ini.
