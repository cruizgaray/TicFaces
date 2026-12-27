import math
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticpop\src\main"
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

# Reference Pop-Art CMY Palette
WHITE = (252, 252, 252)
CYAN = (0, 180, 240)       # #00B4F0
YELLOW = (255, 212, 0)     # #FFD400
MAGENTA = (245, 0, 111)    # #F5006F

FONT_BOLD = os.path.join(FONT_DIR, "barlow_condensed_bold.ttf")

def make_diagonal_stripes(w, h, color_rgb, period=16, stripe_w=8):
    """Create a crisp 45-degree diagonal striped RGBA texture."""
    tex = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(tex)
    # Draw dark-background-friendly diagonal bars at 45° (bottom-left to top-right)
    for offset in range(-h, w + h, period):
        pts = [
            (offset, h),
            (offset + stripe_w, h),
            (offset + h + stripe_w, 0),
            (offset + h, 0),
        ]
        d.polygon(pts, fill=(*color_rgb, 255))
    return tex

def render_striped_digit(digit_char, out_w, out_h, font_size, color_rgb, stripe_period=15, stripe_w=7):
    """Render a single crisp diagonal-striped digit PNG at 4x supersampling."""
    sw, sh = out_w * SS, out_h * SS
    mask = Image.new("L", (sw, sh), 0)
    md = ImageDraw.Draw(mask)
    f = ImageFont.truetype(FONT_BOLD, font_size * SS)
    md.text((sw / 2, sh / 2), digit_char, font=f, fill=255, anchor="mm")

    stripes = make_diagonal_stripes(sw, sh, color_rgb, period=stripe_period * SS, stripe_w=stripe_w * SS)
    # Fill solid black background inside glyph first? Keep transparent gaps so layering shows crisp black lines!
    # Add a subtle crisp outer edge outline matching color_rgb so the striped numeral silhouette reads instantaneously!
    outline_mask = Image.new("L", (sw, sh), 0)
    od = ImageDraw.Draw(outline_mask)
    od.text((sw / 2, sh / 2), digit_char, font=f, fill=0, stroke_width=int(2.2 * SS), stroke_fill=255, anchor="mm")

    out = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    # Composite diagonal stripes clipped by glyph mask
    out.paste(stripes, (0, 0), mask)
    # Composite crisp thin outline in same color
    solid_col = Image.new("RGBA", (sw, sh), (*color_rgb, 255))
    out.paste(solid_col, (0, 0), outline_mask)

    return out.resize((out_w, out_h), Image.Resampling.LANCZOS)

def make_orbit_ring():
    """Full 450x450 rotating outer seconds ring with white pill arc + opposite CMY tricolored accent segments."""
    im = Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = 214 * SS
    cx, cy = CX * SS, CY * SS

    def draw_arc_dots(start_deg, end_deg, half_w_px, color_rgba, steps=90):
        hw = half_w_px * SS
        for i in range(steps + 1):
            ang = math.radians(start_deg + (end_deg - start_deg) * (i / steps) - 90)
            x = cx + r * math.cos(ang)
            y = cy + r * math.sin(ang)
            d.ellipse((x - hw, y - hw, x + hw, y + hw), fill=color_rgba)

    # Full crisp thin white track hairline (completely smooth continuous line)
    draw_arc_dots(0, 360, 1.5, (255, 255, 255, 200), steps=720)

    # Two sweeping thick white pill highlights (top-left & bottom-right)
    draw_arc_dots(-42, 48, 4.4, (255, 255, 255, 255), steps=100)
    draw_arc_dots(138, 228, 4.4, (255, 255, 255, 255), steps=100)

    # Tricolored CMY accent pill cluster #1 (around 80°..108°)
    draw_arc_dots(78, 86, 5.2, (*CYAN, 255), steps=24)
    draw_arc_dots(88, 96, 5.2, (*YELLOW, 255), steps=24)
    draw_arc_dots(98, 106, 5.2, (*MAGENTA, 255), steps=24)

    # Tricolored CMY accent pill cluster #2 (opposite side: 258°..286°)
    draw_arc_dots(258, 266, 5.2, (*CYAN, 255), steps=24)
    draw_arc_dots(268, 276, 5.2, (*YELLOW, 255), steps=24)
    draw_arc_dots(278, 286, 5.2, (*MAGENTA, 255), steps=24)

    return im.resize((SIZE, SIZE), Image.Resampling.LANCZOS)

def make_bolt_icon(size=18):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    d.polygon([
        (10.5 * s, 2 * s),
        (4.5 * s, 10 * s),
        (9.0 * s, 10 * s),
        (7.2 * s, 16.5 * s),
        (13.8 * s, 8.2 * s),
        (9.4 * s, 8.2 * s),
    ], fill=(255, 255, 255, 235))
    return im.resize((size, size), Image.Resampling.LANCZOS)

# 1. Generate striped H1 digits (0, 1, 2) in crisp WHITE
for d_val in range(3):
    img = render_striped_digit(str(d_val), 170, 260, 290, WHITE, stripe_period=15, stripe_w=7)
    img.save(os.path.join(DRAWABLE_DIR, f"h1_{d_val}.png"))

# 2. Generate striped M1 digits (0..5) in vibrant CYAN
for d_val in range(6):
    img = render_striped_digit(str(d_val), 170, 260, 280, CYAN, stripe_period=14, stripe_w=7)
    img.save(os.path.join(DRAWABLE_DIR, f"m1_{d_val}.png"))

# 3. Generate orbiting multicolor second-hand ring & tiny bolt icon
orbit = make_orbit_ring()
orbit.save(os.path.join(DRAWABLE_DIR, "sec_orbit.png"))

bolt = make_bolt_icon(18)
bolt.save(os.path.join(DRAWABLE_DIR, "ic_bolt.png"))

# 4. Render preview.png (20:31 matching cara02.mp4!)
prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))

# Layer order:
# Back: M1 striped cyan ('3') at bottom-left-center
m1_3 = Image.open(os.path.join(DRAWABLE_DIR, "m1_3.png"))
prev.alpha_composite(m1_3, (88, 178))

# Mid: H1 striped white ('2') at top-left
h1_2 = Image.open(os.path.join(DRAWABLE_DIR, "h1_2.png"))
prev.alpha_composite(h1_2, (20, 38))

# Front-center: H2 solid yellow ('0')
dp = ImageDraw.Draw(prev)
f_h2 = ImageFont.truetype(FONT_BOLD, 296)
f_m2 = ImageFont.truetype(FONT_BOLD, 272)
dp.text((224, 174), "0", font=f_h2, fill=(*YELLOW, 255), anchor="mm")

# Front-right: M2 solid magenta ('1')
dp.text((314, 274), "1", font=f_m2, fill=(*MAGENTA, 255), anchor="mm")

# Right vertical data column
f_col = ImageFont.truetype(FONT_BOLD, 22)
f_col_sm = ImageFont.truetype(FONT_BOLD, 20)
dp.text((386, 178), "29°C", font=f_col, fill=(*WHITE, 245), anchor="mm")
dp.text((384, 208), "26/SÁB", font=f_col_sm, fill=(*WHITE, 235), anchor="mm")
dp.text((384, 238), "S/2762", font=f_col_sm, fill=(*WHITE, 235), anchor="mm")
dp.text((384, 268), "84%", font=f_col, fill=(*WHITE, 245), anchor="mm")
prev.alpha_composite(bolt, (384 - 9, 286))

# Orbiting multicolor seconds ring (angled just like frame 00:00!)
prev.alpha_composite(orbit)

# Circular mask
mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out_prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out_prev.paste(prev, (0, 0), mask)
out_prev.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicPop assets and preview generated!")
