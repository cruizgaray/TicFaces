import math
import os
import shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticnavy\src\main"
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
SS = 2
S = SIZE * SS
C = S // 2

# Default NAUTIC / NAVY palette (classic navy, crisp white, heritage crimson red)
C_BG = (0x09, 0x1B, 0x36)       # themeColor.3 deep navy
C_HH = (0xFF, 0xFF, 0xFF)       # themeColor.0 crisp white HH
C_MM = (0xE0, 0x1E, 0x2E)       # themeColor.1 heritage crimson red MM
C_ACC = (0xB8, 0xCB, 0xE6)      # themeColor.2 cool silver-blue ss/date/comps

FONT_BOLD = os.path.join(FONT_DIR, "barlow_condensed_bold.ttf")


def make_bg_overlay():
    """Subtle vignette, nautical horizontal racing stripe (red + crisp white pinstripes), and 60 fine minute ticks."""
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Subtle radial sheen from center
    glow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    px = glow.load()
    for y in range(SIZE):
        for x in range(SIZE):
            dist = math.hypot(x - 225, y - 225) / 225.0
            if dist < 1.0:
                a = int(38 * (1.0 - dist * dist))
                px[x, y] = (180, 205, 240, a)
            else:
                a = int(min(90, 90 * (dist - 1.0)))
                px[x, y] = (0, 0, 0, a)
    img.alpha_composite(glow.resize((S, S), Image.Resampling.BILINEAR))

    # Crisp nautical horizontal band across the center (y=213..237)
    # Dark backing edge -> white pinstripe -> bold crimson bar -> white pinstripe
    d.rectangle((0, 211 * SS, S, 239 * SS), fill=(0, 0, 0, 95))
    d.rectangle((0, 214 * SS, S, 218 * SS), fill=(255, 255, 255, 235))
    d.rectangle((0, 218 * SS, S, 232 * SS), fill=(0xD9, 0x1E, 0x2E, 255))
    d.rectangle((0, 232 * SS, S, 236 * SS), fill=(255, 255, 255, 235))

    # Subtle recessed ring just inside bezel
    d.ellipse((12 * SS, 12 * SS, S - 12 * SS, S - 12 * SS), outline=(255, 255, 255, 38), width=2)

    # 60 delicate minute ticks around perimeter
    r_out = 216 * SS
    for i in range(60):
        ang = math.radians(i * 6 - 90)
        is_hr = (i % 5 == 0)
        r_in = (203 if is_hr else 209) * SS
        x1 = C + math.cos(ang) * r_in
        y1 = C + math.sin(ang) * r_in
        x2 = C + math.cos(ang) * r_out
        y2 = C + math.sin(ang) * r_out
        col = (255, 255, 255, 215 if is_hr else 110)
        d.line((x1, y1, x2, y2), fill=col, width=(3 if is_hr else 2) * SS // 2)

    return img.resize((SIZE, SIZE), Image.Resampling.LANCZOS)


def draw_3d_text(canvas, pos, text, font, face_rgb, extrude=7, cast_up=0):
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    cx, cy = pos

    # Soft cast drop shadow
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.text((cx + extrude * 0.9, cy + extrude * 1.1), text, font=font, fill=(0, 0, 0, 200), anchor="mm")
    if cast_up > 0:
        sd.text((cx, cy - cast_up), text, font=font, fill=(0, 0, 0, 150), anchor="mm")
    sh = sh.filter(ImageFilter.GaussianBlur(4.5))
    layer.alpha_composite(sh)

    ld = ImageDraw.Draw(layer)
    # 3D side extrusion bevel steps
    for step in range(extrude, 0, -1):
        t = 1.0 - (step / (extrude + 1.0))
        sr = int(face_rgb[0] * (0.14 + 0.30 * t))
        sg = int(face_rgb[1] * (0.14 + 0.30 * t))
        sb = int(face_rgb[2] * (0.18 + 0.32 * t))
        ld.text((cx + step, cy + step), text, font=font, fill=(sr, sg, sb, 255), anchor="mm")

    # Specular top-left highlight rim
    ld.text((cx - 1.3, cy - 1.3), text, font=font, fill=(255, 255, 255, 135), anchor="mm")
    # Crisp main front face
    ld.text((cx, cy), text, font=font, fill=(*face_rgb, 255), anchor="mm")

    canvas.alpha_composite(layer)


def main():
    bg_overlay = make_bg_overlay()
    bg_overlay.save(os.path.join(DRAWABLE_DIR, "bg_nautic.png"))

    # Render faithful 3D preview.png
    prev = Image.new("RGBA", (SIZE, SIZE), (*C_BG, 255))
    prev.alpha_composite(bg_overlay)

    f_big = ImageFont.truetype(FONT_BOLD, 174)
    f_sec = ImageFont.truetype(FONT_BOLD, 44)
    f_date = ImageFont.truetype(FONT_BOLD, 22)
    f_comp = ImageFont.truetype(FONT_BOLD, 22)

    # Top date centered inside ticks
    dp = ImageDraw.Draw(prev)
    dp.text((225, 44), "VIE 01 ENE", font=f_date, fill=(*C_ACC, 245), anchor="mm")

    # Left & Right clean circular/pill complication pods over the nautical band
    for cx_pod in (72, 378):
        dp.rounded_rectangle(
            (cx_pod - 44, 200, cx_pod + 44, 250),
            radius=25,
            fill=(7, 20, 42, 235),
            outline=(255, 255, 255, 165),
            width=2,
        )
    dp.text((72, 225), "86%", font=f_comp, fill=(*C_HH, 245), anchor="mm")
    dp.text((378, 225), "6.4k", font=f_comp, fill=(*C_HH, 245), anchor="mm")

    # Giant 3D stacked HH / MM + bottom centered ss
    draw_3d_text(prev, (225, 134), "10", f_big, C_HH, extrude=7, cast_up=0)
    draw_3d_text(prev, (225, 294), "12", f_big, C_MM, extrude=8, cast_up=4)
    draw_3d_text(prev, (225, 386), "45", f_sec, C_ACC, extrude=4, cast_up=2)

    # Circular mask
    mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
    ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
    mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    out.paste(prev, (0, 0), mask)
    out.save(os.path.join(DRAWABLE_DIR, "preview.png"))

    print("TicNavy assets & 3D preview generated!")


if __name__ == "__main__":
    main()
