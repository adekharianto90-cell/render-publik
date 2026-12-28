#!/usr/bin/env python3
"""Pasca-proses Ep01: label JAKARTA | 06:12 WIB (0-12 dtk), hook text
0-3 dtk, subtitle dialog kecil miring bawah per timing naskah GPT,
bisikan ekor di atas cut-to-black. Tanpa VO (dikerjakan pihak lain).
Usage: pasca_ep01.py <dir-frame-jpg> <mp4-keluar>
Frame f0000.jpg..f1775.jpg dari animasi_ep01.py (74 dtk, 24 fps).
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

FPS = 24
TOTAL = 1776
W, H = 720, 1280
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_ITALIC = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"

# (mulai, selesai, baris) — timing persis NASKAH-GPT.md
DIALOG = [
    (0, 3, "Ayah... kok ada kereta di langit?"),
    (3, 6, "Hah? Mana, Nak?"),
    (6, 9, "Itu, di gedung kaca!"),
    (9, 12, "Astaga! Kalian lihat pantulannya?"),
    (12, 15, "Tapi langitnya kosong!"),
    (15, 18, "Jangan lepas tangan Ayah, ya."),
    (18, 21, "Yah, keretanya berhenti di atas stasiun."),
    (21, 24, "Semua penumpangnya berdiri menghadap sini!"),
    (24, 27, "Mungkin cuma pantulan iklan, Nak."),
    (27, 30, "Tapi Yah, nggak ada layarnya."),
    (30, 34, "Lihat! Pantulannya mulai hilang!"),
    (34, 38, "Sudah, mungkin semuanya kembali normal."),
    (38, 42, "Berarti kita tetap sekolah, Yah?"),
    (42, 46, "Iya, Nak. Kita lanjut jalan."),
    (46, 51, "Tunggu... siapa anak yang di sebelahmu?"),
    (51, 56, "Maksud Bapak apa? Ini anak saya!"),
    (56, 62, "Ayah... jangan lihat pantulannya lagi."),
    (62, 70, "Yang dipegang Ayah... bukan tangan aku."),
    (70.5, 73.5, "Yah... aku dari tadi di sini."),
]
HOOK = ["AYAH... KOK ADA", "KERETA DI LANGIT?", "PADAHAL RELNYA", "ADA DI BAWAH..."]

def label_png(teks):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT_BOLD, int(W * 0.052))
    bb = d.textbbox((0, 0), teks, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, pad_y = int(W * 0.055), int(H * 0.014)
    x0 = (W - tw) // 2 - pad_x
    y0 = int(H * 0.085)
    x1, y1 = x0 + tw + 2 * pad_x, y0 + th + 2 * pad_y
    d.rounded_rectangle([x0, y0, x1, y1], radius=int(H * 0.012),
                        fill=(18, 16, 14, 235), outline=(240, 225, 200, 255),
                        width=2)
    d.text(((W - tw) // 2 - bb[0], y0 + pad_y - bb[1]), teks,
           font=font, fill=(245, 232, 210, 255))
    return img

def hook_png():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT_BOLD, 44)
    tinggi = 56
    y0 = int(H * 0.20)
    for i, baris in enumerate(HOOK):
        bb = d.textbbox((0, 0), baris, font=font)
        x = (W - (bb[2] - bb[0])) // 2 - bb[0]
        y = y0 + i * tinggi
        d.text((x + 3, y + 3), baris, font=font, fill=(0, 0, 0, 220))
        d.text((x, y), baris, font=font, fill=(255, 244, 214, 255))
    return img

def subtitle_png(teks):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT_ITALIC, 30)
    kata, baris, kini = teks.split(), [], ""
    for k in kata:
        coba = (kini + " " + k).strip()
        if d.textbbox((0, 0), coba, font=font)[2] > W - 140 and kini:
            baris.append(kini)
            kini = k
        else:
            kini = coba
    baris.append(kini)
    lebar = max(d.textbbox((0, 0), b, font=font)[2] for b in baris)
    tinggi_baris = 40
    x0 = (W - lebar) // 2 - 22
    y0 = int(H * 0.815)
    x1 = (W + lebar) // 2 + 22
    y1 = y0 + tinggi_baris * len(baris) + 24
    d.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=(10, 8, 8, 165))
    for i, b in enumerate(baris):
        bb = d.textbbox((0, 0), b, font=font)
        d.text(((W - (bb[2] - bb[0])) // 2 - bb[0], y0 + 12 + i * tinggi_baris - bb[1]),
               b, font=font, fill=(248, 244, 235, 255))
    return img

def fade(t, masuk, keluar=None, dur=0.35):
    a = max(0.0, min(1.0, (t - masuk) / dur))
    if keluar is not None:
        a *= max(0.0, min(1.0, (keluar - t) / dur))
    return a

def main():
    dir_frame, mp4 = sys.argv[1], sys.argv[2]
    label = label_png("JAKARTA | 06:12 WIB")
    hook = hook_png()
    subs = [(a, b, subtitle_png(teks)) for a, b, teks in DIALOG]
    dir_out = os.path.join(dir_frame, "pasca")
    os.makedirs(dir_out, exist_ok=True)
    for i in range(TOTAL):
        t = i / FPS
        img = Image.open(os.path.join(dir_frame, f"f{i:04d}.jpg")).convert("RGBA")
        lapis = [(label, fade(t, 0.3, 12.0)), (hook, fade(t, 0.0, 3.0, dur=0.25))]
        if t >= 69.8:
            hitam = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            lapis.append((hitam, min(1.0, (t - 69.8) / 0.4)))
        for a, b, sub in subs:
            if a - 0.4 < t < b + 0.4:
                lapis.append((sub, fade(t, a, b)))
        for gambar, alfa in lapis:
            if alfa > 0:
                l = gambar.copy()
                l.putalpha(l.split()[3].point(lambda v: int(v * alfa)))
                img.alpha_composite(l)
        img.convert("RGB").save(os.path.join(dir_out, f"f{i:04d}.jpg"), quality=92)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS),
         "-i", os.path.join(dir_out, "f%04d.jpg"),
         "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
         "-t", "74", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
         "-preset", "medium", "-c:a", "aac", "-shortest",
         "-movflags", "+faststart", mp4], check=True)
    print("MP4_SELESAI", mp4)

if __name__ == "__main__":
    main()
