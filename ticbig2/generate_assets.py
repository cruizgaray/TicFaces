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
    r"C:\Windows\Fonts\BarlowCondensed-Regular.ttf",
    os.path.join(FONT_DIR, "barlow_condensed_regular.ttf"),
)
shutil.copyfile(
    r"C:\Windows\Fonts\BarlowCondensed-Bold.ttf",
    os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"),
)

SIZE = 450
CX = CY = SIZE // 2
SS = 4

# Exact reference VOLT palette
WHITE = (255, 255, 255)
VOLT = (212, 255, 38)      # #D4FF26 vibrant acid lime
GRAY_H1 = (78, 82, 88)     # #4E5258 muted dark slate for H1
GRAY_SEC = (154, 158, 166) # #9A9EA6 sleek silver-gray for seconds
ORANGE = (255, 107, 26)    # #FF6B1A italic quote marks

FONT_REG = os.path.join(FONT_DIR, "barlow_condensed_regular.ttf")
FONT_BOLD = os.path.join(FONT_DIR, "barlow_condensed_bold.ttf")

def make_tall_text(text, font_path, font_size, color_rgba, scale_x=0.72, scale_y=1.75):
    f = ImageFont.truetype(font_path, font_size * SS)
    bbox = f.getbbox(text)
    tw = (bbox[2] - bbox[0]) + 40 * SS
    th = (bbox[3] - bbox[1]) + 40 * SS
    tmp = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((tw / 2, th / 2), text, font=f, fill=color_rgba, anchor="mm")
    nw = max(1, int(round(tw * scale_x)))
    nh = max(1, int(round(th * scale_y)))
    return tmp.resize((nw, nh), Image.Resampling.LANCZOS)

def make_battery_icon(size=18):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    w = int(1.4 * s)
    d.rounded_rectangle((2*s, 5*s, 14*s, 13*s), radius=1.8*s, outline=(255, 255, 255, 220), width=w)
    d.rectangle((14*s, 7*s, 16*s, 11*s), fill=(255, 255, 255, 220))
    d.rounded_rectangle((4*s, 7*s, 11.5*s, 11*s), radius=0.8*s, fill=(255, 255, 255, 220))
    return im.resize((size, size), Image.Resampling.LANCZOS)

bat_ic = make_battery_icon(18)
bat_ic.save(os.path.join(DRAWABLE_DIR, "ic_bat_horiz.png"))

# Render preview.png fitted harmoniously inside a circular TicWatch dial!
img = Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 255))

# 1. H1 ("0"): ultra-tall muted slate gray on left
h1 = make_tall_text("0", FONT_REG, 178, (*GRAY_H1, 255), scale_x=0.72, scale_y=1.78)
img.alpha_composite(h1, (int(114 * SS - h1.width / 2), int(218 * SS - h1.height / 2)))

# 2. H2 ("9"): ultra-tall crisp pure white towering next to H1
h2 = make_tall_text("9", FONT_REG, 178, (*WHITE, 255), scale_x=0.72, scale_y=1.78)
img.alpha_composite(h2, (int(196 * SS - h2.width / 2), int(218 * SS - h2.height / 2)))

# 3. Vertical Day Label ("FRI") rotated -90° tucked cleanly inside lower left curve!
f_day = ImageFont.truetype(FONT_BOLD, 18 * SS)
day_tmp = Image.new("RGBA", (70 * SS, 30 * SS), (0, 0, 0, 0))
ImageDraw.Draw(day_tmp).text((35 * SS, 15 * SS), "FRI", font=f_day, fill=(*GRAY_SEC, 235), anchor="mm")
day_rot = day_tmp.rotate(90, resample=Image.Resampling.BICUBIC, expand=True)
img.alpha_composite(day_rot, (int(134 * SS - day_rot.width / 2), int(306 * SS - day_rot.height / 2)))

# 4. Top-right Seconds ("00") tall slim silver-gray
sec = make_tall_text("00", FONT_REG, 84, (*GRAY_SEC, 255), scale_x=0.72, scale_y=1.42)
img.alpha_composite(sec, (int(284 * SS - sec.width / 2), int(126 * SS - sec.height / 2)))

# Italic orange double-quote marks (") right beside seconds
d = ImageDraw.Draw(img)
for qx in (326, 336):
    d.polygon([
        ((qx + 2) * SS, 92 * SS),
        ((qx + 7) * SS, 92 * SS),
        ((qx + 4) * SS, 108 * SS),
        ((qx - 1) * SS, 108 * SS),
    ], fill=(*ORANGE, 255))

# 5. Bottom-right Minutes ("28") tall vibrant volt acid-lime
mn = make_tall_text("28", FONT_REG, 128, (*VOLT, 255), scale_x=0.72, scale_y=1.50)
img.alpha_composite(mn, (int(296 * SS - mn.width / 2), int(274 * SS - mn.height / 2)))

# 6. Bottom centered battery icon + "80%"
bat_ss = bat_ic.resize((18 * SS, 18 * SS), Image.Resampling.LANCZOS)
img.alpha_composite(bat_ss, (int(196 * SS), int(396 * SS - 9 * SS)))
f_bat = ImageFont.truetype(FONT_BOLD, 18 * SS)
d.text((220 * SS, 396 * SS), "80%", font=f_bat, fill=(*GRAY_SEC, 240), anchor="lm")

# Circular mask
mask = Image.new("L", (SIZE * SS, SIZE * SS), 0)
ImageDraw.Draw(mask).ellipse((0, 0, SIZE * SS - 1, SIZE * SS - 1), fill=255)
out = Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))
out.paste(img, (0, 0), mask)
out_final = out.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out_final.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicBig2 assets and preview generated!")
