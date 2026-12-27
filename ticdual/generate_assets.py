import math
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticdual\src\main"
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

# Reference color palette
ORANGE = (255, 98, 12)      # #FF620C vivid tactical orange
WHITE = (246, 247, 249)     # #F6F7F9 crisp editorial off-white
DARK_INK = (26, 30, 36)     # #1A1E24
MUTED_INK = (98, 106, 118)  # #626A76
GRID_LINE = (196, 202, 210) # #C4CAD2
SPLIT_X = 166               # vertical dividing line between dark left & white right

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
            _, _, _, a = src[x, y]
            if a:
                dst[x, y] = (r, g, b, a)
    return out

def make_bg_base():
    """Split dial background: obsidian black left (0..SPLIT_X), crisp off-white right (SPLIT_X..450) with grid lines & bezel ticks."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)

    # Left dark panel
    d.rectangle((0, 0, SPLIT_X * SS, SIZE * SS), fill=(6, 6, 8, 255))

    # Right bright editorial panel
    d.rectangle((SPLIT_X * SS, 0, SIZE * SS, SIZE * SS), fill=(*WHITE, 255))

    # Subtle vertical grid bevel line right at the split
    d.line((SPLIT_X * SS, 0, SPLIT_X * SS, SIZE * SS), fill=(*DARK_INK, 235), width=int(2.4 * SS))
    # Subtle inner edge shadow on white panel next to the split
    for i in range(6):
        a = int(34 * (1.0 - i / 6.0))
        d.line(((SPLIT_X + 1 + i) * SS, 0, (SPLIT_X + 1 + i) * SS, SIZE * SS), fill=(0, 0, 0, a), width=SS)

    # Horizontal architectural divider lines on right panel
    # Row 1 bottom (below Date)
    d.line(((SPLIT_X + 6) * SS, 142 * SS, 412 * SS, 142 * SS), fill=(*DARK_INK, 210), width=int(1.8 * SS))
    # Row 2 bottom (below Weather / Health)
    d.line(((SPLIT_X + 6) * SS, 266 * SS, 416 * SS, 266 * SS), fill=(*DARK_INK, 210), width=int(1.8 * SS))
    # Subtle inner vertical divider in Row 2 (right stats)
    d.line((316 * SS, 198 * SS, 316 * SS, 260 * SS), fill=(*GRID_LINE, 220), width=int(1.5 * SS))
    # Subtle inner vertical divider in Row 3 (steps vs extra slot)
    d.line((282 * SS, 278 * SS, 282 * SS, 376 * SS), fill=(*GRID_LINE, 220), width=int(1.5 * SS))

    # Subtle tick marks along the right outer circular bezel
    for i in range(60):
        ang_deg = i * 6.0
        # Only on right half (10°..170° CW from top)
        if not (12 <= ang_deg <= 168):
            continue
        if i % 5 == 0:
            r_in = 205 * SS
            w = 2.6 * SS
            col = (*DARK_INK, 190)
        else:
            r_in = 213 * SS
            w = 1.4 * SS
            col = (*MUTED_INK, 140)
        r_out = 223 * SS
        rad = math.radians(ang_deg - 90)
        d.line(
            (CX * SS + r_in * math.cos(rad), CY * SS + r_in * math.sin(rad),
             CX * SS + r_out * math.cos(rad), CY * SS + r_out * math.sin(rad)),
            fill=col,
            width=int(w),
        )

    # Outer crisp hairline bezel border
    d.ellipse((1 * SS, 1 * SS, (SIZE - 1) * SS, (SIZE - 1) * SS), outline=(*DARK_INK, 160), width=int(1.8 * SS))

    return finish(im)

def make_accent_pillar():
    """White+alpha layer containing the bold vertical accent column along the split seam + top/bottom 12/6 indicators."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)

    # Sleek vertical rounded accent pillar right along the split seam (high contrast next to left text!)
    d.rounded_rectangle(
        (134 * SS, 38 * SS, 158 * SS, 396 * SS),
        radius=8 * SS,
        fill=(255, 255, 255, 255),
    )

    # Top "12" accent numeral bar (small crisp marker on the split top)
    f_bezel = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 24 * SS)
    d.text((CX * SS, 22 * SS), "12", font=f_bezel, fill=(255, 255, 255, 255), anchor="mm")
    d.text((CX * SS, 428 * SS), "6", font=f_bezel, fill=(255, 255, 255, 255), anchor="mm")

    return finish(im)

def make_aod_chrome():
    """Minimal thin grid lines for Always-On Display (visible on pure black AMOLED)."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    d.line((SPLIT_X * SS, 26 * SS, SPLIT_X * SS, 424 * SS), fill=(255, 255, 255, 70), width=int(1.6 * SS))
    d.line(((SPLIT_X + 10) * SS, 142 * SS, 410 * SS, 142 * SS), fill=(255, 255, 255, 50), width=int(1.4 * SS))
    d.line(((SPLIT_X + 10) * SS, 266 * SS, 412 * SS, 266 * SS), fill=(255, 255, 255, 50), width=int(1.4 * SS))
    d.ellipse((196 * SS, 196 * SS, 254 * SS, 254 * SS), outline=(255, 255, 255, 45), width=int(1.6 * SS))
    return finish(im)

def make_battery_icon(size=24):
    """Crisp vertical battery outline icon (white+alpha, tinted dynamically)."""
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    w = int(1.8 * s)
    d.rounded_rectangle((7 * s, 5 * s, 17 * s, 21 * s), radius=2 * s, outline=(255, 255, 255, 255), width=w)
    d.rectangle((10 * s, 2.5 * s, 14 * s, 5 * s), fill=(255, 255, 255, 255))
    d.rounded_rectangle((9.5 * s, 9.5 * s, 14.5 * s, 18.5 * s), radius=1 * s, fill=(255, 255, 255, 255))
    return im.resize((size, size), Image.Resampling.LANCZOS)

def make_hour_hand_outline():
    """Dark crisp outer silhouette for the thick baton hour hand (keeps it ultra-legible on both black and white halves!)."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    d.rounded_rectangle((cx - 8.5 * SS, cy - 122 * SS, cx + 8.5 * SS, cy + 16 * SS),
                        radius=8.5 * SS, fill=(*DARK_INK, 230))
    d.ellipse((cx - 13 * SS, cy - 13 * SS, cx + 13 * SS, cy + 13 * SS), fill=(*DARK_INK, 255))
    return finish(im)

def make_hour_hand_accent():
    """White+alpha inner baton of hour hand (tinted dynamically with theme accent!)."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    d.rounded_rectangle((cx - 6.0 * SS, cy - 119 * SS, cx + 6.0 * SS, cy + 12 * SS),
                        radius=6.0 * SS, fill=(255, 255, 255, 255))
    return finish(im)

def make_minute_hand_outline():
    """Dark crisp outer silhouette for the long baton minute hand."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    d.rounded_rectangle((cx - 7.5 * SS, cy - 178 * SS, cx + 7.5 * SS, cy + 18 * SS),
                        radius=7.5 * SS, fill=(*DARK_INK, 230))
    d.ellipse((cx - 11 * SS, cy - 11 * SS, cx + 11 * SS, cy + 11 * SS), fill=(*DARK_INK, 255))
    return finish(im)

def make_minute_hand_accent():
    """White+alpha inner baton of minute hand (tinted dynamically with theme accent!)."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    d.rounded_rectangle((cx - 5.0 * SS, cy - 175 * SS, cx + 5.0 * SS, cy + 14 * SS),
                        radius=5.0 * SS, fill=(255, 255, 255, 255))
    return finish(im)

def make_second_hand():
    """Sleek dark needle second hand with machined white/dark center target hub."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    # White halo under needle so it stays razor-sharp across the dark left panel
    d.line((cx, cy + 34 * SS, cx, cy - 196 * SS), fill=(255, 255, 255, 220), width=int(4.2 * SS))
    d.line((cx, cy + 34 * SS, cx, cy - 196 * SS), fill=(*DARK_INK, 255), width=int(2.2 * SS))
    # Tiny counterweight ring
    d.ellipse((cx - 6 * SS, cy + 26 * SS, cx + 6 * SS, cy + 38 * SS),
              fill=(255, 255, 255, 255), outline=(*DARK_INK, 255), width=int(2.0 * SS))
    # Machined center pin cap
    d.ellipse((cx - 7.5 * SS, cy - 7.5 * SS, cx + 7.5 * SS, cy + 7.5 * SS),
              fill=(255, 255, 255, 255), outline=(*DARK_INK, 255), width=int(2.4 * SS))
    d.ellipse((cx - 2.6 * SS, cy - 2.6 * SS, cx + 2.6 * SS, cy + 2.6 * SS), fill=(*DARK_INK, 255))
    return finish(im)

# Generate and save WFF assets
bg_base = make_bg_base()
bg_base.save(os.path.join(DRAWABLE_DIR, "dial_bg.png"))

accent_pillar = make_accent_pillar()
accent_pillar.save(os.path.join(DRAWABLE_DIR, "accent_pillar.png"))

aod_chrome = make_aod_chrome()
aod_chrome.save(os.path.join(DRAWABLE_DIR, "aod_chrome.png"))

ic_battery = make_battery_icon(24)
ic_battery.save(os.path.join(DRAWABLE_DIR, "ic_battery.png"))

h_out = make_hour_hand_outline()
h_out.save(os.path.join(DRAWABLE_DIR, "hand_hour_outline.png"))
h_acc = make_hour_hand_accent()
h_acc.save(os.path.join(DRAWABLE_DIR, "hand_hour_accent.png"))

m_out = make_minute_hand_outline()
m_out.save(os.path.join(DRAWABLE_DIR, "hand_minute_outline.png"))
m_acc = make_minute_hand_accent()
m_acc.save(os.path.join(DRAWABLE_DIR, "hand_minute_accent.png"))

s_hand = make_second_hand()
s_hand.save(os.path.join(DRAWABLE_DIR, "hand_second.png"))

# Render preview.png (matching the reference split editorial look!)
prev = bg_base.copy()
prev.alpha_composite(tint(accent_pillar, ORANGE))

dp = ImageDraw.Draw(prev)
f_hh = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 92)
f_mm = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 96)
f_bat = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 34)
f_brand = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 14)

f_day = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_regular.ttf"), 66)
f_mon = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 24)
f_dow = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_regular.ttf"), 18)

f_wx = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_regular.ttf"), 40)
f_stat = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 20)
f_stat_lbl = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_regular.ttf"), 14)

f_steps_lbl = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_regular.ttf"), 24)
f_steps_val = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 44)
f_sub = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_regular.ttf"), 16)

# Left panel stacked time (HH orange on black, MM crisp white, perfectly centered left of the accent stripe)
dp.text((84, 128), "16", font=f_hh, fill=(*ORANGE, 255), anchor="mm")
dp.text((84, 212), "38", font=f_mm, fill=(255, 255, 255, 255), anchor="mm")
dp.text((84, 268), "TICDUAL", font=f_brand, fill=(255, 255, 255, 215), anchor="mm")
dp.text((84, 304), "92%", font=f_bat, fill=(255, 255, 255, 250), anchor="mm")
prev.alpha_composite(tint(ic_battery, ORANGE), (84 - 12, 330))

# Right panel Row 1: Date (24 AUG / MONDAY)
dp.text((228, 94), "24", font=f_day, fill=(*DARK_INK, 255), anchor="mm")
dp.text((266, 80), "AUG", font=f_mon, fill=(*DARK_INK, 245), anchor="lm")
dp.text((266, 106), "MONDAY", font=f_dow, fill=(*MUTED_INK, 235), anchor="lm")

# Right panel Row 2: Weather (20°C) + HR & CAL mini stats
dp.text((254, 178), "20°C", font=f_wx, fill=(*DARK_INK, 245), anchor="mm")
# Sun-cloud mini icon next to 20°C
dp.ellipse((326, 160, 346, 180), outline=(*ORANGE, 255), width=2)
dp.arc((308, 172, 336, 194), 180, 360, fill=(*DARK_INK, 230), width=2)
dp.line((308, 183, 336, 183), fill=(*DARK_INK, 230), width=2)

dp.text((274, 224), "72", font=f_stat, fill=(*DARK_INK, 245), anchor="mm")
dp.text((274, 244), "BPM", font=f_stat_lbl, fill=(*MUTED_INK, 235), anchor="mm")
dp.text((354, 224), "1272", font=f_stat, fill=(*DARK_INK, 245), anchor="mm")
dp.text((354, 244), "CAL", font=f_stat_lbl, fill=(*MUTED_INK, 235), anchor="mm")

# Right panel Row 3: STEPS + live value + right extra slot
dp.text((224, 300), "STEPS", font=f_steps_lbl, fill=(*DARK_INK, 240), anchor="mm")
dp.text((224, 342), "897", font=f_steps_val, fill=(*DARK_INK, 255), anchor="mm")
dp.text((336, 314), "0.72 KM", font=f_sub, fill=(*MUTED_INK, 240), anchor="mm")
dp.text((336, 338), "06:18", font=f_sub, fill=(*DARK_INK, 230), anchor="mm")

# Hybrid Analog Hands (classic ~4:38:52 matching video frames!)
h_comb = h_out.copy()
h_comb.alpha_composite(tint(h_acc, ORANGE))
m_comb = m_out.copy()
m_comb.alpha_composite(tint(m_acc, ORANGE))

prev.alpha_composite(h_comb.rotate(-139, resample=Image.Resampling.BICUBIC))  # ~4:38 -> 139° CW -> PIL -139
prev.alpha_composite(m_comb.rotate(-228, resample=Image.Resampling.BICUBIC))  # ~38 min -> 228° CW -> PIL -228
prev.alpha_composite(s_hand.rotate(62, resample=Image.Resampling.BICUBIC))    # ~50 sec -> 298° CW -> PIL +62

# Circular mask for clean preview
mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out_prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out_prev.paste(prev, (0, 0), mask)
out_prev.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicDual assets and preview generated!")
