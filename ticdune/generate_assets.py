import math
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticdune\src\main"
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

def lerp(a, b, t):
    return a + (b - a) * t

def lerp_rgb(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return (
        int(round(lerp(c1[0], c2[0], t))),
        int(round(lerp(c1[1], c2[1], t))),
        int(round(lerp(c1[2], c2[2], t))),
    )

def make_desert_bg():
    """Painterly layered sandstone desert scene (450x450) with soft sun disc and gentle dune ridges."""
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))
    px = img.load()

    # Sky gradient: warm dusty rose-apricot zenith -> pale sandstone horizon
    sky_top = (158, 122, 98)     # muted warm sandstone dusk
    sky_mid = (206, 166, 134)    # soft peach-sand
    sky_hor = (232, 200, 168)    # warm luminous cream horizon

    # Soft sun disc peeking gently off-center behind the far ridge (keeps hour numeral razor-sharp!)
    sun_cx, sun_cy, sun_r = 128, 196, 52

    # Define 4 flowing dune curves: y(x) + top ridge highlight + bottom gradient color
    def dune1(x):  # furthest misty ridge
        return 222 + 18 * math.sin(x * 0.0115 + 0.6) - 10 * math.cos(x * 0.022)

    def dune2(x):  # mid-far sandstone dune
        return 264 + 26 * math.sin(x * 0.0125 + 2.4) + 8 * math.sin(x * 0.025 + 0.3)

    def dune3(x):  # mid-near warm terracotta dune
        return 318 + 24 * math.sin(x * 0.0135 - 0.5) - 12 * math.cos(x * 0.020 + 1.1)

    def dune4(x):  # foreground deep sandstone trough (great contrast for complications!)
        return 368 + 22 * math.sin(x * 0.0120 + 1.5) + 6 * math.cos(x * 0.026)

    for y in range(SIZE):
        for x in range(SIZE):
            # Sky
            ty = y / 260.0
            if ty < 0.55:
                col = lerp_rgb(sky_top, sky_mid, ty / 0.55)
            else:
                col = lerp_rgb(sky_mid, sky_hor, (ty - 0.55) / 0.45)

            # Soft radial sun glow
            sd = math.hypot(x - sun_cx, y - sun_cy)
            if sd < sun_r * 2.1:
                gt = max(0.0, 1.0 - sd / (sun_r * 2.1))
                col = lerp_rgb(col, (250, 232, 206), (gt ** 2.2) * 0.55)
            if sd < sun_r:
                # Smooth anti-aliased disc edge
                edge = min(1.0, (sun_r - sd) / 2.2)
                col = lerp_rgb(col, (252, 238, 214), edge * 0.65)

            # Layer Dune 1
            d1 = dune1(x)
            if y >= d1 - 1.5:
                alpha = min(1.0, max(0.0, (y - (d1 - 1.5)) / 2.0))
                depth = min(1.0, max(0.0, (y - d1) / 70.0))
                # Gentle sunlit crest highlight
                crest = max(0.0, 1.0 - abs(y - d1) / 7.0)
                c = lerp_rgb((198, 158, 126), (176, 134, 104), depth)
                c = lerp_rgb(c, (226, 192, 158), crest * 0.45)
                col = lerp_rgb(col, c, alpha)

            # Layer Dune 2
            d2 = dune2(x)
            if y >= d2 - 1.5:
                alpha = min(1.0, max(0.0, (y - (d2 - 1.5)) / 2.0))
                depth = min(1.0, max(0.0, (y - d2) / 80.0))
                # Left-vs-right sunlit slope shading based on derivative
                slope = math.cos(x * 0.0125 + 2.4)
                shade = 0.5 + 0.5 * slope
                c_top = lerp_rgb((184, 138, 106), (156, 112, 84), shade * 0.7)
                c_bot = (138, 96, 70)
                c = lerp_rgb(c_top, c_bot, depth)
                crest = max(0.0, 1.0 - abs(y - d2) / 6.0)
                c = lerp_rgb(c, (214, 174, 138), crest * 0.38)
                col = lerp_rgb(col, c, alpha)

            # Layer Dune 3
            d3 = dune3(x)
            if y >= d3 - 1.5:
                alpha = min(1.0, max(0.0, (y - (d3 - 1.5)) / 2.0))
                depth = min(1.0, max(0.0, (y - d3) / 75.0))
                slope = math.cos(x * 0.0135 - 0.5)
                shade = 0.5 + 0.5 * slope
                c_top = lerp_rgb((154, 110, 82), (118, 80, 58), shade * 0.75)
                c_bot = (98, 65, 47)
                c = lerp_rgb(c_top, c_bot, depth)
                crest = max(0.0, 1.0 - abs(y - d3) / 5.5)
                c = lerp_rgb(c, (192, 148, 116), crest * 0.35)
                col = lerp_rgb(col, c, alpha)

            # Layer Dune 4 (foreground deep sandstone)
            d4 = dune4(x)
            if y >= d4 - 1.5:
                alpha = min(1.0, max(0.0, (y - (d4 - 1.5)) / 2.0))
                depth = min(1.0, max(0.0, (y - d4) / 65.0))
                c = lerp_rgb((102, 68, 48), (62, 40, 28), depth)
                crest = max(0.0, 1.0 - abs(y - d4) / 5.0)
                c = lerp_rgb(c, (148, 108, 80), crest * 0.40)
                col = lerp_rgb(col, c, alpha)

            # Subtle dark vignette near circular edge for bezel depth
            dist_edge = math.hypot(x - CX + 0.5, y - CY + 0.5) / 225.0
            if dist_edge > 0.76:
                vt = min(1.0, (dist_edge - 0.76) / 0.24)
                vig = 1.0 - 0.28 * (vt ** 1.8)
                col = (int(col[0] * vig), int(col[1] * vig), int(col[2] * vig))

            px[x, y] = (*col, 255)

    return img

bg = make_desert_bg()
bg.save(os.path.join(DRAWABLE_DIR, "desert_bg.png"))

# Render preview.png
prev = bg.copy()
overlay = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
od = ImageDraw.Draw(overlay)

f_hour = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 172)
f_min = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 172)
f_date = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 24)
f_comp = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 22)

# Top date
od.text((CX, 52), "FRI 25", font=f_date, fill=(250, 238, 224, 235), anchor="mm")

# Huge stacked pastel time: soft cream-sand hour + warm pastel blush-peach minute
od.text((CX, 152), "10", font=f_hour, fill=(252, 238, 220, 225), anchor="mm")
od.text((CX, 286), "09", font=f_min, fill=(246, 208, 184, 235), anchor="mm")

# Bottom subtle complication samples on the foreground sandstone dune
od.text((152, 392), "84%", font=f_comp, fill=(245, 228, 208, 235), anchor="mm")
od.text((298, 392), "5420", font=f_comp, fill=(245, 228, 208, 235), anchor="mm")
# Tiny divider dot between them
od.ellipse((222, 389, 228, 395), fill=(235, 204, 176, 190))

prev.alpha_composite(overlay)

# Circular mask
mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out_prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out_prev.paste(prev, (0, 0), mask)
out_prev.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicDune desert artwork and preview generated!")
