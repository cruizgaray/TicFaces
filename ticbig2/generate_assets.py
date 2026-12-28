import os
import shutil
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticbig2\src\main"
DRAWABLE_DIR = os.path.join(BASE_DIR, "res", "drawable-nodpi")
FONT_DIR = os.path.join(BASE_DIR, "res", "font")
RAW_DIR = os.path.join(BASE_DIR, "res", "raw")
XML_DIR = os.path.join(BASE_DIR, "res", "xml")
VALUES_DIR = os.path.join(BASE_DIR, "res", "values")

for d in (DRAWABLE_DIR, FONT_DIR, RAW_DIR, XML_DIR, VALUES_DIR):
    os.makedirs(d, exist_ok=True)

shutil.copyfile(
    r"C:\Windows\Fonts\BarlowCondensed-Bold.ttf",
    os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"),
)

SIZE = 450
CX = CY = SIZE // 2
SS = 4

# Default coordinated LAVENDER theme (matching user reference image!)
BG = (0x36, 0x45, 0x9A)          # themeColor.3 rich royal lavender-indigo
C_WHITE = (0xFF, 0xFF, 0xFF)     # themeColor.0 H2 bright white
C_MIN = (0xC6, 0xF2, 0xFF)       # themeColor.1 ice-cyan minutes
C_SEC = (0xA4, 0xB4, 0xF8)       # themeColor.2 soft lavender seconds/H1/day/battery

FONT_BOLD = os.path.join(FONT_DIR, "barlow_condensed_bold.ttf")

def make_exact_box_glyph(text, font_path, target_w_px, target_h_px, color_rgba):
    """Render bold condensed text and scale tightly to exact pixel bounding box (top & bottom flush!)."""
    f = ImageFont.truetype(font_path, 320 * SS)
    tmp = Image.new("RGBA", (700 * SS, 500 * SS), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((350 * SS, 250 * SS), text, font=f, fill=color_rgba, anchor="mm")
    bbox = tmp.getbbox()
    cropped = tmp.crop(bbox)
    return cropped.resize((int(target_w_px * SS), int(target_h_px * SS)), Image.Resampling.LANCZOS)

def make_battery_icon(size=18):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    w = int(1.5 * s)
    d.rounded_rectangle((2*s, 5*s, 14*s, 13*s), radius=1.8*s, outline=(255, 255, 255, 235), width=w)
    d.rectangle((14*s, 7*s, 16*s, 11*s), fill=(255, 255, 235))
    d.rounded_rectangle((4*s, 7*s, 11.5*s, 11*s), radius=0.8*s, fill=(255, 255, 235))
    return im.resize((size, size), Image.Resampling.LANCZOS)

bat_ic = make_battery_icon(18)
bat_ic.save(os.path.join(DRAWABLE_DIR, "ic_bat_horiz.png"))

# Render preview.png with EXACT top (y=76) and bottom (y=358) alignment!
# Left block:  H1 (x: 82..148), H2 (x: 158..224), height = 282 px (y: 76..358)
# Right block: ss (x: 244..368, y: 76..196 -> h=120), mm (x: 244..368, y: 210..358 -> h=148)
TOP_Y = 76
BOT_Y = 358
FULL_H = BOT_Y - TOP_Y  # 282 px exact!

img = Image.new("RGBA", (SIZE * SS, SIZE * SS), (*BG, 255))

# 1. H1 ("0") — thick bold vertical condensed, translucent soft lavender
h1 = make_exact_box_glyph("0", FONT_BOLD, 66, FULL_H, (*C_SEC, 145))
img.alpha_composite(h1, (82 * SS, TOP_Y * SS))

# 2. H2 ("9") — thick bold vertical condensed, crisp pure white
h2 = make_exact_box_glyph("9", FONT_BOLD, 66, FULL_H, (*C_WHITE, 255))
img.alpha_composite(h2, (158 * SS, TOP_Y * SS))

# 3. Vertical Day Label ("FRI") rotated -90°, framed tightly in H1's lower notch!
f_day = ImageFont.truetype(FONT_BOLD, 17 * SS)
day_tmp = Image.new("RGBA", (70 * SS, 24 * SS), (0, 0, 0, 0))
ImageDraw.Draw(day_tmp).text((35 * SS, 12 * SS), "FRI", font=f_day, fill=(*C_SEC, 235), anchor="mm")
day_rot = day_tmp.rotate(90, resample=Image.Resampling.BICUBIC, expand=True)
img.alpha_composite(day_rot, (int(142 * SS - day_rot.width / 2), int(298 * SS - day_rot.height / 2)))

# 4. Seconds ("00") — NO quote marks, EXACT same width (124 px) as minutes, top aligned with H1/H2!
sec = make_exact_box_glyph("00", FONT_BOLD, 124, 118, (*C_SEC, 235))
img.alpha_composite(sec, (244 * SS, TOP_Y * SS))

# 5. Minutes ("28") — EXACT same width (124 px) as seconds, bottom aligned with H1/H2!
mn = make_exact_box_glyph("28", FONT_BOLD, 124, 148, (*C_MIN, 255))
img.alpha_composite(mn, (244 * SS, (BOT_Y - 148) * SS))

# 6. Bottom centered battery icon + "80%"
bat_tinted = Image.new("RGBA", bat_ic.size, (0, 0, 0, 0))
src_p, dst_p = bat_ic.load(), bat_tinted.load()
for yy in range(bat_ic.height):
    for xx in range(bat_ic.width):
        a = src_p[xx, yy][3]
        if a:
            dst_p[xx, yy] = (*C_SEC, a)
bat_ss = bat_tinted.resize((18 * SS, 18 * SS), Image.Resampling.LANCZOS)
img.alpha_composite(bat_ss, (194 * SS, (394 - 9) * SS))
d = ImageDraw.Draw(img)
f_bat = ImageFont.truetype(FONT_BOLD, 19 * SS)
d.text((218 * SS, 394 * SS), "80%", font=f_bat, fill=(*C_SEC, 240), anchor="lm")

# Circular mask
mask = Image.new("L", (SIZE * SS, SIZE * SS), 0)
ImageDraw.Draw(mask).ellipse((0, 0, SIZE * SS - 1, SIZE * SS - 1), fill=255)
out = Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))
out.paste(img, (0, 0), mask)
out_final = out.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out_final.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicBig2 v1.1.0 preview generated!")
