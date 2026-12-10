# -*- coding: utf-8 -*-
"""
يسوي صور GIF توضيحية لـ README.
pip install pillow arabic-reshaper python-bidi
python tools/make_demo_gifs.py
"""
import os
import sys

import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from layout_fixer import convert, EN_TO_AR  # noqa: E402  نفس التحويل اللي بالبرنامج

# عربي -> الأزرار حرف حرف (مثل ما الناس تكتب: "hgsghl" مو "hgsbl")
AR_KEY = {ar: en for en, ar in EN_TO_AR.items() if len(ar) == 1 and not ar.isascii()}

OUT = os.path.join(ROOT, "docs")
W, H = 760, 340
FONTS = "C:/Windows/Fonts/"
F_TEXT = ImageFont.truetype(FONTS + "segoeui.ttf", 34)
F_CAP = ImageFont.truetype(FONTS + "segoeuib.ttf", 21)
F_SMALL = ImageFont.truetype(FONTS + "segoeui.ttf", 15)
F_KEY = ImageFont.truetype(FONTS + "segoeuib.ttf", 20)
F_LANG = ImageFont.truetype(FONTS + "segoeuib.ttf", 15)

BG, WIN, BORDER = "#E9EEED", "#FFFFFF", "#D3DAD9"
TEXT, MUTED, ACCENT, KEYBG = "#1B2B2A", "#6B7A79", "#16786E", "#E8F3F1"
SEL, WRONG = "#CCE4FF", "#B3261E"


def is_ar(s):
    return any("\u0600" <= c <= "\u06FF" for c in s)


def shape(s):
    return get_display(arabic_reshaper.reshape(s), base_dir="R" if is_ar(s) else "L")


def frame(text, layout, caption, step, selected=False, caret=True, keys=False,
          done=False):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    # العنوان (الخطوة)
    cap = shape(caption)
    d.text((W - 32 - d.textlength(cap, font=F_CAP), 20), cap, font=F_CAP,
           fill=ACCENT if done else TEXT)
    d.text((32, 24), f"{step}/3", font=F_SMALL, fill=MUTED)

    # نافذة محرر نصوص بسيطة
    x0, y0, x1, y1 = 32, 64, W - 32, 236
    d.rounded_rectangle((x0, y0, x1, y1), radius=12, fill=WIN, outline=BORDER)
    d.rectangle((x0 + 1, y0 + 1, x1 - 1, y0 + 34), fill="#F6F8F8")
    d.rounded_rectangle((x0, y0, x1, y0 + 35), radius=12, outline=BORDER)
    d.rectangle((x0 + 1, y0 + 20, x1 - 1, y0 + 34), fill="#F6F8F8")
    d.line((x0, y0 + 35, x1, y0 + 35), fill=BORDER)
    for i, c in enumerate(("#FF6159", "#FFBD2E", "#28C941")):
        d.ellipse((x0 + 16 + i * 20, y0 + 12, x0 + 28 + i * 20, y0 + 24), fill=c)
    d.text((x0 + 84, y0 + 8), "Notes.txt", font=F_SMALL, fill=MUTED)

    # النص
    shown = shape(text) if text else ""
    tw = d.textlength(shown, font=F_TEXT) if shown else 0
    ty = y0 + 72
    rtl = is_ar(text)
    tx = (x1 - 28 - tw) if rtl else (x0 + 28)
    if selected and shown:
        d.rectangle((tx - 3, ty - 2, tx + tw + 3, ty + 46), fill=SEL)
    if shown:
        d.text((tx, ty), shown, font=F_TEXT, fill=TEXT if done else WRONG)
    if caret and not selected:
        cx = (tx - 3) if rtl else (tx + tw + 3)
        d.line((cx, ty + 4, cx, ty + 44), fill=TEXT, width=2)

    # مؤشر لغة الكيبورد (مثل شريط المهام)
    label = "ENG" if layout == "EN" else shape("عربي")
    lw = d.textlength(label, font=F_LANG)
    lx1, ly0 = x1, 250
    d.rounded_rectangle((lx1 - lw - 28, ly0, lx1, ly0 + 32), radius=8, fill="#1F2A29")
    d.text((lx1 - lw - 14, ly0 + 6), label, font=F_LANG, fill="white")
    hint = shape("لغة الكيبورد:")
    d.text((lx1 - lw - 38 - d.textlength(hint, font=F_SMALL), ly0 + 7), hint,
           font=F_SMALL, fill=MUTED)

    # أزرار الاختصار
    kx = 32
    for i, k in enumerate(("Ctrl", "Shift", "Space")):
        if i:
            d.text((kx + 4, 296), "+", font=F_KEY, fill=MUTED)
            kx += 26
        kw = d.textlength(k, font=F_KEY) + 32
        fill, fg = (ACCENT, "white") if keys else (KEYBG, ACCENT)
        d.rounded_rectangle((kx, 290, kx + kw, 326), radius=8, fill=fill)
        d.text((kx + 16, 295), k, font=F_KEY, fill=fg)
        kx += kw
    d.text((W - 32 - d.textlength("KeyFix", font=F_CAP), 296), "KeyFix",
           font=F_CAP, fill=ACCENT)
    return im


def scene(intended, typed_layout, name):
    if is_ar(intended):
        wrong = "".join(AR_KEY.get(c, c) for c in intended)
    else:
        wrong = convert(intended, "ar")[0]
    assert convert(wrong)[0] == intended, (wrong, convert(wrong))  # البرنامج يرجعها صح
    target = "AR" if typed_layout == "EN" else "EN"
    lang_now = "انكليزي" if typed_layout == "EN" else "عربي"
    lang_new = "عربي" if target == "AR" else "انكليزي"
    c1 = f"كتبت والكيبورد {lang_now}... طلع كلام غلط"
    c2 = "حدد النص ودوس Ctrl + Shift + Space"
    c3 = f"تحولت! والكيبورد صار {lang_new}"

    frames, times = [], []

    def add(im, ms):
        frames.append(im)
        times.append(ms)

    add(frame("", typed_layout, c1, 1), 600)
    for i in range(1, len(wrong) + 1):
        add(frame(wrong[:i], typed_layout, c1, 1), 95)
    for _ in range(2):
        add(frame(wrong, typed_layout, c1, 1, caret=False), 350)
        add(frame(wrong, typed_layout, c1, 1), 350)
    add(frame(wrong, typed_layout, c2, 2, selected=True), 900)
    add(frame(wrong, typed_layout, c2, 2, selected=True, keys=True), 700)
    add(frame(intended, target, c3, 3, done=True), 2600)
    add(frame(intended, target, c3, 3, done=True, caret=False), 400)
    add(frame(intended, target, c3, 3, done=True), 1400)

    pal = [f.convert("P", palette=Image.ADAPTIVE, colors=64) for f in frames]
    path = os.path.join(OUT, name)
    pal[0].save(path, save_all=True, append_images=pal[1:], duration=times,
                loop=0, optimize=True, disposal=1)
    print(name, len(frames), "frames", os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    scene("السلام عليكم شلونك", "EN", "demo-en-to-ar.gif")
    scene("hello, how are you", "AR", "demo-ar-to-en.gif")
