import math
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\tictrail\src\main"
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

# Default Olive / Tactical Orange palette for preview
OLIVE_BG = (52, 64, 48)
ORANGE = (242, 140, 40)
WHITE = (246, 246, 244)
DARK_POD = (24, 28, 22)

def ss_canvas():
    return Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))

def finish(im):
    return im.resize((SIZE, SIZE), Image.Resampling.LANCZOS)

def make_bg_disc():
    """Soft radial white-alpha disc tinted dynamically by themeColor.2 in XML."""
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    px = img.load()
    for y in range(SIZE):
        for x in range(SIZE):
            d = math.hypot(x - CX + 0.5, y - CY + 0.5)
            if d < 224:
                t = d / 224.0
                # Brighter subtle center, tapering slightly toward outer bezel
                a = int(round(255 * (1.0 - 0.35 * (t ** 2.2))))
                px[x, y] = (255, 255, 255, a)
    return img

def make_accent_chrome():
    """White+alpha layer containing 12 o'clock triangle, chart bars, right daylight ticks, compass N arrow."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)

    # 1. Top 12 o'clock inverted triangle
    d.polygon([(216*SS, 14*SS), (234*SS, 14*SS), (225*SS, 26*SS)], fill=(255, 255, 255, 255))

    # 2. Activity bar chart (36 crisp vertical bars across x=116..334, baseline y=228)
    heights = [
        4, 6, 3, 2, 10, 14, 11, 18, 22, 16, 28, 20,
        34, 26, 18, 12, 22, 25, 19, 14, 10, 30, 38, 42,
        40, 34, 26, 14, 8, 6, 10, 6, 4, 3, 2, 2
    ]
    base_y = 226 * SS
    x_start = 114 * SS
    step_x = 6.2 * SS
    bar_w = 3.2 * SS
    for i, h in enumerate(heights):
        bx = x_start + i * step_x
        d.rounded_rectangle((bx, base_y - h * SS, bx + bar_w, base_y), radius=1.2 * SS, fill=(255, 255, 255, 235))

    # 3. Right bezel daylight segmented tick arc (64° to 118° CW from top, r=190..208)
    n_ticks = 17
    for i in range(n_ticks):
        ang_deg = 64.0 + i * (54.0 / (n_ticks - 1))
        rad = math.radians(ang_deg - 90)
        r_in = 186 * SS if i % 4 == 0 else 192 * SS
        r_out = 208 * SS
        w = 3.6 * SS if i % 4 == 0 else 2.2 * SS
        x1 = CX * SS + r_in * math.cos(rad)
        y1 = CY * SS + r_in * math.sin(rad)
        x2 = CX * SS + r_out * math.cos(rad)
        y2 = CY * SS + r_out * math.sin(rad)
        d.line((x1, y1, x2, y2), fill=(255, 255, 255, 240), width=int(w))

    # Tiny sun dot icon at top of right arc (around 58°)
    sr = math.radians(57 - 90)
    sx = CX * SS + 195 * SS * math.cos(sr)
    sy = CY * SS + 195 * SS * math.sin(sr)
    d.ellipse((sx - 4.5*SS, sy - 4.5*SS, sx + 4.5*SS, sy + 4.5*SS), fill=(255, 255, 255, 255))
    for k in range(8):
        ka = math.radians(k * 45)
        d.line((sx + 6.5*SS*math.cos(ka), sy + 6.5*SS*math.sin(ka),
                sx + 9.0*SS*math.cos(ka), sy + 9.0*SS*math.sin(ka)),
               fill=(255, 255, 255, 235), width=int(1.6*SS))

    # Tiny "12" marker at bottom of right arc
    f_12 = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 14 * SS)
    d.text((385 * SS, 323 * SS), "12", font=f_12, fill=(255, 255, 255, 235), anchor="mm")

    # Small north arrow inside center compass pod (225, 302)
    d.polygon([(225*SS, 279*SS), (219*SS, 291*SS), (231*SS, 291*SS)], fill=(255, 255, 255, 240))

    return finish(im)

def make_static_chrome():
    """Subtle chart grid lines, 12AM/6/12PM/6/(h) labels, 3 dark circular pods, compass ring."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)

    # Chart horizontal grid lines
    for gy in (180, 196, 212, 226):
        d.line((108*SS, gy*SS, 342*SS, gy*SS), fill=(255, 255, 255, 36), width=int(1.2 * SS))

    # Chart X labels
    f_xs = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 14 * SS)
    d.text((120*SS, 240*SS), "12AM", font=f_xs, fill=(255, 255, 255, 195), anchor="mm")
    d.text((168*SS, 240*SS), "6", font=f_xs, fill=(255, 255, 255, 175), anchor="mm")
    d.text((225*SS, 240*SS), "12PM", font=f_xs, fill=(255, 255, 255, 195), anchor="mm")
    d.text((282*SS, 240*SS), "6", font=f_xs, fill=(255, 255, 255, 175), anchor="mm")
    d.text((330*SS, 240*SS), "(h)", font=f_xs, fill=(255, 255, 255, 175), anchor="mm")

    # Left battery arc inactive track (228° -> 276° CW from top, r=196)
    cx_s, cy_s, rs = CX * SS, CY * SS, 196 * SS
    hw = 6.0 * SS
    for i in range(60):
        ang = math.radians(228.0 + i * (48.0 / 59.0) - 90)
        x = cx_s + rs * math.cos(ang)
        y = cy_s + rs * math.sin(ang)
        d.ellipse((x - hw, y - hw, x + hw, y + hw), fill=(255, 255, 255, 58))

    # Small signal/battery-bars icon at top of left arc (~284°)
    br = math.radians(284 - 90)
    bx = CX * SS + 194 * SS * math.cos(br)
    by = CY * SS + 194 * SS * math.sin(br)
    d.line((bx - 8*SS, by - 4*SS, bx - 4*SS, by + 2*SS), fill=(255, 255, 255, 210), width=int(2.4*SS))
    d.line((bx - 1*SS, by - 6*SS, bx + 4*SS, by + 2*SS), fill=(255, 255, 255, 210), width=int(2.4*SS))
    d.line((bx + 6*SS, by - 3*SS, bx + 9*SS, by + 2*SS), fill=(255, 255, 255, 210), width=int(2.4*SS))

    # 3 dark circular complication pods: Left (132,302), Center (225,302), Right (318,302)
    pod_r = 40 * SS
    for px_c in (132, 225, 318):
        d.ellipse((px_c*SS - pod_r, 302*SS - pod_r, px_c*SS + pod_r, 302*SS + pod_r),
                  fill=(0, 0, 0, 155),
                  outline=(255, 255, 255, 38),
                  width=int(1.6 * SS))

    # Compass tick ring around center pod (225, 302)
    cr = 33 * SS
    for i in range(12):
        ang = math.radians(i * 30 - 90)
        if i % 3 == 0:
            continue
        x1 = 225*SS + (cr - 3*SS) * math.cos(ang)
        y1 = 302*SS + (cr - 3*SS) * math.sin(ang)
        x2 = 225*SS + (cr + 3*SS) * math.cos(ang)
        y2 = 302*SS + (cr + 3*SS) * math.sin(ang)
        d.line((x1, y1, x2, y2), fill=(255, 255, 255, 165), width=int(1.6 * SS))

    f_card = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 11 * SS)
    d.text((225*SS, 269*SS), "N", font=f_card, fill=(255, 255, 255, 230), anchor="mm")
    d.text((258*SS, 302*SS), "E", font=f_card, fill=(255, 255, 255, 185), anchor="mm")
    d.text((225*SS, 335*SS), "S", font=f_card, fill=(255, 255, 255, 185), anchor="mm")
    d.text((192*SS, 302*SS), "W", font=f_card, fill=(255, 255, 255, 185), anchor="mm")

    # Subtle bottom arc line framing the base
    d.ellipse((1*SS, 1*SS, (SIZE - 1)*SS, (SIZE - 1)*SS), outline=(255, 255, 255, 32), width=int(1.6 * SS))

    return finish(im)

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

def make_wallet_icon(size=30):
    """Clean Google Wallet-style card icon for the Billetera complication preview."""
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    w = int(1.8 * s)
    d.rounded_rectangle((4*s, 8*s, 26*s, 22*s), radius=3*s, outline=(*WHITE, 245), width=w)
    d.line((4*s, 13*s, 26*s, 13*s), fill=(*ORANGE, 255), width=int(2.2 * s))
    d.ellipse((19*s, 16*s, 22.5*s, 19.5*s), fill=(*WHITE, 245))
    return im.resize((size, size), Image.Resampling.LANCZOS)

bg_disc = make_bg_disc()
bg_disc.save(os.path.join(DRAWABLE_DIR, "bg_disc.png"))

accent = make_accent_chrome()
accent.save(os.path.join(DRAWABLE_DIR, "accent_chrome.png"))

static_ch = make_static_chrome()
static_ch.save(os.path.join(DRAWABLE_DIR, "static_chrome.png"))

# Render preview.png
prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))
prev.alpha_composite(tint(bg_disc, OLIVE_BG))
prev.alpha_composite(static_ch)
prev.alpha_composite(tint(accent, ORANGE))

# Live left battery fill arc preview (~36%)
bat_ss = ss_canvas()
bd = ImageDraw.Draw(bat_ss)
hw = 5.8 * SS
for i in range(22):
    ang = math.radians(228.0 + i * (48.0 / 59.0) - 90)
    x = CX * SS + 196 * SS * math.cos(ang)
    y = CY * SS + 196 * SS * math.sin(ang)
    bd.ellipse((x - hw, y - hw, x + hw, y + hw), fill=(*WHITE, 255))
prev.alpha_composite(finish(bat_ss))

dp = ImageDraw.Draw(prev)
f_date = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 24)
f_time = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 68)
f_lbl = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 17)
f_pod = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 20)
f_bat = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 16)

# Date: 28 SAT
dp.text((208, 52), "28", font=f_date, fill=(*WHITE, 250), anchor="rm")
dp.text((216, 52), "SAT", font=f_date, fill=(*ORANGE, 255), anchor="lm")

# Time: 10:08:30
dp.text((CX, 102), "10:08:30", font=f_time, fill=(*WHITE, 255), anchor="mm")

# Chart header
dp.text((112, 162), "Steps", font=f_lbl, fill=(*ORANGE, 245), anchor="lm")
dp.text((338, 162), "3,457", font=f_lbl, fill=(*WHITE, 245), anchor="rm")

# Left battery percent label (tucked cleanly below the white arc tip)
dp.text((106, 370), "36%", font=f_bat, fill=(*WHITE, 235), anchor="mm")

# Left pod: Wallet / Billetera preview icon
w_ic = make_wallet_icon(30)
prev.alpha_composite(w_ic, (132 - 15, 294 - 15))
dp.text((132, 321), "PAY", font=f_bat, fill=(*WHITE, 230), anchor="mm")

# Center pod: compass degree / sample readout
f_pod_sm = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 17)
dp.text((225, 305), "06:30", font=f_pod_sm, fill=(*WHITE, 245), anchor="mm")

# Right pod: sample temp / steps
dp.text((318, 293), "23°", font=f_pod, fill=(*WHITE, 245), anchor="mm")
dp.text((318, 316), "SOL", font=f_bat, fill=(*ORANGE, 235), anchor="mm")

# Bottom footer note
dp.text((CX, 386), "BILLETERA  ·  TICTRAIL", font=f_bat, fill=(*WHITE, 190), anchor="mm")

# Circular mask
mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out_prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out_prev.paste(prev, (0, 0), mask)
out_prev.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicTrail assets and preview generated!")
