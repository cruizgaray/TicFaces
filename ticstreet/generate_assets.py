import math
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticstreet\src\main"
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
    r"C:\Windows\Fonts\Roboto-Black.ttf",
    os.path.join(FONT_DIR, "roboto_black.ttf"),
)

SIZE = 450
CX = CY = SIZE // 2
SS = 4

# Default Cream / Taupe / Crimson palette
CREAM = (246, 216, 185)     # #F6D8B9
TAUPE = (163, 144, 120)     # #A39078
CRIMSON = (204, 16, 16)     # #CC1010
SEC_RED = (224, 18, 18)     # #E01212
INK = (14, 14, 14)          # #0E0E0E
GRAY_PILL = (194, 194, 194) # #C2C2C2

def ss_canvas():
    return Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))

def finish(im):
    return im.resize((SIZE, SIZE), Image.Resampling.LANCZOS)

def draw_curved_text(canvas, text, r_px, start_deg_cw, step_deg, font, color_rgba, flip_bottom=False):
    """Draw individual characters placed evenly along a circle centered at (CX, CY)."""
    for i, ch in enumerate(text):
        if ch == " ":
            continue
        ang_deg = start_deg_cw + i * step_deg
        rad = math.radians(ang_deg - 90)
        x = CX * SS + r_px * SS * math.cos(rad)
        y = CY * SS + r_px * SS * math.sin(rad)
        bbox = font.getbbox(ch)
        tw = bbox[2] - bbox[0] + 12 * SS
        th = bbox[3] - bbox[1] + 12 * SS
        tmp = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        ImageDraw.Draw(tmp).text((tw / 2, th / 2), ch, font=font, fill=color_rgba, anchor="mm")
        rot_angle = (-ang_deg + 180) if flip_bottom else (-ang_deg)
        rot = tmp.rotate(rot_angle, resample=Image.Resampling.BICUBIC, expand=True)
        canvas.alpha_composite(rot, (int(round(x - rot.width / 2)), int(round(y - rot.height / 2))))

def draw_screw(d, x_px, y_px, r_px=11):
    xs, ys, rs = x_px * SS, y_px * SS, r_px * SS
    d.ellipse((xs - rs, ys - rs, xs + rs, ys + rs),
              fill=(*GRAY_PILL, 255), outline=(*INK, 255), width=int(2.2 * SS))
    slot = rs * 0.56
    w = int(2.2 * SS)
    d.line((xs - slot, ys, xs + slot, ys), fill=(*INK, 255), width=w)
    d.line((xs, ys - slot, xs, ys + slot), fill=(*INK, 255), width=w)

def draw_rivet_shadow(bg_img, x_px, y_px, max_r=26):
    px = bg_img.load()
    for y in range(max(0, y_px - max_r), min(SIZE, y_px + max_r + 1)):
        for x in range(max(0, x_px - max_r), min(SIZE, x_px + max_r + 1)):
            dist = math.hypot(x - x_px, y - y_px)
            if dist < max_r:
                t = 1.0 - dist / max_r
                darken = 1.0 - 0.36 * (t ** 1.8)
                r, g, b, a = px[x, y]
                px[x, y] = (int(r * darken), int(g * darken), int(b * darken), a)

def draw_pill_arc_track(d, r_px, thickness_px, start_deg_cw, end_deg_cw, fill_rgba, outline_rgba=None, extra_w=0):
    """Draw a smooth rounded-cap arc track centered at (CX, CY) using dense polyline/circles."""
    steps = 120
    half_w = (thickness_px / 2.0 + extra_w) * SS
    cx_s, cy_s = CX * SS, CY * SS
    rs = r_px * SS
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(start_deg_cw + (end_deg_cw - start_deg_cw) * t - 90)
        x = cx_s + rs * math.cos(ang)
        y = cy_s + rs * math.sin(ang)
        d.ellipse((x - half_w, y - half_w, x + half_w, y + half_w), fill=fill_rgba)

def draw_block_numeral(canvas, text, cx_px, cy_px, font_size, fill_rgba, stroke_rgba, stroke_px=3.0):
    f = ImageFont.truetype(os.path.join(FONT_DIR, "barlow_condensed_bold.ttf"), font_size * SS)
    d = ImageDraw.Draw(canvas)
    d.text(
        (cx_px * SS, cy_px * SS),
        text,
        font=f,
        fill=fill_rgba,
        stroke_width=int(stroke_px * SS),
        stroke_fill=stroke_rgba,
        anchor="mm",
    )

def make_background():
    # Base cream dial (white+alpha? Actually bake warm cream with subtle outer darkening; we also add a theme-tintable base layer in XML!)
    bg = Image.new("RGBA", (SIZE, SIZE), (*CREAM, 255))
    # Subtle soft radial shadow around the 4 cardinal rivets
    rivets = [(225, 22), (428, 225), (225, 428), (22, 225)]
    for rx, ry in rivets:
        draw_rivet_shadow(bg, rx, ry, max_r=26)

    layer = ss_canvas()
    d = ImageDraw.Draw(layer)

    # Subtle outer bezel ring hairline
    d.ellipse((1*SS, 1*SS, (SIZE - 1)*SS, (SIZE - 1)*SS), outline=(*INK, 190), width=int(2.0 * SS))

    # 4 cardinal rivet dots (black center + crisp white rim)
    for rx, ry in rivets:
        r_out = 10.5 * SS
        r_in = 7.8 * SS
        d.ellipse((rx*SS - r_out, ry*SS - r_out, rx*SS + r_out, ry*SS + r_out), fill=(255, 255, 255, 255))
        d.ellipse((rx*SS - r_in, ry*SS - r_in, rx*SS + r_in, ry*SS + r_in), fill=(*INK, 255))

    # Top-right STEPS pill arc outline & gray fill (16° to 76° CW from top)
    draw_pill_arc_track(d, 198, 20, 17, 74, (*INK, 255), extra_w=1.8)
    draw_pill_arc_track(d, 198, 20, 17, 74, (*GRAY_PILL, 255), extra_w=0)

    # Bottom-left BATTERY pill arc outline & gray fill (194° to 251° CW from top)
    draw_pill_arc_track(d, 198, 20, 194, 251, (*INK, 255), extra_w=1.8)
    draw_pill_arc_track(d, 198, 20, 194, 251, (*GRAY_PILL, 255), extra_w=0)

    # 2 industrial Phillips screws
    draw_screw(d, 394, 172, 10)
    draw_screw(d, 52, 286, 10)

    # Bottom-right gray circular date window
    dcx, dcy, dr = 348 * SS, 348 * SS, 36 * SS
    d.ellipse((dcx - dr, dcy - dr, dcx + dr, dcy + dr),
              fill=(*GRAY_PILL, 255), outline=(*INK, 255), width=int(2.2 * SS))

    # Curved tracked industrial labels
    f_arc = ImageFont.truetype(os.path.join(FONT_DIR, "roboto_black.ttf"), 14 * SS)
    draw_curved_text(layer, "TICSTREET", 198, 287, 6.2, f_arc, (*INK, 240), flip_bottom=False)
    draw_curved_text(layer, "STEPS", 168, 25, 8.0, f_arc, (*INK, 240), flip_bottom=False)
    draw_curved_text(layer, "BATTERY", 168, 240, -7.2, f_arc, (*INK, 240), flip_bottom=True)

    # Oversized chunky taupe numerals with crisp black border (12, 3, 6, 9)
    draw_block_numeral(layer, "12", 225, 102, 146, (*TAUPE, 255), (*INK, 255), stroke_px=2.6)
    draw_block_numeral(layer, "9", 104, 224, 146, (*TAUPE, 255), (*INK, 255), stroke_px=2.6)
    draw_block_numeral(layer, "3", 346, 224, 146, (*TAUPE, 255), (*INK, 255), stroke_px=2.6)
    draw_block_numeral(layer, "6", 225, 346, 146, (*TAUPE, 255), (*INK, 255), stroke_px=2.6)

    bg.alpha_composite(finish(layer))
    return bg

def make_hour_hand_fill():
    """White+alpha capsule body of hour hand (tinted dynamically in XML with red/theme accent!)."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    d.rounded_rectangle((cx - 13*SS, cy - 122*SS, cx + 13*SS, cy - 16*SS),
                        radius=13*SS, fill=(255, 255, 255, 255))
    return finish(im)

def make_hour_hand_border():
    """Crisp black outer border of the chunky hour hand."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    d.rounded_rectangle((cx - 13*SS, cy - 122*SS, cx + 13*SS, cy - 16*SS),
                        radius=13*SS, outline=(*INK, 255), width=int(2.6*SS))
    return finish(im)

def make_minute_hand():
    """Bold rounded black capsule minute hand with crisp white outer border."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    # White outer halo border so it stands out cleanly over the dark '6'
    d.rounded_rectangle((cx - 13.5*SS, cy - 186*SS, cx + 13.5*SS, cy - 16*SS),
                        radius=13.5*SS, fill=(255, 255, 255, 255))
    d.rounded_rectangle((cx - 10.5*SS, cy - 183*SS, cx + 10.5*SS, cy - 19*SS),
                        radius=10.5*SS, fill=(*INK, 255))
    return finish(im)

def make_second_hand_tip():
    """White+alpha needle second hand + collar (tinted crimson/accent in XML)."""
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    d.polygon([
        (cx - 2.6*SS, cy + 28*SS),
        (cx - 1.8*SS, cy - 202*SS),
        (cx + 1.8*SS, cy - 202*SS),
        (cx + 2.6*SS, cy + 28*SS),
    ], fill=(255, 255, 255, 255))
    d.ellipse((cx - 9*SS, cy - 9*SS, cx + 9*SS, cy + 9*SS), fill=(255, 255, 255, 255))
    return finish(im)

def make_second_hand_pin():
    im = ss_canvas()
    d = ImageDraw.Draw(im)
    cx, cy = CX * SS, CY * SS
    d.ellipse((cx - 4.8*SS, cy - 4.8*SS, cx + 4.8*SS, cy + 4.8*SS), fill=(*INK, 255))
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

bg = make_background()
bg.save(os.path.join(DRAWABLE_DIR, "dial_bg.png"))

h_fill = make_hour_hand_fill()
h_fill.save(os.path.join(DRAWABLE_DIR, "hand_hour_fill.png"))

h_border = make_hour_hand_border()
h_border.save(os.path.join(DRAWABLE_DIR, "hand_hour_border.png"))

m_hand = make_minute_hand()
m_hand.save(os.path.join(DRAWABLE_DIR, "hand_minute.png"))

s_tip = make_second_hand_tip()
s_tip.save(os.path.join(DRAWABLE_DIR, "hand_second_tip.png"))

s_pin = make_second_hand_pin()
s_pin.save(os.path.join(DRAWABLE_DIR, "hand_second_pin.png"))

# Render preview.png (10:35:10 matching the reference look!)
prev = bg.copy()
p_ss = ss_canvas()
pd = ImageDraw.Draw(p_ss)
# Sample live battery fill on bottom-left arc (~35%)
draw_pill_arc_track(pd, 198, 17, 251, 229, (*INK, 255), extra_w=0)
# Sample live steps fill on top-right arc (~42%)
draw_pill_arc_track(pd, 198, 17, 17, 41, (*INK, 255), extra_w=0)
prev.alpha_composite(finish(p_ss))

# Date numeral '24' in bottom-right circle
dp = ImageDraw.Draw(prev)
f_date = ImageFont.truetype(os.path.join(FONT_DIR, "roboto_black.ttf"), 38)
dp.text((348, 349), "24", font=f_date, fill=(*INK, 255), anchor="mm")

# Hands at ~10:34:10
hour_combined = tint(h_fill, CRIMSON)
hour_combined.alpha_composite(h_border)
prev.alpha_composite(hour_combined.rotate(43, resample=Image.Resampling.BICUBIC))  # ~10:34 -> 317° -> PIL CCW +43°
prev.alpha_composite(m_hand.rotate(156, resample=Image.Resampling.BICUBIC))       # ~34 min -> 204° -> PIL CCW +156°
prev.alpha_composite(tint(s_tip, SEC_RED).rotate(-62, resample=Image.Resampling.BICUBIC))
prev.alpha_composite(s_pin)

# Circular mask for clean preview
mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out_prev = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out_prev.paste(prev, (0, 0), mask)
out_prev.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicStreet assets and preview generated!")
