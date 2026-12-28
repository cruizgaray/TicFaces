import math
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticdisc\src\main"
DRAWABLE_DIR = os.path.join(BASE_DIR, "res", "drawable-nodpi")
FONT_DIR = os.path.join(BASE_DIR, "res", "font")
RAW_DIR = os.path.join(BASE_DIR, "res", "raw")
XML_DIR = os.path.join(BASE_DIR, "res", "xml")
VALUES_DIR = os.path.join(BASE_DIR, "res", "values")

for d in (DRAWABLE_DIR, FONT_DIR, RAW_DIR, XML_DIR, VALUES_DIR):
    os.makedirs(d, exist_ok=True)

shutil.copyfile(
    r"C:\Windows\Fonts\Roboto-Bold.ttf",
    os.path.join(FONT_DIR, "roboto_bold.ttf"),
)
shutil.copyfile(
    r"C:\Windows\Fonts\BarlowCondensed-Bold.ttf",
    os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"),
)

SIZE = 450
CX = CY = SIZE // 2
SS = 4

# Default GRAPHITE reference palette
HAND_LIGHT = (0xE8, 0xEA, 0xED)  # themeColor.0
ACCENT = (0xEE, 0x6C, 0x4D)      # themeColor.1 coral
OUTER_BG = (0x2D, 0x2F, 0x31)    # themeColor.2 matte graphite outer ring
INNER_BG = (0x1C, 0x1E, 0x20)    # themeColor.3 matte dark center disc

FONT_BOLD = os.path.join(FONT_DIR, "roboto_bold.ttf")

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

def make_bg_outer():
    """White+alpha full circle with subtle top-to-bottom shading (tinted dynamically by themeColor.2!)."""
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    px = im.load()
    for y in range(SIZE):
        for x in range(SIZE):
            d = math.hypot(x - CX + 0.5, y - CY + 0.5)
            if d > 224.5:
                continue
            # Slight subtle vertical falloff (brighter top, deeper matte bottom)
            t = y / float(SIZE)
            a = int(round(255 * (1.0 - 0.42 * (t ** 1.35))))
            px[x, y] = (255, 255, 255, a)
    return im

def make_bg_inner():
    """White+alpha inner circular disc (r = 148 px, tinted dynamically by themeColor.3!)."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    r = 148 * SS
    d.ellipse((CX * SS - r, CY * SS - r, CX * SS + r, CY * SS + r), fill=(255, 255, 255, 255))
    return finish(im)

def make_hand_hour():
    """Signature floating rounded capsule pill strictly OUTSIDE the inner disc (r = 160..208 px)."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    d.rounded_rectangle((cx - 12.5 * SS, cy - 208 * SS, cx + 12.5 * SS, cy - 160 * SS),
                        radius=12.5 * SS, fill=(255, 255, 255, 255))
    return finish(im)

def make_hand_minute():
    """Bold clean rounded baton minute hand from center to outer edge (r = 0..208 px)."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    d.rounded_rectangle((cx - 10 * SS, cy - 208 * SS, cx + 10 * SS, cy + 10 * SS),
                        radius=10 * SS, fill=(255, 255, 255, 255))
    return finish(im)

def make_hand_second():
    """Razor-fine needle second hand with central pin cap (tinted by themeColor.1!)."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    d.line((cx, cy, cx, cy - 210 * SS), fill=(255, 255, 255, 255), width=int(3.6 * SS))
    d.ellipse((cx - 5.5 * SS, cy - 5.5 * SS, cx + 5.5 * SS, cy + 5.5 * SS), fill=(255, 255, 255, 255))
    return finish(im)

def make_shoe_icon(size=28):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    d.polygon([
        (6*s, 18*s), (22*s, 18*s), (22*s, 14*s),
        (16*s, 11*s), (13*s, 7*s), (7*s, 11*s),
    ], fill=(255, 255, 255, 245))
    d.line((6*s, 20*s, 22*s, 20*s), fill=(255, 255, 255, 245), width=int(1.8*s))
    return im.resize((size, size), Image.Resampling.LANCZOS)

def make_spark_icon(size=28):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    cx, cy = 14 * s, 14 * s
    d.ellipse((cx - 3.2*s, cy - 8*s, cx + 3.2*s, cy - 1.6*s), fill=(255, 255, 255, 245))
    d.polygon([(cx - 4*s, cy + 1*s), (cx + 4*s, cy + 1*s), (cx + 3*s, cy + 9*s), (cx - 3*s, cy + 9*s)], fill=(255, 255, 255, 245))
    d.line((cx - 8*s, cy - 3*s, cx - 3*s, cy + 2*s), fill=(255, 255, 255, 245), width=int(2.2*s))
    d.line((cx + 8*s, cy - 3*s, cx + 3*s, cy + 2*s), fill=(255, 255, 255, 245), width=int(2.2*s))
    return im.resize((size, size), Image.Resampling.LANCZOS)

# Save WFF assets
bg_outer = make_bg_outer()
bg_outer.save(os.path.join(DRAWABLE_DIR, "bg_outer.png"))

bg_inner = make_bg_inner()
bg_inner.save(os.path.join(DRAWABLE_DIR, "bg_inner.png"))

h_hand = make_hand_hour()
h_hand.save(os.path.join(DRAWABLE_DIR, "hand_hour.png"))

m_hand = make_hand_minute()
m_hand.save(os.path.join(DRAWABLE_DIR, "hand_minute.png"))

s_hand = make_hand_second()
s_hand.save(os.path.join(DRAWABLE_DIR, "hand_second.png"))

shoe = make_shoe_icon(28)
spark = make_spark_icon(28)

# Render preview.png (matching 10:08:30!)
prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))
prev.alpha_composite(tint(bg_outer, OUTER_BG))
prev.alpha_composite(tint(bg_inner, INNER_BG))

# Left complication (92)
prev.alpha_composite(tint(spark, ACCENT), (132 - 14, 206 - 14))
dp = ImageDraw.Draw(prev)
f_val = ImageFont.truetype(FONT_BOLD, 30)
f_dow = ImageFont.truetype(FONT_BOLD, 17)
f_steps = ImageFont.truetype(FONT_BOLD, 24)
dp.text((132, 242), "92", font=f_val, fill=(*HAND_LIGHT, 255), anchor="mm")

# Right date (TUE / 28)
dp.text((318, 208), "LUN", font=f_dow, fill=(*ACCENT, 255), anchor="mm")
dp.text((318, 242), "28", font=f_val, fill=(*HAND_LIGHT, 255), anchor="mm")

# Bottom complication (3,457)
prev.alpha_composite(tint(shoe, ACCENT), (225 - 14, 286 - 14))
dp.text((225, 326), "3,457", font=f_steps, fill=(*HAND_LIGHT, 255), anchor="mm")

# Hands: 10:08:30 (floating pill at 10h, baton minute at ~8 min, coral second straight down at 6h!)
prev.alpha_composite(tint(h_hand, HAND_LIGHT).rotate(56, resample=Image.Resampling.BICUBIC))
prev.alpha_composite(tint(m_hand, HAND_LIGHT).rotate(-48, resample=Image.Resampling.BICUBIC))
prev.alpha_composite(tint(s_hand, ACCENT).rotate(180, resample=Image.Resampling.BICUBIC))

# Circular mask
mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out.paste(prev, (0, 0), mask)
out.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicDisc assets and preview generated!")
