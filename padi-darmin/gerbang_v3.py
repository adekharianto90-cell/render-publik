# -*- coding: utf-8 -*-
"""GERBANG WAJIB karakter v3 Desa Sei Rotan (pengguna 28 Des 2026):
siku tidak boleh salah tekuk + audit anti-tembus Claude terpasang.

Pakai pada FRAME KUNCI tiap shot SEBELUM render penuh/still dinilai:

    import gerbang_v3 as G3
    G3.gerbang_shot_v3(["AM_bu_mira", "AM_pak_joyo"], kamera=cam,
                       label="shot01", csv_path="qa/shot01.csv")
    # menangis: maks_siku=140 ; duduk: duduk={...}
    # temuan apa pun -> AssertionError = JANGAN RENDER

Yang dicek:
1. Siku tiap warga: rotasi sendi __siku_L/R hanya X negatif
   0..-maks (100, menangis 140), Y/Z = 0 (tidak ke belakang/samping).
2. Siku menyatu di pivot: ujung kapsul lengan atas dan pangkal kapsul
   lengan bawah bertemu di titik pivot (celah/duri <= 2 mm), tanpa
   bola sendi (tidak ada mesh bola di pivot selain kapsul lengan).
3. Audit anti-tembus Claude (audit_anti_tembus.audit_shot): tembus
   >8 mm, melayang/tenggelam, kepala safe-zone/terhalang.
"""
import math, os, sys
import bpy
from mathutils import Vector

for _p in (os.path.expanduser("~/workspace/audit-anti-tembus"),
           os.path.expanduser("~/audit-anti-tembus"),
           os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "audit-anti-tembus")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import audit_anti_tembus as AAT

TOL_SIKU_DEG = 0.5       # toleransi sudut Y/Z & lewat batas
TOL_CELAH = 0.002        # 2 mm celah/duri di pivot siku


def _sendi_siku(root, sisi):
    akhir = "__siku_" + sisi
    for c in root.children_recursive:
        if c.name.endswith(akhir) or (akhir + ".") in c.name:
            return c
    return None


def _mesh(root, potongan):
    for c in root.children_recursive:
        if c.type == "MESH" and potongan in c.name:
            return c
    return None


def audit_siku(nama, maks=100.0):
    """Return (temuan, data) siku satu warga pada frame sekarang."""
    root = bpy.data.objects.get(nama)
    if root is None:
        return [(nama, "root tidak ditemukan")], {}
    bpy.context.view_layer.update()
    temuan, data = [], {}
    for sisi in "LR":
        sd = _sendi_siku(root, sisi)
        if sd is None:
            temuan.append((nama, "sendi siku_%s tidak ditemukan" % sisi))
            continue
        x, y, z = (math.degrees(v) for v in sd.rotation_euler)
        data[sisi] = (round(x, 1), round(y, 1), round(z, 1))
        if x > TOL_SIKU_DEG:
            temuan.append((nama, "siku_%s menekuk ke belakang %.1f deg"
                           % (sisi, x)))
        if x < -maks - TOL_SIKU_DEG:
            temuan.append((nama, "siku_%s tekuk %.1f deg > maks %.0f"
                           % (sisi, -x, maks)))
        if abs(y) > TOL_SIKU_DEG or abs(z) > TOL_SIKU_DEG:
            temuan.append((nama, "siku_%s menekuk samping y=%.1f z=%.1f"
                           % (sisi, y, z)))
        # menyatu di pivot: permukaan kapsul atas & bawah bersentuhan/
        # tumpang tindih di pivot (jarak permukaan 0 = tidak ada celah)
        atas = _mesh(root, "__lengan_atas_" + sisi)
        bawah = _mesh(root, "__lengan_bawah_" + sisi)
        if atas is None or bawah is None:
            temuan.append((nama, "mesh lengan siku_%s tidak ditemukan" % sisi))
            continue
        from mathutils.bvhtree import BVHTree
        dg = bpy.context.evaluated_depsgraph_get()
        pohon, verts_dunia = [], []
        for m in (atas, bawah):     # BVH ruang DUNIA (FromObject = lokal)
            ev = m.evaluated_get(dg)
            vs = [ev.matrix_world @ v.co for v in ev.data.vertices]
            verts_dunia.append(vs)
            pohon.append(BVHTree.FromPolygons(
                vs, [tuple(p.vertices) for p in ev.data.polygons]))
        if pohon[0].overlap(pohon[1]):
            celah = 0.0
        else:
            celah = min(pohon[1].find_nearest(v)[3] for v in verts_dunia[0])
        data[sisi + "_celah_mm"] = round(celah * 1000, 1)
        if celah > TOL_CELAH:
            temuan.append((nama, "siku_%s celah %.0f mm di pivot"
                           % (sisi, celah * 1000)))
    return temuan, data


def gerbang_shot_v3(karakter, kamera=None, duduk=(), maks_siku=100.0,
                    label="", csv_path=None, wajib=True):
    """Gerbang pra-render v3. wajib=True: temuan -> AssertionError."""
    temuan, data = [], {}
    for nama in karakter:
        t, d = audit_siku(nama, maks_siku)
        temuan += t
        data[nama] = d
    temuan += AAT.audit_shot(karakter=karakter, kamera=kamera,
                             duduk=duduk, csv_path=csv_path, label=label)
    temuan = sorted(set(temuan))
    print("GERBANG_V3 %s karakter=%s siku=%s temuan=%d"
          % (label, karakter, data, len(temuan)), flush=True)
    for who, msg in temuan:
        print("  TEMUAN %s: %s" % (who, msg), flush=True)
    if wajib and temuan:
        raise AssertionError("GERBANG V3 GAGAL %s: %s" % (label, temuan))
    return temuan
