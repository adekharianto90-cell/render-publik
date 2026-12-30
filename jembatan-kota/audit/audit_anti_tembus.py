"""audit_anti_tembus.py — gerbang pra-render anti-tembus semua proyek.

Adaptasi kampung_toolkit.py dari Claude (26 Des 2026) untuk konvensi
nyata dua dunia pengguna, tanpa menuntut collection CHAR_/GROUND:

- Sei Rotan: root karakter = Empty "AM_*" tanpa parent; part = semua
  keturunannya. Tanah = nama mengandung tanah/jalan/aspal/pematang/dll.
- Warung Bon / chibi: root karakter = armature rig karakter; part =
  mesh yang terikat armature itu (modifier ARMATURE) + keturunan rig.
  Karakter duduk di jok mobil: daftarkan di `duduk={...}`.
- Air TIDAK PERNAH collider (pengecualian hukum pengguna): nama
  mengandung air/genangan/riak/ikan dilewati. Outline, kabel di atas
  kepala, tanaman lunak (padi/bunga/rumput kecil), awan/kunang juga
  dilewati.
- Objek lingkungan hanya diaudit bila bounding box-nya dekat karakter
  (radius `jarak_maks`) supaya dunia 500 hektar tetap cepat; pohon
  satu-mesh diproxy ke batang tengah (kotak sempit), rumah/mobil
  memakai mesh aslinya karena BVH overlap + kedalaman vertex cukup.
- Clearance: tembus dilaporkan bila kedalaman > TOL_TEMBUS (8 mm);
  sentuhan permukaan (duduk di jok, genggaman) yang diizinkan hanya
  dilaporkan bila tembus lebih dalam dari toleransi itu.

Pakai di skrip build/still, SEBELUM render penuh:

    import sys; sys.path.insert(0, "~/workspace/audit-anti-tembus")
    import audit_anti_tembus as AAT
    temuan = AAT.audit_shot(karakter=["AM_wati", "AM_anak_ngaji1"],
                            kamera=bpy.context.scene.camera,
                            csv_path="qa_audit.csv")
    assert not temuan, temuan   # gerbang: jangan render bila ada temuan

Untuk karakter duduk (jok mobil/kursi): duduk={"qennan", "sinta"}.
Nama karakter chibi = nama rig/armature-nya.
"""
import csv
import math
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kampung_toolkit_claude as kt

TOL_TEMBUS = kt.TOL_TEMBUS          # 8 mm
TOL_TANAH = 0.02                    # kaki: toleransi 2 cm (alas kaki chibi)
SAFE_X = kt.SAFE_X                  # (0.06, 0.88)
SAFE_Y = kt.SAFE_Y                  # (0.33, 0.90) bawah = subtitle/UI

KATA_AIR = ("air", "genangan", "riak", "ikan", "sungai_air")
KATA_LEWAT = ("outline", "kabel", "awan", "cumulus", "kunang", "padi",
              "bunga", "flower", "rumpun_rumput", "capung", "kupu",
              "burung", "teks", "subtitle", "bayangan", "shadow")
KATA_TANAH = ("tanah", "jalan", "aspal", "setapak", "pematang",
              "lumpur", "halaman", "lapangan", "teras", "platform",
              "geladak", "dasar_", "lantai", "ground", "grass",
              "rumput_dasar", "marka", "bund")
KATA_POHON = ("pohon", "beringin", "kelapa", "mangga", "jati",
              "mahoni", "pinus")
# sentuhan yang sah: hanya tembus dalam yang dilaporkan
KATA_SENTUH_SAH = ("jok", "kursi", "bangku", "setir", "dasbor",
                   "dashboard", "ember", "gelas", "hp", "ponsel",
                   "amplop", "karung", "senter", "telur", "cangkang")


def _mengandung(nama, kata):
    n = nama.lower()
    return any(k in n for k in kata)


def _root_karakter(nama):
    """Cari root karakter: objek persis bernama itu, atau armature yang
    namanya mengandung nama karakter (chibi)."""
    o = bpy.data.objects.get(nama)
    if o:
        return o
    for o in bpy.data.objects:
        if o.type == "ARMATURE" and nama.lower() in o.name.lower():
            return o
    return None


def _part_karakter(root):
    """Semua mesh part karakter: keturunan root + mesh ber-armature root."""
    parts = {o.name: o for o in root.children_recursive
             if o.type == "MESH" and not o.hide_render
             and "outline" not in o.name.lower()}
    if root.type == "ARMATURE":
        for o in bpy.data.objects:
            if o.type != "MESH" or o.hide_render:
                continue
            if "outline" in o.name.lower():
                continue
            for m in o.modifiers:
                if m.type == "ARMATURE" and m.object is root:
                    parts[o.name] = o
    return list(parts.values())


def _bbox(obj):
    cs = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    lo = Vector([min(c[i] for c in cs) for i in range(3)])
    hi = Vector([max(c[i] for c in cs) for i in range(3)])
    return lo, hi


class _ProxyPohon:
    """Pohon satu mesh (batang+kanopi): proxy kotak batang di tengah
    supaya kanopi di atas kepala tidak dituduh menembus karakter."""

    def __init__(self, geo):
        cx = (geo.lo.x + geo.hi.x) / 2
        cy = (geo.lo.y + geo.hi.y) / 2
        r = 0.22
        self.name = geo.name + " (proxy batang)"
        self.lo = Vector((cx - r, cy - r, geo.lo.z))
        self.hi = Vector((cx + r, cy + r, min(geo.hi.z, geo.lo.z + 2.2)))
        self.verts = [Vector((x, y, z))
                      for x in (self.lo.x, self.hi.x)
                      for y in (self.lo.y, self.hi.y)
                      for z in (self.lo.z, self.hi.z)]
        from mathutils.bvhtree import BVHTree
        tris = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5),
                (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6),
                (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
        self.bvh = BVHTree.FromPolygons(self.verts, tris)
        self.closed = True


def audit_shot(karakter, kamera=None, duduk=(), jarak_maks=4.0,
               csv_path=None, label=""):
    """Audit satu frame/shot yang sedang terpose.

    karakter: daftar nama root (AM_wati / nama rig chibi).
    duduk: nama karakter yang duduk (tidak dicek menapak tanah).
    Return: daftar temuan (subjek, masalah). Kosong = lolos gerbang.
    """
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    temuan = []

    actors = {}
    for nama in karakter:
        root = _root_karakter(nama)
        if root is None:
            temuan.append((nama, "root karakter tidak ditemukan"))
            continue
        parts = [kt.Geo(o, dg) for o in _part_karakter(root)]
        parts = [p for p in parts if p.verts and p.bvh]
        if not parts:
            temuan.append((nama, "tidak ada part mesh terlihat"))
            continue
        actors[nama] = parts
        # tandai role/owner sesuai saran Claude (untuk audit lanjutan)
        root["role"] = "char"
        root["owner"] = nama

    if not actors:
        return temuan

    # pusat semua karakter untuk saringan jarak lingkungan
    pusat = [v for parts in actors.values() for p in parts
             for v in (p.lo, p.hi)]
    c_lo = Vector([min(v[i] for v in pusat) for i in range(3)])
    c_hi = Vector([max(v[i] for v in pusat) for i in range(3)])
    milik_karakter = {p.name for parts in actors.values() for p in parts}

    others, ground = [], []
    for o in scene.objects:
        if o.type not in {"MESH", "CURVE", "FONT"} or o.hide_render:
            continue
        if o.name in milik_karakter:
            continue
        if _mengandung(o.name, KATA_AIR) or _mengandung(o.name, KATA_LEWAT):
            continue
        lo, hi = _bbox(o)
        if hi.x < c_lo.x - jarak_maks or lo.x > c_hi.x + jarak_maks \
                or hi.y < c_lo.y - jarak_maks or lo.y > c_hi.y + jarak_maks:
            continue
        g = kt.Geo(o, dg)
        if not g.verts or not g.bvh:
            continue
        if _mengandung(o.name, KATA_TANAH):
            ground.append(g)
        else:
            # proxy batang hanya untuk pohon yang bbox-nya memang
            # sebatang pohon; mesh pulau/kelompok besar (mis.
            # pohon_05_island) memakai mesh aslinya agar pusat bbox
            # tidak salah dituduh batang.
            if _mengandung(o.name, KATA_POHON) and (g.hi.z - g.lo.z) > 2.5 \
                    and (g.hi.x - g.lo.x) <= 5.0 and (g.hi.y - g.lo.y) <= 5.0:
                g = _ProxyPohon(g)
            others.append(g)

    names = sorted(actors)
    for i, an in enumerate(names):
        parts = actors[an]
        # 1) tembus lingkungan/prop
        for a in parts:
            for b in others:
                if not kt.box_hit(a, b):
                    continue
                d = max(kt.depth(a, b), kt.depth(b, a))
                if d > TOL_TEMBUS:
                    temuan.append((an, f"tembus {d*1000:.0f} mm: "
                                       f"{a.name} x {b.name}"))
                elif _mengandung(b.name, KATA_SENTUH_SAH):
                    pass  # sentuhan sah dalam toleransi
                elif a.bvh.overlap(b.bvh) and d > 0.002:
                    temuan.append((an, f"sentuh/tembus tipis "
                                       f"{d*1000:.0f} mm: {a.name} x {b.name}"))
        # 2) tembus karakter lain
        for bn in names[i + 1:]:
            for a in parts:
                for b in actors[bn]:
                    if not kt.box_hit(a, b):
                        continue
                    d = max(kt.depth(a, b), kt.depth(b, a))
                    if d > TOL_TEMBUS:
                        temuan.append((an, f"tembus karakter {d*1000:.0f} mm: "
                                           f"{a.name} x {bn}/{b.name}"))
        # 3) melayang / tenggelam (raycast kaki ke tanah)
        if an not in duduk:
            low = min((v for p in parts for v in p.verts),
                      key=lambda v: v.z)
            zs = []
            for g in ground:
                hit = g.bvh.ray_cast(
                    Vector((low.x, low.y, low.z + 0.5)),
                    Vector((0, 0, -1)))[0]
                if hit:
                    zs.append(hit.z)
            if not zs:
                temuan.append((an, "tidak ada tanah di bawah kaki "
                                   f"({low.x:.2f},{low.y:.2f})"))
            else:
                gap = low.z - max(zs)
                if abs(gap) > TOL_TANAH:
                    kind = "melayang" if gap > 0 else "tenggelam"
                    temuan.append((an, f"{kind} {abs(gap)*1000:.0f} mm"))

    # 4) framing: kepala subjek dalam safe zone + tidak terhalang
    cam = kamera or scene.camera
    if cam is not None:
        for an, parts in actors.items():
            kepala = [p for p in parts
                      if "kepala" in p.name.lower()
                      or "head" in p.name.lower()] or parts
            pts = [world_to_camera_view(scene, cam, v)
                   for p in kepala for v in p.verts]
            xs = [p.x for p in pts]
            ys = [p.y for p in pts]
            if min(p.z for p in pts) <= 0:
                temuan.append((an, "kepala di belakang kamera"))
            elif min(xs) < SAFE_X[0] or max(xs) > SAFE_X[1] \
                    or min(ys) < SAFE_Y[0] or max(ys) > SAFE_Y[1]:
                temuan.append((an, f"kepala keluar safe zone "
                                   f"x {min(xs):.2f}-{max(xs):.2f} "
                                   f"y {min(ys):.2f}-{max(ys):.2f}"))
            center = sum((v for p in kepala for v in p.verts), Vector()) \
                / sum(len(p.verts) for p in kepala)
            origin = cam.matrix_world.translation
            vec = center - origin
            hit, _, _, _, obj, _ = scene.ray_cast(
                dg, origin, vec.normalized(), distance=vec.length)
            # kaca/kabin mobil tembus pandang di framing dasbor:
            # bukan penghalang wajah
            if hit and obj.name not in milik_karakter \
                    and not _mengandung(obj.name, KATA_AIR + KATA_LEWAT
                                        + ("kaca", "kabin", "glass")):
                temuan.append((an, f"kepala terhalang {obj.name}"))

    # buang duplikat, urutkan
    temuan = sorted(set(temuan))
    print(f"AUDIT_ANTI_TEMBUS {label} karakter={names} "
          f"lingkungan={len(others)} tanah={len(ground)} "
          f"temuan={len(temuan)}", flush=True)
    for who, msg in temuan:
        print(f"  TEMUAN {who}: {msg}", flush=True)
    if csv_path:
        with open(csv_path, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["shot", "subjek", "masalah"])
            for who, msg in temuan:
                w.writerow([label, who, msg])
    return temuan
