import os
import shutil
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticbold\src\main"
DRAWABLE_DIR = os.path.join(BASE_DIR, "res", "drawable-nodpi")
FONT_DIR = os.path.join(BASE_DIR, "res", "font")
RAW_DIR = os.path.join(BASE_DIR, "res", "raw")
XML_DIR = os.path.join(BASE_DIR, "res", "xml")
VALUES_DIR = os.path.join(BASE_DIR, "res", "values")

for d in (DRAWABLE_DIR, FONT_DIR, RAW_DIR, XML_DIR, VALUES_DIR):
    os.makedirs(d, exist_ok=True)

shutil.copyfile(
    r"C:\Windows\Fonts\Roboto-Black.ttf",
    os.path.join(FONT_DIR, "roboto_black.ttf"),
)
shutil.copyfile(
    r"C:\Windows\Fonts\BarlowCondensed-Bold.ttf",
    os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"),
)

SIZE = 450
CX = CY = SIZE // 2
SS = 4

# Default ICE palette (matching reference image!)
C_MM = (0xDC, 0xE6, 0xF6)     # #DCE6F6 crisp ice-white minutes
C_HH = (0xB6, 0xC4, 0xDE)     # #B6C4DE cool silver-blue hours
C_ACC = (0xFF, 0x8A, 0x75)    # #FF8A75 salmon-coral day label
C_LBL = (0xE2, 0xE8, 0xF0)    # #E2E8F0 right column text

FONT_BLACK = os.path.join(FONT_DIR, "roboto_black.ttf")
FONT_COND = os.path.join(FONT_DIR, "barlow_condensed_bold.ttf")

def make_battery_icon(size=22):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    w = int(1.6 * s)
    d.rounded_rectangle((2*s, 6*s, 17*s, 16*s), radius=2.2*s, outline=(255, 255, 255, 235), width=w)
    d.rectangle((17*s, 8.5*s, 19.5*s, 13.5*s), fill=(255, 255, 255, 235))
    d.rounded_rectangle((4.5*s, 8.5*s, 12.5*s, 13.5*s), radius=1*s, fill=(255, 255, 255, 235))
    return im.resize((size, size), Image.Resampling.LANCZOS)

def make_sun_icon(size=24):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    cx, cy = 12 * s, 12 * s
    d.ellipse((cx - 4.5*s, cy - 4.5*s, cx + 4.5*s, cy + 4.5*s), outline=(255, 255, 255, 235), width=int(1.6*s))
    import math
    for i in range(8):
        ang = math.radians(i * 45)
        d.line((cx + 6.5*s*math.cos(ang), cy + 6.5*s*math.sin(ang),
                cx + 9.2*s*math.cos(ang), cy + 9.2*s*math.sin(ang)),
               fill=(255, 255, 255, 235), width=int(1.6*s))
    return im.resize((size, size), Image.Resampling.LANCZOS)

bat_ic = make_battery_icon(22)
bat_ic.save(os.path.join(DRAWABLE_DIR, "ic_bat.png"))

sun_ic = make_sun_icon(24)
sun_ic.save(os.path.join(DRAWABLE_DIR, "ic_sun.png"))

# Render preview.png fitted crisply on circular AMOLED dial!
img = Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 255))

# Massive chunky stacked HH / MM with slight dynamic counter-clockwise tilt (-6°)
f_big = ImageFont.truetype(FONT_BLACK, 186 * SS)
hh_tmp = Image.new("RGBA", (320 * SS, 220 * SS), (0, 0, 0, 0))
ImageDraw.Draw(hh_tmp).text((160 * SS, 110 * SS), "03", font=f_big, fill=(*C_HH, 255), anchor="mm")
hh_rot = hh_tmp.rotate(6, resample=Image.Resampling.BICUBIC, expand=True)
img.alpha_composite(hh_rot, (int(174 * SS - hh_rot.width / 2), int(146 * SS - hh_rot.height / 2)))

mm_tmp = Image.new("RGBA", (320 * SS, 220 * SS), (0, 0, 0, 0))
ImageDraw.Draw(mm_tmp).text((160 * SS, 110 * SS), "49", font=f_big, fill=(*C_MM, 255), anchor="mm")
mm_rot = mm_tmp.rotate(6, resample=Image.Resampling.BICUBIC, expand=True)
img.alpha_composite(mm_rot, (int(196 * SS - mm_rot.width / 2), int(298 * SS - mm_rot.height / 2)))

# Right vertical info column
d = ImageDraw.Draw(img)
f_dow = ImageFont.truetype(FONT_COND, 28 * SS)
f_val = ImageFont.truetype(FONT_COND, 22 * SS)

# Top-right weather icon + temp
sun_ss = sun_ic.resize((24 * SS, 24 * SS), Image.Resampling.LANCZOS)
img.alpha_composite(sun_ss, (346 * SS - 12 * SS, 116 * SS - 12 * SS))
d.text((346 * SS, 144 * SS), "31°", font=f_val, fill=(*C_LBL, 245), anchor="mm")

# Middle-right coral day + date
d.text((356 * SS, 214 * SS), "DOM", font=f_dow, fill=(*C_ACC, 255), anchor="mm")
d.text((356 * SS, 242 * SS), "12/27", font=f_val, fill=(*C_LBL, 235), anchor="mm")

# Bottom-right battery icon + percent
bat_ss = bat_ic.resize((22 * SS, 22 * SS), Image.Resampling.LANCZOS)
img.alpha_composite(bat_ss, (346 * SS - 11 * SS, 306 * SS - 11 * SS))
d.text((346 * SS, 334 * SS), "71%", font=f_val, fill=(*C_LBL, 245), anchor="mm")

# Circular mask
mask = Image.new("L", (SIZE * SS, SIZE * SS), 0)
ImageDraw.Draw(mask).ellipse((0, 0, SIZE * SS - 1, SIZE * SS - 1), fill=255)
out = Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))
out.paste(img, (0, 0), mask)
out_final = out.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out_final.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicBold assets and preview generated!")
