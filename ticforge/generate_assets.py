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
SILVER = (232, 236, 242)    # #E8ECF2 crisp silver-white text
MUTED = (146, 154, 166)     # #929AA6 embossed corner icon gray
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

def draw_3d_graphite_numeral(base_ss, text, cx_px, cy_px, font_size):
    """Deeply extruded 3D machined graphite numeral with directional specular highlight & heavy cast shadow."""
    f = ImageFont.truetype(FONT_BOLD, font_size * SS)
    cx_s, cy_s = cx_px * SS, cy_px * SS

    # 1. Deep soft cast shadow (ambient occlusion + directional offset)
    sh = Image.new("RGBA", base_ss.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((cx_s + 8 * SS, cy_s + 10 * SS), text, font=f, fill=(0, 0, 0, 235), anchor="mm")
    sh = sh.filter(ImageFilter.GaussianBlur(radius=6.5 * SS))
    base_ss.alpha_composite(sh)

    # 2. Thick 3D extruded graphite side walls (stepping diagonally down-right)
    extrude_layers = 8
    for step in range(extrude_layers, 0, -1):
        ox = step * 0.85 * SS
        oy = step * 1.05 * SS
        shade = int(10 + (extrude_layers - step) * 3.2)  # dark gunmetal walls (10..34)
        wall = Image.new("RGBA", base_ss.size, (0, 0, 0, 0))
        ImageDraw.Draw(wall).text(
            (cx_s + ox, cy_s + oy), text, font=f,
            fill=(shade, shade + 1, shade + 3, 255), anchor="mm",
        )
        base_ss.alpha_composite(wall)

    # 3. Crisp top-left metallic specular chamfer highlight
    hl = Image.new("RGBA", base_ss.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).text(
        (cx_s - 2.4 * SS, cy_s - 2.4 * SS), text, font=f,
        fill=(182, 190, 202, 240), anchor="mm",
    )
    base_ss.alpha_composite(hl)

    # 4. Crisp bottom-right inner bevel lip
    bl = Image.new("RGBA", base_ss.size, (0, 0, 0, 0))
    ImageDraw.Draw(bl).text(
        (cx_s + 1.8 * SS, cy_s + 1.8 * SS), text, font=f,
        fill=(18, 20, 24, 245), anchor="mm",
    )
    base_ss.alpha_composite(bl)

    # 5. Main sculpted solid graphite face with vertical sheen gradient
    mask = Image.new("L", base_ss.size, 0)
    ImageDraw.Draw(mask).text((cx_s, cy_s), text, font=f, fill=255, anchor="mm")

    bbox = mask.getbbox()
    grad = Image.new("RGBA", base_ss.size, (0, 0, 0, 0))
    if bbox:
        x0, y0, x1, y1 = bbox
        gd = ImageDraw.Draw(grad)
        h = max(1, y1 - y0)
        for yy in range(y0, y1):
            t = (yy - y0) / h
            # Machined brushed graphite sheen: bright slate top -> deep graphite middle -> dark gunmetal base
            if t < 0.35:
                v = 112 - 52 * (t / 0.35)
            elif t < 0.72:
                v = 60 - 18 * ((t - 0.35) / 0.37)
            else:
                v = 42 + 24 * ((t - 0.72) / 0.28)
            grain = math.sin(yy * 0.14) * 3.0
            c = int(max(24, min(148, v + grain)))
            gd.line((x0, yy, x1, yy), fill=(c - 1, c, c + 3, 255))

    base_ss.paste(grad, (0, 0), mask)

    # 6. Razor-thin recessed inner dark rim line for crisp machined edge
    rim = Image.new("RGBA", base_ss.size, (0, 0, 0, 0))
    ImageDraw.Draw(rim).text(
        (cx_s, cy_s), text, font=f,
        fill=(0, 0, 0, 0),
        stroke_width=int(1.2 * SS),
        stroke_fill=(26, 28, 32, 165),
        anchor="mm",
    )
    base_ss.alpha_composite(rim)

def make_recessed_well(d, cx_px, cy_px, r_px):
    """Deeply carved circular recessed well with top-left inner shadow and bottom-right catch light."""
    csx, csy, rs = cx_px * SS, cy_px * SS, r_px * SS
    # Bottom-right catch-light rim
    d.ellipse((csx - rs - 1*SS, csy - rs - 1*SS, csx + rs + 2.5*SS, csy + rs + 2.5*SS),
              fill=(108, 114, 124, 215))
    # Top-left deep bevel lip
    d.ellipse((csx - rs - 2.2*SS, csy - rs - 2.2*SS, csx + rs + 1*SS, csy + rs + 1*SS),
              fill=(8, 9, 11, 235))
    # Deep recessed charcoal floor
    d.ellipse((csx - rs, csy - rs, csx + rs, csy + rs),
              fill=(18, 20, 23, 255))
    # Inner concave shadow ring
    d.ellipse((csx - rs + 1.5*SS, csy - rs + 1.5*SS, csx + rs - 1.5*SS, csy + rs - 1.5*SS),
              outline=(6, 7, 9, 220), width=int(2.2*SS))

def make_recessed_pill(d, x0, y0, x1, y1, radius=10):
    s = SS
    # Bottom-right rim catch light
    d.rounded_rectangle((x0*s - 1*s, y0*s - 1*s, x1*s + 2.2*s, y1*s + 2.2*s),
                        radius=radius*s, fill=(104, 112, 122, 205))
    # Top-left inner bevel shadow
    d.rounded_rectangle((x0*s - 2*s, y0*s - 2*s, x1*s + 0.8*s, y1*s + 0.8*s),
                        radius=radius*s, fill=(8, 9, 11, 240))
    # Deep dark recessed screen floor
    d.rounded_rectangle((x0*s, y0*s, x1*s, y1*s),
                        radius=radius*s, fill=(14, 16, 18, 255),
                        outline=(44, 48, 54, 190), width=int(1.2*s))

def make_dial_and_static_neon():
    # Rich deep machined radial graphite dial
    bg = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))
    px = bg.load()
    for y in range(SIZE):
        for x in range(SIZE):
            dx, dy = x - CX + 0.5, y - CY + 0.5
            d = math.hypot(dx, dy)
            if d > 224.5:
                px[x, y] = (0, 0, 0, 255)
                continue
            # Stronger directional specular lighting across graphite
            light = max(-1.0, min(1.0, (-dx * 0.68 - dy * 0.73) / 225.0))
            base_v = 48 + 30 * light
            # Crisp concentric lathe brushing
            grain = math.sin(d * 1.15) * 2.4 + math.cos(d * 0.42) * 1.4
            v = base_v + grain
            # Sculpted outer machined bezel ring (pronounced metallic chamfer)
            if d > 217:
                t = (d - 217) / 7.5
                v = 132 + 95 * light * (1.0 - t * 0.25)
            elif d > 211:
                v = 16 + 10 * light  # deep outer shadow trench
            elif d > 206:
                v = 62 + 34 * light
            r = int(max(8, min(240, v - 2)))
            g = int(max(8, min(242, v)))
            b = int(max(10, min(246, v + 5)))
            px[x, y] = (r, g, b, 255)

    base_ss = ss_canvas()
    d = ImageDraw.Draw(base_ss)

    # 8 deeply sculpted 3D graphite hour baton markers (skipping 12, 3, 6, 9)
    for i in range(12):
        if i % 3 == 0:
            continue
        ang_deg = i * 30.0
        rad = math.radians(ang_deg - 90)
        ca, sa = math.cos(rad), math.sin(rad)
        r_in, r_out = 160 * SS, 206 * SS
        x1, y1 = CX * SS + r_in * ca, CY * SS + r_in * sa
        x2, y2 = CX * SS + r_out * ca, CY * SS + r_out * sa

        # Deep cast shadow
        d.line((x1 + 5*SS, y1 + 6*SS, x2 + 5*SS, y2 + 6*SS),
               fill=(0, 0, 0, 225), width=int(15 * SS))
        # Extruded dark side walls
        for st in range(5, 0, -1):
            ox, oy = st * 0.8 * SS, st * 1.0 * SS
            shc = 12 + (5 - st) * 4
            d.line((x1 + ox, y1 + oy, x2 + ox, y2 + oy),
                   fill=(shc, shc + 1, shc + 3, 255), width=int(13 * SS))
        # Top-left bright machined bevel highlight
        d.line((x1 - 1.6*SS, y1 - 1.6*SS, x2 - 1.6*SS, y2 - 1.6*SS),
               fill=(178, 186, 198, 240), width=int(11.5 * SS))
        # Main brushed graphite baton body
        d.line((x1, y1, x2, y2), fill=(68, 72, 78, 255), width=int(10 * SS))
        # Recessed dark center flute inside baton (catches the rotating neon glow!)
        d.line((x1, y1, x2, y2), fill=(26, 28, 32, 255), width=int(4.2 * SS))

    # Central elevated 3D machined graphite island (radius 134 px)
    plate_r = 134 * SS
    sh_plate = ss_canvas()
    ImageDraw.Draw(sh_plate).ellipse(
        (CX*SS - plate_r + 8*SS, CY*SS - plate_r + 11*SS,
         CX*SS + plate_r + 8*SS, CY*SS + plate_r + 11*SS),
        fill=(0, 0, 0, 240),
    )
    sh_plate = sh_plate.filter(ImageFilter.GaussianBlur(radius=10 * SS))
    base_ss.alpha_composite(sh_plate)

    # Thick stepped 3D island wall
    for st in range(5, 0, -1):
        ox, oy = st * 0.9 * SS, st * 1.1 * SS
        sc = 12 + (5 - st) * 5
        d.ellipse((CX*SS - plate_r + ox, CY*SS - plate_r + oy,
                   CX*SS + plate_r + ox, CY*SS + plate_r + oy),
                  fill=(sc, sc + 1, sc + 3, 255))

    # Bright top-left chamfer rim highlight
    d.ellipse((CX*SS - plate_r - 2.2*SS, CY*SS - plate_r - 2.2*SS,
               CX*SS + plate_r + 1.5*SS, CY*SS + plate_r + 1.5*SS),
              fill=(158, 166, 178, 235))

    # Main brushed graphite island surface
    d.ellipse((CX*SS - plate_r, CY*SS - plate_r,
               CX*SS + plate_r, CY*SS + plate_r),
              fill=(50, 54, 60, 255))

    # Subtle directional metallic gradient on central island
    island_mask = Image.new("L", base_ss.size, 0)
    ImageDraw.Draw(island_mask).ellipse(
        (CX*SS - plate_r + 2*SS, CY*SS - plate_r + 2*SS,
         CX*SS + plate_r - 2*SS, CY*SS + plate_r - 2*SS),
        fill=255,
    )
    # Concentric machined groove rings on island
    for rr, col_a in ((126, 170), (123, 90), (88, 70)):
        d.ellipse((CX*SS - rr*SS, CY*SS - rr*SS, CX*SS + rr*SS, CY*SS + rr*SS),
                  outline=(24, 26, 30, col_a), width=int(1.8 * SS))

    # 2 deeply recessed circular wells (upper-left & upper-right)
    make_recessed_well(d, 164, 152, 20)
    make_recessed_well(d, 286, 152, 20)

    # 2 deeply recessed horizontal pill windows (Date & Digital Time)
    make_recessed_pill(d, 114, 204, 212, 236, radius=10)
    make_recessed_pill(d, 238, 204, 336, 236, radius=10)

    # Deeply carved curved tracks (bottom-left battery & bottom-right steps)
    for start_d, end_d in ((202.0, 248.0), (112.0, 158.0)):
        # Bottom-right catch-light rim
        for i in range(60):
            ang = math.radians(start_d + i * ((end_d - start_d) / 59.0) - 90)
            x = CX*SS + 108*SS * math.cos(ang) + 1.2*SS
            y = CY*SS + 108*SS * math.sin(ang) + 1.4*SS
            hw = 9.0 * SS
            d.ellipse((x - hw, y - hw, x + hw, y + hw), fill=(116, 122, 134, 185))
        # Dark recessed trough
        for i in range(60):
            ang = math.radians(start_d + i * ((end_d - start_d) / 59.0) - 90)
            x = CX*SS + 108*SS * math.cos(ang)
            y = CY*SS + 108*SS * math.sin(ang)
            hw = 7.8 * SS
            d.ellipse((x - hw, y - hw, x + hw, y + hw), fill=(16, 18, 20, 255))

    # Oversized 3D extruded solid GRAPHITE numerals 12, 3, 6, 9
    draw_3d_graphite_numeral(base_ss, "12", 225, 68, 120)
    draw_3d_graphite_numeral(base_ss, "9", 56, 225, 120)
    draw_3d_graphite_numeral(base_ss, "3", 394, 225, 120)
    draw_3d_graphite_numeral(base_ss, "6", 225, 382, 120)

    # Subtle embossed corner shortcut icons with crisp dark shadow
    def draw_corner_icon(kind, px_c, py_c):
        s = SS
        for ox, oy, col in ((1.8, 2.2, (0, 0, 0, 210)), (0, 0, (*MUTED, 225))):
            cx_i = (px_c + ox) * s
            cy_i = (py_c + oy) * s
            w = int(2.4 * s)
            if kind == "alarm":
                d.ellipse((cx_i - 10*s, cy_i - 9*s, cx_i + 10*s, cy_i + 11*s), outline=col, width=w)
                d.line((cx_i - 12*s, cy_i - 8*s, cx_i - 6*s, cy_i - 13*s), fill=col, width=w)
                d.line((cx_i + 12*s, cy_i - 8*s, cx_i + 6*s, cy_i - 13*s), fill=col, width=w)
                d.line((cx_i, cy_i - 4*s, cx_i, cy_i + 2*s, cx_i + 5*s, cy_i + 4*s), fill=col, width=w)
            elif kind == "music":
                d.line((cx_i - 4*s, cy_i + 7*s, cx_i - 4*s, cy_i - 8*s, cx_i + 8*s, cy_i - 11*s, cx_i + 8*s, cy_i + 4*s), fill=col, width=w)
                d.ellipse((cx_i - 10*s, cy_i + 4*s, cx_i - 3*s, cy_i + 11*s), fill=col)
                d.ellipse((cx_i + 2*s, cy_i + 1*s, cx_i + 9*s, cy_i + 8*s), fill=col)
            elif kind == "timer":
                d.ellipse((cx_i - 10*s, cy_i - 9*s, cx_i + 10*s, cy_i + 11*s), outline=col, width=w)
                d.line((cx_i - 4*s, cy_i - 13*s, cx_i + 4*s, cy_i - 13*s), fill=col, width=w)
                d.line((cx_i, cy_i - 13*s, cx_i, cy_i - 9*s), fill=col, width=w)
                d.pieslice((cx_i - 7*s, cy_i - 6*s, cx_i + 7*s, cy_i + 8*s), -90, 20, fill=col)
            elif kind == "chat":
                d.rounded_rectangle((cx_i - 11*s, cy_i - 8*s, cx_i + 11*s, cy_i + 6*s), radius=5*s, outline=col, width=w)
                d.polygon([(cx_i - 5*s, cy_i + 6*s), (cx_i - 10*s, cy_i + 12*s), (cx_i, cy_i + 6*s)], fill=col)

    draw_corner_icon("alarm", 98, 102)
    draw_corner_icon("music", 352, 102)
    draw_corner_icon("timer", 98, 348)
    draw_corner_icon("chat", 352, 348)

    # Machined water-drop & compass icons inside upper recessed wells
    d.polygon([(164*SS, 141*SS), (156*SS, 155*SS), (164*SS, 162*SS), (172*SS, 155*SS)], fill=(*SILVER, 230))
    d.ellipse((157*SS, 150*SS, 171*SS, 163*SS), fill=(*SILVER, 230))
    d.polygon([(293*SS, 144*SS), (282*SS, 154*SS), (288*SS, 156*SS)], fill=(*SILVER, 230))
    d.polygon([(279*SS, 160*SS), (290*SS, 150*SS), (284*SS, 148*SS)], fill=(*MUTED, 195))

    bg.alpha_composite(finish(base_ss))
    return bg

def make_neon_sweep():
    """Conic glowing neon sweep arc (white+alpha, rotated smoothly every 60s and tinted by themeColor.0!)."""
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    px = im.load()
    for y in range(SIZE):
        for x in range(SIZE):
            dx, dy = x - CX + 0.5, y - CY + 0.5
            d = math.hypot(dx, dy)
            if d < 126 or d > 222:
                continue
            # Angle clockwise from 12 o'clock: 0° at top, trailing behind 0° (-110°..0°)
            ang_deg = (math.degrees(math.atan2(dy, dx)) + 90.0) % 360.0
            # Trail behind 0° (i.e. 240°..360°)
            if ang_deg < 240.0 and ang_deg > 10.0:
                continue
            if ang_deg <= 10.0:
                # Sharp soft falloff slightly ahead of the tip
                ang_fade = (1.0 - ang_deg / 10.0) ** 2.0
            else:
                # Long luminous comet tail sweeping back 120°
                t = (ang_deg - 240.0) / 120.0
                ang_fade = t ** 2.4

            # Sharp glowing rim ring at r=211 + softer radial glow sweeping inward to the numerals/batons (r=132..214)
            rim_glow = math.exp(-(((d - 211.0) / 3.8) ** 2))
            num_glow = 0.50 * math.exp(-(((d - 182.0) / 28.0) ** 2))
            edge_glow = 0.36 * math.exp(-(((d - 134.0) / 6.0) ** 2))
            radial = min(1.0, rim_glow + num_glow + edge_glow)

            alpha = int(round(255 * min(1.0, ang_fade * radial * 1.15)))
            if alpha > 0:
                px[x, y] = (255, 255, 255, alpha)
    return im

def make_hand_hour():
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    # Heavy 3D drop shadow
    sh = ss_canvas()
    ImageDraw.Draw(sh).polygon([
        (cx - 5*SS + 5*SS, cy + 16*SS + 6*SS),
        (cx - 9.5*SS + 5*SS, cy - 58*SS + 6*SS),
        (cx + 5*SS, cy - 110*SS + 6*SS),
        (cx + 9.5*SS + 5*SS, cy - 58*SS + 6*SS),
        (cx + 5*SS + 5*SS, cy + 16*SS + 6*SS),
    ], fill=(0, 0, 0, 225))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=4 * SS))
    im.alpha_composite(sh)
    # Faceted dark/light 3D sword blade (left facet lit, right facet deep graphite)
    d.polygon([
        (cx - 5.5*SS, cy + 16*SS),
        (cx - 9.5*SS, cy - 58*SS),
        (cx, cy - 110*SS),
        (cx, cy + 16*SS),
    ], fill=(118, 124, 134, 255))
    d.polygon([
        (cx, cy + 16*SS),
        (cx, cy - 110*SS),
        (cx + 9.5*SS, cy - 58*SS),
        (cx + 5.5*SS, cy + 16*SS),
    ], fill=(38, 42, 48, 255))
    # Crisp luminous center spine
    d.line((cx, cy - 104*SS, cx, cy - 22*SS), fill=(214, 220, 230, 235), width=int(1.8 * SS))
    d.ellipse((cx - 13*SS, cy - 13*SS, cx + 13*SS, cy + 13*SS),
              fill=(54, 58, 64, 255), outline=(146, 154, 166, 235), width=int(2.2 * SS))
    return finish(im)

def make_hand_minute():
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    sh = ss_canvas()
    ImageDraw.Draw(sh).polygon([
        (cx - 4.5*SS + 5*SS, cy + 18*SS + 6*SS),
        (cx - 7.8*SS + 5*SS, cy - 92*SS + 6*SS),
        (cx + 5*SS, cy - 162*SS + 6*SS),
        (cx + 7.8*SS + 5*SS, cy - 92*SS + 6*SS),
        (cx + 4.5*SS + 5*SS, cy + 18*SS + 6*SS),
    ], fill=(0, 0, 0, 225))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=4 * SS))
    im.alpha_composite(sh)
    d.polygon([
        (cx - 4.5*SS, cy + 18*SS),
        (cx - 7.8*SS, cy - 92*SS),
        (cx, cy - 162*SS),
        (cx, cy + 18*SS),
    ], fill=(128, 134, 146, 255))
    d.polygon([
        (cx, cy + 18*SS),
        (cx, cy - 162*SS),
        (cx + 7.8*SS, cy - 92*SS),
        (cx + 4.5*SS, cy + 18*SS),
    ], fill=(42, 46, 52, 255))
    d.line((cx, cy - 154*SS, cx, cy - 26*SS), fill=(224, 230, 238, 240), width=int(1.6 * SS))
    d.ellipse((cx - 9.5*SS, cy - 9.5*SS, cx + 9.5*SS, cy + 9.5*SS),
              fill=(58, 62, 68, 255), outline=(162, 170, 182, 235), width=int(1.8 * SS))
    return finish(im)

def make_hand_second():
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    d.line((cx, cy + 32*SS, cx, cy - 208*SS), fill=(255, 255, 255, 245), width=int(2.4 * SS))
    d.ellipse((cx - 6*SS, cy - 6*SS, cx + 6*SS, cy + 6*SS), fill=(255, 255, 255, 255))
    return finish(im)

# Generate and save WFF assets
dial_bg = make_dial_and_static_neon()
dial_bg.save(os.path.join(DRAWABLE_DIR, "dial_bg.png"))

neon_sweep = make_neon_sweep()
neon_sweep.save(os.path.join(DRAWABLE_DIR, "neon_sweep.png"))

h_hand = make_hand_hour()
h_hand.save(os.path.join(DRAWABLE_DIR, "hand_hour.png"))
m_hand = make_hand_minute()
m_hand.save(os.path.join(DRAWABLE_DIR, "hand_minute.png"))
s_hand = make_hand_second()
s_hand.save(os.path.join(DRAWABLE_DIR, "hand_second.png"))

# Render preview.png showing the sweeping neon glow orbiting with the second hand!
prev = dial_bg.copy()
sec_angle_cw = 72.0  # ~12 seconds mark -> illuminates 1, 2, 3!
prev.alpha_composite(tint(neon_sweep, CYAN).rotate(-sec_angle_cw, resample=Image.Resampling.BICUBIC))

# Sample live battery & steps arcs
arcs_ss = ss_canvas()
ad = ImageDraw.Draw(arcs_ss)
for i in range(46):
    ang = math.radians(248.0 - i * (37.0 / 45.0) - 90)
    x = CX*SS + 108*SS * math.cos(ang)
    y = CY*SS + 108*SS * math.sin(ang)
    ad.ellipse((x - 5*SS, y - 5*SS, x + 5*SS, y + 5*SS), fill=(*CYAN, 235))
for i in range(30):
    ang = math.radians(158.0 - i * (25.0 / 29.0) - 90)
    x = CX*SS + 108*SS * math.cos(ang)
    y = CY*SS + 108*SS * math.sin(ang)
    ad.ellipse((x - 5*SS, y - 5*SS, x + 5*SS, y + 5*SS), fill=(*(RED_DOT if i < 6 else CYAN), 235))
prev.alpha_composite(finish(arcs_ss))

dp = ImageDraw.Draw(prev)
f_sm = ImageFont.truetype(FONT_BOLD, 19)
f_pill = ImageFont.truetype(FONT_BOLD, 20)
f_stat = ImageFont.truetype(FONT_BOLD, 24)

dp.text((164, 186), "24°C", font=f_sm, fill=(*SILVER, 245), anchor="mm")
dp.text((286, 186), "N 315°", font=f_sm, fill=(*SILVER, 235), anchor="mm")
dp.text((163, 220), "27-12 DOM", font=f_pill, fill=(*SILVER, 245), anchor="mm")
dp.text((287, 220), "10:09:12", font=f_pill, fill=(*CYAN, 255), anchor="mm")
dp.text((178, 258), "80%", font=f_stat, fill=(*SILVER, 245), anchor="mm")
dp.text((274, 258), "7645", font=f_stat, fill=(*SILVER, 245), anchor="mm")

prev.alpha_composite(h_hand.rotate(55.5, resample=Image.Resampling.BICUBIC))
prev.alpha_composite(m_hand.rotate(-54, resample=Image.Resampling.BICUBIC))
prev.alpha_composite(tint(s_hand, CYAN).rotate(-sec_angle_cw, resample=Image.Resampling.BICUBIC))

mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out_prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out_prev.paste(prev, (0, 0), mask)
out_prev.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicForge 3D graphite + rotating neon sweep generated!")
