import os
import shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE_DIR = r"g:\Mi unidad\Ticwatch\TicFaces\ticbig2\src\main"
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

SIZE = 450
SS = 4

# Default coordinated LAVENDER theme
BG = (0x36, 0x45, 0x9A)          # themeColor.3 rich royal lavender-indigo
C_WHITE = (0xFF, 0xFF, 0xFF)     # themeColor.0 H2 bright white
C_MIN = (0xC6, 0xF2, 0xFF)       # themeColor.1 ice-cyan minutes
C_SEC = (0xA4, 0xB4, 0xF8)       # themeColor.2 soft lavender seconds/H1/day/battery

FONT_BOLD = os.path.join(FONT_DIR, "barlow_condensed_bold.ttf")


def make_exact_box_glyph(text, font_path, target_w_px, target_h_px, color_rgba):
    """Render bold condensed text and scale tightly to exact pixel bounding box (top & bottom flush!)."""
    f = ImageFont.truetype(font_path, 320 * SS)
    tmp = Image.new("RGBA", (700 * SS, 500 * SS), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((350 * SS, 250 * SS), text, font=f, fill=color_rgba, anchor="mm")
    bbox = tmp.getbbox()
    cropped = tmp.crop(bbox)
    return cropped.resize((int(target_w_px * SS), int(target_h_px * SS)), Image.Resampling.LANCZOS)


def tint(im, rgb, alpha_scale=1.0):
    r, g, b = rgb
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    src = im.load()
    dst = out.load()
    for y in range(im.height):
        for x in range(im.width):
            a = src[x, y][3]
            if a:
                dst[x, y] = (r, g, b, int(a * alpha_scale))
    return out


def make_battery_icon(size=18):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = 4
    w = int(1.5 * s)
    d.rounded_rectangle((2 * s, 5 * s, 14 * s, 13 * s), radius=1.8 * s, outline=(255, 255, 255, 235), width=w)
    d.rectangle((14 * s, 7 * s, 16 * s, 11 * s), fill=(255, 255, 255, 235))
    d.rounded_rectangle((4 * s, 7 * s, 11.5 * s, 11 * s), radius=0.8 * s, fill=(255, 255, 255, 235))
    return im.resize((size, size), Image.Resampling.LANCZOS)


# 1. Generate 10 pixel-exact bbox-cropped WHITE+ALPHA digit sprites (d_0.png .. d_9.png)
for val in range(10):
    g = make_exact_box_glyph(str(val), FONT_BOLD, 80, 300, (255, 255, 255, 255))
    g = g.resize((80, 300), Image.Resampling.LANCZOS)
    g.save(os.path.join(DRAWABLE_DIR, f"d_{val}.png"))

bat_ic = make_battery_icon(18)
bat_ic.save(os.path.join(DRAWABLE_DIR, "ic_bat_horiz.png"))

# 2. Render 3D watchface.xml (reuses d_0..d_9 sprites for crisp multi-layer 3D extrusion + rim highlight)
def digit_slot_xml(label, x, y, w, h, expr_template, max_val, tint_ref, face_alpha, extrude_layers):
    """
    extrude_layers: list of (dx, dy, color_hex, alpha_int) drawn behind the face (and rim highlight)
    """
    lines = [f"        <!-- {label} (x={x}, y={y}, {w}x{h}) 3D -->"]
    # Draw each extrusion layer behind face
    for dx, dy, col, a_val in extrude_layers:
        for val in range(max_val + 1):
            cond = expr_template.format(v=val)
            lines.append(
                f'        <PartImage x="{x + dx}" y="{y + dy}" width="{w}" height="{h}" alpha="0" tintColor="{col}">\n'
                f'            <Transform target="alpha" value="({cond}) ? {a_val} : 0" />\n'
                f'            <Variant mode="AMBIENT" target="alpha" value="0" />\n'
                f'            <Image resource="d_{val}" />\n'
                f'        </PartImage>'
            )
    # Front face
    for val in range(max_val + 1):
        cond = expr_template.format(v=val)
        lines.append(
            f'        <PartImage x="{x}" y="{y}" width="{w}" height="{h}" alpha="0" tintColor="{tint_ref}">\n'
            f'            <Transform target="alpha" value="({cond}) ? {face_alpha} : 0" />\n'
            f'            <Variant mode="AMBIENT" target="alpha" value="0" />\n'
            f'            <Image resource="d_{val}" />\n'
            f'        </PartImage>'
        )
    return "\n".join(lines)


def write_watchface_xml():
    # Soft drop shadow + 2 deep extrusion bevel steps + subtle top-left white rim highlight
    ext_h1 = [
        (6, 7, "#FF000000", 110),
        (4, 4, "#FF0E1328", 130),
        (2, 2, "#FF1E2852", 145),
        (-1, -1, "#FFFFFFFF", 65),
    ]
    ext_h2 = [
        (6, 7, "#FF000000", 145),
        (4, 4, "#FF0E1328", 225),
        (2, 2, "#FF222D59", 235),
        (-1, -1, "#FFFFFFFF", 115),
    ]
    ext_sec = [
        (4, 5, "#FF000000", 135),
        (2, 3, "#FF111830", 215),
        (-1, -1, "#FFFFFFFF", 100),
    ]
    ext_min = [
        (5, 6, "#FF000000", 145),
        (3, 4, "#FF101830", 225),
        (1, 2, "#FF212E58", 230),
        (-1, -1, "#FFFFFFFF", 115),
    ]

    blocks = "\n\n".join([
        digit_slot_xml("H1", 82, 76, 66, 282, "(([HOUR_0_23] - ([HOUR_0_23] % 10)) / 10) == {v}", 2, "[CONFIGURATION.themeColor.2]", 175, ext_h1),
        digit_slot_xml("H2", 158, 76, 66, 282, "([HOUR_0_23] % 10) == {v}", 9, "[CONFIGURATION.themeColor.0]", 255, ext_h2),
        digit_slot_xml("S1", 244, 76, 60, 120, "(([SECOND] - ([SECOND] % 10)) / 10) == {v}", 5, "[CONFIGURATION.themeColor.2]", 235, ext_sec),
        digit_slot_xml("S2", 312, 76, 60, 120, "([SECOND] % 10) == {v}", 9, "[CONFIGURATION.themeColor.2]", 235, ext_sec),
        digit_slot_xml("M1", 244, 210, 60, 148, "(([MINUTE] - ([MINUTE] % 10)) / 10) == {v}", 5, "[CONFIGURATION.themeColor.1]", 255, ext_min),
        digit_slot_xml("M2", 312, 210, 60, 148, "([MINUTE] % 10) == {v}", 9, "[CONFIGURATION.themeColor.1]", 255, ext_min),
    ])

    xml = f'''<?xml version="1.0" encoding="utf-8"?>
<WatchFace width="450" height="450" clipShape="CIRCLE">
    <Metadata key="CLOCK_TYPE" value="DIGITAL" />
    <Metadata key="PREVIEW_TIME" value="09:28:00" />

    <UserConfigurations>
        <ColorConfiguration id="themeColor" displayName="theme_color_label" defaultValue="lavender">
            <!-- 0: H2 bright white | 1: minutes vibrant accent | 2: H1/seconds/day/battery tonal | 3: coordinated dial bg -->
            <ColorOption id="lavender" displayName="color_lavender" colors="#FFFFFFFF #FFC6F2FF #FFA4B4F8 #FF36459A" />
            <ColorOption id="green" displayName="color_green" colors="#FFECFDF5 #FF5EEAD4 #FF34D399 #FF0D3127" />
            <ColorOption id="sandstone" displayName="color_sandstone" colors="#FFF5ECE0 #FFD6C0A2 #FFB09574 #FF3B2E22" />
            <ColorOption id="volt" displayName="color_volt" colors="#FFFFFFFF #FFD4FF26 #FF9AA692 #FF162112" />
            <ColorOption id="coral" displayName="color_coral" colors="#FFFFFFFF #FFFF9DB8 #FFE0829D #FF3D1A26" />
            <ColorOption id="cyan" displayName="color_cyan" colors="#FFF0FAFF #FF7CE8FF #FF63B8D4 #FF0E2B3D" />
        </ColorConfiguration>
    </UserConfigurations>

    <Scene backgroundColor="[CONFIGURATION.themeColor.3]">
        <!-- Fondo negro AMOLED puro en modo Ambiente (AOD) -->
        <PartDraw x="0" y="0" width="450" height="450" alpha="0">
            <Variant mode="AMBIENT" target="alpha" value="255" />
            <Rectangle x="0" y="0" width="450" height="450">
                <Fill color="#FF000000" />
            </Rectangle>
        </PartDraw>

        <!-- Día de la semana COMPLETO + número de día centrado arriba (ej. LUNES 28) -->
        <PartText x="75" y="28" width="300" height="32" alpha="245">
            <Variant mode="AMBIENT" target="alpha" value="120" />
            <Text align="CENTER">
                <Font family="barlow_condensed_bold" size="24" weight="BOLD" color="[CONFIGURATION.themeColor.2]">
                    <Upper>
                        <Template>%s %s<Parameter expression="[DAY_OF_WEEK_F]" /><Parameter expression="[DAY]" /></Template>
                    </Upper>
                </Font>
            </Text>
        </PartText>

{blocks}

        <!-- Hora digital limpia solo para modo AOD (ahorro AMOLED) -->
        <DigitalClock x="45" y="138" width="360" height="174" alpha="0">
            <Variant mode="AMBIENT" target="alpha" value="160" />
            <TimeText format="hh:mm" hourFormat="SYNC_TO_DEVICE" align="CENTER" x="0" y="0" width="360" height="174">
                <Font family="barlow_condensed_bold" size="148" weight="BOLD" color="[CONFIGURATION.themeColor.0]" />
            </TimeText>
        </DigitalClock>

        <!-- Complicación inferior centrada (icono dinámico según la app/dato elegido!) -->
        <ComplicationSlot slotId="1" name="comp_bottom" displayName="comp_bottom"
            x="145" y="376" width="160" height="36"
            supportedTypes="SHORT_TEXT RANGED_VALUE MONOCHROMATIC_IMAGE SMALL_IMAGE EMPTY">
            <BoundingRoundBox x="0" y="0" width="160" height="36" cornerRadius="10" />
            <DefaultProviderPolicy defaultSystemProvider="WATCH_BATTERY" defaultSystemProviderType="SHORT_TEXT" />
            <Complication type="SHORT_TEXT">
                <PartText x="0" y="4" width="160" height="28" alpha="240">
                    <Variant mode="AMBIENT" target="alpha" value="120" />
                    <Text align="CENTER" ellipsis="TRUE" maxLines="1">
                        <Font family="barlow_condensed_bold" size="20" weight="BOLD" color="[CONFIGURATION.themeColor.2]">
                            <Template>%s<Parameter expression="[COMPLICATION.TEXT]" /></Template>
                        </Font>
                    </Text>
                </PartText>
            </Complication>
            <Complication type="RANGED_VALUE">
                <PartText x="0" y="4" width="160" height="28" alpha="240">
                    <Variant mode="AMBIENT" target="alpha" value="120" />
                    <Text align="CENTER" ellipsis="TRUE" maxLines="1">
                        <Font family="barlow_condensed_bold" size="20" weight="BOLD" color="[CONFIGURATION.themeColor.2]">
                            <Template>%s<Parameter expression="[COMPLICATION.TEXT]" /></Template>
                        </Font>
                    </Text>
                </PartText>
            </Complication>
            <Complication type="MONOCHROMATIC_IMAGE">
                <PartImage x="68" y="6" width="24" height="24" alpha="230" tintColor="[CONFIGURATION.themeColor.2]">
                    <Variant mode="AMBIENT" target="alpha" value="0" />
                    <Image resource="[COMPLICATION.MONOCHROMATIC_IMAGE]" />
                </PartImage>
            </Complication>
            <Complication type="SMALL_IMAGE">
                <PartImage x="68" y="6" width="24" height="24" alpha="230">
                    <Variant mode="AMBIENT" target="alpha" value="0" />
                    <Image resource="[COMPLICATION.SMALL_IMAGE]" />
                </PartImage>
            </Complication>
        </ComplicationSlot>
    </Scene>
</WatchFace>
'''
    with open(os.path.join(RAW_DIR, "watchface.xml"), "w", encoding="utf-8") as f:
        f.write(xml)
    print("Generated 3D watchface.xml")


write_watchface_xml()

# 3. Render 3D preview.png matching exact watchface.xml layers!
TOP_Y = 76
BOT_Y = 358
FULL_H = BOT_Y - TOP_Y  # 282 px exact

img = Image.new("RGBA", (SIZE, SIZE), (*BG, 255))


def place_digit_3d(val, x, y, w, h, rgb, alpha=1.0, extrude=5, shadow_alpha=0.58):
    sp = Image.open(os.path.join(DRAWABLE_DIR, f"d_{val}.png")).resize((w, h), Image.Resampling.LANCZOS)

    # Soft cast drop shadow
    sh = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    sh.alpha_composite(tint(sp, (0, 0, 0), shadow_alpha), (x + extrude + 1, y + extrude + 2))
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    img.alpha_composite(sh)

    # Solid 3D side extrusion steps
    for step in range(extrude, 0, -1):
        t = 1.0 - (step / (extrude + 1.0))
        sr = int(14 + (38 - 14) * t)
        sg = int(19 + (48 - 19) * t)
        sb = int(40 + (89 - 40) * t)
        img.alpha_composite(tint(sp, (sr, sg, sb), min(1.0, alpha * 0.96)), (x + step, y + step))

    # Crisp specular top-left rim highlight
    img.alpha_composite(tint(sp, (255, 255, 255), 0.45 * alpha), (x - 1, y - 1))
    # Main front face
    img.alpha_composite(tint(sp, rgb, alpha), (x, y))


# Hours (left block: y = 76..358, h = 282)
place_digit_3d(0, 82, TOP_Y, 66, FULL_H, C_SEC, 0.72, extrude=5, shadow_alpha=0.45)
place_digit_3d(9, 158, TOP_Y, 66, FULL_H, C_WHITE, 1.0, extrude=6, shadow_alpha=0.60)

# Seconds (right top: x = 244..372, y = 76..196, h = 120)
place_digit_3d(0, 244, TOP_Y, 60, 120, C_SEC, 0.92, extrude=4, shadow_alpha=0.52)
place_digit_3d(0, 312, TOP_Y, 60, 120, C_SEC, 0.92, extrude=4, shadow_alpha=0.52)

# Minutes (right bottom: x = 244..372, y = 210..358, h = 148)
place_digit_3d(2, 244, 210, 60, 148, C_MIN, 1.0, extrude=5, shadow_alpha=0.58)
place_digit_3d(8, 312, 210, 60, 148, C_MIN, 1.0, extrude=5, shadow_alpha=0.58)

# Full centered Day of Week + Day number above numbers
d = ImageDraw.Draw(img)
f_day = ImageFont.truetype(FONT_BOLD, 24)
d.text((225, 44), "LUNES 28", font=f_day, fill=(*C_SEC, 245), anchor="mm")

# Bottom battery icon + "80%"
img.alpha_composite(tint(bat_ic, C_SEC, 0.92), (194, 385))
f_bat = ImageFont.truetype(FONT_BOLD, 19)
d.text((218, 394), "80%", font=f_bat, fill=(*C_SEC, 240), anchor="lm")

# Circular mask
mask_ss = Image.new("L", (SIZE * 4, SIZE * 4), 0)
ImageDraw.Draw(mask_ss).ellipse((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), fill=255)
mask = mask_ss.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
out = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
out.paste(img, (0, 0), mask)
out.save(os.path.join(DRAWABLE_DIR, "preview.png"))

print("TicBig2 v1.3.0 3D sprites, watchface.xml & preview generated!")
