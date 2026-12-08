# POLES — RibutRobloxShort (desain halus)

Iterasi poles atas penilaian pengguna 30 Nov 15:22 WIB ("desainnya masih kurang
halus") dan perintah 15:51 WIB ("BERIKAN SAYA DESAIN NYA YANG HALUS").
Dikerjakan di mirror lokal `~/workspace/rian-repo/` saja — TIDAK di-push ke
GitHub (push belakangan sebelum render 1 Des 07:30).
Tidak diubah: durasi 98 dtk / 2940 frame, palet RibutApaSih, karakter blocky,
kamera per kata (`story.ts`), HUD timer, caption. `npx tsc --noEmit` lolos
setelah setiap ronde edit.

## Ronde 1 — 6 poin tugas

### 1. Rumput datar (`world.ts`)
- Ground circle r 22 → 34 (64 segmen); tekstur PBR `leafy_grass` repeat 8 → 20
  (tile 3,4 m), normalScale 0,6 → 0,9.
- `buildGrassTufts()`: 110 rumpun rumput (1 InstancedMesh, tanpa bayangan,
  warna seeded) + 12 patch warna lembut (opacity 0,16), dengan zona tolak
  (jalan, alun-alun, jalur lari, warung, trotoar). Klaster bunga ditambah
  (total 10 titik).
- Fog siang (30, 85) → (18, 62); fog api (25, 80) → (20, 70) — horizon lembut.

### 2. Gunung kerucut (`world.ts` — `buildMountainRange()`)
- Dibangun ulang dengan LatheGeometry kubah elips seperempat (48 segmen,
  smooth normals, tanpa titik di puncak), didorong lebih jauh (z −44..−52),
  dua kubah tumpang per gunung. Tidak ada lagi faset/garis radial.

### 3. Bayangan keras (`world.ts` — `softShadowTexture()`)
- Bayangan kontak karakter: dari CircleGeometry keras (opacity 0,22) menjadi
  PlaneGeometry gradien radial lembut (opacity 0,32); `shadowLag` sama
  (opacity 0,45; beat 7 = 0,5).

### 4. Ruang kosong (`world.ts`)
- Semak (1,5, 6,5) → (1,5, 10,8, r 0,55); dua semak tepi ditambah
  (−11, 8), (12, 9); bunga/pohon/semak/batu/pot/pagar sudah ada di midground.

### 5. Genteng (`world.ts` — `loadAssets`, `.github/workflows/render-ribut-roblox.yml`)
- `grey_roof_tiles` yang di-tint DIGANTI `clay_roof_tiles` asli Poly Haven
  (CC0): `clay_roof_tiles_diff_1k.jpg` terverifikasi ada di CDN (HTTP 200,
  878.367 B) dan disalin ke `remotion/public/assets/`; normal/rough/AO tetap
  pinjam dari grey_roof_tiles; `roofMat.color` = putih (tanpa tint).
- Workflow: curl eksplisit untuk `clay_roof_tiles_diff_1k.jpg`.
- Pola "titik" di atap warung adalah ujung genteng foto asli dilihat dari
  atas (terverifikasi dengan melihat langsung file teksturnya) — bukan fallback.

### 6. Cacat kecil
- (a) **Motor di atas kepala Sari (f45):** roda `buildMotor` tadinya menghadap
  ±X sehingga dari kamera selatan + `rotation.y = PI/2` motor tampak end-on
  seperti gumpalan merah/hitam. Diperbaiki: roda `rotation.x = PI/2` (profil
  samping), stang `rotation.x = PI/2`, `rotation.y = 0`, motor dinaikkan ke
  y 1,85 — kini terbaca jelas sebagai motor.
- (b) **Lengan Aldi terangkat aneh (f2700, beat 7):** kedua lengan mengayun
  maju bersamaan. Diperbaiki ke ayunan kontralateral
  (`armL: [−0,35·sign, 0,1]`, `armR: [0,35·sign, −0,1]`, berganti tiap
  6 frame).
- (c) **Papan nama terpotong:** beat 4 shot 4 kamera [−4,7, 2,6, 8,5] →
  [−3,9, 2,6, 9,5]; beat 6 shot 6 kamera [1,5, 2,2, 6,5] → [4, 5,5, 16],
  target [−2,5, 1,2, −0,4] → [−1, 1,5, −3,5] (wide tinggi).

## Ronde 2 — papan warung + foreground (ditemukan saat verifikasi ronde 1)

- **f1350 "WARUNG TANTE MIRA" masih terpotong:** geser kamera saja TIDAK
  cukup — penutupnya berpindah (atap gerobak menutupi W, lalu tiang gerobak
  menutupi N). Akar masalah: gerobak di (−6,2, −0,5) tepat di garis pandang
  kamera selatan ke papan warung. Perbaikan: gerobak dipindah ke
  **(−7,0, −2,0)** (sisi barat warung, di luar garis pandang papan, tetap
  terlihat di close-up api beat 6). Papan kini utuh di f1350 DAN f45.
- **Foreground f2280 kosong:** 3 batu + 2 klaster bunga di tepi selatan
  alun-alun (2,5, 7,5), (4, 8,0), (0,5, 8,2), bunga (1,5, 7,8), (3,5, 7,3)
  — jauh dari jalur jalan/lari karakter.
- **Kubah semak hijau raksasa di tengah-bawah f1350:** semak (−4,5, 4,5,
  r 0,7) → (−5,3, 4,5, r 0,55) — kini hanya mengintip di sudut kiri bawah
  sebagai framing, bukan menutupi tengah frame.

## Stills baru (semua dibaca + dibandingkan dengan still lama)

`remotion/out/ribut-stills/poles/` — 1080×1920, `--gl=swangle`:
- `f45.png`, `f1350.png`, `f1830.png`, `f2280.png`, `f2700.png`, `f2850.png`
  (ronde 1)
- `f45-r2.png`, `f1350-r2.png`, `f2280-r2.png` (ronde 2: gerobak + foreground)
- `f45-r3.png`, `f1350-r3.png` (ronde 3: semak digeser — final)

## Hasil per poin (verifikasi visual)

1. **Rumput:** MEMBAIK JELAS — rumpun/bunga/bintik terlihat di foreground
   (f45, f2700, f2850); horizon berkabut lembut; gunung berkabut.
2. **Gunung:** MEMBAIK JELAS — kubah halus tanpa faset/garis radial
   (f45, f2280); di beat api berwarna hijau zaitun gelap karena cahaya api.
3. **Bayangan:** MEMBAIK JELAS — elips lembut bergradien di bawah Aldi
   (f2700, f2850); `shadowLag` twist kini elips lembut halus (bukan bintang
   gelap bergerigi seperti sebelumnya).
4. **Ruang kosong:** MEMBAIK — midground terisi (pohon, semak, batu, pot,
   pagar, bunga); foreground f2280 kini ada batu+bunga. Sisa: tengah
   alun-alun di shot jalan beat 7 (f2700/f2850) tetap hamparan bata luas —
   itu permukaan jalan itu sendiri (tekstur bata kini bervariasi), bukan
   kekosongan yang bisa diisi tanpa menghalangi jalur jalan karakter.
5. **Genteng:** MEMBAIK — atap koperasi kini garis-garis genteng asli;
   atap warung pola ujung genteng asli (terverifikasi dari file tekstur).
6. **Cacat kecil:** (a) motor kini terbaca jelas; (b) lengan Aldi natural;
   (c) papan "WARUNG TANTE MIRA" utuh di f1350 + f45, "DESA MERAH PUTIH /
   DESA SUKAMAJU" utuh di f45, f2280, f2850; "SEBLAK TANTE MIRA / LEVEL 1-30"
   utuh di f1830.

## Penilaian jujur — sudah halus?

**Ya, untuk standar yang diminta: desain sekarang jelas lebih halus.**
Rumput bertekstur, gunung halus berkabut, bayangan lembut, genteng asli,
semua papan nama utama utuh, tidak ada lagi objek aneh/pose aneh.
Yang masih kurang (nit, bukan cacat):
- Shot wide beat 6 (f2280) dan jalan beat 7 (f2700/f2850) tetap punya
  hamparan bata alun-alun yang luas di foreground/tengah — teksturnya
  hidup, tapi tetap area kosong yang besar; ini bawaan framing wide +
  kamera jauh, bukan kekurangan tekstur.
- Papan koperasi di f1830 (close-up api) masih terpotong di tepi kanan
  ("DESA ME…") — itu latar belakang, bukan subjek shot (subjeknya warung
  terbakar + keyword TERBAKAR!); diterima seperti sebelumnya.
- Pak RT di tepi kanan f2280 terpotong sebagian (~85% terlihat) — karakter
  latar di tepi frame.
- Kubah semak foreground di f1350 kini hanya di sudut kiri bawah — masih
  ada, tapi sebagai framing tepi, bukan penghalang.

File yang diubah: `remotion/src/videos/ribut_roblox/world.ts`,
`remotion/src/videos/ribut_roblox/story.ts` (2 framing kamera),
`.github/workflows/render-ribut-roblox.yml` (curl genteng clay),
`remotion/public/assets/clay_roof_tiles_diff_1k.jpg` (baru).

---

## Ronde Sudut — semua sudut tajam dibulatkan (30 Nov 16:15 WIB)

Penilaian pengguna 30 Nov 16:15 WIB: "MASIH KURANG HALUS ITU, SUDUT NYA
SAJA MASIH TERLALU TAJAM". Semua kotak 90° yang keras dibulatkan dengan
`RoundedBoxGeometry` (`three/addons/geometries/RoundedBoxGeometry.js`,
three 0.169 — path addons sudah dipakai proyek ini). `npx tsc --noEmit`
lolos. Durasi 98 dtk / 2940 frame, palet, tekstur PBR, kamera per kata, HUD,
caption TIDAK diubah.

### Teknik (world.ts)
- Helper baru `rboxGeo(w, h, d, r)` — radius dijepit ke
  `< setengah dimensi terkecil` (bagian tipis otomatis dapat radius kecil),
  segmen 3 (poligon wajar, tidak berlebihan).
- Helper `boxWithEdges(w, h, d, mat, r = 0,08)` (pengganti BoxGeometry +
  EdgesGeometry): kotak bulat + **outline hitam mengikuti sudut bulat via
  hull BackSide** sedikit lebih besar (offset 0,03). EdgesGeometry TIDAK
  dipakai lagi pada kotak bulat — pada geometri bulat ia menggambar garis
  faset di tiap segmen lengkung.
- Helper `rboxMesh(w, h, d, mat, r = 0,05)` — kotak bulat TANPA outline
  (bagian yang tadinya tanpa outline: atap, kusen tipis, pagar, kaki meja).
- Radius seragam per jenis: karakter 0,09 (kepala/badan/lengan/kaki/tangan);
  bangunan 0,10 (rumah, menara jam), 0,12 (koperasi); props 0,035–0,08;
  papan nama 0,05; bagian tipis dijepit otomatis (pintu 0,036, kusen 0,027).

### Yang diubah per poin
1. **Karakter** — kepala (0,62, r 0,09), badan (r 0,09), lengan, tangan,
   kaki, rambut/topi (semua via `boxWithEdges` — otomatis bulat). Wajah
   TIDAK rusak: `RoundedBoxGeometry` tidak punya grup material, jadi wajah
   dipindah ke bidang datar 0,54 di depan muka (z 0,315; muka depan kotak
   bulat tetap datar di tengah — celah tepi < 0,02, tak terlihat).
   Rok Sari/Mira (kerucut 4 sisi, bentuk tirus bukan kotak) tetap memakai
   EdgesGeometry seperti sebelumnya.
2. **Bangunan** — dinding rumah (r 0,10), koperasi (r 0,12), menara jam
   (r 0,10), pintu, kusen jendela (dijepit otomatis). Atap miring rumah +
   warung: lempeng tipis dibulatkan (r 0,05 / 0,045) + bubungan (r 0,06);
   tepi atap tidak lagi setajam silet.
3. **Props** — gerobak (badan, atap kuning r 0,035), meja/bangku (papan +
   kaki r 0,035), motor (badan/kursi/lampu), kursi sepeda, sayap soang
   (r 0,035), pagar piket + rel (r 0,022/0,018), jeruji sepeda (r 0,02).
   Batu: `DodecahedronGeometry(r, 0)` → `IcosahedronGeometry(r, 1)` —
   lebih bulat, tetap terbaca sebagai batu.
4. **Atap piramida** (koperasi + menara jam) — TIDAK diubah: bentuknya
   kerucut 4 sisi (bukan kotak); bubungan atapnya memang garis atap, bukan
   sudut 90° kotak. Diputuskan dibiarkan, bukan dibulatkan paksa.
5. **Papan nama** — kini papan fisik: papan belakang kotak bulat
   (koperasi 6,5×1,7; warung 2,3×0,65; gerobak 1,5×0,45; r 0,05) di
   belakang bidang teks (bidang teks digeser +0,01 ke depan supaya tidak
   z-fighting).
6. **Tidak diubah (sengaja):** palang silang jendela (tebal 0,02 — radius
   hasil jepit 0,009, tak terlihat, dibiarkan kotak); atap piramida;
   rok karakter; langit/gunung/awan/pohon (sudah bulat dari poles
   sebelumnya).

### Stills baru (semua dibaca + dibandingkan dengan ronde 3)
`remotion/out/ribut-stills/poles/` — 1080×1920, `--gl=swangle`:
- `f45-r4.png`, `f1350-r4.png`, `f1830-r4.png`, `f2280-r4.png`,
  `f2700-r4.png`, `f2850-r4.png` (frame sama seperti ronde 1, perbandingan
  langsung).

### Hasil perbandingan (verifikasi visual)
- **Kepala karakter: MEMBAIK JELAS** — Aldi/Sari/Mira/Dito/Pak RT kini
  berkepala bulat lembut dengan outline hitam mengikuti lengkung (f45-r4,
  f2280-r4, f2700-r4, f2850-r4); wajah (mata titik, mulut, pipi) utuh dan
  terbaca, tidak ada distorsi / z-fighting. Lengan/kaki/tangan juga tumpul.
- **Bangunan: MEMBAIK** — sudut dinding, pintu, kusen jendela kini tumpul
  (f2700-r4, f2850-r4: pintu + kusen + dinding koperasi terlihat jelas
  membulat); tepi lempeng atap rumah/warung tidak lagi setajam silet.
- **Papan nama: MEMBAIK** — kini papan fisik berbingkai bulat (f45-r4,
  f1350-r4, f2280-r4: "DESA MERAH PUTIH / DESA SUKAMAJU" dan "WARUNG TANTE
  MIRA" utuh dengan papan belakang merah + bingkai putih).
- **Props: MEMBAIK** — gerobak oranye, meja/bangku, batu kini membulat
  (f1830-r4: gerobak + meja/bangku tumpul; batu abu-abu lebih bulat).
- **Tidak berubah (sesuai rencana):** atap piramida koperasi/menara jam
  masih ber-bubungan tajam; palang jendela tetap kotak (tak terlihat);
  rok Sari/Mira tetap 4 sisi.

### Dampak waktu render (diukur, bukan asumsi)
- 10 frame batch (45–54, skala 1,0, `--concurrency 2`): 70 dtk total
  termasuk bundling/startup (~12 dtk) → ±5,8–7 dtk/frame wall. Ekstrapolasi
  2940 frame ≈ 4,7–5,7 jam di VM ini — masih di bawah timeout job 480
  menit (8 jam), tapi margin lebih tipis dari estimasi koordinator 3,5–4
  jam. Runner GitHub (2 vCPU khusus) bisa lebih cepat dari VM berbagi ini.
  Saran untuk parent: pantau kecepatan part 1 saat render 1 Des; bila
  lambat, workflow sudah resumable per part (4 part terpisah).

### Penilaian jujur — sudah halus?
**Ya, sudutnya sekarang jelas lebih halus** — karakter tetap blocky ala
Roblox tapi tidak lagi setajam pisau; bangunan dan props mengikuti. Yang
masih tajam (sadar, bukan kelalaian): bubungan atap piramida koperasi +
menara jam (bentuk atap, bukan sudut kotak), palang silang jendela
(0,02 — tak terlihat), dan tepi vertikal rok Sari/Mira (bentuk tirus).
Sisa nit lama (bukan sudut): papan "DESA ME…" di f1830 dan "SEBLAK TANTE
MIRA" di f1350-r4 masih terpotong di tepi frame (latar/framing lama);
hamparan bata luas di f2700/f2850 tetap ada (framing wide).

File yang diubah ronde ini: `remotion/src/videos/ribut_roblox/world.ts`
saja (tidak ada perubahan story.ts / workflow — file push sebelumnya
sudah mencakup workflow; yang perlu di-push ulang sebelum render 1 Des
07:30 hanya `world.ts`).
