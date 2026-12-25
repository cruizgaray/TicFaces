import math
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticmisti\src\main"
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

def misti_ridge_y(x):
    """Iconic symmetrical stratovolcano cone of El Misti with a gentle flat-notched caldera crater."""
    # Volcano peak centered at x=225, rising from y=322 up to y=178
    dx = x - 225.0
    adx = abs(dx)
    # Smooth concave exponential-like volcanic flank
    if adx < 26:
        # Subtle flat-dipping crater rim
        crater_dip = 4.5 * math.exp(-((dx / 12.0) ** 2))
        y = 180.0 + crater_dip + 0.011 * (adx ** 2)
    else:
        # Iconic sweeping Misti cone slope with subtle natural micro-ridges
        t = (adx - 26.0) / 195.0
        y = 187.4 + 148.0 * (1.0 - math.exp(-2.35 * t))
        y += 2.6 * math.sin(x * 0.055) + 1.4 * math.cos(x * 0.13)
    return y

def foothills_left_y(x):
    # Distant silhouette hint of Chachani shoulder on far left
    return 282.0 + 18.0 * math.sin(x * 0.018 + 1.2) - 8.0 * math.cos(x * 0.042)

def foothills_right_y(x):
    # Distant silhouette hint of Pichu Pichu ridge on far right
    return 288.0 + 16.0 * math.sin(x * 0.016 - 0.7) + 6.0 * math.cos(x * 0.048)

def foreground_y(x):
    # Dark volcanic sillar valley ridge anchoring the bottom complications
    return 358.0 + 14.0 * math.sin(x * 0.015 + 2.3) - 6.0 * math.cos(x * 0.032)

def make_misti_bg():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))
    px = img.load()

    # High-altitude Arequipa sunset sky: deep slate-indigo -> dusty mauve-rose -> warm golden-apricot horizon
    sky_top = (30, 38, 62)       # deep Andean twilight
    sky_mid = (118, 86, 102)     # dusky violet-rose
    sky_low = (212, 144, 108)    # warm Arequipa sunset amber
    sky_hor = (242, 198, 152)    # golden luminous horizon

    sun_cx, sun_cy, sun_r = 122, 232, 46

    for y in range(SIZE):
        for x in range(SIZE):
            # Sky gradient
            ty = min(1.0, y / 305.0)
            if ty < 0.42:
                col = lerp_rgb(sky_top, sky_mid, ty / 0.42)
            elif ty < 0.78:
                col = lerp_rgb(sky_mid, sky_low, (ty - 0.42) / 0.36)
            else:
                col = lerp_rgb(sky_low, sky_hor, (ty - 0.78) / 0.22)

            # Soft glowing sun peeking behind left flank
            sd = math.hypot(x - sun_cx, y - sun_cy)
            if sd < sun_r * 2.8:
                gt = max(0.0, 1.0 - sd / (sun_r * 2.8))
                col = lerp_rgb(col, (254, 224, 178), (gt ** 2.1) * 0.48)
            if sd < sun_r:
                edge = min(1.0, (sun_r - sd) / 2.2)
                col = lerp_rgb(col, (255, 240, 210), edge * 0.52)

            # Distant Andean foothills behind Misti's flanks
            fl = foothills_left_y(x)
            if y >= fl - 1.5 and x < 175:
                a = min(1.0, max(0.0, (y - (fl - 1.5)) / 2.0)) * min(1.0, (175 - x) / 60.0)
                depth = min(1.0, (y - fl) / 70.0)
                c = lerp_rgb((108, 86, 102), (62, 48, 60), depth)
                col = lerp_rgb(col, c, a)

            fr = foothills_right_y(x)
            if y >= fr - 1.5 and x > 275:
                a = min(1.0, max(0.0, (y - (fr - 1.5)) / 2.0)) * min(1.0, (x - 275) / 60.0)
                depth = min(1.0, (y - fr) / 70.0)
                c = lerp_rgb((92, 74, 92), (52, 40, 52), depth)
                col = lerp_rgb(col, c, a)

            # El Misti Volcano Cone
            my = misti_ridge_y(x)
            if y >= my - 1.5:
                a = min(1.0, max(0.0, (y - (my - 1.5)) / 2.0))
                dx = x - 225.0
                # Height factor: 0 at peak (y=180), 1 near base (y=340)
                hf = min(1.0, max(0.0, (y - 180.0) / 160.0))

                # Sun comes from the left -> warm sunlit rose-terracotta left flank, cool deep volcanic plum-basalt right flank
                sun_side = 1.0 / (1.0 + math.exp(dx * 0.065))  # 1 on left, 0 on right
                lit_col = lerp_rgb((152, 102, 86), (76, 52, 50), hf)
                dark_col = lerp_rgb((72, 58, 72), (34, 28, 36), hf)
                # Subtle radial volcanic gullies (barrancos) radiating from summit
                angle = math.atan2(dx, max(12.0, y - 165.0))
                gully = 0.5 + 0.5 * math.sin(angle * 22.0 + math.sin(angle * 7.0) * 0.6)
                vc = lerp_rgb(dark_col, lit_col, sun_side)
                vc = lerp_rgb(vc, lerp_rgb(vc, (28, 20, 26), 0.35), gully * 0.28)

                # Rim light along left sunlit slope
                if dx < 0 and (y - my) < 5.0:
                    rim = max(0.0, 1.0 - (y - my) / 5.0) * min(1.0, abs(dx) / 20.0)
                    vc = lerp_rgb(vc, (242, 186, 138), rim * 0.65)

                # Realistic jagged snow cap near the summit descending along the gullies
                snow_line = 224.0 + 18.0 * math.sin(angle * 16.0) + 9.0 * math.cos(angle * 28.0) - abs(dx) * 0.14
                if y < snow_line and abs(dx) < 88:
                    sf = min(1.0, max(0.0, (snow_line - y) / 9.0))
                    # Warm cream-pink snow on sunlit left, cool glacial blue-lavender on shaded right
                    snow_lit = (250, 232, 218)
                    snow_shade = (182, 190, 214)
                    snow_c = lerp_rgb(snow_shade, snow_lit, sun_side)
                    vc = lerp_rgb(vc, snow_c, sf * 0.88)

                col = lerp_rgb(col, vc, a)

            # Soft atmospheric mist hugging the volcano base
            if 295 < y < 375:
                mt = math.sin(((y - 295) / 80.0) * math.pi)
                col = lerp_rgb(col, (142, 108, 104), mt * 0.16)

            # Foreground dark volcanic sillar ridge (high contrast for bottom complications)
            fg = foreground_y(x)
            if y >= fg - 1.5:
                a = min(1.0, max(0.0, (y - (fg - 1.5)) / 2.0))
                depth = min(1.0, max(0.0, (y - fg) / 80.0))
                c = lerp_rgb((40, 30, 34), (16, 12, 15), depth)
                crest = max(0.0, 1.0 - abs(y - fg) / 4.5)
                c = lerp_rgb(c, (96, 68, 66), crest * 0.35)
                col = lerp_rgb(col, c, a)

            # Subtle circular vignette
            dist_edge = math.hypot(x - CX + 0.5, y - CY + 0.5) / 225.0
            if dist_edge > 0.78:
                vt = min(1.0, (dist_edge - 0.78) / 0.22)
                vig = 1.0 - 0.32 * (vt ** 1.8)
                col = (int(col[0] * vig), int(col[1] * vig), int(col[2] * vig))

            px[x, y] = (*col, 255)

    return img

bg = make_misti_bg()
bg.save(os.path.join(DRAWABLE_DIR, "misti_bg.png"))

# Render preview.png
prev = bg.copy()
ov = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
od = ImageDraw.Draw(ov)

f_time = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 186)
f_date = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 23)
f_sub = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 13)
f_comp = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 22)

# Top subtle date
od.text((CX, 46), "FRI 25", font=f_date, fill=(249, 238, 224, 235), anchor="mm")

# EXTRA-LARGE stacked time floating majestically over El Misti
# Slight dark drop-shadow for crisp readability across both sky & snow peak
od.text((CX, 142 + 3), "10", font=f_time, fill=(14, 12, 18, 85), anchor="mm")
od.text((CX, 278 + 3), "09", font=f_time, fill=(14, 12, 18, 95), anchor="mm")

od.text((CX, 142), "10", font=f_time, fill=(249, 242, 232, 228), anchor="mm")
od.text((CX, 278), "09", font=f_time, fill=(242, 198, 160, 232), anchor="mm")

# Subtle hometown label above foreground ridge
od.text((CX, 372), "AREQUIPA · EL MISTI", font=f_sub, fill=(238, 214, 194, 200), anchor="mm")

# Bottom complications
od.text((150, 398), "86%", font=f_comp, fill=(246, 232, 216, 240), anchor="mm")
od.text((300, 398), "6140", font=f_comp, fill=(246, 232, 216, 240), anchor="mm")
od.ellipse((222, 395, 228, 401), fill=(242, 198, 160, 200))

prev.alpha_composite(ov)

mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out_prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out_prev.paste(prev, (0, 0), mask)
out_prev.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicMisti artwork and preview generated!")
