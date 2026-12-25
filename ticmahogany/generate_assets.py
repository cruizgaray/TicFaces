import math
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

PROJECT_DIR = r"g:\Mi unidad\Ticwatch\TicMahogany"
DRAWABLE_DIR = os.path.join(PROJECT_DIR, "res", "drawable-nodpi")
FONT_DIR = os.path.join(PROJECT_DIR, "res", "font")
RAW_DIR = os.path.join(PROJECT_DIR, "res", "raw")
XML_DIR = os.path.join(PROJECT_DIR, "res", "xml")
VALUES_DIR = os.path.join(PROJECT_DIR, "res", "values")

for d in (DRAWABLE_DIR, FONT_DIR, RAW_DIR, XML_DIR, VALUES_DIR):
    os.makedirs(d, exist_ok=True)

# 1. Copy fonts
shutil.copyfile(
    r"C:\Windows\Fonts\BarlowCondensed-Bold.ttf",
    os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"),
)
shutil.copyfile(
    r"C:\Windows\Fonts\BarlowCondensed-Regular.ttf",
    os.path.join(FONT_DIR, "barlow_condensed_regular.ttf"),
)

SIZE = 450
CENTER = SIZE // 2

# 2. Generate white-alpha radial glow (tinted dynamically in watchface.xml)
glow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
px = glow.load()
max_r = 165.0
for y in range(SIZE):
    for x in range(SIZE):
        d = math.hypot(x - CENTER + 0.5, y - CENTER + 0.5)
        if d < max_r:
            t = d / max_r
            # Smooth Gaussian-like falloff similar to the reference image
            alpha = int(round(255 * ((1.0 - t * t) ** 2.1)))
            px[x, y] = (255, 255, 255, alpha)
glow.save(os.path.join(DRAWABLE_DIR, "bg_glow.png"))

# 3. Generate high-res supersampled 60-dot circular bezel ring (white + alpha for dynamic tinting)
SS = 4
ring_ss = Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))
draw_ring = ImageDraw.Draw(ring_ss)
ring_r = 174 * SS
for i in range(60):
    angle_rad = math.radians(i * 6 - 90)
    cx = (CENTER * SS) + ring_r * math.cos(angle_rad)
    cy = (CENTER * SS) + ring_r * math.sin(angle_rad)
    if i % 5 == 0:
        dot_r = 2.9 * SS
        a = 235
    else:
        dot_r = 1.65 * SS
        a = 175
    draw_ring.ellipse(
        (cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r),
        fill=(255, 255, 255, a),
    )
ring = ring_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
ring.save(os.path.join(DRAWABLE_DIR, "dots_ring.png"))

# 4. Also create small crisp monochrome default icon fallback drawables (calendar, sunset, battery, alarm)
def make_calendar_icon(size=24):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    w = int(1.6 * s)
    d.rounded_rectangle((4*s, 5*s, 20*s, 20*s), radius=2*s, outline=(255, 255, 255, 255), width=w)
    d.line((4*s, 9*s, 20*s, 9*s), fill=(255, 255, 255, 255), width=w)
    d.line((8*s, 3*s, 8*s, 6*s), fill=(255, 255, 255, 255), width=w)
    d.line((16*s, 3*s, 16*s, 6*s), fill=(255, 255, 255, 255), width=w)
    f = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 9 * s)
    d.text((12*s, 14.5*s), "31", font=f, fill=(255, 255, 255, 255), anchor="mm")
    return im.resize((size, size), Image.Resampling.LANCZOS)

def make_sunset_icon(size=24):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    w = int(1.6 * s)
    # Horizon line
    d.line((3*s, 15*s, 21*s, 15*s), fill=(255, 255, 255, 255), width=w)
    # Half sun arc
    d.arc((7*s, 10*s, 17*s, 20*s), start=180, end=360, fill=(255, 255, 255, 255), width=w)
    # Down arrow
    d.line((12*s, 4*s, 12*s, 9*s), fill=(255, 255, 255, 255), width=w)
    d.line((9*s, 7*s, 12*s, 9.5*s, 15*s, 7*s), fill=(255, 255, 255, 255), width=w)
    return im.resize((size, size), Image.Resampling.LANCZOS)

def make_battery_icon(size=24):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    w = int(1.6 * s)
    d.rounded_rectangle((7*s, 6*s, 17*s, 20*s), radius=2*s, outline=(255, 255, 255, 255), width=w)
    d.rectangle((10*s, 3.5*s, 14*s, 6*s), fill=(255, 255, 255, 255))
    d.rounded_rectangle((9.5*s, 10.5*s, 14.5*s, 17.5*s), radius=1*s, fill=(255, 255, 255, 255))
    return im.resize((size, size), Image.Resampling.LANCZOS)

def make_alarm_icon(size=24):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    w = int(1.6 * s)
    d.ellipse((5*s, 6*s, 19*s, 20*s), outline=(255, 255, 255, 255), width=w)
    d.line((4*s, 7*s, 7.5*s, 4*s), fill=(255, 255, 255, 255), width=w)
    d.line((20*s, 7*s, 16.5*s, 4*s), fill=(255, 255, 255, 255), width=w)
    d.line((12*s, 9.5*s, 12*s, 13.5*s, 15*s, 15*s), fill=(255, 255, 255, 255), width=w)
    return im.resize((size, size), Image.Resampling.LANCZOS)

def tint_image(im, rgb):
    r, g, b = rgb
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    src = im.load()
    dst = out.load()
    for y in range(im.height):
        for x in range(im.width):
            _, _, _, a = src[x, y]
            dst[x, y] = (r, g, b, a)
    return out

def draw_rotated_text(base, text, font, fill, center_xy, angle_deg):
    bbox = font.getbbox(text)
    tw = bbox[2] - bbox[0] + 16
    th = bbox[3] - bbox[1] + 16
    tmp = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.text((tw / 2, th / 2), text, font=font, fill=fill, anchor="mm")
    rot = tmp.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    bx = int(round(center_xy[0] - rot.width / 2))
    by = int(round(center_xy[1] - rot.height / 2))
    base.alpha_composite(rot, (bx, by))

# 5. Render preview.png (450x450 circular watch face preview)
GOLD = (242, 210, 126, 255)      # #F2D27E main digits
CREAM = (246, 232, 190, 255)     # #F6E8BE date & outer labels
OFFWHITE = (238, 232, 218, 255)  # #EEE8DA event subtitle
GLOW_RGB = (78, 56, 28)          # Warm mahogany/amber radial glow
RING_RGB = (224, 192, 118)       # Subtle warm gold dots

preview = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))
preview.alpha_composite(tint_image(glow, GLOW_RGB))
preview.alpha_composite(tint_image(ring, RING_RGB))

d_prev = ImageDraw.Draw(preview)

f_time = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 144)
f_date = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 28)
f_event_title = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_regular.ttf"), 23)
f_event_time = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_regular.ttf"), 21)
f_corner = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 21)

# Top date
d_prev.text((CENTER, 112), "WED 28", font=f_date, fill=CREAM, anchor="mm")

# Center big time
d_prev.text((CENTER, 214), "10:09", font=f_time, fill=GOLD, anchor="mm")

# Bottom event (LONG_TEXT)
d_prev.text((CENTER, 304), "Meeting with Jack", font=f_event_title, fill=OFFWHITE, anchor="mm")
d_prev.text((CENTER, 330), "8:20—10:30", font=f_event_time, fill=(224, 212, 184, 235), anchor="mm")

# 4 corner complications along the rim
# Angles: 0 = 3 o'clock, -90 = 12 o'clock (PIL screen coords)
# Outer label radius = 198, Inner icon radius = 149
def polar(r, deg_from_top_cw):
    rad = math.radians(deg_from_top_cw - 90)
    return (CENTER + r * math.cos(rad), CENTER + r * math.sin(rad))

# Top-Left (326° -> 10:50 o'clock)
icon_tl = tint_image(make_calendar_icon(22), CREAM[:3])
ix, iy = polar(149, 326)
preview.alpha_composite(icon_tl, (int(round(ix - 11)), int(round(iy - 11))))
draw_rotated_text(preview, "13:00", f_corner, CREAM, polar(198, 326), 34)

# Top-Right (34° -> 1:05 o'clock)
icon_tr = tint_image(make_sunset_icon(22), CREAM[:3])
ix, iy = polar(149, 34)
preview.alpha_composite(icon_tr, (int(round(ix - 11)), int(round(iy - 11))))
draw_rotated_text(preview, "SET", f_corner, CREAM, polar(198, 34), -34)

# Bottom-Left (214° -> 7:05 o'clock)
icon_bl = tint_image(make_battery_icon(22), CREAM[:3])
ix, iy = polar(149, 214)
preview.alpha_composite(icon_bl, (int(round(ix - 11)), int(round(iy - 11))))
draw_rotated_text(preview, "78", f_corner, CREAM, polar(198, 214), -34)

# Bottom-Right (146° -> 4:55 o'clock)
icon_br = tint_image(make_alarm_icon(22), CREAM[:3])
ix, iy = polar(149, 146)
preview.alpha_composite(icon_br, (int(round(ix - 11)), int(round(iy - 11))))
draw_rotated_text(preview, "08:00", f_corner, CREAM, polar(198, 146), 34)

# Apply circular mask for clean preview.png
mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out_prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out_prev.paste(preview, (0, 0), mask)
out_prev.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("Assets and preview generated successfully!")
