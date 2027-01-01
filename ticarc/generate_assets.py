import math
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT_DIR = os.path.join(os.path.dirname(__file__), "src", "main", "res", "drawable-nodpi")
FONT_DIR = os.path.join(os.path.dirname(__file__), "src", "main", "res", "font")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(FONT_DIR, exist_ok=True)

SIZE = 450
SS = 2  # supersampling factor
S = SIZE * SS
C = S // 2


def load_font(size_px, bold=False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size_px)
    return ImageFont.load_default()


def save_png(img, name):
    out = img.resize((SIZE, SIZE), Image.LANCZOS) if img.size != (SIZE, SIZE) else img
    path = os.path.join(OUT_DIR, name)
    out.save(path, "PNG")
    print(f"saved {name} ({out.size[0]}x{out.size[1]})")


def draw_dial_bg():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    draw = ImageDraw.Draw(img)

    # Subtle radial matte charcoal gradient
    for r in range(C, 0, -2):
        t = r / C
        # Edge pure dark #080908, center slightly warmer #141614
        val = int(8 + 13 * (1 - t * t))
        draw.ellipse((C - r, C - r, C + r, C + r), fill=(val, val + 1, val, 255))

    # Very subtle inner bezel ring
    draw.ellipse((10, 10, S - 10, S - 10), outline=(42, 46, 42, 200), width=3)

    # 48 minor minute ticks (skip every 5th where tinted hour ticks go)
    r_outer = 212 * SS
    r_inner_min = 200 * SS
    for i in range(60):
        if i % 5 == 0:
            continue
        ang = math.radians(i * 6 - 90)
        x1 = C + math.cos(ang) * r_inner_min
        y1 = C + math.sin(ang) * r_inner_min
        x2 = C + math.cos(ang) * r_outer
        y2 = C + math.sin(ang) * r_outer
        draw.line((x1, y1, x2, y2), fill=(195, 200, 195, 210), width=2 * SS)

    # Even-hour numerals: 12, 2, 4, 8, 10 (no 6, space reserved for HR subdial & date)
    font_num = load_font(22 * SS, bold=False)
    r_num = 176 * SS
    numerals = [
        (12, 0, 0),
        (2, 60, -60),
        (4, 120, -120),
        (8, 240, 120),
        (10, 300, 60),
    ]
    for label, deg, rot in numerals:
        ang = math.radians(deg - 90)
        nx = C + math.cos(ang) * r_num
        ny = C + math.sin(ang) * r_num
        txt = str(label)
        tmp = Image.new("RGBA", (120 * SS, 60 * SS), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        bbox = td.textbbox((0, 0), txt, font=font_num)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        tx = (tmp.width - tw) / 2 - bbox[0]
        ty = (tmp.height - th) / 2 - bbox[1]
        td.text((tx, ty), txt, font=font_num, fill=(235, 238, 235, 240))
        rotated = tmp.rotate(rot, resample=Image.BICUBIC, expand=True)
        img.alpha_composite(rotated, (int(nx - rotated.width / 2), int(ny - rotated.height / 2)))

    # Bottom circular complication background pod (center x=225, y=306, r=46)
    pod_cx, pod_cy, pod_r = C, 306 * SS, 46 * SS
    draw.ellipse(
        (pod_cx - pod_r, pod_cy - pod_r, pod_cx + pod_r, pod_cy + pod_r),
        fill=(38, 40, 38, 245),
        outline=(54, 58, 54, 180),
        width=2,
    )

    return img


def draw_hour_ticks_mask():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    r_outer = 213 * SS
    r_inner = 194 * SS
    for i in range(0, 60, 5):
        ang = math.radians(i * 6 - 90)
        x1 = C + math.cos(ang) * r_inner
        y1 = C + math.sin(ang) * r_inner
        x2 = C + math.cos(ang) * r_outer
        y2 = C + math.sin(ang) * r_outer
        draw.line((x1, y1, x2, y2), fill=(255, 255, 255, 255), width=3 * SS)
    return img


def draw_arc_segment_mask(seg_idx, color=(255, 255, 255, 255), num_segs=8):
    """
    8 segments sweeping clockwise from 8 o'clock (150 deg in PIL) to 4 o'clock (30 deg in PIL),
    i.e., 150 -> 390 deg (total span 240 deg).
    Each segment gets 30 deg slot with ~2.6 deg gap.
    """
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    r_outer = 126 * SS
    r_inner = 104 * SS
    total_span = 240.0
    slot = total_span / num_segs
    gap = 2.8
    start_deg = 150.0 + seg_idx * slot + gap / 2.0
    end_deg = 150.0 + (seg_idx + 1) * slot - gap / 2.0

    steps = 40
    pts_outer = []
    pts_inner = []
    for k in range(steps + 1):
        t = k / steps
        ang = math.radians(start_deg + (end_deg - start_deg) * t)
        pts_outer.append((C + math.cos(ang) * r_outer, C + math.sin(ang) * r_outer))
        pts_inner.append((C + math.cos(ang) * r_inner, C + math.sin(ang) * r_inner))
    poly = pts_outer + list(reversed(pts_inner))
    draw.polygon(poly, fill=color)
    return img


def draw_shoe_icon():
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Sleek tilted running shoe silhouette (matches reference orientation)
    # Body
    shoe_pts = [
        (26, 56), (48, 42), (62, 54), (96, 68), (104, 78), (96, 88), (28, 66), (22, 60)
    ]
    d.polygon(shoe_pts, fill=(255, 255, 255, 255))
    # Sole line
    d.line((26, 72, 98, 94), fill=(255, 255, 255, 255), width=7)
    out = img.resize((64, 64), Image.LANCZOS)
    return out


def draw_heart_icon():
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((20, 26, 66, 72), fill=(255, 255, 255, 255))
    d.ellipse((62, 26, 108, 72), fill=(255, 255, 255, 255))
    d.polygon([(23, 56), (105, 56), (64, 106)], fill=(255, 255, 255, 255))
    return img.resize((64, 64), Image.LANCZOS)


def draw_hour_hand():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # Soft drop shadow
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    w = 13 * SS
    top = C - 108 * SS
    bot = C + 12 * SS
    sd.rounded_rectangle((C - w // 2 + 2, top + 3, C + w // 2 + 2, bot + 3), radius=w // 2, fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    img.alpha_composite(sh)

    d = ImageDraw.Draw(img)
    d.rounded_rectangle((C - w // 2, top, C + w // 2, bot), radius=w // 2, fill=(246, 248, 246, 255))
    return img


def draw_minute_hand():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    w = 11 * SS
    top = C - 168 * SS
    bot = C + 14 * SS
    sd.rounded_rectangle((C - w // 2 + 2, top + 3, C + w // 2 + 2, bot + 3), radius=w // 2, fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    img.alpha_composite(sh)

    d = ImageDraw.Draw(img)
    d.rounded_rectangle((C - w // 2, top, C + w // 2, bot), radius=w // 2, fill=(248, 250, 248, 255))
    return img


def draw_minute_hand_accent():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = 5 * SS
    top = C - 162 * SS
    bot = C - 114 * SS
    d.rounded_rectangle((C - w // 2, top, C + w // 2, bot), radius=w // 2, fill=(255, 255, 255, 255))
    return img


def draw_second_hand():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = 3 * SS
    d.line((C, C + 32 * SS, C, C - 172 * SS), fill=(255, 255, 255, 255), width=w)
    # Center boss ring
    r = 7 * SS
    d.ellipse((C - r, C - r, C + r, C + r), fill=(255, 255, 255, 255))
    return img


def draw_curved_text(canvas, text_parts, radius, center_angle_deg=90, font=None):
    """
    Draw curved text along the bottom arc of the dial (counter-clockwise visual reading left-to-right).
    text_parts: list of (string, rgba_color)
    """
    full = "".join(t for t, _ in text_parts)
    colors = []
    for t, col in text_parts:
        colors.extend([col] * len(t))

    # Measure total angular width
    char_adv = []
    tmp = ImageDraw.Draw(canvas)
    for ch in full:
        bb = tmp.textbbox((0, 0), ch, font=font)
        w = max(bb[2] - bb[0], 6 * SS) + 3.2 * SS
        char_adv.append(w)

    total_arc = sum(char_adv)
    total_deg = math.degrees(total_arc / radius)
    # At bottom of circle (90 deg in screen coords: x = C + r cos a, y = C + r sin a),
    # left-to-right reading goes from larger angle to smaller angle!
    cur_arc = -total_arc / 2.0

    ascent, descent = font.getmetrics()
    for ch, adv, col in zip(full, char_adv, colors):
        mid_arc = cur_arc + adv / 2.0
        cur_arc += adv
        ang_deg = center_angle_deg - math.degrees(mid_arc / radius)
        ang = math.radians(ang_deg)
        x = C + math.cos(ang) * radius
        y = C + math.sin(ang) * radius

        glyph = Image.new("RGBA", (60 * SS, 60 * SS), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glyph)
        bb = gd.textbbox((0, 0), ch, font=font)
        gw = bb[2] - bb[0]
        baseline_y = glyph.height / 2 + ascent * 0.36
        gd.text(((glyph.width - gw) / 2 - bb[0], baseline_y - ascent), ch, font=font, fill=col)

        # Rotate glyph tangent to bottom curve
        rot_deg = 90 - ang_deg
        rot = glyph.rotate(rot_deg, resample=Image.BICUBIC, expand=True)
        canvas.alpha_composite(rot, (int(x - rot.width / 2), int(y - rot.height / 2)))


def tint_image(img, rgb):
    r, g, b = rgb
    px = img.split()
    alpha = px[3]
    solid = Image.new("RGBA", img.size, (r, g, b, 255))
    solid.putalpha(alpha)
    return solid


def build_preview(bg, ticks_mask, track, segs, shoe, heart, hand_h, hand_m, hand_ma, hand_s):
    accent = (120, 214, 34)      # #78D622 lime green
    accent_soft = (181, 236, 124) # #B5EC7C light lime

    canvas = bg.copy()
    canvas.alpha_composite(tint_image(ticks_mask, accent))
    canvas.alpha_composite(track)

    # Light all 8 segments (or 7 for dynamic realism)
    for idx, seg in enumerate(segs):
        canvas.alpha_composite(tint_image(seg, accent))

    # Running shoe icon at bottom-left near start of arc
    shoe_lg = shoe.resize((26 * SS, 26 * SS), Image.LANCZOS)
    canvas.alpha_composite(tint_image(shoe_lg, accent), (126 * SS, 294 * SS))

    # Bottom complication pod contents (101 BPM + heart)
    heart_lg = heart.resize((18 * SS, 18 * SS), Image.LANCZOS)
    canvas.alpha_composite(tint_image(heart_lg, accent), (C - 9 * SS, 274 * SS))
    draw = ImageDraw.Draw(canvas)
    f_val = load_font(26 * SS, bold=True)
    f_lbl = load_font(12 * SS, bold=True)
    for txt, fy, fnt, col in [
        ("101", 306 * SS, f_val, (245, 248, 245, 255)),
        ("BPM", 328 * SS, f_lbl, (175, 182, 175, 255)),
    ]:
        bb = draw.textbbox((0, 0), txt, font=fnt)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        draw.text((C - tw / 2 - bb[0], fy - th / 2 - bb[1]), txt, font=fnt, fill=col)

    # Curved date at bottom: "SUNDAY, " white + "28" lime
    f_date = load_font(14 * SS, bold=False)
    draw_curved_text(
        canvas,
        [("DOMINGO, ", (230, 234, 230, 240)), ("28", (*accent_soft, 255))],
        radius=176 * SS,
        center_angle_deg=90,
        font=f_date,
    )

    # Analog hands at 12:22:45 (matches visual balance of reference)
    hh_rot = hand_h.rotate(-11, resample=Image.BICUBIC)
    mm_rot = hand_m.rotate(-134, resample=Image.BICUBIC)
    mma_rot = tint_image(hand_ma, accent_soft).rotate(-134, resample=Image.BICUBIC)
    ss_rot = tint_image(hand_s, accent_soft).rotate(-270, resample=Image.BICUBIC)

    canvas.alpha_composite(hh_rot)
    canvas.alpha_composite(mm_rot)
    canvas.alpha_composite(mma_rot)
    canvas.alpha_composite(ss_rot)

    # Tiny white & red center cap
    r_cap = 6 * SS
    r_dot = 2.6 * SS
    draw.ellipse((C - r_cap, C - r_cap, C + r_cap, C + r_cap), fill=(245, 245, 245, 255))
    draw.ellipse((C - r_dot, C - r_dot, C + r_dot, C + r_dot), fill=(235, 64, 52, 255))

    return canvas


def main():
    bg = draw_dial_bg()
    ticks_mask = draw_hour_ticks_mask()

    # Build combined dark track for all 8 segments
    track = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    segs = []
    for i in range(8):
        track.alpha_composite(draw_arc_segment_mask(i, color=(38, 44, 36, 230)))
        seg = draw_arc_segment_mask(i, color=(255, 255, 255, 255))
        segs.append(seg)

    shoe = draw_shoe_icon()
    heart = draw_heart_icon()
    hand_h = draw_hour_hand()
    hand_m = draw_minute_hand()
    hand_ma = draw_minute_hand_accent()
    hand_s = draw_second_hand()

    save_png(bg, "bg_dial.png")
    save_png(ticks_mask, "ticks_hour.png")
    save_png(track, "arc_track.png")
    for i, seg in enumerate(segs):
        save_png(seg, f"seg_{i}.png")
    shoe.save(os.path.join(OUT_DIR, "ic_shoe.png"), "PNG")
    heart.save(os.path.join(OUT_DIR, "ic_heart.png"), "PNG")
    save_png(hand_h, "hand_hour.png")
    save_png(hand_m, "hand_min.png")
    save_png(hand_ma, "hand_min_accent.png")
    save_png(hand_s, "hand_sec.png")

    preview = build_preview(bg, ticks_mask, track, segs, shoe, heart, hand_h, hand_m, hand_ma, hand_s)
    save_png(preview, "preview.png")
    print("All TicArc assets generated successfully!")


if __name__ == "__main__":
    main()
