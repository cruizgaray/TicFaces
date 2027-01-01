import math
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticpace\src\main"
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

# Default ICE sporty monochromatic 3D palette (3 distinct tones of blue!)
HH_COLOR = (0x2B, 0x6F, 0xA3)   # themeColor.0 deep steel blue (back layer)
MM_COLOR = (0x68, 0xB5, 0xF0)   # themeColor.1 vibrant sky blue (middle layer, overlapping HH)
SS_COLOR = (0xCF, 0xE9, 0xFF)   # themeColor.2 icy pale blue (front layer)
MAGENTA = (0x68, 0xB5, 0xF0)    # runner icon matches primary accent
BAR_BLUE = (0x68, 0xB5, 0xF0)   # active steps bar
WHITE = (0xF8, 0xFA, 0xFC)      # themeColor.3 crisp labels

AMBER = (0xFB, 0xBF, 0x24)
FOOT_BLUE = (0x38, 0xBD, 0xF8)
HEART_RED = (0xF4, 0x3F, 0x5E)

FONT_BOLD = os.path.join(FONT_DIR, "barlow_condensed_bold.ttf")

def ss_canvas():
    return Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))

def finish(im):
    return im.resize((SIZE, SIZE), Image.Resampling.LANCZOS)

def make_bg_chrome():
    """Subtle dark AMOLED sporty background with delicate recessed bar tracks and bottom horizon lines."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)

    # Subtle ambient sheen behind left metrics panel
    glow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    px = glow.load()
    for y in range(SIZE):
        for x in range(SIZE):
            d_l = math.hypot((x - 108) * 1.15, (y - 230) * 0.85)
            if d_l < 155:
                t = (1.0 - d_l / 155.0) ** 2.2
                a = int(round(46 * t))
                px[x, y] = (140, 160, 190, a)
    im.alpha_composite(glow.resize((SIZE * SS, SIZE * SS), Image.Resampling.BILINEAR))

    # Row 1 bar track (battery) — x: 56..178, y: 174
    d.rounded_rectangle((56*SS, 173*SS, 178*SS, 181*SS), radius=4*SS, fill=(78, 84, 96, 155))
    # Row 2 bar track (steps) — x: 56..178, y: 247
    d.rounded_rectangle((56*SS, 246*SS, 178*SS, 254*SS), radius=4*SS, fill=(78, 84, 96, 155))
    # Row 3 subtle triple horizon speed lines (echoing the reference image!)
    for idx, (ly, alpha, width) in enumerate(((320, 150, 1.8), (332, 105, 1.4), (344, 65, 1.1))):
        d.line((68*SS, ly*SS, 190*SS, ly*SS), fill=(180, 194, 214, alpha), width=int(width * SS))

    return finish(im)

def make_runner_icon(size=30):
    """Dynamic running silhouette icon (white+alpha, tinted dynamically in XML)."""
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    col = (255, 255, 255, 255)
    # Head
    d.ellipse((15.5*s, 2.5*s, 20.5*s, 7.5*s), fill=col)
    # Torso (leaning forward)
    d.line((17*s, 8.5*s, 13.5*s, 16.5*s), fill=col, width=int(3.0*s))
    # Arms
    d.line((10*s, 11.5*s, 15.5*s, 10*s, 21.5*s, 13*s), fill=col, width=int(2.2*s))
    # Back leg
    d.line((13.5*s, 16.5*s, 8.5*s, 20.5*s, 7*s, 26.5*s), fill=col, width=int(2.5*s))
    # Front leg
    d.line((13.5*s, 16.5*s, 19.5*s, 19.5*s, 17.5*s, 26.5*s), fill=col, width=int(2.5*s))
    return im.resize((size, size), Image.Resampling.LANCZOS)

def make_timer_icon(size=26):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    col = (*AMBER, 255)
    # Speed dashes left
    d.line((2*s, 10*s, 7*s, 10*s), fill=col, width=int(1.8*s))
    d.line((1*s, 14*s, 6*s, 14*s), fill=col, width=int(1.8*s))
    d.line((3*s, 18*s, 7.5*s, 18*s), fill=col, width=int(1.8*s))
    # Stopwatch ring
    d.ellipse((8*s, 7*s, 23*s, 22*s), outline=col, width=int(2.0*s))
    d.line((13*s, 4*s, 18*s, 4*s), fill=col, width=int(2.0*s))
    d.line((15.5*s, 11*s, 15.5*s, 15*s, 18.5*s, 16*s), fill=col, width=int(1.8*s))
    return im.resize((size, size), Image.Resampling.LANCZOS)

def make_steps_icon(size=26):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    col = (*FOOT_BLUE, 255)
    d.ellipse((5*s, 4*s, 11.5*s, 14*s), fill=col)
    d.ellipse((6.2*s, 15*s, 11*s, 19.5*s), fill=col)
    d.ellipse((13.5*s, 7*s, 20*s, 17*s), fill=col)
    d.ellipse((14.2*s, 18*s, 19*s, 22.5*s), fill=col)
    return im.resize((size, size), Image.Resampling.LANCZOS)

def make_heart_icon(size=26):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    col = (*HEART_RED, 255)
    d.ellipse((4*s, 6*s, 13.5*s, 15.5*s), fill=col)
    d.ellipse((12.5*s, 6*s, 22*s, 15.5*s), fill=col)
    d.polygon([(4.5*s, 12.5*s), (21.5*s, 12.5*s), (13*s, 22.5*s)], fill=col)
    return im.resize((size, size), Image.Resampling.LANCZOS)

def tint(im, rgb):
    r, g, b = rgb
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    src, dst = im.load(), out.load()
    for y in range(im.height):
        for x in range(im.width):
            a = src[x, y][3]
            if a:
                dst[x, y] = (r, g, b, a)
    return out

# Save WFF assets
bg_chrome = make_bg_chrome()
bg_chrome.save(os.path.join(DRAWABLE_DIR, "bg_chrome.png"))

ic_runner = make_runner_icon(30)
ic_runner.save(os.path.join(DRAWABLE_DIR, "ic_runner.png"))

ic_timer = make_timer_icon(26)
ic_timer.save(os.path.join(DRAWABLE_DIR, "ic_timer.png"))

ic_steps = make_steps_icon(26)
ic_steps.save(os.path.join(DRAWABLE_DIR, "ic_steps.png"))

ic_heart = make_heart_icon(26)
ic_heart.save(os.path.join(DRAWABLE_DIR, "ic_heart.png"))

# Render preview.png
prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))
prev.alpha_composite(bg_chrome)

# Active sample progress bars (Row 1 battery ~84%, Row 2 steps ~62%)
bars = ss_canvas()
bd = ImageDraw.Draw(bars)
bd.rounded_rectangle((56*SS, 173*SS, 158*SS, 181*SS), radius=4*SS, fill=(*AMBER, 240))
bd.rounded_rectangle((56*SS, 246*SS, 132*SS, 254*SS), radius=4*SS, fill=(*BAR_BLUE, 240))
prev.alpha_composite(finish(bars))

# Top-center runner icon shifted slightly left to clear giant HH digits
prev.alpha_composite(tint(ic_runner, MAGENTA), (168, 36))

dp = ImageDraw.Draw(prev)
f_date = ImageFont.truetype(FONT_BOLD, 24)
f_time = ImageFont.truetype(FONT_BOLD, 210)
f_sec = ImageFont.truetype(FONT_BOLD, 78)
f_val = ImageFont.truetype(FONT_BOLD, 27)

# Top-left date
dp.text((130, 86), "JUE 31", font=f_date, fill=(*WHITE, 245), anchor="mm")

# Left 3 metric rows
prev.alpha_composite(ic_timer, (62, 136))
dp.text((100, 149), "84%", font=f_val, fill=(*WHITE, 250), anchor="lm")

prev.alpha_composite(ic_steps, (62, 209))
dp.text((100, 222), "6,420", font=f_val, fill=(*WHITE, 250), anchor="lm")

prev.alpha_composite(ic_heart, (62, 282))
dp.text((100, 295), "72", font=f_val, fill=(*WHITE, 250), anchor="lm")

def draw_3d_text(canvas, pos, text, font, face_rgb, extrude=6, cast_up=0):
    """Draw true layered 3D extruded text with soft cast shadow and crisp specular rim."""
    from PIL import ImageFilter
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    cx, cy = pos

    # Soft cast shadow behind (and slightly upward for overlapping digits)
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.text((cx + extrude * 0.9, cy + extrude * 1.1), text, font=font, fill=(0, 0, 0, 190), anchor="mm")
    if cast_up > 0:
        sd.text((cx, cy - cast_up), text, font=font, fill=(0, 0, 0, 165), anchor="mm")
    sh = sh.filter(ImageFilter.GaussianBlur(5))
    layer.alpha_composite(sh)

    ld = ImageDraw.Draw(layer)
    # 3D side extrusion steps (back to front, progressively brighter darkened shade)
    for step in range(extrude, 0, -1):
        t = 1.0 - (step / (extrude + 1.0))
        sr = int(face_rgb[0] * (0.16 + 0.34 * t))
        sg = int(face_rgb[1] * (0.16 + 0.34 * t))
        sb = int(face_rgb[2] * (0.18 + 0.36 * t))
        ld.text((cx + step, cy + step), text, font=font, fill=(sr, sg, sb, 255), anchor="mm")

    # Specular top-left highlight bevel
    ld.text((cx - 1.3, cy - 1.3), text, font=font, fill=(255, 255, 255, 130), anchor="mm")
    # Main front face
    ld.text((cx, cy), text, font=font, fill=(*face_rgb, 255), anchor="mm")

    canvas.alpha_composite(layer)


# Right giant XL full-height stacked 3D time (10 / 12 overlapping / 17 seconds)
draw_3d_text(prev, (288, 120), "10", f_time, HH_COLOR, extrude=7, cast_up=0)
draw_3d_text(prev, (288, 246), "12", f_time, MM_COLOR, extrude=8, cast_up=6)
draw_3d_text(prev, (288, 356), "17", f_sec, SS_COLOR, extrude=5, cast_up=4)

# Circular mask
mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out.paste(prev, (0, 0), mask)
out.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicPace assets and preview generated!")
