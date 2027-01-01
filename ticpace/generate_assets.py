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

# Default ICE sporty palette (matching reference image!)
ICE_BLUE = (0xCF, 0xE3, 0xFA)   # themeColor.0 digits
MAGENTA = (0xF4, 0x3F, 0x9E)    # themeColor.1 runner accent
BAR_BLUE = (0x38, 0xBD, 0xF8)   # themeColor.2 active bar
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

# Top-center runner icon
prev.alpha_composite(tint(ic_runner, MAGENTA), (210, 46))

dp = ImageDraw.Draw(prev)
f_date = ImageFont.truetype(FONT_BOLD, 24)
f_time = ImageFont.truetype(FONT_BOLD, 146)
f_sec = ImageFont.truetype(FONT_BOLD, 46)
f_val = ImageFont.truetype(FONT_BOLD, 27)

# Top-left date
dp.text((146, 86), "JUE 31", font=f_date, fill=(*WHITE, 245), anchor="mm")

# Left 3 metric rows
prev.alpha_composite(ic_timer, (62, 136))
dp.text((100, 149), "84%", font=f_val, fill=(*WHITE, 250), anchor="lm")

prev.alpha_composite(ic_steps, (62, 209))
dp.text((100, 222), "6,420", font=f_val, fill=(*WHITE, 250), anchor="lm")

prev.alpha_composite(ic_heart, (62, 282))
dp.text((100, 295), "72", font=f_val, fill=(*WHITE, 250), anchor="lm")

# Right giant stacked time (10 / 12 + 17 seconds)
dp.text((302, 144), "10", font=f_time, fill=(*ICE_BLUE, 255), anchor="mm")
dp.text((302, 266), "12", font=f_time, fill=(*ICE_BLUE, 255), anchor="mm")
dp.text((302, 356), "17", font=f_sec, fill=(*ICE_BLUE, 240), anchor="mm")

# Circular mask
mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out.paste(prev, (0, 0), mask)
out.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicPace assets and preview generated!")
