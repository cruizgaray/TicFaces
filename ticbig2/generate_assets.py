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
SS = 4

# Default coordinated LAVENDER theme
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

def tint(im, rgb, alpha_scale=1.0):
    r, g, b = rgb
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    src = im.load()
    dst = out.load()
    for y in range(im.height):
        for x in range(im.width):
            a = src[x, y][3]
            if a:
                dst[x, y] = (r, g, b, int(a * alpha_scale))
    return out

def make_battery_icon(size=18):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    w = int(1.5 * s)
    d.rounded_rectangle((2*s, 5*s, 14*s, 13*s), radius=1.8*s, outline=(255, 255, 255, 235), width=w)
    d.rectangle((14*s, 7*s, 16*s, 11*s), fill=(255, 255, 255, 235))
    d.rounded_rectangle((4*s, 7*s, 11.5*s, 11*s), radius=0.8*s, fill=(255, 255, 255, 235))
    return im.resize((size, size), Image.Resampling.LANCZOS)

# 1. Generate 10 pixel-exact bbox-cropped WHITE+ALPHA digit sprites (d_0.png .. d_9.png)!
# Resolution: 80 x 300 px (crisp when stretched/scaled cleanly to H1/H2 66x282 or s1/s2 60x120 or m1/m2 60x148!)
for val in range(10):
    g = make_exact_box_glyph(str(val), FONT_BOLD, 80, 300, (255, 255, 255, 255))
    g = g.resize((80, 300), Image.Resampling.LANCZOS)
    g.save(os.path.join(DRAWABLE_DIR, f"d_{val}.png"))

bat_ic = make_battery_icon(18)
bat_ic.save(os.path.join(DRAWABLE_DIR, "ic_bat_horiz.png"))

# 2. Render preview.png using the EXACT SAME digit sprites & coordinates as watchface.xml!
TOP_Y = 76
BOT_Y = 358
FULL_H = BOT_Y - TOP_Y  # 282 px exact!

img = Image.new("RGBA", (SIZE, SIZE), (*BG, 255))

def place_digit(val, x, y, w, h, rgb, alpha=1.0):
    sp = Image.open(os.path.join(DRAWABLE_DIR, f"d_{val}.png")).resize((w, h), Image.Resampling.LANCZOS)
    img.alpha_composite(tint(sp, rgb, alpha), (x, y))

# Hours (left block: y = 76..358, h = 282)
place_digit(0, 82, TOP_Y, 66, FULL_H, C_SEC, 0.57)
place_digit(9, 158, TOP_Y, 66, FULL_H, C_WHITE, 1.0)

# Seconds (right top: x = 244..372, y = 76..196, h = 120)
place_digit(0, 244, TOP_Y, 60, 120, C_SEC, 0.92)
place_digit(0, 312, TOP_Y, 60, 120, C_SEC, 0.92)

# Minutes (right bottom: x = 244..372, y = 210..358, h = 148)
place_digit(2, 244, 210, 60, 148, C_MIN, 1.0)
place_digit(8, 312, 210, 60, 148, C_MIN, 1.0)

# Full centered Day of Week + Day number above numbers (e.g. LUNES 28)
d = ImageDraw.Draw(img)
f_day = ImageFont.truetype(FONT_BOLD, 24)
d.text((225, 44), "LUNES 28", font=f_day, fill=(*C_SEC, 245), anchor="mm")

# Bottom battery icon + "80%"
img.alpha_composite(tint(bat_ic, C_SEC, 0.92), (194, 385))
f_bat = ImageFont.truetype(FONT_BOLD, 19)
d.text((218, 394), "80%", font=f_bat, fill=(*C_SEC, 240), anchor="lm")

# Circular mask
mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out.paste(img, (0, 0), mask)
out.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicBig2 v1.2.0 pixel-exact digit sprites & preview generated!")
