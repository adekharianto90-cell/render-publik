# anti_tembus.py — sistem anti-tembus desa-tetap (perintah pengguna
# 20 Des 2026 03:32 WIB: "buat semua karakter dan objek di desa tetap
# menjadi anti tembus, kecuali air").
#
# Cara pakai di skrip animasi/still video (setelah import gaya_asalmula):
#   import anti_tembus as AT
#   at = AT.AntiTembus()            # collider statis otomatis dari scene
#   at.daftar_semua_penduduk()      # 13 root AM_* jadi penggerak
#   at.daftar(bebek_root, radius=0.22)   # hewan/prop bergerak lain
#   ... tiap frame, SETELAH posisi semua penggerak diatur pemanggil:
#   at.selesaikan()                 # dorong-keluar, sebelum render
#
# Aturan:
# - Karakter vs karakter, karakter vs objek, hewan/prop bergerak vs
#   semuanya: tidak boleh menembus. Resolusi dorong-keluar (push-out)
#   lingkaran (penggerak) lawan AABB (objek statis) dan lingkaran lawan
#   lingkaran (sesama penggerak), diulang beberapa iterasi per frame
#   supaya tidak bergetar/melesat.
# - PENGECUALIAN AIR: air BUKAN collider. Karakter/hewan/objek boleh
#   masuk/menembus genangan sawah, saluran, parit, kolam, sungai,
#   selokan. Daftar pengecualian eksplisit: KATA_AIR di bawah (nama
#   objek / nama material). Riak dan ikan di air juga bukan collider.
# - Tanah di bawah air tetap anti-tembus: kaki tidak tenggelam menembus
#   tanah/lumpur/pematang. Itu dijaga lantai zona (daftar_zona_lantai)
#   + lantai bawaan; permukaan air sendiri tidak menahan siapa pun.
# - Objek statis terdaftar OTOMATIS dari isi scene (bukan daftar manual):
#   semua mesh terlihat yang bukan tanah/jalan/rumput/tanaman kecil/
#   kanopi di atas kepala/bagian karakter. Prop cerita baru yang
#   ditambahkan skrip video sebelum AntiTembus() dibuat ikut terdaftar;
#   prop yang dibuat sesudahnya: panggil at.daftar_statis(obj) atau
#   at.segarkan_statis().
# - Penggerak yang sedang duduk/berdiri di atas objek (kaki di atas
#   permukaan atas collider, mis. duduk di bangku, naik rampa kandang)
#   tidak didorong menyamping oleh objek itu.
#
# Modul ini tidak mengubah file .blend apa pun dan tidak menyentuh
# tampilan/cahaya/kamera. Inti hitungnya murni Python (bisa diuji
# tanpa Blender: lihat uji_anti_tembus.py).
import math

# --- pengecualian AIR (eksplisit): nama objek/material mengandung kata
# ini = air, BUKAN collider, boleh ditembus siapa pun.
KATA_AIR = ("air", "genangan", "riak")
# benda hidup di dalam/di atas air juga bukan collider
KATA_DI_AIR = ("ikan",)
# kabel listrik di atas kepala (jaringan tiang+kabel 20 Des 2026):
# bukan collider; tiang listriknya sendiri (batang_tiang_listrik)
# mesh di tanah = collider statis otomatis.
KATA_KABEL = ("kabel_listrik", "kabel_sambungan", "kabel_turun")
# tanah & permukaan yang diinjak: bukan collider menyamping,
# ketinggiannya dijaga lewat lantai zona.
KATA_TANAH = ("tanah", "jalan", "setapak", "pematang", "lumpur",
              "rumput", "grass", "marka", "garis_tepi", "tepi_petak",
              "tepi_saluran", "aspal", "halaman", "lapangan",
              "dasar_saluran", "dasar_sungai", "parit_dasar", "tebing",
              "bund", "geladak", "batu_loncatan", "platform", "teras")
# tanaman kecil/lunak yang wajar dilewati kaki (bukan tembok).
# Semak, batang singkong, daun rendah tetap collider (objek padat).
KATA_LUNAK = ("padi", "flower", "bunga", "kunang", "burung",
              "kupu", "capung", "rumpun_rumput")
# pohon satu mesh (batang+kanopi, AABB selebar kanopi): collider-nya
# dikecilkan ke batang di tengah, bukan seluruh tajuk.
KATA_POHON_UTUH = ("pohon", "pinus", "beringin", "kelapa", "mangga",
                   "jati", "mahoni")
# bagian tubuh karakter/hewan: collider-nya lingkaran root-nya,
# bukan tiap mesh bagian (alis/mata/lengan/...).
KOLEKSI_KARAKTER = ("Penduduk_AsalMula",)
AWALAN_HEWAN = ("bebek_", "anjing", "musang", "kambing", "ayam_",
                "kucing", "burung_")
# kanopi/daun di atas tinggi ini tidak menghalangi badan
Z_KANOPI = 1.95
# benda sangat kecil & rendah di tanah (brondolan, kerikil): dilewati
UKURAN_MIN = 0.14
TINGGI_MIN = 0.30


def _mengandung(nama, kata_kata):
    n = nama.lower()
    return any(k in n for k in kata_kata)


class Penggerak:
    """Satu benda bergerak: root Blender (punya .location) atau titik
    uji sederhana. radius = jari-jari lingkaran badan di bidang XY,
    tinggi = tinggi badan dari kaki (untuk uji tumpang-tindih Z)."""
    __slots__ = ("obj", "nama", "radius", "tinggi", "terkunci",
                 "lantai", "x", "y", "z")

    def __init__(self, obj, radius, tinggi=1.6, terkunci=False,
                 lantai=None, nama=None):
        self.obj = obj
        self.nama = nama or getattr(obj, "name", "penggerak")
        self.radius = float(radius)
        self.tinggi = float(tinggi)
        self.terkunci = terkunci      # True: tidak ikut terdorong
        self.lantai = lantai          # z kaki minimum khusus (opsional)
        self.x = self.y = self.z = 0.0
        self.ambil()

    def ambil(self):
        loc = self.obj.location
        self.x, self.y, self.z = float(loc.x), float(loc.y), float(loc.z)

    def tulis(self):
        self.obj.location.x = self.x
        self.obj.location.y = self.y
        self.obj.location.z = self.z


class AntiTembus:
    def __init__(self, scene_objects=None, lantai_bawaan=-0.14,
                 bangun_statis=True, abaikan=()):
        """scene_objects: iterable objek Blender; None = bpy.data.objects.
        lantai_bawaan: z kaki terendah yang diizinkan di mana pun
        (lumpur sawah -0,135; jadi kaki boleh masuk air sampai lumpur,
        tidak menembus tanah di bawahnya).
        abaikan: awalan nama prop bergerak cerita (bagian-bagiannya
        jangan jadi collider statis; root-nya didaftarkan daftar())."""
        self.abaikan = tuple(abaikan)
        self.penggerak = []
        self.statis = []        # (minx,miny,maxx,maxy,minz,maxz,nama)
        self.zona_lantai = []   # (minx,miny,maxx,maxy,z_lantai,nama)
        self.lantai_bawaan = lantai_bawaan
        self._grid = {}
        self._sel = 2.0
        self.laporan_statis = {}
        if bangun_statis:
            if scene_objects is None:
                import bpy
                scene_objects = list(bpy.data.objects)
            self.bangun_statis(scene_objects)
            try:
                self.zona_lantai_desa = self.daftar_zona_lantai_desa()
            except Exception:
                self.zona_lantai_desa = []

    # ---------- pendaftaran ----------
    def daftar(self, obj, radius=0.40, tinggi=1.6, terkunci=False,
               lantai=None, nama=None):
        p = Penggerak(obj, radius, tinggi, terkunci, lantai, nama)
        self.penggerak.append(p)
        return p

    def daftar_semua_penduduk(self, radius_dewasa=0.40):
        """Semua root AM_* (13 penduduk) jadi penggerak. Kepala bulat
        besar diameter 0,77 -> radius 0,40; anak skala 0,68 -> 0,27."""
        import bpy
        hasil = []
        for o in bpy.data.objects:
            if o.name.startswith("AM_") and o.parent is None:
                skala = max(o.scale.x, o.scale.y)
                hasil.append(self.daftar(
                    o, radius=radius_dewasa * skala,
                    tinggi=1.6 * o.scale.z))
        return hasil

    def daftar_zona_lantai(self, minx, miny, maxx, maxy, z, nama=""):
        """Tanah di bawah air / pematang: kaki tidak boleh di bawah z
        di dalam kotak ini. Contoh petak sawah lumpur z=-0,12."""
        self.zona_lantai.append((minx, miny, maxx, maxy, z, nama))

    def daftar_zona_lantai_desa(self):
        """Zona lantai bawaan desa-tetap dari objek scene sendiri:
        lumpur petak sawah (di bawah genangan air z -0,07), puncak
        pematang sawah/saluran (tanah pinggiran di atas air), dasar
        saluran/parit/sungai. Kaki boleh masuk air, tidak menembus
        tanah di bawahnya, dan terangkat ke pematang bila melintasinya
        (skrip animasi tetap mengatur z jalur; ini jaring pengaman)."""
        import bpy
        aturan = (("tanah_sawah", "atas"),        # lumpur -0,11
                   ("pematang_sawah", "atas"),     # puncak 0,16
                   ("pematang_saluran", "atas"),   # puncak 0,10
                   ("dasar_saluran", "atas"),      # 0,02 di bawah air 0,06
                   ("parit_dasar", "atas"),
                   ("dasar_sungai", "atas"),
                   ("mushola_teras", "atas"),
                   ("balai_desa_teras", "atas"))
        dibuat = []
        for o in bpy.data.objects:
            if o.type != 'MESH':
                continue
            for awalan, _mode in aturan:
                if o.name.startswith(awalan):
                    minx, miny, maxx, maxy, minz, maxz = self._aabb(o)
                    self.daftar_zona_lantai(minx, miny, maxx, maxy,
                                            maxz, o.name)
                    dibuat.append((o.name, round(maxz, 3)))
                    break
        return dibuat

    def _alasan_lewat(self, o):
        """None = jadi collider statis; selain itu alasan dilewati."""
        if o.type != 'MESH':
            return "bukan_mesh"
        if o.hide_render:
            return "tersembunyi"
        nama = o.name
        mats = [s.material.name for s in o.material_slots if s.material]
        if _mengandung(nama, KATA_AIR) or any(
                _mengandung(m, KATA_AIR) for m in mats):
            return "AIR_dikecualikan"
        if _mengandung(nama, KATA_DI_AIR):
            return "di_air"
        if _mengandung(nama, KATA_KABEL):
            return "kabel_di_atas_kepala"
        # bagian karakter: root AM_* / koleksi penduduk
        p = o
        while p is not None:
            if p.name.startswith("AM_"):
                return "bagian_karakter"
            p = p.parent
        if any(c.name in KOLEKSI_KARAKTER for c in o.users_collection):
            return "bagian_karakter"
        if nama.lower().startswith(AWALAN_HEWAN):
            return "bagian_hewan"
        if self.abaikan and nama.startswith(self.abaikan):
            return "prop_bergerak_diabaikan"
        if _mengandung(nama, KATA_TANAH):
            return "tanah_di_injak"
        if _mengandung(nama, KATA_LUNAK):
            return "tanaman_lunak"
        return None

    def _aabb(self, o):
        from mathutils import Vector
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        return (min(v.x for v in cs), min(v.y for v in cs),
                max(v.x for v in cs), max(v.y for v in cs),
                min(v.z for v in cs), max(v.z for v in cs))

    def daftar_statis(self, o, paksa=False):
        """Daftarkan satu objek statis. Mengembalikan True bila masuk."""
        if not paksa:
            alasan = self._alasan_lewat(o)
            if alasan:
                self.laporan_statis[alasan] = \
                    self.laporan_statis.get(alasan, 0) + 1
                return False
        minx, miny, maxx, maxy, minz, maxz = self._aabb(o)
        if minz > Z_KANOPI:
            self.laporan_statis["kanopi_di_atas_kepala"] = \
                self.laporan_statis.get("kanopi_di_atas_kepala", 0) + 1
            return False
        if (_mengandung(o.name, KATA_POHON_UTUH)
                and maxx - minx > 2.2 and maxy - miny > 2.2
                and maxz > 2.5):
            # batang di tengah AABB kanopi: kotak 0,7 x 0,7 m
            cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
            self._tambah_statis(cx - 0.35, cy - 0.35, cx + 0.35,
                                cy + 0.35, 0.0, maxz, o.name + " (batang)")
            self.laporan_statis["pohon_dikecilkan_ke_batang"] = \
                self.laporan_statis.get("pohon_dikecilkan_ke_batang", 0) + 1
            return True
        if (maxx - minx < UKURAN_MIN and maxy - miny < UKURAN_MIN
                and maxz < TINGGI_MIN):
            self.laporan_statis["benda_kecil_di_tanah"] = \
                self.laporan_statis.get("benda_kecil_di_tanah", 0) + 1
            return False
        self._tambah_statis(minx, miny, maxx, maxy, minz, maxz, o.name)
        return True

    def _tambah_statis(self, minx, miny, maxx, maxy, minz, maxz, nama):
        idx = len(self.statis)
        self.statis.append((minx, miny, maxx, maxy, minz, maxz, nama))
        c = self._sel
        for gx in range(int(math.floor(minx / c)),
                        int(math.floor(maxx / c)) + 1):
            for gy in range(int(math.floor(miny / c)),
                            int(math.floor(maxy / c)) + 1):
                self._grid.setdefault((gx, gy), []).append(idx)

    def tambah_kotak_statis(self, minx, miny, maxx, maxy, minz, maxz,
                            nama="kotak"):
        """Collider statis manual (untuk uji / prop tanpa mesh)."""
        self._tambah_statis(minx, miny, maxx, maxy, minz, maxz, nama)

    def bangun_statis(self, objects):
        for o in objects:
            self.daftar_statis(o)
        self.laporan_statis["collider_statis"] = len(self.statis)
        return len(self.statis)

    def segarkan_statis(self):
        """Bangun ulang collider statis dari scene saat ini (setelah
        skrip video menambah prop cerita baru). Penggerak tetap."""
        import bpy
        self.statis = []
        self._grid = {}
        self.laporan_statis = {}
        return self.bangun_statis(list(bpy.data.objects))

    # ---------- penyelesaian per frame ----------
    def _statis_dekat(self, x, y, r):
        c = self._sel
        terlihat = set()
        for gx in range(int(math.floor((x - r) / c)),
                        int(math.floor((x + r) / c)) + 1):
            for gy in range(int(math.floor((y - r) / c)),
                            int(math.floor((y + r) / c)) + 1):
                for idx in self._grid.get((gx, gy), ()):
                    if idx not in terlihat:
                        terlihat.add(idx)
                        yield self.statis[idx]

    def _dorong_dari_kotak(self, p, kotak):
        minx, miny, maxx, maxy, minz, maxz, _nama = kotak
        # uji Z: badan penggerak harus bertumpang tindih dengan kotak;
        # kaki di atas permukaan atas (duduk/naik) = tidak didorong.
        if p.z >= maxz - 0.04 or p.z + p.tinggi <= minz + 0.02:
            return 0.0
        cx = min(max(p.x, minx), maxx)
        cy = min(max(p.y, miny), maxy)
        dx, dy = p.x - cx, p.y - cy
        d2 = dx * dx + dy * dy
        if d2 > p.radius * p.radius:
            return 0.0
        if d2 > 1e-12:
            d = math.sqrt(d2)
            geser = p.radius - d
            p.x += dx / d * geser
            p.y += dy / d * geser
            return geser
        # pusat lingkaran di dalam kotak: keluar lewat sisi terdekat
        sisi = [(p.x - minx, -1, 0), (maxx - p.x, 1, 0),
                (p.y - miny, 0, -1), (maxy - p.y, 0, 1)]
        jarak, sx, sy = min(sisi)
        geser = jarak + p.radius
        p.x += sx * geser
        p.y += sy * geser
        return geser

    def _dorong_antar_penggerak(self, a, b):
        if a.terkunci and b.terkunci:
            return 0.0
        # uji Z: yang satu di atas yang lain (digendong/naik) dilewati
        if a.z >= b.z + b.tinggi - 0.04 or b.z >= a.z + a.tinggi - 0.04:
            return 0.0
        dx, dy = b.x - a.x, b.y - a.y
        perlu = a.radius + b.radius
        d2 = dx * dx + dy * dy
        if d2 >= perlu * perlu:
            return 0.0
        if d2 > 1e-12:
            d = math.sqrt(d2)
            ux, uy = dx / d, dy / d
        else:
            ux, uy, d = 1.0, 0.0, 0.0
        tumpang = perlu - d
        if a.terkunci:
            b.x += ux * tumpang; b.y += uy * tumpang
        elif b.terkunci:
            a.x -= ux * tumpang; a.y -= uy * tumpang
        else:
            setengah = tumpang / 2.0
            a.x -= ux * setengah; a.y -= uy * setengah
            b.x += ux * setengah; b.y += uy * setengah
        return tumpang

    def _jaga_lantai(self, p):
        """Kaki tidak menembus tanah di bawah air/pematang."""
        lantai = self.lantai_bawaan
        if p.lantai is not None:
            lantai = max(lantai, p.lantai)
        for minx, miny, maxx, maxy, z, _n in self.zona_lantai:
            if minx <= p.x <= maxx and miny <= p.y <= maxy:
                lantai = max(lantai, z)
        if p.z < lantai:
            p.z = lantai
            return True
        return False

    def selesaikan(self, iterasi=4):
        """Panggil tiap frame setelah posisi diatur, sebelum render.
        Mengembalikan geseran terbesar (m) untuk pemantauan QA."""
        for p in self.penggerak:
            p.ambil()
        terbesar = 0.0
        for _ in range(iterasi):
            bergerak = 0.0
            for p in self.penggerak:
                if p.terkunci:
                    continue
                for kotak in self._statis_dekat(p.x, p.y, p.radius):
                    bergerak = max(bergerak,
                                   self._dorong_dari_kotak(p, kotak))
            for i in range(len(self.penggerak)):
                for j in range(i + 1, len(self.penggerak)):
                    bergerak = max(bergerak, self._dorong_antar_penggerak(
                        self.penggerak[i], self.penggerak[j]))
            terbesar = max(terbesar, bergerak)
            if bergerak < 1e-6:
                break
        for p in self.penggerak:
            if not p.terkunci:
                self._jaga_lantai(p)
            p.tulis()
        return terbesar

    def audit(self):
        """Daftar tembusan yang masih ada saat ini [(a, b, tumpang_m)].
        Untuk QA: hasil kosong = bersih. Air tidak pernah muncul di
        sini karena air memang bukan collider."""
        for p in self.penggerak:
            p.ambil()
        hasil = []
        for p in self.penggerak:
            for kotak in self._statis_dekat(p.x, p.y, p.radius):
                minx, miny, maxx, maxy, minz, maxz, nama = kotak
                if p.z >= maxz - 0.04 or p.z + p.tinggi <= minz + 0.02:
                    continue
                cx = min(max(p.x, minx), maxx)
                cy = min(max(p.y, miny), maxy)
                d = math.hypot(p.x - cx, p.y - cy)
                if d < p.radius - 1e-6:
                    hasil.append((p.nama, nama, round(p.radius - d, 4)))
        for i in range(len(self.penggerak)):
            for j in range(i + 1, len(self.penggerak)):
                a, b = self.penggerak[i], self.penggerak[j]
                if a.z >= b.z + b.tinggi - 0.04 or \
                        b.z >= a.z + a.tinggi - 0.04:
                    continue
                d = math.hypot(b.x - a.x, b.y - a.y)
                perlu = a.radius + b.radius
                if d < perlu - 1e-6:
                    hasil.append((a.nama, b.nama, round(perlu - d, 4)))
        return hasil
