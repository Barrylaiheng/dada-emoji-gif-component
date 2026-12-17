import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


OUTPUT_SIZE = 240
SUPERSAMPLE = 4
SOURCE_SIZE = 500

ORANGE = "#FF8C43"
WHITE = "#FFFFFF"
BLACK = "#000000"
RED = "#FF3D8C"
BLUSH = "#FF6B6B"
FRIED = "#D99A2E"
FRIED_EDGE = "#B9822C"

# 所有坐标均来自原始 500×500 图标，所有表情共用这些固定锚点。
LEFT_PUPIL_CENTER = (189.5, 249.5)
RIGHT_EYE_CENTER = (362.5, 249.5)
LEFT_PUPIL_RADIUS = 47
RIGHT_WHITE_RADIUS = 58
RIGHT_PUPIL_RADIUS = 28

EMOTIONS = [
    "neutral",
    "happy",
    "laughing",
    "funny",
    "loving",
    "confident",
    "cool",
    "kissy",
    "delicious",
    "relaxed",
    "sleepy",
    "winking",
    "silly",
    "angry",
    "sad",
    "crying",
    "embarrassed",
    "surprised",
    "shocked",
    "thinking",
    "confused",
]

CHINESE_NAMES = {
    "neutral": "中性",
    "happy": "开心",
    "laughing": "大笑",
    "funny": "俏皮",
    "loving": "喜爱",
    "confident": "自信",
    "cool": "酷",
    "kissy": "亲亲",
    "delicious": "美味",
    "relaxed": "放松",
    "sleepy": "困倦",
    "winking": "眨眼",
    "silly": "搞怪",
    "angry": "生气",
    "sad": "难过",
    "crying": "哭泣",
    "embarrassed": "害羞",
    "surprised": "惊讶",
    "shocked": "震惊",
    "thinking": "思考",
    "confused": "困惑",
}


class DadaCanvas:
    def __init__(self):
        self.scale = OUTPUT_SIZE * SUPERSAMPLE / SOURCE_SIZE
        size = OUTPUT_SIZE * SUPERSAMPLE
        self.image = Image.new("RGB", (size, size), ORANGE)
        self.draw = ImageDraw.Draw(self.image)
        self.eye_state = {
            side: {
                "blink": 0.0,
                "dx": 0.0,
                "dy": 0.0,
                "angle": 0.0,
                "x_scale": 1.0,
                "y_scale": 1.0,
            }
            for side in ("left", "right")
        }

    def point(self, x, y):
        return (round(x * self.scale), round(y * self.scale))

    def ellipse(self, center, rx, ry=None, color=BLACK):
        if ry is None:
            ry = rx
        x, y = center
        self.draw.ellipse(
            [self.point(x - rx, y - ry), self.point(x + rx, y + ry)], fill=color
        )

    def rectangle(self, box, color=ORANGE):
        self.draw.rectangle(
            [self.point(box[0], box[1]), self.point(box[2], box[3])], fill=color
        )

    def polygon(self, points, color=WHITE):
        self.draw.polygon([self.point(x, y) for x, y in points], fill=color)

    def line(self, points, color=WHITE, width=10):
        self.draw.line(
            [self.point(x, y) for x, y in points],
            fill=color,
            width=max(1, round(width * self.scale)),
            joint="curve",
        )

    def quadratic(self, p0, p1, p2, steps=16):
        points = []
        for i in range(steps + 1):
            t = i / steps
            u = 1 - t
            points.append(
                (
                    u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
                    u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1],
                )
            )
        return points

    def cubic(self, p0, p1, p2, p3, steps=48):
        points = []
        for i in range(steps + 1):
            t = i / steps
            u = 1 - t
            points.append(
                (
                    u**3 * p0[0]
                    + 3 * u * u * t * p1[0]
                    + 3 * u * t * t * p2[0]
                    + t**3 * p3[0],
                    u**3 * p0[1]
                    + 3 * u * u * t * p1[1]
                    + 3 * u * t * t * p2[1]
                    + t**3 * p3[1],
                )
            )
        return points

    def finish(self):
        return self.image.resize((OUTPUT_SIZE, OUTPUT_SIZE), Image.Resampling.LANCZOS)


def draw_left_white(c, y_scale=1.0):
    start = (105, 146)
    outline = [start]
    outline += c.quadratic(start, (95, 146), (95, 156), steps=12)[1:]
    outline.append((95, 336))
    outline += c.quadratic((95, 336), (95, 346), (105, 346), steps=12)[1:]
    outline.append((194, 346))
    outline += c.cubic((194, 346), (241, 346), (283, 305), (283, 246))[1:]
    outline += c.cubic((283, 246), (283, 187), (241, 146), (194, 146))[1:]
    outline = [(x, 246 + (y - 246) * y_scale) for x, y in outline]
    c.polygon(outline, WHITE)


def draw_heart(c, center, radius, color=WHITE):
    cx, cy = center
    points = []
    for i in range(100):
        t = 2 * math.pi * i / 100
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        points.append((cx + x * radius / 17, cy - y * radius / 17))
    c.polygon(points, color)


def draw_drumstick(c, center, radius, angle=0):
    cx, cy = center
    theta = math.radians(angle)
    cos_a, sin_a = math.cos(theta), math.sin(theta)

    def world(x, y):
        return (cx + x * cos_a - y * sin_a, cy + x * sin_a + y * cos_a)

    bone_start = (0.18 * radius, 0.18 * radius)
    bone_end = (0.68 * radius, 0.68 * radius)
    knobs = ((0.74 * radius, 0.58 * radius), (0.58 * radius, 0.74 * radius))

    # 鸡腿肉不描边，白色骨头使用黑色外轮廓。
    draw_pill(c, world(*bone_start), world(*bone_end), 0.26 * radius, BLACK)
    for knob in knobs:
        c.ellipse(world(*knob), 0.21 * radius, color=BLACK)
    draw_pill(c, world(*bone_start), world(*bone_end), 0.12 * radius, WHITE)
    for knob in knobs:
        c.ellipse(world(*knob), 0.11 * radius, color=WHITE)

    meat_points = []
    inner_meat_points = []
    meat_angle = math.radians(45)
    cos_m, sin_m = math.cos(meat_angle), math.sin(meat_angle)
    meat_center = (-0.18 * radius, -0.18 * radius)
    for i in range(64):
        t = 2 * math.pi * i / 64
        crust = 1 + 0.022 * math.sin(5 * t) + 0.014 * math.sin(9 * t)
        x = 0.58 * radius * math.cos(t) * crust
        y = 0.78 * radius * math.sin(t) * crust
        local_x = meat_center[0] + x * cos_m - y * sin_m
        local_y = meat_center[1] + x * sin_m + y * cos_m
        meat_points.append(world(local_x, local_y))
        inner_meat_points.append(
            world(
                meat_center[0] + (local_x - meat_center[0]) * 0.90,
                meat_center[1] + (local_y - meat_center[1]) * 0.90,
            )
        )
    c.polygon(meat_points, FRIED_EDGE)
    c.polygon(inner_meat_points, FRIED)
    c.ellipse(world(-0.38 * radius, -0.38 * radius), 0.065 * radius, color=FRIED_EDGE)
    c.ellipse(world(-0.12 * radius, -0.48 * radius), 0.045 * radius, color=FRIED_EDGE)
    c.ellipse(world(-0.43 * radius, -0.08 * radius), 0.04 * radius, color=FRIED_EDGE)


def draw_pupil(c, center, radius, style="circle"):
    if style == "spiral":
        points = []
        for i in range(90):
            t = i / 89 * math.pi * 4.5
            r = radius * i / 89
            points.append((center[0] + math.cos(t) * r, center[1] + math.sin(t) * r))
        c.line(points, BLACK, max(5, radius * 0.18))
    else:
        c.ellipse(center, radius, color=BLACK)


def draw_open_eyes(
    c,
    left_offset=(0, 0),
    right_offset=(0, 0),
    left_radius=LEFT_PUPIL_RADIUS,
    right_radius=RIGHT_PUPIL_RADIUS,
    left_style="circle",
    right_style="circle",
    left_y_scale=1.0,
    right_y_scale=1.0,
):
    draw_left_white(c, left_y_scale)
    c.ellipse(
        RIGHT_EYE_CENTER,
        RIGHT_WHITE_RADIUS,
        RIGHT_WHITE_RADIUS * right_y_scale,
        color=WHITE,
    )
    left_center = tuple(a + b for a, b in zip(LEFT_PUPIL_CENTER, left_offset))
    right_center = tuple(a + b for a, b in zip(RIGHT_EYE_CENTER, right_offset))
    draw_pupil(c, left_center, left_radius, left_style)
    draw_pupil(c, right_center, right_radius, right_style)


def draw_pill(c, start, end, width, color=WHITE):
    c.line([start, end], color, width)
    radius = width / 2
    c.ellipse(start, radius, color=color)
    c.ellipse(end, radius, color=color)


def draw_sunglasses_lenses(c):
    left = [(104, 208), (260, 208)]
    left += c.quadratic((260, 208), (282, 208), (286, 230), steps=12)[1:]
    left += c.cubic((286, 230), (283, 270), (267, 290), (239, 300), steps=20)[1:]
    left += c.quadratic((239, 300), (185, 310), (137, 299), steps=20)[1:]
    left += c.cubic((137, 299), (105, 292), (93, 267), (91, 235), steps=20)[1:]
    left += c.quadratic((91, 235), (89, 214), (104, 208), steps=12)[1:]
    c.polygon(left, BLACK)

    right = [(320, 210), (405, 210)]
    right += c.quadratic((405, 210), (424, 210), (426, 230), steps=12)[1:]
    right += c.cubic((426, 230), (424, 267), (410, 288), (388, 296), steps=20)[1:]
    right += c.quadratic((388, 296), (353, 302), (326, 290), steps=20)[1:]
    right += c.cubic((326, 290), (307, 280), (302, 254), (304, 230), steps=20)[1:]
    right += c.quadratic((304, 230), (306, 212), (320, 210), steps=12)[1:]
    c.polygon(right, BLACK)

    c.line([(126, 228), (155, 216)], WHITE, 8)
    c.line([(329, 228), (349, 217)], WHITE, 7)


def draw_arc_eye(c, side, direction="up"):
    if side == "left":
        start, end, width = (122, 250), (257, 250), 16
        control_y = 185 if direction == "up" else 310
    else:
        start, end, width = (323, 250), (402, 250), 12
        control_y = 215 if direction == "up" else 282
    control = ((start[0] + end[0]) / 2, control_y)
    c.line(c.quadratic(start, control, end), WHITE, width)


def draw_soft_squint(c):
    left_start, left_control, left_end = (122, 250), (190, 272), (257, 260)
    right_start, right_control, right_end = (323, 260), (362.5, 270), (402, 250)
    c.line(c.quadratic(left_start, left_control, left_end), WHITE, 20)
    c.line(c.quadratic(right_start, right_control, right_end), WHITE, 16)
    c.ellipse(left_start, 10, color=WHITE)
    c.ellipse(left_end, 10, color=WHITE)
    c.ellipse(right_start, 8, color=WHITE)
    c.ellipse(right_end, 8, color=WHITE)


def draw_tear(c, x, y, size=24, color=WHITE, angle=0):
    radians = math.radians(angle)
    cos_a, sin_a = math.cos(radians), math.sin(radians)

    def rotate(point):
        px, py = point
        return (x + px * cos_a - py * sin_a, y + px * sin_a + py * cos_a)

    c.polygon(
        [rotate(point) for point in ((0, -size), (-size * 0.55, size * 0.25), (size * 0.55, size * 0.25))],
        color,
    )
    bulb_center = rotate((0, size * 0.25))
    c.ellipse(bulb_center, size * 0.55, color=color)


def draw_headphones(c, slide_y=0):
    left = c.cubic((69, 240 + slide_y), (69, 120 + slide_y), (150, 72 + slide_y), (257.5, 72 + slide_y))
    right = c.cubic((257.5, 72 + slide_y), (365, 72 + slide_y), (446, 120 + slide_y), (446, 240 + slide_y))
    c.line(left + right[1:], BLACK, 24)
    c.ellipse((69, 240 + slide_y), 12, color=BLACK)
    c.ellipse((446, 240 + slide_y), 12, color=BLACK)
    draw_pill(c, (69, 225 + slide_y), (69, 285 + slide_y), 36, BLACK)
    draw_pill(c, (446, 225 + slide_y), (446, 285 + slide_y), 36, BLACK)


def draw_music_note(c, center, size=1.0):
    cx, cy = center
    c.ellipse((cx, cy), 10 * size, 8 * size, color=WHITE)
    draw_pill(c, (cx + 8 * size, cy), (cx + 8 * size, cy - 34 * size), 7 * size, WHITE)
    c.line(
        c.quadratic(
            (cx + 8 * size, cy - 34 * size),
            (cx + 25 * size, cy - 30 * size),
            (cx + 21 * size, cy - 18 * size),
        ),
        WHITE,
        7 * size,
    )


def draw_sparkle(c, center, radius=22, color=WHITE):
    cx, cy = center
    c.polygon(
        [(cx, cy - radius), (cx + radius * 0.22, cy - radius * 0.22),
         (cx + radius, cy), (cx + radius * 0.22, cy + radius * 0.22),
         (cx, cy + radius), (cx - radius * 0.22, cy + radius * 0.22),
         (cx - radius, cy), (cx - radius * 0.22, cy - radius * 0.22)],
        color,
    )


def render_emotion(name):
    c = DadaCanvas()

    if name == "neutral":
        draw_open_eyes(c)
    elif name == "happy":
        # Otto：眼睛纵向抬起，下眼睑向上托，而不是闭眼笑。
        draw_open_eyes(c, left_offset=(0, -2), right_offset=(0, 5), left_y_scale=1.15, right_y_scale=1.15)
        c.ellipse((190, 355), 105, 70, color=ORANGE)
        c.ellipse((362.5, 325), 68, 50, color=ORANGE)
    elif name == "laughing":
        draw_arc_eye(c, "left", "up")
        draw_arc_eye(c, "right", "up")
        draw_tear(c, 103, 215, 20)
        draw_tear(c, 420, 220, 16)
    elif name == "funny":
        # Otto：一只眼纵向睁大，另一只眼眯起，配一个小闪光。
        draw_left_white(c, 1.28)
        draw_pupil(c, LEFT_PUPIL_CENTER, LEFT_PUPIL_RADIUS)
        draw_pill(c, (318, 250), (405, 265), 30)
        draw_sparkle(c, (426, 178), 18)
    elif name == "loving":
        draw_heart(c, LEFT_PUPIL_CENTER, 76)
        draw_heart(c, RIGHT_EYE_CENTER, 48)
    elif name == "confident":
        draw_pill(c, (122, 250), (255, 255), 36)
        draw_pill(c, (323, 255), (402, 250), 29)
    elif name == "cool":
        draw_pill(c, (120, 250), (252, 250), 72)
        draw_pill(c, (320, 250), (405, 250), 58)
        c.line([(250, 240), (322, 240)], WHITE, 12)
        c.line([(122, 225), (91, 207)], WHITE, 9)
        c.line([(404, 225), (431, 207)], WHITE, 8)
    elif name == "kissy":
        draw_pill(c, (122, 250), (255, 255), 34)
        draw_pill(c, (323, 255), (402, 250), 27)
        draw_heart(c, (423, 315), 23)
    elif name == "delicious":
        draw_arc_eye(c, "left", "up")
        c.ellipse((190, 264), 10, color=WHITE)
        draw_pill(c, (320, 250), (405, 262), 30)
        c.ellipse((422, 300), 7, color=WHITE)
    elif name == "relaxed":
        draw_arc_eye(c, "left", "down")
        draw_arc_eye(c, "right", "down")
    elif name == "sleepy":
        draw_pill(c, (120, 255), (257, 265), 34)
        draw_pill(c, (322, 265), (403, 255), 27)
    elif name == "winking":
        draw_left_white(c)
        draw_pupil(c, LEFT_PUPIL_CENTER, LEFT_PUPIL_RADIUS)
        draw_pill(c, (320, 255), (404, 265), 29)
        draw_sparkle(c, (426, 178), 18)
    elif name == "confused":
        draw_open_eyes(c, left_style="spiral", right_style="spiral")
    elif name == "angry":
        draw_pill(c, (116, 225), (257, 267), 48)
        draw_pill(c, (316, 267), (407, 225), 37)
    elif name == "sad":
        # Otto 的悲伤关键帧是纵向睁大的“水汪汪眼睛”，不是怒眉或闭眼。
        draw_open_eyes(c, left_offset=(0, 18), right_offset=(0, 12), left_radius=38, right_radius=23, left_y_scale=1.18, right_y_scale=1.2)
    elif name == "crying":
        draw_pill(c, (118, 250), (257, 235), 38)
        draw_pill(c, (320, 235), (405, 250), 30)
        draw_tear(c, 145, 318, 25)
        draw_tear(c, 390, 310, 20)
    elif name == "embarrassed":
        draw_soft_squint(c)
        c.ellipse((112, 330), 32, 14, color=BLUSH)
        c.ellipse((398, 330), 32, 14, color=BLUSH)
    elif name == "surprised":
        draw_open_eyes(c, left_radius=26, right_radius=16, left_y_scale=1.28, right_y_scale=1.28)
    elif name == "shocked":
        draw_open_eyes(c, left_radius=41, right_radius=26)
        c.ellipse(LEFT_PUPIL_CENTER, 21, color=ORANGE)
        c.ellipse(RIGHT_EYE_CENTER, 13, color=ORANGE)
        c.ellipse((181, 240), 7, color=WHITE)
        c.ellipse((357, 243), 5, color=WHITE)
        draw_sparkle(c, (283, 150), 18)
    elif name == "thinking":
        c.ellipse((180, 250), 34, color=WHITE)
        c.ellipse((272, 250), 23, color=WHITE)
        c.ellipse((362, 250), 34, color=WHITE)
    elif name == "silly":
        draw_left_white(c, 1.15)
        draw_pupil(c, LEFT_PUPIL_CENTER, LEFT_PUPIL_RADIUS)
        draw_pill(c, (320, 255), (404, 270), 38)
    else:
        raise ValueError(f"未知表情：{name}")

    return c.finish()


def render_neutral():
    return render_emotion("neutral")


def load_font(size):
    try:
        return ImageFont.truetype("msyh.ttc", size)
    except OSError:
        return ImageFont.load_default()


def make_contact_sheet(images):
    columns = 3
    rows = math.ceil(len(EMOTIONS) / columns)
    tile_w, tile_h = 240, 282
    gap, margin, header = 16, 24, 76
    width = margin * 2 + columns * tile_w + (columns - 1) * gap
    height = header + margin + rows * tile_h + (rows - 1) * gap + margin
    sheet = Image.new("RGB", (width, height), "#202020")
    draw = ImageDraw.Draw(sheet)
    draw.text((margin, 18), "DaDa 静态表情母版 · 21 Emotions", font=load_font(30), fill=WHITE)

    for index, name in enumerate(EMOTIONS):
        col, row = index % columns, index // columns
        x = margin + col * (tile_w + gap)
        y = header + row * (tile_h + gap)
        sheet.paste(images[name], (x, y))
        label = f"{name}  {CHINESE_NAMES[name]}"
        draw.text((x + 8, y + 247), label, font=load_font(20), fill=WHITE)
    return sheet


SAMPLE_EMOTIONS = ["happy", "loving", "winking", "thinking"]
SAMPLE_FRAMES = 33


def draw_eye_whites(c):
    draw_left_white(c)
    c.ellipse(RIGHT_EYE_CENTER, RIGHT_WHITE_RADIUS, color=WHITE)


def draw_happy_pupils(c, offset_y=0):
    for center, radius, width in (
        (LEFT_PUPIL_CENTER, 37, 15),
        (RIGHT_EYE_CENTER, 23, 10),
    ):
        cx, cy = center
        cy += offset_y
        c.line(
            c.quadratic(
                (cx - radius, cy + 7),
                (cx, cy - radius),
                (cx + radius, cy + 7),
            ),
            BLACK,
            width,
        )


def draw_chevron_pupil(c):
    cx, cy = RIGHT_EYE_CENTER
    tip = (cx - 13, cy)
    draw_pill(c, (cx + 17, cy - 20), tip, 12, BLACK)
    draw_pill(c, tip, (cx + 17, cy + 20), 12, BLACK)


def transform_eye(
    c,
    side,
    blink=0.0,
    dx=0.0,
    dy=0.0,
    angle=0.0,
    x_scale=1.0,
    y_scale=1.0,
    fade_pupil=True,
    source_image=None,
):
    blink = max(0.0, min(1.0, blink))
    t = smoothstep(blink)
    if side == "left":
        box = (82, 124, 296, 376)
        center = LEFT_PUPIL_CENTER
        blink_dx = 4
        blink_angle = -7
    else:
        box = (294, 170, 432, 330)
        center = RIGHT_EYE_CENTER
        blink_dx = -4
        blink_angle = 9

    pixel_box = (*c.point(box[0], box[1]), *c.point(box[2], box[3]))
    crop = (source_image or c.image).crop(pixel_box)

    # 接近闭合时直接遮住瞳孔，避免灰色淡出造成“虚眼”。
    if fade_pupil and blink >= 0.65:
        pixels = np.array(crop)
        dark = pixels.max(axis=2) < 210
        red = (
            (pixels[:, :, 0] > 150)
            & (pixels[:, :, 1] < 120)
            & (pixels[:, :, 2] < 120)
        )
        pupil_mask = dark | red
        pixels[pupil_mask] = 255
        crop = Image.fromarray(pixels, "RGB")

    # 只提取眼白和瞳孔，旋转时不会用矩形背景盖住另一只眼。
    pixels = np.array(crop)
    orange = np.array((255, 140, 67), dtype=np.int16)
    difference = np.abs(pixels.astype(np.int16) - orange)
    mask_array = np.where(difference.max(axis=2) > 12, 255, 0).astype(np.uint8)
    mask = Image.fromarray(mask_array, "L")

    width = max(1, round(crop.width * x_scale * (1 + 0.04 * t)))
    height = max(1, round(crop.height * y_scale * (1 - 0.94 * t)))
    size = (width, height)
    crop = crop.resize(size, Image.Resampling.BICUBIC)
    mask = mask.resize(size, Image.Resampling.BICUBIC)

    rotation = angle + blink_angle * t
    crop = crop.rotate(rotation, resample=Image.Resampling.BICUBIC, expand=True)
    mask = mask.rotate(rotation, resample=Image.Resampling.BICUBIC, expand=True)

    center_x = center[0] + dx + blink_dx * t
    center_y = center[1] + dy + 22 * t
    px, py = c.point(center_x, center_y)
    position = (round(px - crop.width / 2), round(py - crop.height / 2))
    c.image.paste(crop, position, mask)


def apply_blink(c, left=0.0, right=0.0):
    for side, amount in (("left", left), ("right", right)):
        c.eye_state[side]["blink"] = max(c.eye_state[side]["blink"], amount)


def pose_eye(c, side, dx=0.0, dy=0.0, angle=0.0, x_scale=1.0, y_scale=1.0):
    state = c.eye_state[side]
    state["dx"] += dx
    state["dy"] += dy
    state["angle"] += angle
    state["x_scale"] *= x_scale
    state["y_scale"] *= y_scale


def flush_eye_transforms(c):
    # 双眼从同一原图取图并统一合成，避免后一只眼的裁剪框切到前一只。
    active = {}
    for side, state in c.eye_state.items():
        if (
            state["blink"]
            or state["dx"]
            or state["dy"]
            or state["angle"]
            or state["x_scale"] != 1.0
            or state["y_scale"] != 1.0
        ):
            active[side] = state
    if not active:
        return

    source = c.image.copy()
    boxes = {
        "left": (82, 124, 296, 376),
        "right": (294, 170, 432, 330),
    }
    for side in active:
        c.rectangle(boxes[side])
    for side, state in active.items():
        transform_eye(c, side, **state, source_image=source)


def smoothstep(value):
    value = max(0.0, min(1.0, value))
    return value * value * (3 - 2 * value)


def pupil_offset(start, end, progress):
    t = smoothstep(progress)
    return tuple(a + (b - a) * t for a, b in zip(start, end))


def render_sample_frame(name, frame):
    c = DadaCanvas()

    if name in ("happy", "loving", "delicious"):
        showing_expression = 9 <= frame <= 27
        if showing_expression and name == "happy":
            bounce = -4 * math.sin((frame - 9) * math.pi / 8) if 11 <= frame <= 24 else 0
            draw_eye_whites(c)
            draw_happy_pupils(c, bounce)
        elif showing_expression and name == "loving":
            pulse = 1 + 0.09 * math.sin((frame - 11) * math.pi / 4) if 11 <= frame <= 24 else 1
            draw_eye_whites(c)
            draw_heart(c, LEFT_PUPIL_CENTER, LEFT_PUPIL_RADIUS * pulse, RED)
            draw_heart(c, RIGHT_EYE_CENTER, RIGHT_PUPIL_RADIUS * pulse, RED)
        elif showing_expression:
            pulse = 1 + 0.05 * math.sin((frame - 9) * math.pi / 4)
            sway = 8 * math.sin((frame - 8) * math.pi / 5) * expression_strength(frame)
            draw_eye_whites(c)
            draw_drumstick(c, LEFT_PUPIL_CENTER, LEFT_PUPIL_RADIUS * pulse, -8 + sway)
            draw_drumstick(c, RIGHT_EYE_CENTER, RIGHT_PUPIL_RADIUS * pulse, -8 + sway)
        else:
            draw_open_eyes(c)

        blink = 0.0
        if 6 <= frame <= 8:
            blink = (0.35, 0.85, 1.0)[frame - 6]
        elif 9 <= frame <= 10:
            blink = (0.7, 0.25)[frame - 9]
        elif 25 <= frame <= 27:
            blink = (0.35, 0.85, 1.0)[frame - 25]
        elif 28 <= frame <= 29:
            blink = (0.7, 0.25)[frame - 28]
        apply_blink(c, blink, blink)

        left_x = right_x = left_y = right_y = 0.0
        left_angle = right_angle = 0.0
        if name == "happy":
            if 6 <= frame <= 8:
                anticipation = smoothstep((frame - 5) / 3)
                left_y = right_y = 22 * anticipation
            elif 9 <= frame <= 11:
                jump = smoothstep((frame - 8) / 3)
                left_y = 22 + (-48 - 22) * jump
                right_y = 22 + (-40 - 22) * jump
                left_x, right_x = -12 * jump, 12 * jump
                left_angle, right_angle = -6 * jump, 6 * jump
            elif 12 <= frame <= 24:
                bob = 10 * math.sin((frame - 11) * math.pi / 4)
                left_y, right_y = -48 + bob, -40 + bob
                left_x, right_x = -12, 12
                left_angle, right_angle = -6, 6
            elif 25 <= frame <= 32:
                remain = 1 - smoothstep((frame - 24) / 8)
                left_y, right_y = -48 * remain, -40 * remain
                left_x, right_x = -12 * remain, 12 * remain
                left_angle, right_angle = -6 * remain, 6 * remain
        else:
            if 6 <= frame <= 10:
                rise = smoothstep((frame - 5) / 5)
                left_y, right_y = -25 * rise, -20 * rise
                left_x, right_x = 4 * rise, -4 * rise
                left_angle, right_angle = 6 * rise, -6 * rise
            elif 11 <= frame <= 24:
                float_y = 7 * math.sin((frame - 11) * math.pi / 4)
                left_y, right_y = -25 + float_y, -20 + float_y
                left_x, right_x = 4, -4
                left_angle, right_angle = 6, -6
            elif 25 <= frame <= 32:
                remain = 1 - smoothstep((frame - 24) / 8)
                left_y, right_y = -25 * remain, -20 * remain
                left_x, right_x = 4 * remain, -4 * remain
                left_angle, right_angle = 6 * remain, -6 * remain
        pose_eye(c, "left", left_x, left_y, left_angle)
        pose_eye(c, "right", right_x, right_y, right_angle)

    elif name == "winking":
        showing_chevron = 8 <= frame <= 26
        left_look = (7, 0) if 9 <= frame <= 25 else (0, 0)
        if showing_chevron:
            draw_eye_whites(c)
            left_center = tuple(a + b for a, b in zip(LEFT_PUPIL_CENTER, left_look))
            draw_pupil(c, left_center, LEFT_PUPIL_RADIUS)
            draw_chevron_pupil(c)
        else:
            draw_open_eyes(c, left_offset=left_look)

        right_blink = 0.0
        if 5 <= frame <= 8:
            right_blink = (0.25, 0.65, 1.0, 1.0)[frame - 5]
        elif 9 <= frame <= 10:
            right_blink = (0.7, 0.3)[frame - 9]
        elif 24 <= frame <= 26:
            right_blink = (0.35, 0.8, 1.0)[frame - 24]
        elif 27 <= frame <= 28:
            right_blink = (0.7, 0.3)[frame - 27]
        apply_blink(c, right=right_blink)
        reaction = max(right_blink, 1.0 if 10 <= frame <= 23 else 0.0)
        if reaction > 0:
            pose_eye(
                c,
                "left",
                dx=-10 * reaction,
                dy=-20 * reaction,
                angle=-5 * reaction,
                x_scale=1 - 0.04 * reaction,
                y_scale=1 + 0.08 * reaction,
            )
            pose_eye(
                c,
                "right",
                dx=8 * reaction,
                dy=12 * reaction,
                angle=8 * reaction,
                x_scale=1 + 0.02 * reaction,
                y_scale=1 - 0.04 * reaction,
            )

    elif name == "thinking":
        left_offset = right_offset = (0, 0)
        if 5 <= frame <= 9:
            progress = (frame - 4) / 6
            left_offset = pupil_offset((0, 0), (14, -12), progress)
            right_offset = pupil_offset((0, 0), (9, -8), progress)
        elif 10 <= frame <= 21:
            drift = 2 * math.sin((frame - 10) * math.pi / 6)
            left_offset = (14 + drift, -12)
            right_offset = (9 + drift * 0.5, -8)
        elif 22 <= frame <= 26:
            progress = (frame - 21) / 6
            left_offset = pupil_offset((14, -12), (-12, -5), progress)
            right_offset = pupil_offset((9, -8), (-8, -3), progress)
        elif 27 <= frame <= 32:
            progress = (frame - 26) / 6
            left_offset = pupil_offset((-12, -5), (0, 0), progress)
            right_offset = pupil_offset((-8, -3), (0, 0), progress)
        draw_open_eyes(c, left_offset=left_offset, right_offset=right_offset)
        if 19 <= frame <= 21:
            blink = (0.45, 1.0, 0.45)[frame - 19]
            apply_blink(c, blink, blink)
        pose_eye(
            c,
            "left",
            dx=left_offset[0] * 0.85,
            dy=left_offset[1] * 1.5,
            angle=3 * left_offset[0] / 14,
        )
        pose_eye(
            c,
            "right",
            dx=right_offset[0] * 1.1,
            dy=right_offset[1] * 3.0,
            angle=-4 * right_offset[0] / 9,
        )
    else:
        raise ValueError(f"未知动态样片：{name}")

    flush_eye_transforms(c)
    return c.finish()


def transition_blink(frame, enter=5, exit=25):
    values = {
        enter: 0.25,
        enter + 1: 0.65,
        enter + 2: 1.0,
        enter + 3: 0.7,
        enter + 4: 0.3,
        exit: 0.35,
        exit + 1: 0.85,
        exit + 2: 1.0,
        exit + 3: 0.7,
        exit + 4: 0.3,
    }
    return values.get(frame, 0.0)


def expression_strength(frame, start=8, end=26, fade=3):
    rise = smoothstep((frame - start) / fade)
    fall = 1 - smoothstep((frame - (end - fade)) / fade)
    return max(0.0, min(rise, fall))


def render_additional_frame(name, frame):
    c = DadaCanvas()
    showing_expression = 8 <= frame <= 26

    if name == "neutral":
        # 整组视线在 240 空间内缓慢游移，中间插入一次自然眨眼。
        phase = 2 * math.pi * (frame % 32) / 32
        gaze = math.sin(phase)
        dx = 15 * gaze
        dy = 3 * math.sin(2 * phase)
        draw_open_eyes(
            c,
            left_offset=(dx * 0.45, dy),
            right_offset=(dx * 0.55, dy * 0.7),
        )
        blink = (0.25, 0.75, 1.0, 0.65, 0.2)[frame - 14] if 14 <= frame <= 18 else 0.0
        apply_blink(c, blink, blink)
        pose_eye(c, "left", dx=dx, dy=dy, angle=1.5 * gaze)
        pose_eye(c, "right", dx=dx, dy=dy, angle=1.5 * gaze)

    elif name == "laughing":
        if showing_expression:
            draw_arc_eye(c, "left", "up")
            draw_arc_eye(c, "right", "up")
        else:
            draw_open_eyes(c)
        blink = transition_blink(frame)
        apply_blink(c, blink, blink)
        strength = expression_strength(frame)
        rock = 5 * math.sin((frame - 8) * math.pi / 3) * strength
        bounce = -12 * abs(math.sin((frame - 8) * math.pi / 4)) * strength
        pose_eye(c, "left", dx=-7 * strength + rock, dy=-16 * strength + bounce, angle=-7 * strength)
        pose_eye(c, "right", dx=7 * strength + rock, dy=-13 * strength + bounce, angle=7 * strength)

    elif name == "funny":
        look = 9 * math.sin((frame - 8) * math.pi / 5) * expression_strength(frame)
        if showing_expression:
            draw_left_white(c)
            draw_pupil(c, (LEFT_PUPIL_CENTER[0] + look, LEFT_PUPIL_CENTER[1] - 7), LEFT_PUPIL_RADIUS)
            draw_pill(c, (318, 250), (405, 265), 30)
        else:
            draw_open_eyes(c)
        blink = transition_blink(frame)
        apply_blink(c, blink, blink)
        strength = expression_strength(frame)
        pose_eye(c, "left", dx=-10 * strength, dy=-24 * strength, angle=-6 * strength, y_scale=1 + 0.16 * strength)
        pose_eye(c, "right", dx=10 * strength, dy=14 * strength, angle=8 * strength, y_scale=1 - 0.05 * strength)

    elif name == "confident":
        if 5 <= frame <= 11:
            strength = smoothstep((frame - 5) / 6)
        elif 12 <= frame <= 23:
            strength = 1.0
        elif 24 <= frame <= 31:
            strength = 1 - smoothstep((frame - 24) / 7)
        else:
            strength = 0.0

        # 不躲闪地直视靠近：瞳孔保持正中，眼白向前放大并稳定停住。
        draw_open_eyes(c)
        pose_eye(c, "left", dx=-4 * strength, dy=-10 * strength, x_scale=1 + 0.07 * strength, y_scale=1 + 0.07 * strength)
        pose_eye(c, "right", dx=4 * strength, dy=-10 * strength, x_scale=1 + 0.09 * strength, y_scale=1 + 0.09 * strength)

    elif name == "cool":
        if showing_expression:
            if frame <= 11:
                slide_y = -45 * (1 - smoothstep((frame - 7) / 4))
            elif frame >= 24:
                slide_y = -45 * smoothstep((frame - 23) / 4)
            else:
                slide_y = 0.0
            draw_sunglasses_lenses(c)
        else:
            slide_y = 0.0
            draw_open_eyes(c)
        blink = transition_blink(frame)
        visible_blink = 0.0 if showing_expression else blink
        apply_blink(c, visible_blink, visible_blink)
        pose_eye(c, "left", dx=-5, dy=slide_y - 6, angle=-4)
        pose_eye(c, "right", dx=5, dy=slide_y - 6, angle=4)

    elif name == "kissy":
        if showing_expression:
            draw_pill(c, (122, 250), (255, 255), 34)
            draw_pill(c, (323, 255), (402, 250), 27)
        else:
            draw_open_eyes(c)
        blink = transition_blink(frame)
        apply_blink(c, blink, blink)
        strength = expression_strength(frame)
        pucker = 4 * math.sin((frame - 8) * math.pi / 4) * strength
        pose_eye(c, "left", dx=-9 * strength, dy=-10 * strength + pucker, angle=-5 * strength)
        pose_eye(c, "right", dx=9 * strength, dy=-10 * strength + pucker, angle=5 * strength)

    elif name == "relaxed":
        if showing_expression:
            if frame <= 11:
                slide_y = -55 * (1 - smoothstep((frame - 7) / 4))
            elif frame >= 24:
                slide_y = -55 * smoothstep((frame - 23) / 4)
            else:
                slide_y = 0.0
            draw_soft_squint(c)
        else:
            slide_y = 0.0
            draw_open_eyes(c)
        blink = transition_blink(frame)
        apply_blink(c, blink, blink)
        strength = expression_strength(frame)
        breath = math.sin(2 * math.pi * (frame - 8) / 18) * strength
        pose_eye(c, "left", dy=8 * strength + 5 * breath, angle=1.5 * breath, y_scale=1 + 0.03 * breath)
        pose_eye(c, "right", dy=8 * strength + 5 * breath, angle=1.5 * breath, y_scale=1 + 0.03 * breath)

    elif name == "sleepy":
        if showing_expression:
            draw_arc_eye(c, "left", "down")
            draw_arc_eye(c, "right", "down")
        else:
            draw_open_eyes(c)
        blink = transition_blink(frame)
        apply_blink(c, blink, blink)
        strength = expression_strength(frame)
        breath = math.sin(2 * math.pi * (frame - 8) / 18) * strength
        pose_eye(c, "left", dx=-4 * strength, dy=8 * strength + 8 * breath, angle=3 * breath, y_scale=1 + 0.04 * breath)
        pose_eye(c, "right", dx=4 * strength, dy=8 * strength + 8 * breath, angle=3 * breath, y_scale=1 + 0.04 * breath)

    elif name == "confused":
        phase = 2 * math.pi * (frame % 32) / 32
        wobble = math.sin(phase)
        draw_eye_whites(c)
        draw_pupil(c, (LEFT_PUPIL_CENTER[0] - 7 * wobble, LEFT_PUPIL_CENTER[1]), LEFT_PUPIL_RADIUS, "spiral")
        draw_pupil(c, (RIGHT_EYE_CENTER[0] + 4 * wobble, RIGHT_EYE_CENTER[1]), RIGHT_PUPIL_RADIUS, "spiral")
        # 通过旋转整只眼睛带动漩涡，首末帧共用同一相位。
        pose_eye(c, "left", dx=-8 * wobble, dy=5 * math.cos(phase), angle=360 * (frame % 32) / 32)
        pose_eye(c, "right", dx=8 * wobble, dy=-4 * math.cos(phase), angle=-360 * (frame % 32) / 32)

    elif name == "angry":
        if showing_expression:
            draw_pill(c, (116, 225), (257, 267), 48)
            draw_pill(c, (316, 267), (407, 225), 37)
        else:
            draw_open_eyes(c)
        blink = transition_blink(frame)
        apply_blink(c, blink, blink)
        strength = expression_strength(frame)
        shake = (0, -3, 3, -2, 2, 0)[(frame - 8) % 6] * strength if 11 <= frame <= 23 else 0
        pose_eye(c, "left", dx=-10 * strength + shake, dy=-12 * strength, angle=-5 * strength)
        pose_eye(c, "right", dx=10 * strength + shake, dy=-12 * strength, angle=5 * strength)

    elif name == "sad":
        if 4 <= frame <= 10:
            strength = smoothstep((frame - 4) / 6)
        elif 11 <= frame <= 24:
            strength = 1.0
        elif 25 <= frame <= 32:
            strength = 1 - smoothstep((frame - 25) / 7)
        else:
            strength = 0.0
        draw_open_eyes(
            c,
            left_offset=(0, 18 * strength),
            right_offset=(0, 12 * strength),
            left_radius=LEFT_PUPIL_RADIUS - 9 * strength,
            right_radius=RIGHT_PUPIL_RADIUS - 5 * strength,
            left_y_scale=1 + 0.12 * strength,
            right_y_scale=1 + 0.14 * strength,
        )
        blink = (0.35, 1.0, 0.35)[frame - 18] if 18 <= frame <= 20 else 0.0
        apply_blink(c, blink, blink)
        tremble = 1.5 * math.sin(frame * math.pi / 2) * strength
        pose_eye(c, "left", dx=-5 * strength + tremble, dy=12 * strength, angle=3 * strength)
        pose_eye(c, "right", dx=5 * strength + tremble, dy=12 * strength, angle=-3 * strength)

    elif name == "crying":
        if showing_expression:
            draw_pill(c, (118, 250), (257, 235), 38)
            draw_pill(c, (320, 235), (405, 250), 30)
        else:
            draw_open_eyes(c)
        blink = transition_blink(frame)
        apply_blink(c, blink, blink)
        strength = expression_strength(frame)
        sob = 5 * math.sin((frame - 8) * math.pi / 3) * strength
        pose_eye(c, "left", dx=-7 * strength, dy=-6 * strength + sob, angle=-5 * strength)
        pose_eye(c, "right", dx=7 * strength, dy=-6 * strength - sob, angle=5 * strength)

    elif name == "embarrassed":
        strength = expression_strength(frame)
        if showing_expression:
            draw_soft_squint(c)
        else:
            draw_open_eyes(c)
        blink = transition_blink(frame)
        apply_blink(c, blink, blink)
        shy = 2 * math.sin((frame - 8) * math.pi / 5) * strength
        pose_eye(c, "left", dx=-4 * strength, dy=8 * strength + shy, angle=-2 * strength)
        pose_eye(c, "right", dx=-4 * strength, dy=8 * strength + shy, angle=-2 * strength)

    elif name == "surprised":
        showing_expression = 7 <= frame <= 26
        strength = expression_strength(frame, 7, 26)
        if showing_expression:
            draw_open_eyes(c, left_radius=26, right_radius=16)
        else:
            draw_open_eyes(c)
        blink = transition_blink(frame, enter=4, exit=24)
        apply_blink(c, blink, blink)
        tremble = 2 * math.sin(frame * math.pi / 2) * strength
        pose_eye(c, "left", dx=-12 * strength + tremble, dy=-18 * strength, angle=-3 * strength, x_scale=1 + 0.06 * strength, y_scale=1 + 0.2 * strength)
        pose_eye(c, "right", dx=12 * strength + tremble, dy=-18 * strength, angle=3 * strength, x_scale=1 + 0.1 * strength, y_scale=1 + 0.24 * strength)

    elif name == "shocked":
        showing_expression = 6 <= frame <= 26
        strength = expression_strength(frame, 6, 26)
        if showing_expression:
            draw_open_eyes(c, left_radius=41, right_radius=26)
            c.ellipse(LEFT_PUPIL_CENTER, 21, color=ORANGE)
            c.ellipse(RIGHT_EYE_CENTER, 13, color=ORANGE)
            c.ellipse((181, 240), 7, color=WHITE)
            c.ellipse((357, 243), 5, color=WHITE)
        else:
            draw_open_eyes(c)
        blink = transition_blink(frame, enter=3, exit=24)
        apply_blink(c, blink, blink)
        shake = (0, -2, 2, -1, 1, 0)[frame % 6] * strength
        pose_eye(c, "left", dx=-15 * strength + shake, dy=-22 * strength, angle=-4 * strength, x_scale=1 + 0.1 * strength, y_scale=1 + 0.14 * strength)
        pose_eye(c, "right", dx=15 * strength + shake, dy=-22 * strength, angle=4 * strength, x_scale=1 + 0.14 * strength, y_scale=1 + 0.18 * strength)

    elif name == "silly":
        if showing_expression:
            phase = 2 * math.pi * (frame - 8) / 18
            left_offset = (12 * math.cos(phase), 9 * math.sin(phase))
            draw_left_white(c)
            draw_pupil(c, tuple(a + b for a, b in zip(LEFT_PUPIL_CENTER, left_offset)), LEFT_PUPIL_RADIUS)
            draw_pill(c, (320, 255), (404, 270), 38)
        else:
            phase = 0.0
            draw_open_eyes(c)
        blink = transition_blink(frame)
        apply_blink(c, blink, blink)
        strength = expression_strength(frame)
        tilt = math.sin(phase) * strength
        pose_eye(c, "left", dx=-9 * strength, dy=-18 * strength + 5 * tilt, angle=9 * tilt, y_scale=1 + 0.14 * strength)
        pose_eye(c, "right", dx=10 * strength, dy=12 * strength - 4 * tilt, angle=-9 * strength)

    else:
        raise ValueError(f"未知动态表情：{name}")

    flush_eye_transforms(c)

    # 辅助元素在眼白变换之后绘制，避免被眼部裁剪框误擦除。
    if name == "laughing" and 10 <= frame <= 25:
        # 大笑泪从外眼角斜向甩出，避免额侧竖滴水珠读起来像汗。
        for index, (x, y, size, angle) in enumerate(((116, 232, 30, 72), (404, 232, 26, -72))):
            life = ((frame - 10 + index * 6) % 12) / 12
            radius = size * math.sin(math.pi * life)
            if radius > 3:
                direction = -1 if index == 0 else 1
                draw_tear(c, x + direction * 72 * life, y + 42 * life, radius, angle=angle)

    elif name == "funny" and 10 <= frame <= 25:
        pulse = 0.5 + 0.5 * math.sin((frame - 10) * math.pi / 4)
        draw_sparkle(c, (426, 178), 11 + 9 * pulse)

    elif name == "confident" and strength > 0.02:
        c.ellipse((185, 420 - 55 * strength), 105, 48, color=ORANGE)
        c.ellipse((365, 380 - 50 * strength), 68, 45, color=ORANGE)

    elif name == "cool":
        if showing_expression:
            c.line([(273, 216 + slide_y), (318, 216 + slide_y)], BLACK, 11)
            c.line([(99, 206 + slide_y), (72, 189 + slide_y)], BLACK, 10)
            c.line([(416, 206 + slide_y), (443, 189 + slide_y)], BLACK, 9)
        if 13 <= frame <= 22:
            pulse = math.sin(math.pi * (frame - 13) / 9)
            draw_sparkle(c, (433, 174), 8 + 15 * pulse)

    elif name == "kissy" and 10 <= frame <= 25:
        for index in range(2):
            life = ((frame - 10 + index * 8) % 16) / 16
            radius = 25 * math.sin(math.pi * life)
            if radius > 3:
                draw_heart(c, (405 + 42 * life, 330 - 125 * life), radius, RED)

    elif name == "angry" and 9 <= frame <= 26:
        scale = smoothstep((frame - 9) / 3) * (1 - smoothstep((frame - 23) / 3))
        if scale > 0.2:
            scale *= 1.08 * (0.97 + 0.03 * math.sin((frame - 8) * math.pi / 2))
            cx, cy = 400, 135
            width = 11 * scale
            arms = [
                ((-6, -30), (-6, -12), (-23, -12)),
                ((6, -30), (6, -12), (23, -12)),
                ((-23, 12), (-6, 12), (-6, 30)),
                ((23, 12), (6, 12), (6, 30)),
            ]
            for start, control, end in arms:
                points = [
                    (cx + start[0] * scale, cy + start[1] * scale),
                    (cx + control[0] * scale, cy + control[1] * scale),
                    (cx + end[0] * scale, cy + end[1] * scale),
                ]
                c.line(c.quadratic(*points, steps=12), BLACK, width)
                c.ellipse(points[0], width / 2, color=BLACK)
                c.ellipse(points[-1], width / 2, color=BLACK)
    elif name == "crying" and 9 <= frame <= 24:
        for index in range(2):
            direction = -1 if index == 0 else 1
            eye_sob = sob if index == 0 else -sob
            x = (165 if index == 0 else 375) + direction * 7 * strength
            y = 245 - 6 * strength + eye_sob
            flow = math.sin((frame - 9) * math.pi / 3 + index * math.pi / 2)
            length = (110 + 15 * flow) * strength
            width = 11 * strength
            radius = 20 * strength
            draw_pill(c, (x, y), (x, y + length - radius + 4), width, WHITE)
            draw_tear(c, x, y + length, radius)

    elif name == "embarrassed" and 9 <= frame <= 26:
        blush_scale = smoothstep((frame - 9) / 2) * (1 - smoothstep((frame - 24) / 3))
        if blush_scale > 0.15:
            c.ellipse((112, 330 + shy), 32 * blush_scale, 14 * blush_scale, color=BLUSH)
            c.ellipse((398, 330 + shy), 32 * blush_scale, 14 * blush_scale, color=BLUSH)

    elif name == "relaxed":
        if showing_expression:
            draw_headphones(c, slide_y)
            for index in range(2):
                life = (frame - (11 + index * 4)) / 10
                if 0 <= life <= 1:
                    scale = smoothstep(life / 0.2) * (1 - smoothstep((life - 0.8) / 0.2))
                    if scale > 0.15:
                        center = (300 + 45 * index + 8 * life, 170 - 8 * index - 25 * life)
                        draw_music_note(c, center, scale * (1.25 if index == 0 else 0.95))
    elif name == "sleepy" and 9 <= frame <= 29:
        for index, base_size in enumerate((50, 40, 30)):
            life = (frame - (9 + index * 3)) / 12
            if 0 <= life <= 1:
                scale = smoothstep(life / 0.2) * (1 - smoothstep((life - 0.8) / 0.2))
                size = base_size * scale
                if size > 12:
                    cx = 338 + 58 * index + 10 * life
                    cy = 190 - 44 * index - 58 * life
                    half_w = size * 0.42
                    half_h = size * 0.36
                    width = size * 0.18
                    tilt = math.radians((-8, 5, -6)[index])
                    cos_z, sin_z = math.cos(tilt), math.sin(tilt)

                    def z_point(x, y):
                        return (cx + x * cos_z - y * sin_z, cy + x * sin_z + y * cos_z)

                    top_left = z_point(-half_w, -half_h)
                    top_right = z_point(half_w, -half_h)
                    bottom_left = z_point(-half_w, half_h)
                    bottom_right = z_point(half_w, half_h)
                    draw_pill(c, top_left, top_right, width, BLACK)
                    draw_pill(c, top_right, bottom_left, width, BLACK)
                    draw_pill(c, bottom_left, bottom_right, width, BLACK)

    elif name == "embarrassed" and strength > 0.02:
        c.rectangle((88, 138, 290, 146 + 94 * strength))
        c.rectangle((298, 184, 428, 190 + 50 * strength))

    elif name == "shocked" and 8 <= frame <= 24:
        pulse = 0.5 + 0.5 * math.sin((frame - 8) * math.pi / 4)
        draw_sparkle(c, (283, 145), 10 + 12 * pulse)
        draw_sparkle(c, (435, 184), 6 + 8 * (1 - pulse))

    return c.finish()


def render_dynamic_frame(name, frame):
    if name in SAMPLE_EMOTIONS or name == "delicious":
        return render_sample_frame(name, frame)
    return render_additional_frame(name, frame)


def clean_export_frame(image):
    if image.size != (OUTPUT_SIZE, OUTPUT_SIZE):
        return image
    pixels = np.array(image)
    filtered = np.array(image.filter(ImageFilter.MedianFilter(3)))
    masks = (
        (pixels[:, :, 0] > 245) & (pixels[:, :, 1] > 245) & (pixels[:, :, 2] > 245),
        (pixels[:, :, 0] < 15) & (pixels[:, :, 1] < 15) & (pixels[:, :, 2] < 15),
    )
    for mask in masks:
        seen = np.zeros(mask.shape, dtype=bool)
        for y, x in zip(*np.nonzero(mask)):
            if seen[y, x]:
                continue
            stack = [(int(y), int(x))]
            seen[y, x] = True
            component = []
            while stack:
                cy, cx = stack.pop()
                component.append((cy, cx))
                for ny in range(max(0, cy - 1), min(OUTPUT_SIZE, cy + 2)):
                    for nx in range(max(0, cx - 1), min(OUTPUT_SIZE, cx + 2)):
                        if mask[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            stack.append((ny, nx))
            if len(component) <= 2:
                core_colors = np.array(((255, 140, 67), (255, 255, 255), (0, 0, 0), (255, 61, 140)))
                neighborhood = np.array([filtered[cy, cx] for cy, cx in component])
                median_color = np.median(neighborhood, axis=0)
                replacement = core_colors[np.argmin(np.sum((core_colors - median_color) ** 2, axis=1))]
                for cy, cx in component:
                    pixels[cy, cx] = replacement
    return Image.fromarray(pixels, "RGB")


def clean_quantized_frame(frame):
    if frame.size != (OUTPUT_SIZE, OUTPUT_SIZE):
        return frame
    indices = np.array(frame)
    pixels = np.array(frame.convert("RGB"))
    masks = (
        (pixels[:, :, 0] > 245) & (pixels[:, :, 1] > 245) & (pixels[:, :, 2] > 245),
        (pixels[:, :, 0] < 15) & (pixels[:, :, 1] < 15) & (pixels[:, :, 2] < 15),
        (pixels[:, :, 0] > 220) & (pixels[:, :, 1] < 120) & (pixels[:, :, 2] > 90) & (pixels[:, :, 2] < 190),
    )
    for mask in masks:
        seen = np.zeros(mask.shape, dtype=bool)
        for y, x in zip(*np.nonzero(mask)):
            if seen[y, x]:
                continue
            stack = [(int(y), int(x))]
            seen[y, x] = True
            component = []
            while stack:
                cy, cx = stack.pop()
                component.append((cy, cx))
                for ny in range(max(0, cy - 1), min(OUTPUT_SIZE, cy + 2)):
                    for nx in range(max(0, cx - 1), min(OUTPUT_SIZE, cx + 2)):
                        if mask[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            stack.append((ny, nx))
            if len(component) <= 2:
                component_set = set(component)
                neighbors = []
                for cy, cx in component:
                    for ny in range(max(0, cy - 2), min(OUTPUT_SIZE, cy + 3)):
                        for nx in range(max(0, cx - 2), min(OUTPUT_SIZE, cx + 3)):
                            if (ny, nx) not in component_set:
                                neighbors.append(indices[ny, nx])
                if neighbors:
                    replacement = np.argmax(np.bincount(neighbors))
                    for cy, cx in component:
                        indices[cy, cx] = replacement
    cleaned = Image.fromarray(indices, "P")
    cleaned.putpalette(frame.getpalette())
    cleaned.info.update(frame.info)
    return cleaned


def save_gif(frames, path, colors=64):
    frames = [clean_export_frame(frame) for frame in frames]
    swatches = (ORANGE, WHITE, BLACK, RED, BLUSH, FRIED, FRIED_EDGE, "#202020")
    atlas = Image.new("RGB", (60 * (len(frames) + len(swatches)), 60))
    for index, frame in enumerate(frames):
        atlas.paste(frame.resize((60, 60), Image.Resampling.LANCZOS), (index * 60, 0))
    for index, color in enumerate(swatches, start=len(frames)):
        atlas.paste(Image.new("RGB", (60, 60), color), (index * 60, 0))
    palette = atlas.quantize(colors=colors, method=Image.Quantize.MEDIANCUT)
    quantized = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    quantized = [clean_quantized_frame(frame) for frame in quantized]
    quantized[0].save(
        path,
        save_all=True,
        append_images=quantized[1:],
        duration=80,
        loop=0,
        optimize=True,
        disposal=2,
    )


def make_dynamic_samples(output_dir):
    sample_dir = output_dir / "samples"
    sample_dir.mkdir(parents=True, exist_ok=True)
    all_frames = {}
    for name in SAMPLE_EMOTIONS:
        frames = [render_sample_frame(name, index) for index in range(SAMPLE_FRAMES)]
        all_frames[name] = frames
        save_gif(frames, sample_dir / f"{name}.gif")

    margin, gap, label_h = 12, 12, 30
    tile_w = OUTPUT_SIZE
    width = margin * 2 + tile_w * 2 + gap
    height = margin * 2 + (OUTPUT_SIZE + label_h) * 2 + gap
    preview_frames = []
    for frame_index in range(SAMPLE_FRAMES):
        preview = Image.new("RGB", (width, height), "#202020")
        draw = ImageDraw.Draw(preview)
        for index, name in enumerate(SAMPLE_EMOTIONS):
            col, row = index % 2, index // 2
            x = margin + col * (tile_w + gap)
            y = margin + row * (OUTPUT_SIZE + label_h + gap)
            preview.paste(all_frames[name][frame_index], (x, y))
            draw.text(
                (x + 6, y + OUTPUT_SIZE + 3),
                f"{name}  {CHINESE_NAMES[name]}",
                font=load_font(18),
                fill=WHITE,
            )
        preview_frames.append(preview)
    save_gif(preview_frames, output_dir / "dynamic-samples-audited.gif", colors=96)


def make_dynamic_pack(output_dir):
    dynamic_dir = output_dir / "gif"
    dynamic_dir.mkdir(parents=True, exist_ok=True)
    all_frames = {}
    for name in EMOTIONS:
        frames = [render_dynamic_frame(name, index) for index in range(SAMPLE_FRAMES)]
        all_frames[name] = frames
        save_gif(frames, dynamic_dir / f"{name}.gif")

    columns = 3
    rows = math.ceil(len(EMOTIONS) / columns)
    margin, gap, label_h, header = 12, 12, 30, 54
    tile_w = OUTPUT_SIZE
    width = margin * 2 + columns * tile_w + (columns - 1) * gap
    height = header + margin + rows * (OUTPUT_SIZE + label_h) + (rows - 1) * gap + margin
    preview_frames = []
    for frame_index in range(SAMPLE_FRAMES):
        preview = Image.new("RGB", (width, height), "#202020")
        draw = ImageDraw.Draw(preview)
        draw.text((margin, 12), "DaDa 动态表情 · 21 Emotions", font=load_font(26), fill=WHITE)
        for index, name in enumerate(EMOTIONS):
            col, row = index % columns, index // columns
            x = margin + col * (tile_w + gap)
            y = header + row * (OUTPUT_SIZE + label_h + gap)
            preview.paste(all_frames[name][frame_index], (x, y))
            draw.text(
                (x + 6, y + OUTPUT_SIZE + 3),
                f"{name}  {CHINESE_NAMES[name]}",
                font=load_font(18),
                fill=WHITE,
            )
        preview_frames.append(preview)
    save_gif(preview_frames, output_dir / "dada-dynamic-21.gif", colors=128)


if __name__ == "__main__":
    output_dir = Path(__file__).resolve().parent / "dada"
    static_dir = output_dir / "static"
    static_dir.mkdir(parents=True, exist_ok=True)

    images = {name: render_emotion(name) for name in EMOTIONS}
    for name, image in images.items():
        image.save(static_dir / f"{name}.png")
    images["neutral"].save(output_dir / "neutral.png")
    make_contact_sheet(images).save(output_dir / "static-contact-sheet.png")
    make_dynamic_samples(output_dir)
    make_dynamic_pack(output_dir)
