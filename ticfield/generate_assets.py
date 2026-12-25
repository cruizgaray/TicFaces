import math
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticfield\src\main"
DRAWABLE_DIR = os.path.join(BASE_DIR, "res", "drawable-nodpi")
FONT_DIR = os.path.join(BASE_DIR, "res", "font")
RAW_DIR = os.path.join(BASE_DIR, "res", "raw")
XML_DIR = os.path.join(BASE_DIR, "res", "xml")
VALUES_DIR = os.path.join(BASE_DIR, "res", "values")

for d in (DRAWABLE_DIR, FONT_DIR, RAW_DIR, XML_DIR, VALUES_DIR):
    os.makedirs(d, exist_ok=True)

# Fonts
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
SS = 4  # 4x supersampling for razor-sharp antialiased assets

# Reference palette
ORANGE = (234, 106, 14)       # #EA6A0E
ORANGE_BRIGHT = (245, 122, 24)
TITANIUM = (205, 187, 162)    # #CDBBA2
TITANIUM_LIGHT = (224, 210, 190)
DARK_METAL = (42, 37, 32)     # #2A2520
RING_DARK = (26, 23, 20)
TICK_MUTED = (108, 102, 94)

def ss_canvas():
    return Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))

def finish(im, size=SIZE):
    return im.resize((size, size), Image.Resampling.LANCZOS)

def draw_double_outlined_numeral(canvas, text, cx_px, cy_px, font_size, color_rgba):
    """Draw chunky athletic double-outlined numeral (like the reference 12, 8, 4)."""
    font_path = os.path.join(FONT_DIR, "barlow_condensed_bold.ttf")
    f = ImageFont.truetype(font_path, font_size * SS)
    cx_s, cy_s = cx_px * SS, cy_px * SS
    # Outer stroke
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.text((cx_s, cy_s), text, font=f, fill=color_rgba, anchor="mm")
    # Hollow out inner area with slightly shifted smaller mask using stroke technique
    # PIL supports stroke_width on text! Draw thick outer, cut middle, draw inner!
    d.text(
        (cx_s, cy_s), text, font=f,
        fill=(0, 0, 0, 0),
        stroke_width=int(5.2 * SS),
        stroke_fill=color_rgba,
        anchor="mm",
    )
    # Create clean double-line effect by drawing dark inset groove
    groove = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(groove)
    gd.text(
        (cx_s, cy_s), text, font=f,
        fill=(0, 0, 0, 0),
        stroke_width=int(2.2 * SS),
        stroke_fill=(0, 0, 0, 255),
        anchor="mm",
    )
    # Punch groove out of layer alpha
    lpx = layer.load()
    gpx = groove.load()
    bbox = d.textbbox((cx_s, cy_s), text, font=f, stroke_width=int(6 * SS), anchor="mm")
    x0 = max(0, int(bbox[0]) - 2)
    y0 = max(0, int(bbox[1]) - 2)
    x1 = min(canvas.width, int(bbox[2]) + 2)
    y1 = min(canvas.height, int(bbox[3]) + 2)
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b, a = lpx[x, y]
            if a > 0:
                ga = gpx[x, y][3]
                if ga > 0:
                    na = int(a * (1.0 - ga / 255.0))
                    lpx[x, y] = (r, g, b, na)
    # Solid thin crisp inner fill
    d.text((cx_s, cy_s), text, font=f, fill=(color_rgba[0], color_rgba[1], color_rgba[2], 32), anchor="mm")
    canvas.alpha_composite(layer)

def make_subdial_well(draw_obj, cx_px, cy_px, r_px):
    """Draw recessed dark circular subdial with subtle metallic bevel ring."""
    csx, csy = cx_px * SS, cy_px * SS
    rs = r_px * SS
    # Outer dark bevel shadow
    draw_obj.ellipse((csx - rs - 3*SS, csy - rs - 3*SS, csx + rs + 3*SS, csy + rs + 3*SS),
                     fill=(8, 7, 6, 255))
    # Subtle metallic chamfer ring
    draw_obj.ellipse((csx - rs, csy - rs, csx + rs, csy + rs),
                     fill=(18, 16, 14, 255),
                     outline=(64, 58, 50, 220),
                     width=int(2.2 * SS))
    # Slightly darker inner recess
    ri = rs - 6 * SS
    draw_obj.ellipse((csx - ri, csy - ri, csx + ri, csy + ri),
                     fill=(14, 12, 10, 255))

def make_background():
    # Base radial charcoal-to-black dial
    bg = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))
    px = bg.load()
    for y in range(SIZE):
        for x in range(SIZE):
            d = math.hypot(x - CX + 0.5, y - CY + 0.5)
            t = min(1.0, d / 225.0)
            # Subtle warm gunmetal center glow fading to pure AMOLED black
            v = (1.0 - t * t) ** 1.65
            r = int(round(36 * v))
            g = int(round(30 * v))
            b = int(round(24 * v))
            px[x, y] = (r, g, b, 255)

    dial = ss_canvas()
    d = ImageDraw.Draw(dial)

    # Outer 60 minute ticks
    for i in range(60):
        ang = math.radians(i * 6 - 90)
        ca, sa = math.cos(ang), math.sin(ang)
        if i == 0 or i == 30:
            # Skip single tick; we draw double orange bars instead
            continue
        elif i % 5 == 0:
            # Major metallic baton marker
            r_in = 190 * SS if i in (15, 45) else 194 * SS
            r_out = 224 * SS
            w = 10 * SS if i in (15, 45) else 8 * SS
            col = TITANIUM_LIGHT if i in (15, 45) else TITANIUM
        else:
            r_in = 207 * SS
            r_out = 223 * SS
            w = 2.6 * SS
            col = TICK_MUTED
        x1 = CX * SS + r_in * ca
        y1 = CY * SS + r_in * sa
        x2 = CX * SS + r_out * ca
        y2 = CY * SS + r_out * sa
        d.line((x1, y1, x2, y2), fill=(col[0], col[1], col[2], 245), width=int(w))

    # Recessed subdials: Left (128,178), Right (322,178), Bottom (225,316)
    make_subdial_well(d, 128, 178, 69)
    make_subdial_well(d, 322, 178, 69)
    make_subdial_well(d, 225, 316, 69)

    # Day labels on left subdial
    f_day = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 15 * SS)
    days = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
    for idx, label in enumerate(days):
        ang_deg = idx * (360.0 / 7.0)  # 0 = top (SUN), clockwise
        rad = math.radians(ang_deg - 90)
        lr = 53 * SS
        lx = 128 * SS + lr * math.cos(rad)
        ly = 178 * SS + lr * math.sin(rad)
        bbox = f_day.getbbox(label)
        tw, th = bbox[2] - bbox[0] + 10*SS, bbox[3] - bbox[1] + 10*SS
        tmp = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        ImageDraw.Draw(tmp).text((tw/2, th/2), label, font=f_day, fill=(TITANIUM[0], TITANIUM[1], TITANIUM[2], 230), anchor="mm")
        rot = tmp.rotate(-ang_deg, resample=Image.Resampling.BICUBIC, expand=True)
        dial.alpha_composite(rot, (int(round(lx - rot.width/2)), int(round(ly - rot.height/2))))

    # Subtle side divider dashes in right subdial
    d.line((268 * SS, 178 * SS, 286 * SS, 178 * SS), fill=(115, 108, 98, 170), width=int(1.6 * SS))
    d.line((358 * SS, 178 * SS, 376 * SS, 178 * SS), fill=(115, 108, 98, 170), width=int(1.6 * SS))

    # Oversized 8 and 4 double-outlined titanium numerals
    draw_double_outlined_numeral(dial, "8", 88, 304, 106, (*TITANIUM, 230))
    draw_double_outlined_numeral(dial, "4", 362, 304, 106, (*TITANIUM, 230))

    # Bottom subdial: dark inactive 20-segment arc track (225, 316) from -130° to +130° CW from top
    arc_cx, arc_cy = 225 * SS, 316 * SS
    r_in, r_out = 46 * SS, 57 * SS
    n_seg = 20
    start_deg = -132.0
    end_deg = 132.0
    step = (end_deg - start_deg) / n_seg
    gap = 3.2
    for i in range(n_seg):
        a0 = math.radians(start_deg + i * step + gap / 2 - 90)
        a1 = math.radians(start_deg + (i + 1) * step - gap / 2 - 90)
        pts = [
            (arc_cx + r_in * math.cos(a0), arc_cy + r_in * math.sin(a0)),
            (arc_cx + r_out * math.cos(a0), arc_cy + r_out * math.sin(a0)),
            (arc_cx + r_out * math.cos(a1), arc_cy + r_out * math.sin(a1)),
            (arc_cx + r_in * math.cos(a1), arc_cy + r_in * math.sin(a1)),
        ]
        d.polygon(pts, fill=(48, 43, 38, 255))

    # 0 and F labels at ends of step gauge
    f_0f = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 17 * SS)
    d.text((192 * SS, 360 * SS), "0", font=f_0f, fill=(*TITANIUM, 235), anchor="mm")
    d.text((258 * SS, 360 * SS), "F", font=f_0f, fill=(*TITANIUM, 235), anchor="mm")

    bg.alpha_composite(finish(dial))
    return bg

def make_accent_layer():
    """White+alpha layer containing 12/6 double baton bars & double-outlined 12 numeral for dynamic theme tinting."""
    layer = ss_canvas()
    d = ImageDraw.Draw(layer)
    # Double bars at 12 o'clock
    d.rectangle((200 * SS, 0, 221 * SS, 28 * SS), fill=(255, 255, 255, 255))
    d.rectangle((229 * SS, 0, 250 * SS, 28 * SS), fill=(255, 255, 255, 255))
    # Double bars at 6 o'clock
    d.rectangle((200 * SS, 422 * SS, 221 * SS, 450 * SS), fill=(255, 255, 255, 255))
    d.rectangle((229 * SS, 422 * SS, 250 * SS, 450 * SS), fill=(255, 255, 255, 255))
    # Double-outlined numeral 12
    draw_double_outlined_numeral(layer, "12", 225, 76, 108, (255, 255, 255, 255))
    return finish(layer)

def make_step_mask():
    """Mask matching background around the bottom subdial step arc so an orange sweeping Arc looks segmented!"""
    m = ss_canvas()
    d = ImageDraw.Draw(m)
    arc_cx, arc_cy = 225 * SS, 316 * SS
    # Draw solid dark well patch then punch out 20 crisp segment windows
    d.ellipse((arc_cx - 62*SS, arc_cy - 62*SS, arc_cx + 62*SS, arc_cy + 62*SS), fill=(14, 12, 10, 255))
    # Re-create exact 20 segment windows as transparent holes
    r_in, r_out = 46 * SS, 57 * SS
    n_seg = 20
    start_deg = -132.0
    end_deg = 132.0
    step = (end_deg - start_deg) / n_seg
    gap = 3.2
    for i in range(n_seg):
        a0 = math.radians(start_deg + i * step + gap / 2 - 90)
        a1 = math.radians(start_deg + (i + 1) * step - gap / 2 - 90)
        pts = [
            (arc_cx + r_in * math.cos(a0), arc_cy + r_in * math.sin(a0)),
            (arc_cx + r_out * math.cos(a0), arc_cy + r_out * math.sin(a0)),
            (arc_cx + r_out * math.cos(a1), arc_cy + r_out * math.sin(a1)),
            (arc_cx + r_in * math.cos(a1), arc_cy + r_in * math.sin(a1)),
        ]
        d.polygon(pts, fill=(0, 0, 0, 0))
    # Small cutout region in bottom-center where 0 / walker / F sit
    d.polygon([
        (arc_cx - 38*SS, arc_cy + 16*SS),
        (arc_cx + 38*SS, arc_cy + 16*SS),
        (arc_cx + 46*SS, arc_cy + 64*SS),
        (arc_cx - 46*SS, arc_cy + 64*SS),
    ], fill=(14, 12, 10, 255))
    # Crop just to the subdial area (140x140 centered at 225, 316 -> x:155..295, y:246..386)
    out = finish(m)
    return out.crop((155, 246, 295, 386))

def make_day_pointer():
    """Small white pill bar rotated around left subdial center (128,178) at r=36."""
    w, h = 140 * SS, 140 * SS
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Placed directly at top (SUN position, angle=0)
    cx_l, cy_l = 70 * SS, 70 * SS
    d.rounded_rectangle((cx_l - 12*SS, cy_l - 38*SS, cx_l + 12*SS, cy_l - 32*SS),
                        radius=3*SS, fill=(255, 255, 255, 255))
    return im.resize((140, 140), Image.Resampling.LANCZOS)

def make_hour_hand():
    """Chunky tactical sword hour hand (pointing straight up at 12, full 450x450 canvas for exact pivot)."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    # Main dark metal blade
    blade = [
        (cx - 10*SS, cy + 16*SS),
        (cx - 13*SS, cy - 60*SS),
        (cx - 14*SS, cy - 110*SS),
        (cx, cy - 134*SS),
        (cx + 14*SS, cy - 110*SS),
        (cx + 13*SS, cy - 60*SS),
        (cx + 10*SS, cy + 16*SS),
    ]
    d.polygon(blade, fill=(58, 52, 46, 255), outline=(22, 19, 16, 255))
    # Metallic champagne border inlay on upper section
    inlay_outer = [
        (cx - 11*SS, cy - 52*SS),
        (cx - 12*SS, cy - 108*SS),
        (cx, cy - 130*SS),
        (cx + 12*SS, cy - 108*SS),
        (cx + 11*SS, cy - 52*SS),
    ]
    d.polygon(inlay_outer, fill=(*TITANIUM_LIGHT, 255))
    # Inner dark slot with twin luminous stripes
    inlay_inner = [
        (cx - 6*SS, cy - 58*SS),
        (cx - 7*SS, cy - 104*SS),
        (cx, cy - 121*SS),
        (cx + 7*SS, cy - 104*SS),
        (cx + 6*SS, cy - 58*SS),
    ]
    d.polygon(inlay_inner, fill=(92, 84, 74, 255))
    d.line((cx - 2*SS, cy - 66*SS, cx - 2*SS, cy - 108*SS), fill=(*TITANIUM_LIGHT, 220), width=int(2.2 * SS))
    d.line((cx + 2*SS, cy - 66*SS, cx + 2*SS, cy - 108*SS), fill=(*TITANIUM_LIGHT, 220), width=int(2.2 * SS))
    # Hub ring
    d.ellipse((cx - 16*SS, cy - 16*SS, cx + 16*SS, cy + 16*SS),
              fill=(54, 48, 42, 255), outline=(20, 18, 15, 255), width=int(2.5*SS))
    return finish(im)

def make_minute_hand():
    """Longer chunky tactical sword minute hand (pointing straight up at 12)."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    blade = [
        (cx - 9*SS, cy + 18*SS),
        (cx - 12*SS, cy - 72*SS),
        (cx - 13*SS, cy - 168*SS),
        (cx, cy - 196*SS),
        (cx + 13*SS, cy - 168*SS),
        (cx + 12*SS, cy - 72*SS),
        (cx + 9*SS, cy + 18*SS),
    ]
    d.polygon(blade, fill=(58, 52, 46, 255), outline=(22, 19, 16, 255))
    inlay_outer = [
        (cx - 10*SS, cy - 66*SS),
        (cx - 11*SS, cy - 165*SS),
        (cx, cy - 190*SS),
        (cx + 11*SS, cy - 165*SS),
        (cx + 10*SS, cy - 66*SS),
    ]
    d.polygon(inlay_outer, fill=(*TITANIUM_LIGHT, 255))
    inlay_inner = [
        (cx - 5.5*SS, cy - 72*SS),
        (cx - 6*SS, cy - 160*SS),
        (cx, cy - 180*SS),
        (cx + 6*SS, cy - 160*SS),
        (cx + 5.5*SS, cy - 72*SS),
    ]
    d.polygon(inlay_inner, fill=(92, 84, 74, 255))
    d.line((cx - 1.8*SS, cy - 82*SS, cx - 1.8*SS, cy - 164*SS), fill=(*TITANIUM_LIGHT, 220), width=int(2.0 * SS))
    d.line((cx + 1.8*SS, cy - 82*SS, cx + 1.8*SS, cy - 164*SS), fill=(*TITANIUM_LIGHT, 220), width=int(2.0 * SS))
    d.ellipse((cx - 12*SS, cy - 12*SS, cx + 12*SS, cy + 12*SS),
              fill=(66, 58, 50, 255), outline=(20, 18, 15, 255), width=int(2.0*SS))
    return finish(im)

def make_second_hand_base():
    """Dark counterweight stem + machined cap for second hand."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    d.polygon([
        (cx - 4.2*SS, cy + 32*SS),
        (cx - 2.6*SS, cy - 48*SS),
        (cx + 2.6*SS, cy - 48*SS),
        (cx + 4.2*SS, cy + 32*SS),
    ], fill=(46, 42, 38, 255), outline=(18, 16, 14, 255))
    d.ellipse((cx - 8*SS, cy - 8*SS, cx + 8*SS, cy + 8*SS),
              fill=(78, 70, 62, 255), outline=(24, 20, 17, 255), width=int(2*SS))
    d.ellipse((cx - 3.2*SS, cy - 3.2*SS, cx + 3.2*SS, cy + 3.2*SS),
              fill=(32, 28, 25, 255))
    return finish(im)

def make_second_hand_tip():
    """White+alpha upper blade of second hand (tinted dynamically with theme accent!)."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    d.rectangle((cx - 2.0*SS, cy - 196*SS, cx + 2.0*SS, cy - 46*SS), fill=(255, 255, 255, 255))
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

def make_walker_icon(size=24):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    col = (*TITANIUM, 245)
    # Head
    d.ellipse((11.5*s, 2.5*s, 15.5*s, 6.5*s), fill=col)
    # Torso
    d.line((13*s, 7*s, 11.5*s, 13.5*s), fill=col, width=int(2.4*s))
    # Arms
    d.line((8.5*s, 10.5*s, 12.5*s, 8.5*s, 16.5*s, 11.5*s), fill=col, width=int(1.9*s))
    # Legs
    d.line((11.5*s, 13*s, 8.5*s, 19.5*s), fill=col, width=int(2.2*s))
    d.line((11.5*s, 13*s, 14.5*s, 16.5*s, 15*s, 20.5*s), fill=col, width=int(2.2*s))
    return im.resize((size, size), Image.Resampling.LANCZOS)

def make_storm_preview_icon(size=38):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    col = (*ORANGE_BRIGHT, 255)
    w = int(2.2 * s)
    # Cloud outline
    d.arc((6*s, 10*s, 16*s, 20*s), 130, 310, fill=col, width=w)
    d.arc((11*s, 5*s, 25*s, 19*s), 180, 355, fill=col, width=w)
    d.arc((20*s, 9*s, 32*s, 21*s), 260, 80, fill=col, width=w)
    d.line((9*s, 20.5*s, 26*s, 20.5*s), fill=col, width=w)
    # Lightning bolt
    d.polygon([(19*s, 18*s), (14.5*s, 26*s), (18.5*s, 26*s), (16*s, 34*s), (23.5*s, 24*s), (19.5*s, 24*s)], fill=col)
    return im.resize((size, size), Image.Resampling.LANCZOS)

# Save all WFF assets
bg = make_background()
bg.save(os.path.join(DRAWABLE_DIR, "dial_bg.png"))

accent = make_accent_layer()
accent.save(os.path.join(DRAWABLE_DIR, "dial_accent.png"))

step_mask = make_step_mask()
step_mask.save(os.path.join(DRAWABLE_DIR, "step_mask.png"))

day_ptr = make_day_pointer()
day_ptr.save(os.path.join(DRAWABLE_DIR, "day_pointer.png"))

h_hand = make_hour_hand()
h_hand.save(os.path.join(DRAWABLE_DIR, "hand_hour.png"))

m_hand = make_minute_hand()
m_hand.save(os.path.join(DRAWABLE_DIR, "hand_minute.png"))

s_base = make_second_hand_base()
s_base.save(os.path.join(DRAWABLE_DIR, "hand_second_base.png"))

s_tip = make_second_hand_tip()
s_tip.save(os.path.join(DRAWABLE_DIR, "hand_second_tip.png"))

walker = make_walker_icon(24)
walker.save(os.path.join(DRAWABLE_DIR, "ic_walker.png"))

# Generate preview.png (10:10 or 8:21 matching reference composition!)
prev = bg.copy()
prev.alpha_composite(tint(accent, ORANGE))

dp = ImageDraw.Draw(prev)
# Highlight active day WED (~154.3° from top CW)
ptr_rot = tint(day_ptr, ORANGE_BRIGHT).rotate(-3 * (360.0 / 7.0), resample=Image.Resampling.BICUBIC)
prev.alpha_composite(ptr_rot, (128 - 70, 178 - 70))

f_num_lg = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 27)
f_num_sm = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 19)
f_steps = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), 28)

# Left subdial date
dp.text((128, 169), "13", font=f_num_lg, fill=(*TITANIUM_LIGHT, 255), anchor="mm")
dp.text((128, 193), "AUG", font=f_num_sm, fill=(*TITANIUM, 240), anchor="mm")

# Right subdial weather sample
dp.text((322, 146), "26°", font=f_num_lg, fill=(*TITANIUM_LIGHT, 255), anchor="mm")
storm = make_storm_preview_icon(36)
prev.alpha_composite(storm, (322 - 18, 178 - 18))
dp.text((322, 212), "45%", font=f_num_sm, fill=(*TITANIUM, 235), anchor="mm")

# Bottom subdial active orange segments (12 of 20 lit = 60% = 5600 steps)
seg_ss = ss_canvas()
sd = ImageDraw.Draw(seg_ss)
arc_cx, arc_cy = 225 * SS, 316 * SS
r_in, r_out = 46 * SS, 57 * SS
n_seg = 20
start_deg, end_deg = -132.0, 132.0
step = (end_deg - start_deg) / n_seg
for i in range(12):
    a0 = math.radians(start_deg + i * step + 1.6 - 90)
    a1 = math.radians(start_deg + (i + 1) * step - 1.6 - 90)
    pts = [
        (arc_cx + r_in * math.cos(a0), arc_cy + r_in * math.sin(a0)),
        (arc_cx + r_out * math.cos(a0), arc_cy + r_out * math.sin(a0)),
        (arc_cx + r_out * math.cos(a1), arc_cy + r_out * math.sin(a1)),
        (arc_cx + r_in * math.cos(a1), arc_cy + r_in * math.sin(a1)),
    ]
    sd.polygon(pts, fill=(*ORANGE_BRIGHT, 255))
prev.alpha_composite(finish(seg_ss))
dp.text((225, 313), "5600", font=f_steps, fill=(*TITANIUM_LIGHT, 255), anchor="mm")
prev.alpha_composite(walker, (225 - 12, 338))

# Rotate hands to classic watch position ~8:21:00
prev.alpha_composite(h_hand.rotate(-250.5, resample=Image.Resampling.BICUBIC))
prev.alpha_composite(m_hand.rotate(-126, resample=Image.Resampling.BICUBIC))
prev.alpha_composite(s_base)
prev.alpha_composite(tint(s_tip, ORANGE_BRIGHT))

# Circular mask for preview.png
mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out_prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out_prev.paste(prev, (0, 0), mask)
out_prev.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicField assets and preview generated!")
