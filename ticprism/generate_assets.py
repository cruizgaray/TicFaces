import math
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticprism\src\main"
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

# Default PRISM palette
C_H1 = (0, 229, 255)      # Cyan #00E5FF
C_H2 = (255, 214, 0)      # Yellow #FFD600
C_M1 = (255, 46, 136)     # Magenta #FF2E88
C_M2 = (0, 230, 118)      # Lime #00E676
WHITE = (248, 250, 252)

FONT_BOLD = os.path.join(FONT_DIR, "barlow_condensed_bold.ttf")

def hsv_to_rgb(h, s=0.92, v=1.0):
    h = h % 1.0
    i = int(h * 6.0)
    f = (h * 6.0) - i
    p = v * (1.0 - s)
    q = v * (1.0 - s * f)
    t = v * (1.0 - s * (1.0 - f))
    i = i % 6
    if i == 0: r, g, b = v, t, p
    elif i == 1: r, g, b = q, v, p
    elif i == 2: r, g, b = p, v, t
    elif i == 3: r, g, b = p, q, v
    elif i == 4: r, g, b = t, p, v
    else: r, g, b = v, p, q
    return int(round(r * 255)), int(round(g * 255)), int(round(b * 255))

def make_prism_ring():
    """Razor-crisp full rainbow spectrum gradient bezel ring (subtle inner glow + vibrant outer line)."""
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    px = im.load()
    for y in range(SIZE):
        for x in range(SIZE):
            dx, dy = x - CX + 0.5, y - CY + 0.5
            d = math.hypot(dx, dy)
            if d < 204 or d > 224:
                continue
            ang = ((math.degrees(math.atan2(dy, dx)) + 90.0) % 360.0) / 360.0
            rgb = hsv_to_rgb(ang, s=0.92, v=1.0)
            # Crisp thin line at r=217 + soft glow inward
            line = math.exp(-(((d - 217.5) / 2.2) ** 2))
            glow = 0.28 * math.exp(-(((d - 214.0) / 6.5) ** 2))
            alpha = int(round(255 * min(1.0, line + glow)))
            if alpha > 0:
                px[x, y] = (*rgb, alpha)
    return im

def make_digit_glows():
    """4 subtle soft color-matched ambient glows on pure AMOLED black behind the 4 huge digits."""
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    px = im.load()
    centers = [
        (162, 146, C_H1),
        (288, 146, C_H2),
        (162, 304, C_M1),
        (288, 304, C_M2),
    ]
    for y in range(SIZE):
        for x in range(SIZE):
            r_acc = g_acc = b_acc = a_acc = 0.0
            for gx, gy, col in centers:
                d = math.hypot(x - gx, y - gy)
                if d < 96:
                    t = (1.0 - (d / 96.0) ** 2) ** 2.2
                    w = t * 0.20
                    r_acc += col[0] * w
                    g_acc += col[1] * w
                    b_acc += col[2] * w
                    a_acc += w
            if a_acc > 0.004:
                alpha = int(round(255 * min(1.0, a_acc)))
                rr = int(min(255, r_acc / a_acc))
                gg = int(min(255, g_acc / a_acc))
                bb = int(min(255, b_acc / a_acc))
                px[x, y] = (rr, gg, bb, alpha)
    return im

def make_second_dot():
    """Bright crisp white glowing orbiting second indicator bead riding the rainbow ring at r=217.5."""
    ss = Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(ss)
    cx, cy = CX * SS, (CY - 217.5) * SS
    d.ellipse((cx - 8*SS, cy - 8*SS, cx + 8*SS, cy + 8*SS), fill=(255, 255, 255, 110))
    d.ellipse((cx - 5*SS, cy - 5*SS, cx + 5*SS, cy + 5*SS), fill=(255, 255, 255, 255))
    return ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)

# Save WFF assets
prism_ring = make_prism_ring()
prism_ring.save(os.path.join(DRAWABLE_DIR, "prism_ring.png"))

digit_glows = make_digit_glows()
digit_glows.save(os.path.join(DRAWABLE_DIR, "digit_glows.png"))

sec_dot = make_second_dot()
sec_dot.save(os.path.join(DRAWABLE_DIR, "sec_dot.png"))

# Render preview.png
prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))
prev.alpha_composite(digit_glows)
prev.alpha_composite(prism_ring)
prev.alpha_composite(sec_dot.rotate(-48, resample=Image.Resampling.BICUBIC))

dp = ImageDraw.Draw(prev)
f_date = ImageFont.truetype(FONT_BOLD, 24)
f_digit = ImageFont.truetype(FONT_BOLD, 206)
f_comp = ImageFont.truetype(FONT_BOLD, 23)

# Top Date
dp.text((CX, 44), "DOM 27", font=f_date, fill=(*WHITE, 245), anchor="mm")

# 4 Extra-Large Multi-Color Digits (2x2 tight kinetic grid!)
dp.text((168, 148), "1", font=f_digit, fill=(*C_H1, 255), anchor="mm")
dp.text((274, 148), "0", font=f_digit, fill=(*C_H2, 255), anchor="mm")
dp.text((168, 302), "2", font=f_digit, fill=(*C_M1, 255), anchor="mm")
dp.text((274, 302), "8", font=f_digit, fill=(*C_M2, 255), anchor="mm")

# Bottom clean complications
dp.text((164, 402), "88%", font=f_comp, fill=(*WHITE, 240), anchor="mm")
dp.ellipse((222, 399, 228, 405), fill=(*WHITE, 180))
dp.text((286, 402), "6420", font=f_comp, fill=(*WHITE, 240), anchor="mm")

# Circular mask
mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out_prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out_prev.paste(prev, (0, 0), mask)
out_prev.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicPrism assets and preview generated!")
