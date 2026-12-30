# dunia_kota.py — loader objek Claude paten (paten-claude-kota/) ke dunia
# kota lahan kosong konstruksi video Semen Bicara.
#
# Tiap file Claude adalah scene utuh (bersihkan scene + tanah/latar +
# matahari + kamera + render). Loader ini men-strip bagian itu:
#   - blok BERSIHKAN SCENE dibuang,
#   - seksi tanah/aspal/trotoar/tembok latar duplikat dibuang (daftar
#     STRIP per file),
#   - ekor SUN/PENCAHAYAAN/KAMERA/RENDER dibuang,
#   - objek LIGHT/CAMERA sisa dihapus,
# lalu semua objek baru di-parent ke satu Empty root `claude_<nama>`
# pada offset/rotasi/skala penempatan. File paten TIDAK diubah.
#
# Patch loader (file asli tetap paten, dicatat di paten-claude-kota/README.md):
#   - 03 pagar: mix() memberi float ke soket RGBA ShaderNodeMix untuk
#     cabang karat Metallic -> ValueError di Blender 4.5 & 5.3.
#     Patch: float dibungkus jadi (v,v,v,1) untuk soket warna.
#   - 05 molen: snapshot objek drum sebelum seksi RANGKA supaya drum
#     bisa diputar animasi.py lewat molen_poros.
import bpy, os, re
from mathutils import Vector

BASE = os.path.dirname(os.path.abspath(__file__))
PATEN = os.path.join(BASE, 'paten-claude-kota')

STRIP = {
    '01_karung_semen.py': ['LANTAI TANAH, BATU, DAN TEMBOK BATA'],
    '02_gedung_kota_ruko.py': ['TROTOAR, ASPAL, MARKA, POT', 'TIANG DAN KABEL'],
    '03_pagar_seng_proyek.py': ['TANAH DAN KERIKIL', 'TEMBOK TETANGGA'],
    '04_drainase_u_ditch.py': ['ASPAL, TROTOAR, TANAH'],
    '05_molen.py': ['TANAH PROYEK', 'TEMBOK BATA', 'KARUNG SEMEN & KAIN GONI'],
    '06_gerobak_dorong.py': ['TANAH, TUMPAHAN, BATU', 'TEMBOK BATA',
                             'KARUNG SEMEN & KAIN GONI'],
    '07_warung_kaki_lima.py': ['TROTOAR, ASPAL, TEMBOK'],
    '08_tiang_lampu_kota.py': ['TROTOAR, PEMBATAS, ASPAL', 'RUKO LATAR'],
    '09_hebel_bata_pasir_berterpal.py': ['TANAH, BATU, PECAHAN', 'TEMBOK LATAR',
                                        'KARUNG SEMEN'],
}
EKOR = ['(5) SUN', '(5) DIRECTIONAL', 'PENCAHAYAAN', '# ===== (5)']


def _is_header(lines, i):
    """Baris header seksi: '# --- JUDUL ---' / '# ===== JUDUL =====' /
    judul huruf besar di antara dua baris '# ===...' (gaya file 01)."""
    s = lines[i].strip()
    if re.match(r'^#\s*[-=]{3,}.+[-=]{3,}$', s):
        return True
    if re.match(r'^# [A-Z0-9 ,&()/.\-]{4,}$', s) and i > 0 and \
            re.match(r'^#\s*={3,}$', lines[i - 1].strip()):
        return True
    return False


def _awal_seksi(lines, i):
    """Mundur dari baris judul ke baris pagar '# ===' di atasnya."""
    j = i
    while j > 0 and re.match(r'^#\s*={3,}$', lines[j - 1].strip()):
        j -= 1
    return j


def strip_sumber(nama_file):
    src = open(os.path.join(PATEN, nama_file)).read()
    if nama_file.startswith('03_'):
        src = src.replace(
            "            if isinstance(v, (int, float, tuple)):\n"
            "                n.inputs[i].default_value = v",
            "            if isinstance(v, (int, float, tuple)):\n"
            "                if i > 0 and isinstance(v, (int, float)):\n"
            "                    v = (v, v, v, 1)  # patch loader: float->RGBA\n"
            "                n.inputs[i].default_value = v")
    if nama_file.startswith('04_'):
        # panjang/tengah didefinisikan di seksi aspal yang di-strip
        src = src.replace('# ---------- AIR MENGALIR ----------',
                          '# ---------- AIR MENGALIR ----------\n'
                          'panjang, tengah = N * SEG, Y0 + N * SEG / 2', 1)
        # hukum dunia: air BIRU BENING (asli Claude hijau gelap keruh)
        src = src.replace('"Base Color": (.16, .2, .13, 1)',
                          '"Base Color": (.08, .42, .95, 1)')
        src = src.replace('"Transmission Weight": 0.85',
                          '"Transmission Weight": 0.45, '
                          '"Emission Color": (.05, .3, .9, 1), '
                          '"Emission Strength": 0.35')  # air terbaca biru di celah saluran
        # permukaan air dinaikkan mendekati bibir saluran agar terlihat
        src = src.replace('kotak("AirSaluran", (0.8, panjang, 0.24), (0, tengah, -0.58), air, 0)',
                          'kotak("AirSaluran", (0.8, panjang, 0.24), (0, tengah, -0.25), air, 0)')
    if nama_file.startswith('05_'):
        src = src.replace('# ---------- RANGKA, KAKI, RODA ----------',
                          '__DRUM_OBJS = list(bpy.data.objects)\n'
                          '# ---------- RANGKA, KAKI, RODA ----------', 1)
    lines = src.split('\n')
    buang = ['BERSIHKAN SCENE'] + STRIP.get(nama_file, [])
    hasil, i = [], 0
    while i < len(lines):
        if any(e in lines[i] for e in EKOR) and _is_header(lines, i):
            break  # ekor matahari/kamera/render: buang sampai EOF
        if _is_header(lines, i) and any(b in lines[i] for b in buang):
            i += 1
            if i < len(lines) and re.match(r'^#\s*={3,}$', lines[i].strip()):
                i += 1  # pagar penutup judul gaya file 01
            while i < len(lines) and not _is_header(lines, i):
                i += 1
            continue
        hasil.append(lines[i])
        i += 1
    return '\n'.join(hasil)


def muat(nama_file, nama_root, loc=(0, 0, 0), rotz_deg=0.0, skala=1.0,
         saring=None):
    """Exec file Claude ter-strip, parent objek baru ke Empty root.

    saring: fungsi(ob)->bool di koordinat LOKAL file (sebelum transform
    root); False = objek dihapus (mis. pagar depan tengah, sisa karung
    untuk instans aktor). Return (root, [objek baru], namespace).
    """
    sebelum = set(bpy.data.objects)
    ns = {'__name__': 'claude_' + nama_root, '__file__': os.path.join(PATEN, nama_file),
          'scene': bpy.context.scene,  # `scene=` ada di blok clear yang di-strip
          # 01: link(ob) juga didefinisikan di blok clear; file lain
          # mendefinisikan link() sendiri dan menimpa ini.
          'link': lambda ob: (bpy.context.scene.collection.objects.link(ob), ob)[1]}
    exec(compile(strip_sumber(nama_file), nama_file, 'exec'), ns)
    bpy.context.view_layer.update()
    baru = [o for o in bpy.data.objects if o not in sebelum]
    dg = bpy.context.evaluated_depsgraph_get()
    hapus = []
    for o in baru:
        if o.type in ('LIGHT', 'CAMERA'):
            hapus.append(o)
        elif saring is not None and o.parent is None and not saring(o, dg):
            hapus.append(o)
    for o in hapus:
        for anak in list(o.children_recursive):
            if anak in baru:
                baru.remove(anak)
            bpy.data.objects.remove(anak, do_unlink=True)
        if o in baru:
            baru.remove(o)
        bpy.data.objects.remove(o, do_unlink=True)
    root = bpy.data.objects.new('claude_' + nama_root, None)
    bpy.context.scene.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, rotz_deg * 3.141592653589793 / 180.0)
    root.scale = (skala, skala, skala)
    bpy.context.view_layer.update()
    from mathutils import Matrix
    for o in baru:
        if o.parent is None:
            o.parent = root
            # identitas: transform root BENAR-BENAR menggeser objek
            # (inverse root akan membatalkan penempatan)
            o.matrix_parent_inverse = Matrix.Identity(4)
    bpy.context.view_layer.update()
    print(f'CLAUDE {nama_root}: {len(baru)} objek dari {nama_file} '
          f'loc={loc} rotz={rotz_deg} skala={skala}')
    return root, baru, ns


def pusat(ob, dg):
    ev = ob.evaluated_get(dg)
    cs = [ev.matrix_world @ Vector(c) for c in ev.bound_box]
    return Vector((sum(c.x for c in cs) / 8, sum(c.y for c in cs) / 8,
                   sum(c.z for c in cs) / 8))
