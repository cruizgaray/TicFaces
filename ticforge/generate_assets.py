import math
import os
import shutil
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticforge\src\main"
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

CYAN = (0, 229, 255)        # #00E5FF glowing reference accent
SILVER = (224, 230, 236)    # #E0E6EC crisp white-silver text
MUTED = (140, 148, 158)     # #8C949E embossed corner icon gray
RED_DOT = (232, 56, 56)

FONT_BOLD = os.path.join(FONT_DIR, "barlow_condensed_bold.ttf")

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

def draw_embossed_numeral(base_ss, accent_ss, text, cx_px, cy_px, font_size):
    """Draw 3D machined gunmetal numeral with top-left highlight, drop shadow, and accent inlay channel."""
    f = ImageFont.truetype(FONT_BOLD, font_size * SS)
    cx_s, cy_s = cx_px * SS, cy_px * SS

    # Soft dark drop shadow
    sh = Image.new("RGBA", base_ss.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((cx_s + 5 * SS, cy_s + 7 * SS), text, font=f, fill=(0, 0, 0, 210), anchor="mm")
    sh = sh.filter(ImageFilter.GaussianBlur(radius=5 * SS))
    base_ss.alpha_composite(sh)

    # Top-left metallic chamfer highlight
    hl = Image.new("RGBA", base_ss.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).text((cx_s - 2.2 * SS, cy_s - 2.2 * SS), text, font=f, fill=(138, 144, 152, 235), anchor="mm")
    base_ss.alpha_composite(hl)

    # Bottom-right dark bevel lip
    bl = Image.new("RGBA", base_ss.size, (0, 0, 0, 0))
    ImageDraw.Draw(bl).text((cx_s + 2.0 * SS, cy_s + 2.0 * SS), text, font=f, fill=(16, 18, 20, 240), anchor="mm")
    base_ss.alpha_composite(bl)

    # Main brushed gunmetal face
    face = Image.new("RGBA", base_ss.size, (0, 0, 0, 0))
    ImageDraw.Draw(face).text((cx_s, cy_s), text, font=f, fill=(64, 68, 72, 255), anchor="mm")
    base_ss.alpha_composite(face)

    # Thin bright accent channel inset on right/outer curve of the numeral (white+alpha for tinting)
    ch = Image.new("RGBA", accent_ss.size, (0, 0, 0, 0))
    ImageDraw.Draw(ch).text(
        (cx_s, cy_s), text, font=f,
        fill=(0, 0, 0, 0),
        stroke_width=int(2.4 * SS),
        stroke_fill=(255, 255, 255, 195),
        anchor="mm",
    )
    # Soft glow around accent stroke
    ch_glow = ch.filter(ImageFilter.GaussianBlur(radius=3.5 * SS))
    accent_ss.alpha_composite(ch_glow)
    accent_ss.alpha_composite(ch)

def make_dial_and_accent():
    # Base brushed radial gunmetal background (1x for speed, crisp shading)
    bg = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))
    px = bg.load()
    for y in range(SIZE):
        for x in range(SIZE):
            dx, dy = x - CX + 0.5, y - CY + 0.5
            d = math.hypot(dx, dy)
            if d > 224.5:
                px[x, y] = (0, 0, 0, 255)
                continue
            # Directional metallic sheen (top-left lit -> bottom-right dark)
            light = max(-1.0, min(1.0, (-dx * 0.65 - dy * 0.75) / 225.0))
            base_v = 34 + 22 * light
            # Subtle brushed radial micro-texture
            grain = math.sin(d * 0.9) * 1.4
            v = base_v + grain
            # Outer machined silver-titanium bevel ring
            if d > 218:
                t = (d - 218) / 6.5
                v = 110 + 75 * light * (1.0 - t * 0.35)
            elif d > 212:
                v = 22 + 12 * light
            r = int(max(6, min(230, v - 1)))
            g = int(max(6, min(232, v)))
            b = int(max(8, min(236, v + 3)))
            px[x, y] = (r, g, b, 255)

    # Supersampled 3D elements + accent overlay
    base_ss = ss_canvas()
    acc_ss = ss_canvas()
    d = ImageDraw.Draw(base_ss)
    da = ImageDraw.Draw(acc_ss)

    # 8 sculpted hour baton markers (skipping 12, 3, 6, 9)
    for i in range(12):
        if i % 3 == 0:
            continue
        ang_deg = i * 30.0
        rad = math.radians(ang_deg - 90)
        ca, sa = math.cos(rad), math.sin(rad)
        r_in, r_out = 166 * SS, 208 * SS
        x1, y1 = CX * SS + r_in * ca, CY * SS + r_in * sa
        x2, y2 = CX * SS + r_out * ca, CY * SS + r_out * sa

        # Baton shadow
        d.line((x1 + 3 * SS, y1 + 4 * SS, x2 + 3 * SS, y2 + 4 * SS),
               fill=(0, 0, 0, 200), width=int(12 * SS))
        # Metallic bevel body
        d.line((x1, y1, x2, y2), fill=(76, 80, 86, 255), width=int(10 * SS))
        d.line((x1, y1, x2, y2), fill=(36, 38, 42, 255), width=int(6 * SS))

        # Glowing accent inlay strip on alternate batons (1, 2, 4, 5, 7, 8, 10, 11 — crisp symmetrical ring!)
        if i in (1, 2, 4, 5, 7, 8, 10, 11):
            ri1, ri2 = 171 * SS, 204 * SS
            ax1, ay1 = CX * SS + ri1 * ca, CY * SS + ri1 * sa
            ax2, ay2 = CX * SS + ri2 * ca, CY * SS + ri2 * sa
            da.line((ax1, ay1, ax2, ay2), fill=(255, 255, 255, 235), width=int(3.2 * SS))

    # Central elevated circular machined island (radius 132 px)
    plate_r = 132 * SS
    sh_plate = ss_canvas()
    ImageDraw.Draw(sh_plate).ellipse(
        (CX * SS - plate_r + 6 * SS, CY * SS - plate_r + 8 * SS,
         CX * SS + plate_r + 6 * SS, CY * SS + plate_r + 8 * SS),
        fill=(0, 0, 0, 225),
    )
    sh_plate = sh_plate.filter(ImageFilter.GaussianBlur(radius=9 * SS))
    base_ss.alpha_composite(sh_plate)

    # Subtle outer metallic rim highlight on island
    d.ellipse((CX * SS - plate_r - 2 * SS, CY * SS - plate_r - 2 * SS,
               CX * SS + plate_r + 2 * SS, CY * SS + plate_r + 2 * SS),
              fill=(98, 104, 112, 220))
    # Main matte charcoal inner plate
    d.ellipse((CX * SS - plate_r, CY * SS - plate_r,
               CX * SS + plate_r, CY * SS + plate_r),
              fill=(34, 36, 40, 255))
    # Subtle inner recessed ring edge
    ri_p = 126 * SS
    d.ellipse((CX * SS - ri_p, CY * SS - ri_p,
               CX * SS + ri_p, CY * SS + ri_p),
              outline=(54, 58, 64, 180), width=int(1.6 * SS))

    # 2 small recessed circular sensor/complication wells (upper-left & upper-right of center plate)
    for wx, wy in ((164, 152), (286, 152)):
        wr = 19 * SS
        d.ellipse((wx * SS - wr - 2 * SS, wy * SS - wr - 2 * SS,
                   wx * SS + wr + 2 * SS, wy * SS + wr + 2 * SS),
                  fill=(74, 78, 84, 210))
        d.ellipse((wx * SS - wr, wy * SS - wr,
                   wx * SS + wr, wy * SS + wr),
                  fill=(18, 20, 22, 255), outline=(10, 10, 12, 255), width=int(1.6 * SS))

    # 2 recessed horizontal pill windows (Date left & Digital Time right)
    # Left Date Pill: x=116..206, y=206..234
    d.rounded_rectangle((114 * SS, 204 * SS, 212 * SS, 236 * SS),
                        radius=10 * SS, fill=(18, 20, 22, 255),
                        outline=(88, 92, 100, 220), width=int(1.8 * SS))
    # Right Time Pill: x=238..336, y=204..236
    d.rounded_rectangle((238 * SS, 204 * SS, 336 * SS, 236 * SS),
                        radius=10 * SS, fill=(18, 20, 22, 255),
                        outline=(88, 92, 100, 220), width=int(1.8 * SS))

    # Lower-left curved recessed battery track (202° -> 248° CW from top, r=108)
    for i in range(60):
        ang = math.radians(202.0 + i * (46.0 / 59.0) - 90)
        x = CX * SS + 108 * SS * math.cos(ang)
        y = CY * SS + 108 * SS * math.sin(ang)
        hw = 7.5 * SS
        d.ellipse((x - hw, y - hw, x + hw, y + hw), fill=(16, 18, 20, 255))

    # Lower-right curved recessed steps track (112° -> 158° CW from top, r=108)
    for i in range(60):
        ang = math.radians(112.0 + i * (46.0 / 59.0) - 90)
        x = CX * SS + 108 * SS * math.cos(ang)
        y = CY * SS + 108 * SS * math.sin(ang)
        hw = 7.5 * SS
        d.ellipse((x - hw, y - hw, x + hw, y + hw), fill=(16, 18, 20, 255))

    # Subtle outer bevel border around both curved tracks
    for start_d, end_d in ((202.0, 248.0), (112.0, 158.0)):
        for offset_r in (-9.5, 9.5):
            pts = []
            for i in range(40):
                ang = math.radians(start_d + i * ((end_d - start_d) / 39.0) - 90)
                pts.append((CX * SS + (108 + offset_r) * SS * math.cos(ang),
                            CY * SS + (108 + offset_r) * SS * math.sin(ang)))
            d.line(pts, fill=(84, 88, 96, 175), width=int(1.4 * SS))

    # Oversized 3D embossed numerals 12, 3, 6, 9 overlapping the island edge
    draw_embossed_numeral(base_ss, acc_ss, "12", 225, 68, 118)
    draw_embossed_numeral(base_ss, acc_ss, "9", 56, 225, 118)
    draw_embossed_numeral(base_ss, acc_ss, "3", 394, 225, 118)
    draw_embossed_numeral(base_ss, acc_ss, "6", 225, 382, 118)

    # Subtle crisp embossed corner shortcut icons (alarm, music, stopwatch, chat)
    def draw_corner_icon(kind, px_c, py_c):
        col = (*MUTED, 195)
        w = int(2.2 * SS)
        s = SS
        if kind == "alarm":
            d.ellipse((px_c*s - 10*s, py_c*s - 9*s, px_c*s + 10*s, py_c*s + 11*s), outline=col, width=w)
            d.line((px_c*s - 12*s, py_c*s - 8*s, px_c*s - 6*s, py_c*s - 13*s), fill=col, width=w)
            d.line((px_c*s + 12*s, py_c*s - 8*s, px_c*s + 6*s, py_c*s - 13*s), fill=col, width=w)
            d.line((px_c*s, py_c*s - 4*s, px_c*s, py_c*s + 2*s, px_c*s + 5*s, py_c*s + 4*s), fill=col, width=w)
        elif kind == "music":
            d.line((px_c*s - 4*s, py_c*s + 7*s, px_c*s - 4*s, py_c*s - 8*s, px_c*s + 8*s, py_c*s - 11*s, px_c*s + 8*s, py_c*s + 4*s), fill=col, width=w)
            d.ellipse((px_c*s - 10*s, py_c*s + 4*s, px_c*s - 3*s, py_c*s + 11*s), fill=col)
            d.ellipse((px_c*s + 2*s, py_c*s + 1*s, px_c*s + 9*s, py_c*s + 8*s), fill=col)
        elif kind == "timer":
            d.ellipse((px_c*s - 10*s, py_c*s - 9*s, px_c*s + 10*s, py_c*s + 11*s), outline=col, width=w)
            d.line((px_c*s - 4*s, py_c*s - 13*s, px_c*s + 4*s, py_c*s - 13*s), fill=col, width=w)
            d.line((px_c*s, py_c*s - 13*s, px_c*s, py_c*s - 9*s), fill=col, width=w)
            d.pieslice((px_c*s - 7*s, py_c*s - 6*s, px_c*s + 7*s, py_c*s + 8*s), -90, 20, fill=col)
        elif kind == "chat":
            d.rounded_rectangle((px_c*s - 11*s, py_c*s - 8*s, px_c*s + 11*s, py_c*s + 6*s), radius=5*s, outline=col, width=w)
            d.polygon([(px_c*s - 5*s, py_c*s + 6*s), (px_c*s - 10*s, py_c*s + 12*s), (px_c*s, py_c*s + 6*s)], fill=col)

    draw_corner_icon("alarm", 98, 102)
    draw_corner_icon("music", 352, 102)
    draw_corner_icon("timer", 98, 348)
    draw_corner_icon("chat", 352, 348)

    # Tiny machined water-drop glyph inside upper-left well & compass needle inside upper-right well
    d.polygon([(164*SS, 141*SS), (156*SS, 155*SS), (164*SS, 162*SS), (172*SS, 155*SS)], fill=(*SILVER, 220))
    d.ellipse((157*SS, 150*SS, 171*SS, 163*SS), fill=(*SILVER, 220))
    d.polygon([(293*SS, 144*SS), (282*SS, 154*SS), (288*SS, 156*SS)], fill=(*SILVER, 220))
    d.polygon([(279*SS, 160*SS), (290*SS, 150*SS), (284*SS, 148*SS)], fill=(*MUTED, 190))

    bg.alpha_composite(finish(base_ss))
    return bg, finish(acc_ss)

def make_hand_hour():
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    # Soft drop shadow
    sh = ss_canvas()
    ImageDraw.Draw(sh).rounded_rectangle((cx - 8*SS + 3*SS, cy - 104*SS + 4*SS, cx + 8*SS + 3*SS, cy + 16*SS + 4*SS),
                                         radius=8*SS, fill=(0, 0, 0, 195))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=3*SS))
    im.alpha_composite(sh)
    # Dark gunmetal sculpted blade
    d.polygon([
        (cx - 5*SS, cy + 16*SS),
        (cx - 8.5*SS, cy - 58*SS),
        (cx, cy - 108*SS),
        (cx + 8.5*SS, cy - 58*SS),
        (cx + 5*SS, cy + 16*SS),
    ], fill=(54, 58, 64, 255), outline=(14, 16, 18, 255))
    # Metallic top bevel ridge
    d.line((cx, cy - 100*SS, cx, cy - 20*SS), fill=(168, 174, 182, 220), width=int(2.4*SS))
    d.ellipse((cx - 12*SS, cy - 12*SS, cx + 12*SS, cy + 12*SS),
              fill=(44, 48, 52, 255), outline=(104, 110, 118, 230), width=int(2*SS))
    return finish(im)

def make_hand_minute():
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    sh = ss_canvas()
    ImageDraw.Draw(sh).rounded_rectangle((cx - 6.5*SS + 3*SS, cy - 156*SS + 4*SS, cx + 6.5*SS + 3*SS, cy + 18*SS + 4*SS),
                                         radius=6.5*SS, fill=(0, 0, 0, 195))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=3*SS))
    im.alpha_composite(sh)
    d.polygon([
        (cx - 4.5*SS, cy + 18*SS),
        (cx - 7.0*SS, cy - 92*SS),
        (cx, cy - 160*SS),
        (cx + 7.0*SS, cy - 92*SS),
        (cx + 4.5*SS, cy + 18*SS),
    ], fill=(58, 62, 68, 255), outline=(14, 16, 18, 255))
    d.line((cx, cy - 152*SS, cx, cy - 24*SS), fill=(182, 188, 196, 230), width=int(2.0*SS))
    d.ellipse((cx - 9*SS, cy - 9*SS, cx + 9*SS, cy + 9*SS),
              fill=(48, 52, 56, 255), outline=(118, 124, 132, 230), width=int(1.8*SS))
    return finish(im)

def make_hand_second():
    """Ultra-fine machined needle second hand (white+alpha tip tinted in XML)."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    d.line((cx, cy + 32*SS, cx, cy - 186*SS), fill=(255, 255, 255, 240), width=int(2.2*SS))
    d.ellipse((cx - 6*SS, cy - 6*SS, cx + 6*SS, cy + 6*SS), fill=(255, 255, 255, 255))
    return finish(im)

dial_bg, accent_layer = make_dial_and_accent()
dial_bg.save(os.path.join(DRAWABLE_DIR, "dial_bg.png"))
accent_layer.save(os.path.join(DRAWABLE_DIR, "accent_layer.png"))

h_hand = make_hand_hour()
h_hand.save(os.path.join(DRAWABLE_DIR, "hand_hour.png"))
m_hand = make_hand_minute()
m_hand.save(os.path.join(DRAWABLE_DIR, "hand_minute.png"))
s_hand = make_hand_second()
s_hand.save(os.path.join(DRAWABLE_DIR, "hand_second.png"))

# Render preview.png
prev = dial_bg.copy()
prev.alpha_composite(tint(accent_layer, CYAN))

# Sample live battery arc (~80% of 202°..248°) & steps arc (~55% of 112°..158°)
arcs_ss = ss_canvas()
ad = ImageDraw.Draw(arcs_ss)
for i in range(46):
    ang = math.radians(248.0 - i * (37.0 / 45.0) - 90)
    x = CX * SS + 108 * SS * math.cos(ang)
    y = CY * SS + 108 * SS * math.sin(ang)
    ad.ellipse((x - 5*SS, y - 5*SS, x + 5*SS, y + 5*SS), fill=(*CYAN, 235))
for i in range(30):
    ang = math.radians(158.0 - i * (25.0 / 29.0) - 90)
    x = CX * SS + 108 * SS * math.cos(ang)
    y = CY * SS + 108 * SS * math.sin(ang)
    ad.ellipse((x - 5*SS, y - 5*SS, x + 5*SS, y + 5*SS), fill=(*(RED_DOT if i < 6 else CYAN), 235))
prev.alpha_composite(finish(arcs_ss))

dp = ImageDraw.Draw(prev)
f_sm = ImageFont.truetype(FONT_BOLD, 19)
f_pill = ImageFont.truetype(FONT_BOLD, 20)
f_stat = ImageFont.truetype(FONT_BOLD, 24)

# Upper-left weather text
dp.text((164, 186), "24°C", font=f_sm, fill=(*SILVER, 245), anchor="mm")
# Upper-right sample readout
dp.text((286, 186), "N 315°", font=f_sm, fill=(*SILVER, 235), anchor="mm")

# Date & Digital Time inside recessed pills
dp.text((163, 220), "27-12 DOM", font=f_pill, fill=(*SILVER, 245), anchor="mm")
dp.text((287, 220), "10:09:30", font=f_pill, fill=(*CYAN, 255), anchor="mm")

# Lower-left Battery & Lower-right Steps
dp.text((178, 258), "80%", font=f_stat, fill=(*SILVER, 245), anchor="mm")
dp.text((274, 258), "7645", font=f_stat, fill=(*SILVER, 245), anchor="mm")

# Hands at ~10:09:12
prev.alpha_composite(h_hand.rotate(55.5, resample=Image.Resampling.BICUBIC))
prev.alpha_composite(m_hand.rotate(-54, resample=Image.Resampling.BICUBIC))
prev.alpha_composite(tint(s_hand, CYAN).rotate(-72, resample=Image.Resampling.BICUBIC))

# Circular mask
mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out_prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out_prev.paste(prev, (0, 0), mask)
out_prev.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicForge 3D assets and preview generated!")
