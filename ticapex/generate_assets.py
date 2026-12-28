import math
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticapex\src\main"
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
shutil.copyfile(
    r"C:\Windows\Fonts\BarlowCondensed-Regular.ttf",
    os.path.join(FONT_DIR, "barlow_condensed_regular.ttf"),
)

SIZE = 450
CX = CY = SIZE // 2
SS = 4

# Default BRONZE luxury tactical palette
IVORY = (0xF8, 0xF4, 0xEE)     # themeColor.0
BRONZE = (0xD4, 0xA5, 0x6A)    # themeColor.1
BRONZE_DK = (0x9E, 0x78, 0x48) # themeColor.2 glow
GOLD_LT = (0xFF, 0xE2, 0x9A)   # themeColor.3

FONT_BOLD = os.path.join(FONT_DIR, "barlow_condensed_bold.ttf")

def ss_canvas():
    return Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))

def finish(im):
    return im.resize((SIZE, SIZE), Image.Resampling.LANCZOS)

def tint(im, rgb):
    r, g, b = rgb
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    src = im.load()
    dst = out.load()
    for y in range(im.height):
        for x in range(im.width):
            a = src[x, y][3]
            if a:
                dst[x, y] = (r, g, b, a)
    return out

def make_ambient_glow():
    """White+alpha directional luxury glow behind top battery arc, side gauges, and bottom SEC ring."""
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    px = im.load()
    spots = [
        (225, 30, 128, 0.85),   # top battery flare
        (68, 224, 96, 0.70),    # left gauge flare
        (382, 224, 96, 0.70),   # right gauge flare
        (225, 392, 130, 0.75),  # bottom SEC/days flare
    ]
    for y in range(SIZE):
        for x in range(SIZE):
            d_edge = math.hypot(x - CX + 0.5, y - CY + 0.5)
            if d_edge > 224.5:
                continue
            val = 0.0
            for sx, sy, sr, wt in spots:
                dd = math.hypot(x - sx, y - sy)
                if dd < sr:
                    t = 1.0 - (dd / sr)
                    val += wt * (t ** 2.1)
            alpha = int(round(255 * min(0.88, val * 0.78)))
            if alpha > 0:
                px[x, y] = (255, 255, 255, alpha)
    return im

def make_dial_chrome():
    """Tactical chamfered dark wing panels, recessed circular pods, outer tick marks, and bottom day-of-week letters."""
    ss = ss_canvas()
    d = ImageDraw.Draw(ss)

    # 4 dark chamfered corner wing panels (high contrast for corner complications!)
    wings = [
        [(0, 96*SS), (84*SS, 96*SS), (132*SS, 146*SS), (132*SS, 174*SS), (0, 174*SS)],         # Top-left
        [(450*SS, 96*SS), (366*SS, 96*SS), (318*SS, 146*SS), (318*SS, 174*SS), (450*SS, 174*SS)], # Top-right
        [(0, 276*SS), (132*SS, 276*SS), (132*SS, 304*SS), (84*SS, 354*SS), (0, 354*SS)],       # Bottom-left
        [(450*SS, 276*SS), (318*SS, 276*SS), (318*SS, 304*SS), (366*SS, 354*SS), (450*SS, 354*SS)], # Bottom-right
    ]
    for poly in wings:
        d.polygon(poly, fill=(8, 7, 6, 225), outline=(255, 255, 255, 28))

    # Top curved diagonal divider cuts flanking top battery zone
    d.line((68*SS, 38*SS, 134*SS, 108*SS), fill=(0, 0, 0, 170), width=int(4*SS))
    d.line((382*SS, 38*SS, 316*SS, 108*SS), fill=(0, 0, 0, 170), width=int(4*SS))

    # Subtle inactive top battery segmented ticks (-40° .. +40° around 12 o'clock)
    for i in range(41):
        ang = math.radians(-40.0 + i * 2.0 - 90)
        ca, sa = math.cos(ang), math.sin(ang)
        d.line((CX*SS + 196*SS*ca, CY*SS + 196*SS*sa,
                CX*SS + 214*SS*ca, CY*SS + 214*SS*sa),
               fill=(255, 255, 255, 38), width=int(2.2 * SS))

    # Left & Right recessed circular gauge wells (68, 224) and (382, 224)
    for gx, gy in ((68, 224), (382, 224)):
        r_out = 54 * SS
        d.ellipse((gx*SS - r_out, gy*SS - r_out, gx*SS + r_out, gy*SS + r_out),
                  fill=(8, 7, 6, 240), outline=(255, 255, 255, 42), width=int(1.8 * SS))
        # Subtle dark track ring inside gauge
        r_trk = 46 * SS
        d.ellipse((gx*SS - r_trk, gy*SS - r_trk, gx*SS + r_trk, gy*SS + r_trk),
                  outline=(255, 255, 255, 28), width=int(6 * SS))

    # Bottom center SEC recessed circular bezel (225, 344, r=46)
    scx, scy = 225, 344
    d.ellipse(((scx - 48)*SS, (scy - 48)*SS, (scx + 48)*SS, (scy + 48)*SS),
              fill=(8, 7, 6, 250), outline=(255, 255, 255, 48), width=int(2.0 * SS))

    # 60 tiny ticks around the bottom SEC circle
    for i in range(60):
        ang = math.radians(i * 6.0 - 90)
        ca, sa = math.cos(ang), math.sin(ang)
        d.line((scx*SS + 36*SS*ca, scy*SS + 36*SS*sa,
                scx*SS + 44*SS*ca, scy*SS + 44*SS*sa),
               fill=(255, 255, 255, 50), width=int(1.4 * SS))

    # Bottom curved S M T W T F S strip (r=198, centered on 6 o'clock: 150°..210°)
    f_day = ImageFont.truetype(FONT_BOLD, 16 * SS)
    letters = ["S", "M", "T", "W", "T", "F", "S"]
    for idx, ch in enumerate(letters):
        ang_deg = 213.0 - idx * 11.0  # left-to-right across the bottom!
        rad = math.radians(ang_deg - 90)
        lx = CX*SS + 198*SS * math.cos(rad)
        ly = CY*SS + 198*SS * math.sin(rad)
        tmp = Image.new("RGBA", (28*SS, 28*SS), (0, 0, 0, 0))
        ImageDraw.Draw(tmp).text((14*SS, 14*SS), ch, font=f_day, fill=(255, 255, 255, 190), anchor="mm")
        rot = tmp.rotate(-ang_deg + 180, resample=Image.Resampling.BICUBIC, expand=True)
        ss.alpha_composite(rot, (int(lx - rot.width/2), int(ly - rot.height/2)))

    return finish(ss)

def make_sec_ring_accent():
    """96x96 white+alpha rotating bright arc sweeping around the bottom SEC bezel every 60s!"""
    w = 96
    ss = Image.new("RGBA", (w * SS, w * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(ss)
    cx, cy = (w / 2.0) * SS, (w / 2.0) * SS
    for i in range(18):
        ang = math.radians(-i * 6.0 - 90)
        ca, sa = math.cos(ang), math.sin(ang)
        a = int(round(255 * ((1.0 - i / 18.0) ** 1.5)))
        d.line((cx + 36*SS*ca, cy + 36*SS*sa,
                cx + 44*SS*ca, cy + 44*SS*sa),
               fill=(255, 255, 255, a), width=int(2.2 * SS))
    return ss.resize((w, w), Image.Resampling.LANCZOS)

def make_bat_icon(size=20):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    w = int(1.6 * s)
    d.rounded_rectangle((2*s, 5*s, 15*s, 15*s), radius=2*s, outline=(255, 255, 255, 240), width=w)
    d.rectangle((15*s, 8*s, 17.5*s, 12*s), fill=(255, 255, 255, 240))
    d.rounded_rectangle((4.5*s, 7.5*s, 12*s, 12.5*s), radius=1*s, fill=(255, 255, 255, 240))
    return im.resize((size, size), Image.Resampling.LANCZOS)

def make_mountain_icon(size=24):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    d.polygon([(3*s, 19*s), (10*s, 7*s), (15*s, 14*s), (18*s, 10*s), (22*s, 19*s)], fill=(255, 255, 255, 240))
    return im.resize((size, size), Image.Resampling.LANCZOS)

def make_suncloud_icon(size=24):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    d.ellipse((11*s, 4*s, 21*s, 14*s), outline=(255, 255, 255, 240), width=int(1.8*s))
    d.rounded_rectangle((3*s, 11*s, 17*s, 19*s), radius=4*s, fill=(255, 255, 255, 240))
    return im.resize((size, size), Image.Resampling.LANCZOS)

def make_flame_icon(size=22):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    d.polygon([(11*s, 2*s), (17*s, 11*s), (15*s, 19*s), (11*s, 21*s), (7*s, 19*s), (5*s, 11*s)], fill=(255, 255, 255, 240))
    return im.resize((size, size), Image.Resampling.LANCZOS)

def make_steps_icon(size=24):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    d.ellipse((5*s, 6*s, 11*s, 14*s), fill=(255, 255, 255, 240))
    d.ellipse((13*s, 9*s, 19*s, 17*s), fill=(255, 255, 255, 240))
    return im.resize((size, size), Image.Resampling.LANCZOS)

# Save WFF assets
amb_glow = make_ambient_glow()
amb_glow.save(os.path.join(DRAWABLE_DIR, "ambient_glow.png"))

dial_chrome = make_dial_chrome()
dial_chrome.save(os.path.join(DRAWABLE_DIR, "dial_chrome.png"))

sec_ring = make_sec_ring_accent()
sec_ring.save(os.path.join(DRAWABLE_DIR, "sec_ring.png"))

ic_bat = make_bat_icon(20)
ic_bat.save(os.path.join(DRAWABLE_DIR, "ic_bat.png"))

# Render preview.png
prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))
prev.alpha_composite(tint(amb_glow, BRONZE_DK))
prev.alpha_composite(dial_chrome)

# Sample active top battery ticks (89%)
tb_ss = ss_canvas()
td = ImageDraw.Draw(tb_ss)
for i in range(36):
    ang = math.radians(-40.0 + i * 2.0 - 90)
    ca, sa = math.cos(ang), math.sin(ang)
    td.line((CX*SS + 196*SS*ca, CY*SS + 196*SS*sa,
             CX*SS + 214*SS*ca, CY*SS + 214*SS*sa),
            fill=(*BRONZE, 245), width=int(2.4 * SS))
# Sample left & right gauge active arcs
td.arc(((68 - 46)*SS, (224 - 46)*SS, (68 + 46)*SS, (224 + 46)*SS), 110, 42, fill=(*BRONZE, 250), width=int(6.5*SS))
td.arc(((382 - 46)*SS, (224 - 46)*SS, (382 + 46)*SS, (224 + 46)*SS), 190, 62, fill=(*BRONZE, 250), width=int(6.5*SS))
prev.alpha_composite(finish(tb_ss))

# Spinning SEC ring sample
prev.alpha_composite(tint(sec_ring, GOLD_LT).rotate(-54, resample=Image.Resampling.BICUBIC), (225 - 48, 344 - 48))

dp = ImageDraw.Draw(prev)
f_top_bat = ImageFont.truetype(FONT_BOLD, 20)
f_brand = ImageFont.truetype(FONT_BOLD, 21)
f_time = ImageFont.truetype(FONT_BOLD, 120)
f_corner = ImageFont.truetype(FONT_BOLD, 19)
f_gauge = ImageFont.truetype(FONT_BOLD, 24)
f_sec_lbl = ImageFont.truetype(FONT_BOLD, 16)
f_sec_val = ImageFont.truetype(FONT_BOLD, 26)
f_date = ImageFont.truetype(FONT_BOLD, 22)

# Top battery + TICAPEX label
prev.alpha_composite(tint(ic_bat, BRONZE), (190, 38))
dp.text((238, 48), "89%", font=f_top_bat, fill=(*BRONZE, 250), anchor="mm")
dp.text((225, 79), "TICAPEX", font=f_brand, fill=(*GOLD_LT, 235), anchor="mm")

# Huge stacked time: 11 (ivory) / 24 (champagne bronze) with clean clearance above SEC ring
dp.text((225, 140), "11", font=f_time, fill=(*IVORY, 255), anchor="mm")
dp.text((225, 236), "24", font=f_time, fill=(*BRONZE, 255), anchor="mm")

# 4 corners
prev.alpha_composite(tint(make_mountain_icon(24), BRONZE), (60, 114))
dp.text((72, 150), "4500", font=f_corner, fill=(*BRONZE, 245), anchor="mm")

prev.alpha_composite(tint(make_suncloud_icon(24), BRONZE), (366, 114))
dp.text((378, 150), "57°", font=f_corner, fill=(*BRONZE, 245), anchor="mm")

dp.text((72, 300), "104", font=f_corner, fill=(*BRONZE, 245), anchor="mm")
prev.alpha_composite(tint(make_bat_icon(22), BRONZE), (61, 320))

dp.text((378, 300), "66", font=f_corner, fill=(*BRONZE, 245), anchor="mm")
prev.alpha_composite(tint(make_flame_icon(22), BRONZE), (367, 318))

# Left & Right gauges
dp.text((68, 224), "88%", font=f_gauge, fill=(*IVORY, 245), anchor="mm")
prev.alpha_composite(tint(make_steps_icon(24), IVORY), (370, 198))
dp.text((382, 236), "1337", font=f_gauge, fill=(*IVORY, 245), anchor="mm")

# Bottom SEC circle + MAR / 18
dp.text((225, 330), "SEC", font=f_sec_lbl, fill=(*IVORY, 240), anchor="mm")
dp.text((225, 356), "51", font=f_sec_val, fill=(*BRONZE, 255), anchor="mm")
dp.text((136, 358), "DIC", font=f_date, fill=(*IVORY, 230), anchor="mm")
dp.text((314, 358), "28", font=f_date, fill=(*IVORY, 230), anchor="mm")

# Circular mask
mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out.paste(prev, (0, 0), mask)
out.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicApex assets and preview generated!")
