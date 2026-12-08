#!/usr/bin/env python3
"""Bangun captions.ts VO-synced untuk 5 video 30 Nov 2026.

Diadaptasi dari build-captions-29nov.py (pola yang sama: CAPTIONS +
captionAt, segs dengan kata kunci kuning, caption 2-4 kata yang sedang
diucapkan VO). PERBEDAAN vs 29 Nov: MAX_CHARS=32 (bukan 35) — caption
35 karakter TERPOTONG di tepi kanan di video Kain 2200 (29 Nov), jadi
batas aman adalah 32 karakter (fontSize 52 + nowrap + maxWidth 1020).

Pemakaian: python3 scripts/build-captions-30nov.py [slot ...]
  tanpa argumen = semua 5 slot. Menulis
  remotion/src/videos/nov30XXXX/captions.ts + laporan
  workspace/goals/video-30-nov/files/captions_report_XXXX.txt
"""
import json
import os
import re
import sys

GOAL = "/home/hatch/workspace/goals/video-30-nov/files"
PROJ = "/home/hatch/workspace/cartoon-3d-short-project/remotion/src/videos"
SLOTS = ["0700", "1230", "1600", "1900", "2200"]
TITLES = {
    "0700": "Tambal Ban Pak Dedi (gelembung)",
    "1230": "Sayur Mbok Darmi (turgor)",
    "1600": "Kopi Mbah Wiryo (petik merah)",
    "1900": "Kentongan Pak Slamet (sandi)",
    "2200": "Bambu Pak Darno (pati)",
}
VO_WORDS = {
    "0700": "vo_words_0700_elevenlabs.json",
    "1230": "vo_words_1230_elevenlabs.json",
    "1600": "vo_words_1600_elevenlabs.json",
    "1900": "vo_words_1900_builtin.json",
    "2200": "vo_words_2200_builtin.json",
}
KEYWORDS = {
    "0700": ["ban", "gelembung", "air", "kapur", "bocor", "mandi", "tambal", "udara"],
    "1230": ["sayur", "sawi", "air", "segar", "layu", "minum", "tegang", "turgor"],
    "1600": ["kopi", "merah", "gula", "matang", "biji", "hijau", "manis", "padat"],
    "1900": ["kentongan", "tiga", "kebakaran", "malam", "sandi", "aman", "pukul", "bunyi"],
    "2200": ["bambu", "purnama", "bulan", "pati", "bubuk", "golok", "malam", "tebang"],
}
MAX_CHARS = 32


def clean(w):
    return re.sub(r"[^\w]", "", w).lower()


def pick_keyword(g, kw_list):
    words = [clean(w["word"]) for w in g]
    for kw in kw_list:
        if kw in words:
            return {words.index(kw)}
    return {max(range(len(g)), key=lambda j: len(words[j]))}


def split_long(g, kw_list):
    """Pecah grup yang teks polosnya > MAX_CHARS di celah kata terbesar.
    Mengembalikan daftar grup (masing-masing <= MAX_CHARS bila memungkinkan).
    Titik pecah dipilih supaya kedua sisi >= 2 kata bila memungkinkan."""
    plain = " ".join(w["word"] for w in g)
    if len(plain) <= MAX_CHARS or len(g) <= 2:
        return [g]
    # cari titik pecah: celah waktu terbesar antar kata, dengan kedua sisi <= 32
    # dan (bila mungkin) kedua sisi >= 2 kata
    best = None
    for i in range(1, len(g)):
        left = " ".join(w["word"] for w in g[:i])
        right = " ".join(w["word"] for w in g[i:])
        gap = g[i]["start"] - g[i - 1]["end"]
        ok = len(left) <= MAX_CHARS and len(right) <= MAX_CHARS
        both2 = i >= 2 and len(g) - i >= 2
        score = (1 if both2 else 0, 1 if ok else 0, gap)
        if best is None or score > best[0]:
            best = (score, i)
    i = best[1]
    return split_long(g[:i], kw_list) + split_long(g[i:], kw_list)


def build(slot):
    kw_list = KEYWORDS[slot]
    with open(f"{GOAL}/vo/{VO_WORDS[slot]}", encoding="utf-8") as f:
        words = json.load(f)["words"]
    assert words, "no words"

    groups = []
    cur = []
    for i, w in enumerate(words):
        # penjaga panjang di sumber: jangan tambah kata kalau grup sudah
        # >= 2 kata dan akan melewati MAX_CHARS
        if len(cur) >= 2:
            trial = " ".join(x["word"] for x in cur) + " " + w["word"]
            if len(trial) > MAX_CHARS:
                groups.append(cur)
                cur = []
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        ends_sentence = w["word"].endswith((".", ","))
        gap = (nxt["start"] - w["end"]) if nxt else 0.0
        if len(cur) >= 4:
            groups.append(cur)
            cur = []
        elif len(cur) >= 2 and ends_sentence:
            groups.append(cur)
            cur = []
        elif len(cur) >= 3 and gap > 0.6:
            groups.append(cur)
            cur = []
        elif len(cur) >= 3 and nxt is None:
            groups.append(cur)
            cur = []
    if cur:
        if len(cur) == 1 and groups:
            # gabung ke caption terakhir hanya bila tetap <= MAX_CHARS
            # DAN caption terakhir masih < 4 kata (kalau sudah 4 kata,
            # penggabungan jadi 5 kata dan gagal validasi 1-4 kata)
            last_plain = " ".join(x["word"] for x in groups[-1])
            if len(last_plain) + 1 + len(cur[0]["word"]) <= MAX_CHARS and len(groups[-1]) < 4:
                groups[-1].append(cur[0])
            else:
                groups.append(cur)  # caption 1 kata (ekor) — lebih baik dari 2 baris
        else:
            groups.append(cur)

    # penjaga panjang: pecah grup > 32 karakter
    final_groups = []
    for g in groups:
        final_groups.extend(split_long(g, kw_list))
    groups = final_groups

    events = []
    for g in groups:
        start = max(0.0, g[0]["start"] - 0.05)
        end = g[-1]["end"] + 0.20
        kw_idx = pick_keyword(g, kw_list)
        segs = []
        for j, w in enumerate(g):
            txt = w["word"]
            if j > 0:
                txt = " " + txt
            segs.append((txt, j in kw_idx))
        events.append({"start": start, "end": end, "segs": segs,
                       "plain": " ".join(w["word"] for w in g)})

    for i in range(len(events) - 1):
        if events[i]["end"] > events[i + 1]["start"] - 0.05:
            events[i]["end"] = events[i + 1]["start"] - 0.05

    # validasi: semua caption <= 32 karakter, 1-4 kata (pola 2-4 kata;
    # caption 1 kata hanya di ekor bila penggabungan akan melewati 32 karakter)
    longest = max(len(e["plain"]) for e in events)
    over = [e for e in events if len(e["plain"]) > MAX_CHARS]
    assert not over, f"{slot}: {len(over)} caption > {MAX_CHARS} karakter: {[e['plain'] for e in over[:3]]}"
    one_word = [e for e in events if len(e["segs"]) == 1]
    assert all(1 <= len(e["segs"]) <= 4 for e in events), f"{slot}: ada caption di luar 1-4 kata"
    if one_word:
        print(f"  peringatan {slot}: {len(one_word)} caption 1 kata: "
              f"{[e['plain'] for e in one_word]}")

    def ts_str(s):
        return json.dumps(s)

    out_dir = f"{PROJ}/nov30_{slot}"
    os.makedirs(out_dir, exist_ok=True)
    out_ts = f"{out_dir}/captions.ts"
    lines = []
    lines.append(f"// Captions for Nov30{slot} — {TITLES[slot]} — generated from")
    lines.append(f"// {VO_WORDS[slot]} (VO-synced, kata kunci kuning, maks 4 kata /")
    lines.append("// maks 32 karakter, satu baris — batas 32 karena caption 35 karakter")
    lines.append("// terpotong di video Kain 2200 29 Nov). Pola sama dengan captions.ts 29 Nov.")
    lines.append("export type CapSeg = { text: string; yellow: boolean };")
    lines.append("export type Caption = { start: number; end: number; segs: CapSeg[] };")
    lines.append("export const CAPTIONS: Caption[] = [")
    for e in events:
        segs = ", ".join(
            "{ text: %s, yellow: %s }" % (ts_str(t), "true" if y else "false")
            for t, y in e["segs"])
        lines.append("  { start: %s, end: %s, segs: [%s] }," % (e["start"], e["end"], segs))
    lines.append("];")
    lines.append("")
    lines.append("export const captionAt = (t: number): Caption | null => {")
    lines.append("  for (const c of CAPTIONS) if (t >= c.start && t < c.end) return c;")
    lines.append("  return null;")
    lines.append("};")
    lines.append("")
    with open(out_ts, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    report = f"{GOAL}/captions_report_{slot}.txt"
    with open(report, "w", encoding="utf-8") as f:
        f.write(f"Total words: {len(words)}\nTotal captions: {len(events)}\n")
        f.write(f"VO span: {words[0]['start']:.2f}s - {words[-1]['end']:.2f}s\n")
        f.write(f"Caption terpanjang: {longest} karakter\n\n")
        for e in events:
            f.write(f"{e['start']:6.2f} - {e['end']:6.2f}  {e['plain']}\n")

    print(f"{slot}: words={len(words)} captions={len(events)} "
          f"terpanjang={longest} karakter -> {out_ts}")
    return len(words), len(events), longest


if __name__ == "__main__":
    slots = sys.argv[1:] or SLOTS
    for s in slots:
        build(s)
