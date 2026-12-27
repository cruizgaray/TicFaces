import math
import os
import shutil
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticendless\src\main"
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

# Default Champagne Gold luxury palette
GOLD = (226, 190, 120)       # #E2BE78
IVORY = (244, 239, 230)      # #F4EFE6
SLATE = (142, 149, 160)      # #8E95A0
RUBY = (216, 67, 67)         # #D84343 jewel pivot

FONT_BOLD = os.path.join(FONT_DIR, "barlow_condensed_bold.ttf")
FONT_REG = os.path.join(FONT_DIR, "barlow_condensed_regular.ttf")

def ss_canvas(w=SIZE, h=SIZE):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))

def finish(im, w=SIZE, h=SIZE):
    return im.resize((w, h), Image.Resampling.LANCZOS)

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

def draw_curved_text(canvas, text, cx_px, cy_px, r_px, start_deg_cw, step_deg, font, color_rgba, flip_bottom=False):
    for i, ch in enumerate(text):
        if ch == " ":
            continue
        ang_deg = start_deg_cw + i * step_deg
        rad = math.radians(ang_deg - 90)
        x = cx_px * SS + r_px * SS * math.cos(rad)
        y = cy_px * SS + r_px * SS * math.sin(rad)
        bbox = font.getbbox(ch)
        tw = bbox[2] - bbox[0] + 12 * SS
        th = bbox[3] - bbox[1] + 12 * SS
        tmp = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        ImageDraw.Draw(tmp).text((tw / 2, th / 2), ch, font=font, fill=color_rgba, anchor="mm")
        rot_angle = (-ang_deg + 180) if flip_bottom else (-ang_deg)
        rot = tmp.rotate(rot_angle, resample=Image.Resampling.BICUBIC, expand=True)
        canvas.alpha_composite(rot, (int(round(x - rot.width / 2)), int(round(y - rot.height / 2))))

def make_luxury_dial():
    """Obsidian sunburst radial dial with ultra-fine guilloché concentric engraving & precision railway track."""
    bg = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))
    px = bg.load()
    for y in range(SIZE):
        for x in range(SIZE):
            dx, dy = x - CX + 0.5, y - CY + 0.5
            d = math.hypot(dx, dy)
            if d > 224.5:
                px[x, y] = (0, 0, 0, 255)
                continue
            ang = math.atan2(dy, dx)
            # Subtle sunburst satin sheen (classic Swiss dial look)
            sunburst = 0.5 + 0.5 * math.cos(ang * 2.0 + 0.85)
            light = max(-1.0, min(1.0, (-dx * 0.65 - dy * 0.75) / 225.0))
            falloff = max(0.0, 1.0 - (d / 224.5) ** 1.7)
            base_v = 8.0 + 24.0 * falloff + 11.0 * sunburst * falloff + 8.0 * light

            # Ultra-fine concentric guilloché micro-rings (r = 45..182)
            if 44 < d < 184:
                guilloche = math.sin(d * 1.9 + math.sin(ang * 24.0) * 0.35) * 2.2
                base_v += guilloche

            # Outer deep chapter trench + slim machined metallic bezel edge
            if d > 220:
                base_v = 88 + 56 * light
            elif d > 215:
                base_v = 16 + 10 * light
            elif d > 186 and d < 188.5:
                base_v = 48 + 20 * light

            r = int(max(3, min(220, base_v - 1)))
            g = int(max(3, min(222, base_v)))
            b = int(max(5, min(230, base_v + 4)))
            px[x, y] = (r, g, b, 255)

    ss = ss_canvas()
    d = ImageDraw.Draw(ss)

    # Outer precision railway minute/second track (r = 198..210)
    d.ellipse((CX*SS - 210*SS, CY*SS - 210*SS, CX*SS + 210*SS, CY*SS + 210*SS),
              outline=(132, 138, 148, 145), width=int(1.2 * SS))
    d.ellipse((CX*SS - 198*SS, CY*SS - 198*SS, CX*SS + 198*SS, CY*SS + 198*SS),
              outline=(132, 138, 148, 110), width=int(1.0 * SS))

    for i in range(60):
        rad = math.radians(i * 6.0 - 90)
        ca, sa = math.cos(rad), math.sin(rad)
        if i % 5 == 0:
            r1, r2 = 196 * SS, 211 * SS
            w = 2.4 * SS
            col = (210, 214, 222, 225)
        else:
            r1, r2 = 199 * SS, 209 * SS
            w = 1.2 * SS
            col = (140, 146, 156, 155)
        d.line((CX*SS + r1*ca, CY*SS + r1*sa, CX*SS + r2*ca, CY*SS + r2*sa), fill=col, width=int(w))

    # 12 sculpted applied metallic baton indices (double index at 12, omit 6 where tourbillon sits!)
    for i in range(12):
        if i == 6:
            continue
        ang_deg = i * 30.0
        rad = math.radians(ang_deg - 90)
        ca, sa = math.cos(rad), math.sin(rad)
        nx, ny = -sa, ca  # perpendicular unit vector

        offsets = (-5.5, 5.5) if i == 0 else (0.0,)
        r_in = 166 * SS if i % 3 == 0 else 172 * SS
        r_out = 192 * SS
        for off in offsets:
            ox, oy = nx * off * SS, ny * off * SS
            x1, y1 = CX*SS + r_in*ca + ox, CY*SS + r_in*sa + oy
            x2, y2 = CX*SS + r_out*ca + ox, CY*SS + r_out*sa + oy
            # Drop shadow
            d.line((x1 + 2.5*SS, y1 + 3*SS, x2 + 2.5*SS, y2 + 3*SS), fill=(0, 0, 0, 215), width=int(8.5*SS))
            # Polished metallic body
            d.line((x1, y1, x2, y2), fill=(198, 202, 210, 240), width=int(6.8*SS))
            # Shadowed right bevel stripe for 3D prism effect
            d.line((x1 + nx*1.6*SS, y1 + ny*1.6*SS, x2 + nx*1.6*SS, y2 + ny*1.6*SS),
                   fill=(98, 104, 114, 245), width=int(3.2*SS))
            # Crisp thin luminous inlay core
            d.line((x1, y1, x2, y2), fill=(246, 242, 234, 230), width=int(1.6*SS))

    # Recessed framed Date window cleanly BELOW the curved motto (x=185..265, y=126..156)
    d.rounded_rectangle((184*SS, 125*SS, 266*SS, 157*SS), radius=6*SS,
                        fill=(10, 11, 14, 240), outline=(146, 150, 160, 190), width=int(1.5*SS))

    # Dual minimalist recessed subdial rings at 9 o'clock (114, 225) & 3 o'clock (336, 225)
    for scx, scy in ((114, 225), (336, 225)):
        sr = 42 * SS
        d.ellipse((scx*SS - sr - 2*SS, scy*SS - sr - 2*SS, scx*SS + sr + 2*SS, scy*SS + sr + 2*SS),
                  fill=(8, 9, 12, 230))
        d.ellipse((scx*SS - sr, scy*SS - sr, scx*SS + sr, scy*SS + sr),
                  fill=(14, 16, 20, 255), outline=(112, 118, 128, 165), width=int(1.5*SS))
        # Subtle inner hairline tick circle
        for t in range(12):
            tr = math.radians(t * 30 - 90)
            d.line((scx*SS + 35*SS*math.cos(tr), scy*SS + 35*SS*math.sin(tr),
                    scx*SS + 39*SS*math.cos(tr), scy*SS + 39*SS*math.sin(tr)),
                   fill=(136, 142, 152, 130), width=int(1.1*SS))

    # Open-heart Tourbillon aperture well at 6 o'clock (225, 326, r=56)
    tcx, tcy, tr = 225, 326, 56
    # Outer metallic bezel shadow & ring
    sh_t = ss_canvas()
    ImageDraw.Draw(sh_t).ellipse(((tcx - tr)*SS + 2*SS, (tcy - tr)*SS + 4*SS,
                                  (tcx + tr)*SS + 2*SS, (tcy + tr)*SS + 4*SS),
                                 fill=(0, 0, 0, 235))
    sh_t = sh_t.filter(ImageFilter.GaussianBlur(radius=4*SS))
    ss.alpha_composite(sh_t)
    d.ellipse(((tcx - tr)*SS, (tcy - tr)*SS, (tcx + tr)*SS, (tcy + tr)*SS),
              fill=(6, 7, 10, 255), outline=(168, 172, 180, 210), width=int(2.2*SS))
    # Inner dark mechanical gear recess rings
    d.ellipse(((tcx - 48)*SS, (tcy - 48)*SS, (tcx + 48)*SS, (tcy + 48)*SS),
              outline=(64, 68, 76, 140), width=int(1.2*SS))
    d.ellipse(((tcx - 26)*SS, (tcy - 26)*SS, (tcx + 26)*SS, (tcy + 26)*SS),
              outline=(54, 58, 66, 120), width=int(1.2*SS))

    # Subtle 5-minute tiny micro numerals around outer rim
    f_num = ImageFont.truetype(FONT_REG, 12 * SS)
    for m_val in (5, 10, 20, 25, 35, 40, 50, 55):
        ang_deg = m_val * 6.0
        rad = math.radians(ang_deg - 90)
        nx = CX*SS + 150*SS * math.cos(rad)
        ny = CY*SS + 150*SS * math.sin(rad)
        d.text((nx, ny), f"{m_val:02d}", font=f_num, fill=(142, 148, 158, 145), anchor="mm")

    bg.alpha_composite(finish(ss))
    return bg

def make_accent_engravings():
    """White+alpha layer containing the curved engraved motto 'TIME · NEVER · STOPS' + top/bottom crest accents."""
    ss = ss_canvas()
    f_motto = ImageFont.truetype(FONT_BOLD, 16 * SS)
    # Centered gracefully along the upper inner flange (-46° to +46° CW around 12 o'clock, clear above Date pill!)
    draw_curved_text(ss, "TIME · NEVER · STOPS", CX, CY, 130, -49.5, 5.2, f_motto, (255, 255, 255, 240), flip_bottom=False)
    # Subtle delicate bottom arc crest label cleanly between 5 and 7 batons
    f_sub = ImageFont.truetype(FONT_REG, 10 * SS)
    draw_curved_text(ss, "PERPETUAL MOTION", CX, CY, 190, 200.0, -2.65, f_sub, (255, 255, 255, 175), flip_bottom=True)
    # Thin circular frame ring around tourbillon aperture
    d = ImageDraw.Draw(ss)
    d.ellipse(((225 - 56)*SS, (326 - 56)*SS, (225 + 56)*SS, (326 + 56)*SS),
              outline=(255, 255, 255, 210), width=int(2.2 * SS))
    # Tiny 12 o'clock diamond crown above double index
    d.polygon([(225*SS, 24*SS), (221*SS, 29*SS), (225*SS, 34*SS), (229*SS, 29*SS)], fill=(255, 255, 255, 245))
    return finish(ss)

def make_tourbillon_cage():
    """112x112 open-heart mechanical balance wheel & spoked tourbillon cage (white+alpha, rotated continuously at 6 o'clock!)."""
    w = 112
    ss = ss_canvas(w, w)
    d = ImageDraw.Draw(ss)
    cx, cy = (w / 2.0) * SS, (w / 2.0) * SS

    # Outer balance wheel rim with tiny regulating weight screws
    r_out = 43 * SS
    d.ellipse((cx - r_out, cy - r_out, cx + r_out, cy + r_out),
              outline=(255, 255, 255, 245), width=int(3.6 * SS))
    for i in range(12):
        ang = math.radians(i * 30.0)
        sx = cx + (r_out + 1.5*SS) * math.cos(ang)
        sy = cy + (r_out + 1.5*SS) * math.sin(ang)
        d.ellipse((sx - 2.6*SS, sy - 2.6*SS, sx + 2.6*SS, sy + 2.6*SS), fill=(255, 255, 255, 255))

    # Inner hairspring concentric spiral illusion
    for rr, a_val in ((31, 130), (25, 110), (19, 95), (13, 85)):
        d.ellipse((cx - rr*SS, cy - rr*SS, cx + rr*SS, cy + rr*SS),
                  outline=(255, 255, 255, a_val), width=int(1.2 * SS))

    # 3 sculpted lyre-shaped skeletonized tourbillon cage arms
    for k in range(3):
        ang = math.radians(k * 120.0 - 90)
        x1 = cx + 8 * SS * math.cos(ang)
        y1 = cy + 8 * SS * math.sin(ang)
        x2 = cx + 43 * SS * math.cos(ang)
        y2 = cy + 43 * SS * math.sin(ang)
        d.line((x1, y1, x2, y2), fill=(255, 255, 255, 245), width=int(4.2 * SS))
        # Delicate side struts
        ang_l = ang - 0.14
        ang_r = ang + 0.14
        d.line((cx + 16*SS*math.cos(ang_l), cy + 16*SS*math.sin(ang_l),
                cx + 38*SS*math.cos(ang_l), cy + 38*SS*math.sin(ang_l)),
               fill=(255, 255, 255, 180), width=int(1.4 * SS))
        d.line((cx + 16*SS*math.cos(ang_r), cy + 16*SS*math.sin(ang_r),
                cx + 38*SS*math.cos(ang_r), cy + 38*SS*math.sin(ang_r)),
               fill=(255, 255, 255, 180), width=int(1.4 * SS))

    # Tiny blued/accent pointer arrow marking 0° on the cage
    d.polygon([(cx, cy - 49*SS), (cx - 4*SS, cy - 42*SS), (cx + 4*SS, cy - 42*SS)], fill=(255, 255, 255, 255))

    # Central jewel mounting collar
    d.ellipse((cx - 8.5*SS, cy - 8.5*SS, cx + 8.5*SS, cy + 8.5*SS),
              fill=(255, 255, 255, 245))
    d.ellipse((cx - 4.2*SS, cy - 4.2*SS, cx + 4.2*SS, cy + 4.2*SS),
              fill=(0, 0, 0, 255))

    return finish(ss, w, w)

def make_tourbillon_bridge():
    """Static curved horizontal bridge & ruby jewel bearing sitting cleanly OVER the spinning tourbillon cage."""
    w = 112
    ss = ss_canvas(w, w)
    d = ImageDraw.Draw(ss)
    cx, cy = (w / 2.0) * SS, (w / 2.0) * SS
    # Delicate chamfered horizontal bridge bar anchored at left & right of aperture
    d.rounded_rectangle((4*SS, cy - 4.5*SS, (w - 4)*SS, cy + 4.5*SS), radius=3*SS,
                        fill=(146, 152, 162, 235), outline=(28, 30, 34, 240), width=int(1.5*SS))
    # Tiny anchor screws on bridge ends
    for sx in (11, w - 11):
        d.ellipse((sx*SS - 3.5*SS, cy - 3.5*SS, sx*SS + 3.5*SS, cy + 3.5*SS),
                  fill=(82, 86, 94, 255), outline=(20, 22, 26, 255), width=int(1.2*SS))
        d.line(((sx - 2.5)*SS, cy, (sx + 2.5)*SS, cy), fill=(18, 20, 24, 255), width=int(1.2*SS))
    # Central raised chaton collar
    d.ellipse((cx - 9*SS, cy - 9*SS, cx + 9*SS, cy + 9*SS),
              fill=(196, 184, 156, 255), outline=(28, 30, 34, 255), width=int(1.5*SS))
    return finish(ss, w, w)

def make_orbit_glow():
    """Subtle ethereal rotating light reflection around the outer railway chapter ring."""
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    px = im.load()
    for y in range(SIZE):
        for x in range(SIZE):
            dx, dy = x - CX + 0.5, y - CY + 0.5
            d = math.hypot(dx, dy)
            if d < 188 or d > 220:
                continue
            ang_deg = (math.degrees(math.atan2(dy, dx)) + 90.0) % 360.0
            if ang_deg < 280.0 and ang_deg > 8.0:
                continue
            if ang_deg <= 8.0:
                af = (1.0 - ang_deg / 8.0) ** 2.0
            else:
                af = ((ang_deg - 280.0) / 80.0) ** 2.4
            rf = math.exp(-(((d - 208.0) / 4.2) ** 2))
            alpha = int(round(200 * min(1.0, af * rf)))
            if alpha > 0:
                px[x, y] = (255, 255, 255, alpha)
    return im

def make_dauphine_hour():
    """Classic Swiss faceted Dauphine hour hand (left facet bright, right facet shadowed!)."""
    ss = ss_canvas()
    d = ImageDraw.Draw(ss)
    cx, cy = CX * SS, CY * SS
    # Soft cast shadow
    sh = ss_canvas()
    ImageDraw.Draw(sh).polygon([
        (cx - 10*SS + 4*SS, cy + 20*SS + 5*SS),
        (cx + 4*SS, cy - 122*SS + 5*SS),
        (cx + 10*SS + 4*SS, cy + 20*SS + 5*SS),
    ], fill=(0, 0, 0, 215))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=3.5 * SS))
    ss.alpha_composite(sh)
    # Left polished bright facet
    d.polygon([
        (cx - 10*SS, cy + 18*SS),
        (cx, cy - 124*SS),
        (cx, cy + 24*SS),
    ], fill=(244, 240, 232, 255))
    # Right shadowed satin facet
    d.polygon([
        (cx, cy + 24*SS),
        (cx, cy - 124*SS),
        (cx + 10*SS, cy + 18*SS),
    ], fill=(138, 134, 128, 255))
    # Subtle crisp outer edge
    d.line((cx - 10*SS, cy + 18*SS, cx, cy - 124*SS, cx + 10*SS, cy + 18*SS), fill=(24, 26, 30, 140), width=int(1.2*SS))
    return finish(ss)

def make_dauphine_minute():
    """Longer Swiss faceted Dauphine minute hand."""
    ss = ss_canvas()
    d = ImageDraw.Draw(ss)
    cx, cy = CX * SS, CY * SS
    sh = ss_canvas()
    ImageDraw.Draw(sh).polygon([
        (cx - 8*SS + 4*SS, cy + 22*SS + 5*SS),
        (cx + 4*SS, cy - 178*SS + 5*SS),
        (cx + 8*SS + 4*SS, cy + 22*SS + 5*SS),
    ], fill=(0, 0, 0, 215))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=3.5 * SS))
    ss.alpha_composite(sh)
    d.polygon([
        (cx - 8*SS, cy + 20*SS),
        (cx, cy - 182*SS),
        (cx, cy + 26*SS),
    ], fill=(248, 244, 236, 255))
    d.polygon([
        (cx, cy + 26*SS),
        (cx, cy - 182*SS),
        (cx + 8*SS, cy + 20*SS),
    ], fill=(144, 140, 134, 255))
    d.line((cx - 8*SS, cy + 20*SS, cx, cy - 182*SS, cx + 8*SS, cy + 20*SS), fill=(24, 26, 30, 140), width=int(1.2*SS))
    return finish(ss)

def make_second_hand():
    """Ultra-refined needle sweeping second hand with open-ring counterweight (white+alpha, tinted dynamically!)."""
    ss = ss_canvas()
    d = ImageDraw.Draw(ss)
    cx, cy = CX * SS, CY * SS
    d.line((cx, cy + 44*SS, cx, cy - 208*SS), fill=(255, 255, 255, 255), width=int(2.2 * SS))
    # Elegant open counterweight circle
    d.ellipse((cx - 8*SS, cy + 32*SS, cx + 8*SS, cy + 48*SS),
              fill=(0, 0, 0, 0), outline=(255, 255, 255, 255), width=int(2.2 * SS))
    # Central cannon pinion cap
    d.ellipse((cx - 9*SS, cy - 9*SS, cx + 9*SS, cy + 9*SS), fill=(255, 255, 255, 255))
    d.ellipse((cx - 3.2*SS, cy - 3.2*SS, cx + 3.2*SS, cy + 3.2*SS), fill=(18, 20, 24, 255))
    return finish(ss)

# Generate and save WFF assets
dial_bg = make_luxury_dial()
dial_bg.save(os.path.join(DRAWABLE_DIR, "dial_bg.png"))

acc_eng = make_accent_engravings()
acc_eng.save(os.path.join(DRAWABLE_DIR, "accent_engravings.png"))

cage = make_tourbillon_cage()
cage.save(os.path.join(DRAWABLE_DIR, "tourbillon_cage.png"))

bridge = make_tourbillon_bridge()
bridge.save(os.path.join(DRAWABLE_DIR, "tourbillon_bridge.png"))

orbit_glow = make_orbit_glow()
orbit_glow.save(os.path.join(DRAWABLE_DIR, "orbit_glow.png"))

h_hand = make_dauphine_hour()
h_hand.save(os.path.join(DRAWABLE_DIR, "hand_hour.png"))

m_hand = make_dauphine_minute()
m_hand.save(os.path.join(DRAWABLE_DIR, "hand_minute.png"))

s_hand = make_second_hand()
s_hand.save(os.path.join(DRAWABLE_DIR, "hand_second.png"))

# Render preview.png
prev = dial_bg.copy()
prev.alpha_composite(tint(acc_eng, GOLD))

sec_deg = 48.0  # ~8 seconds
prev.alpha_composite(tint(orbit_glow, GOLD).rotate(-sec_deg, resample=Image.Resampling.BICUBIC))

# Spinning tourbillon cage inside 6 o'clock aperture + bridge + ruby jewel pivot
prev.alpha_composite(tint(cage, GOLD).rotate(-sec_deg * 1.0, resample=Image.Resampling.BICUBIC), (225 - 56, 326 - 56))
prev.alpha_composite(bridge, (225 - 56, 326 - 56))
dp = ImageDraw.Draw(prev)
dp.ellipse((225 - 4.5, 326 - 4.5, 225 + 4.5, 326 + 4.5), fill=(*RUBY, 255))

f_date = ImageFont.truetype(FONT_BOLD, 18)
f_sub_lbl = ImageFont.truetype(FONT_REG, 12)
f_sub_val = ImageFont.truetype(FONT_BOLD, 23)

# Top Date Aperture (cleanly below curved motto)
dp.text((225, 141), "DOM 27", font=f_date, fill=(*IVORY, 245), anchor="mm")

# Left subdial (Battery)
dp.text((114, 211), "BAT", font=f_sub_lbl, fill=(*SLATE, 220), anchor="mm")
dp.text((114, 233), "88%", font=f_sub_val, fill=(*IVORY, 245), anchor="mm")

# Right subdial (Steps)
dp.text((336, 211), "STEPS", font=f_sub_lbl, fill=(*SLATE, 220), anchor="mm")
dp.text((336, 233), "6420", font=f_sub_val, fill=(*IVORY, 245), anchor="mm")

# Classic 10:10 Dauphine hands + champagne gold second hand
prev.alpha_composite(h_hand.rotate(55.0, resample=Image.Resampling.BICUBIC))
prev.alpha_composite(m_hand.rotate(-60.0, resample=Image.Resampling.BICUBIC))
prev.alpha_composite(tint(s_hand, GOLD).rotate(-sec_deg, resample=Image.Resampling.BICUBIC))

# Circular mask
mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out_prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out_prev.paste(prev, (0, 0), mask)
out_prev.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicEndless assets and preview generated!")
