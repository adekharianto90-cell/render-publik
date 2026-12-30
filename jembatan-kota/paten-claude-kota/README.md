# Paten Objek Claude — Dunia Kota Semen Bicara

Dipatenkan 30 Des 2026 dari unduhan browser sess-3144314704 (kode Claude
satu objek sekali minta, urutan DAFTAR-OBJEK-CLAUDE.md). File di folder
ini adalah ASLI apa adanya — jangan diubah; integrasi lewat loader
`../dunia_kota.py` (strip scene-clear/kamera/lampu/tanah duplikat,
offset/rotasi/skala penempatan di `../buat_stills.py`).

| File | Objek | Penempatan di dunia |
|---|---|---|
| 01_karung_semen.py | tumpukan karung di palet + karung terbuka berlabel SEMEN 50 kg + pasir/sekop/ember | tumpukan kiri lahan (skala 1,15); instans kedua disaring karung terbuka saja = karung aktor tengah (skala 1,35, trigger close-up "semen") |
| 02_gedung_kota_ruko.py | 3 unit ruko 3 lantai, rolling door, AC, papan nama, tandon | latar belakang lahan y=7 (skala 0,95), fasad menghadap jalan |
| 03_pagar_seng_proyek.py | pagar seng gelombang keliling + gerbang 2 daun + papan peringatan + spanduk | keliling lahan skala 1,22; pagar depan tengah + gerbang dibuang loader (bukaan menghadap jalan/kamera), plank isi lahan di jalur saluran dibuang |
| 04_drainase_u_ditch.py | U-ditch pracetak bersegmen + penutup berlubang + air mengalir (driver riak) + pipa besi + kain karung | tepi belakang lahan memanjang sumbu X (rotZ 90), trigger sorot "drainase"; pipa besi samping dibuang (melayang melintasi lahan) |
| 05_molen.py | molen drum miring + rangka/roda/mesin diesel/corong/sekop/ember | kanan lahan rotZ -24 skala 0,95; drum diputar animasi.py via molen_poros |
| 06_gerobak_dorong.py | gerobak bak baja isi adukan + sekop + roda | tengah-kanan lahan rotZ 28 |
| 07_warung_kaki_lima.py | warung gerobak etalase kaca + tenda/atap seng + lampu gantung + bangku plastik | seberang saluran kanan belakang skala 0,9 |
| 08_tiang_lampu_kota.py | tiang lampu melengkung LED menyala + spanduk | 2 instans di trotoar kiri/kanan, lengan menyorot jalan |
| 09_hebel_bata_pasir_berterpal.py | tumpukan hebel + bata merah di palet + gundukan pasir berterpal + sekop/ember | kanan lahan rotZ -14 |

Belum ada: crane menara (daftar #9 lama) — file ke-9 yang datang adalah
hebel/bata/pasir; crane tidak dipasang.

## Patch loader (asli tidak diubah, di dunia_kota.py)
- 03: `mix()` memberi float ke soket RGBA ShaderNodeMix pada cabang
  karat Metallic → ValueError di Blender 4.5.17 dan 5.3.1. Patch:
  float dibungkus `(v,v,v,1)` untuk soket warna.
- 04: `panjang/tengah` didefinisikan di seksi aspal yang di-strip →
  didefinisikan ulang sebelum seksi air. Warna air asli hijau gelap
  keruh → diganti biru bening (hukum dunia: air biru bening),
  transmission 0,85→0,45.
- 05: snapshot objek drum sebelum seksi rangka (`__DRUM_OBJS`) supaya
  drum bisa berputar di animasi.
- Semua: `scene` + `link(ob)` (01) disediakan loader karena definisinya
  ada di blok BERSIHKAN SCENE yang di-strip.

## 5 istilah paten
Tiap file Claude membawa Procedural Noise + Bump Mapping + Roughness
Map + AO node di materialnya; Directional Shadow dari matahari proyek
(sudut 0,8°), view transform Standard, Emissive Bloom untuk lampu
warung/tiang/mobil. Dicek pada still 16 shot.
