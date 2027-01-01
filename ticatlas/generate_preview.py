import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticatlas\src\main"
DRAWABLE_DIR = os.path.join(BASE_DIR, "res", "drawable-nodpi")
SIZE = 450

# Default ATLAS palette
C_HOUR = (0xBA, 0xC4, 0xB2)   # themeColor.0
C_MAIN = (0xFF, 0xFF, 0xFF)   # themeColor.1
C_SEC = (0xD0, 0xD6, 0xCA)    # themeColor.2
C_BG_BOT = (0x54, 0x58, 0x52) # themeColor.3

FONT_BOLD = r"C:\Windows\Fonts\BarlowCondensed-Bold.ttf"
if not os.path.exists(FONT_BOLD):
    FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"

def draw_3d_text(canvas, pos, text, font, face_rgb, extrude=6, scale_y=1.0, anchor="mm"):
    tmp = Image.new("RGBA", (canvas.size[0], canvas.size[1]), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    cx, cy = pos

    def render_stretched(draw_text_rgb, alpha, ox, oy):
        g = Image.new("RGBA", (320, 260), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        gd.text((160, 130), text, font=font, fill=(*draw_text_rgb, alpha), anchor="mm")
        if abs(scale_y - 1.0) > 0.01:
            nh = int(260 * scale_y)
            g = g.resize((320, nh), Image.Resampling.LANCZOS)
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        px = int(cx - g.width / 2 + ox)
        py = int(cy - g.height / 2 + oy)
        layer.alpha_composite(g, (px, py))
        return layer

    # Soft cast drop shadow
    sh = render_stretched((0, 0, 0), 195, extrude * 0.9, extrude * 1.1)
    sh = sh.filter(ImageFilter.GaussianBlur(4.5))
    tmp.alpha_composite(sh)

    # Solid 3D side extrusion
    for step in range(extrude, 0, -1):
        t = 1.0 - (step / (extrude + 1.0))
        sr = int(20 + (56 - 20) * t)
        sg = int(24 + (62 - 24) * t)
        sb = int(20 + (54 - 20) * t)
        tmp.alpha_composite(render_stretched((sr, sg, sb), 245, step, step))

    # Top-left specular highlight rim
    tmp.alpha_composite(render_stretched((255, 255, 255), 130, -1.3, -1.3))
    # Main front face
    tmp.alpha_composite(render_stretched(face_rgb, 255, 0, 0))

    canvas.alpha_composite(tmp)

def main():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)

    # Bottom dynamic topographic half
    d.rectangle((0, 224, 450, 450), fill=(*C_BG_BOT, 255))
    topo = Image.open(os.path.join(DRAWABLE_DIR, "atlas_topo_lines.png")).convert("RGBA")
    img.alpha_composite(topo)

    f_big = ImageFont.truetype(FONT_BOLD, 178)
    f_sec = ImageFont.truetype(FONT_BOLD, 62)
    f_date = ImageFont.truetype(FONT_BOLD, 28)
    f_date_num = ImageFont.truetype(FONT_BOLD, 30)
    f_date_m = ImageFont.truetype(FONT_BOLD, 26)
    f_ampm = ImageFont.truetype(FONT_BOLD, 28)
    f_comp = ImageFont.truetype(FONT_BOLD, 24)
    f_steps = ImageFont.truetype(FONT_BOLD, 22)

    # 3D big numerals
    draw_3d_text(img, (225, 118), "10", f_big, C_HOUR, extrude=7, scale_y=1.08)
    draw_3d_text(img, (225, 330), "09", f_big, C_MAIN, extrude=7, scale_y=1.06)
    draw_3d_text(img, (358, 272), "25", f_sec, C_MAIN, extrude=4, scale_y=1.0)

    # Stacked date (right top)
    d = ImageDraw.Draw(img)
    d.text((334, 88), "VIE", font=f_date, fill=(*C_MAIN, 255), anchor="lm")
    d.text((334, 124), "25", font=f_date_num, fill=(*C_MAIN, 255), anchor="lm")
    d.text((334, 158), "MAY", font=f_date_m, fill=(*C_SEC, 255), anchor="lm")

    # Left top complication sample (steps)
    d.text((76, 120), "12580", font=f_steps, fill=(*C_MAIN, 255), anchor="mm")

    # Battery tactical circle crossing horizon
    d.ellipse((26, 180, 114, 268), fill=(0, 0, 0, 255), outline=(*C_SEC, 255), width=2)
    d.text((70, 224), "86", font=f_comp, fill=(*C_MAIN, 255), anchor="mm")

    # AM/PM indicator
    d.text((87, 321), "AM", font=f_ampm, fill=(*C_MAIN, 235), anchor="mm")

    # Circular mask
    mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
    ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
    mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    out.save(os.path.join(DRAWABLE_DIR, "preview.png"))
    print("TicAtlas 3D preview.png generated!")

if __name__ == "__main__":
    main()
