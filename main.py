"""Brewed to Perfection: a sleepy owl barista's first latte art (v2).

Pure-stdlib procedural illustration, 1024x1024 PNG to /output/entry.png.

Revision notes from looking at v1: the heavy eyelid was a brown
rectangle that read as an eye patch, the ruffled feathers looked
like sticks, and the heart was sheared so far it became a blob
merged with the steam. V2 gives the lid a curved feather edge with
lashes, makes the ruffles short triangular tufts, shears the heart
only enough to be hilariously crooked, thins the steam, moves the
pitcher into the wing's grip, and adds soft shadows, coffee beans
and a chalk menu so the cafe reads at a glance.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                blend(x, y, c, a) if a < 1 else set_px(x, y, c)


def rect(x0, y0, x1, y1, c, a=1.0):
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            blend(x, y, c, a) if a < 1 else set_px(x, y, c)


def poly(points, c, a=1.0):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            inside = False
            j = len(points) - 1
            for i in range(len(points)):
                xi, yi = points[i]
                xj, yj = points[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                blend(x, y, c, a) if a < 1 else set_px(x, y, c)


def thick_line(x0, y0, x1, y1, width, c, a=1.0):
    steps = max(int(math.hypot(x1 - x0, y1 - y0)), 1)
    for s in range(steps + 1):
        t = s / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width, width, c, a)


def heart(cx, cy, scale, c, skew=0.0, squash=1.0):
    """Implicit heart curve; skew shears it sideways (crooked latte art),
    squash flattens it onto the coffee surface."""
    for y in range(int(cy - 1.4 * scale), int(cy + 1.4 * scale)):
        for x in range(int(cx - 1.7 * scale), int(cx + 1.7 * scale)):
            u = (x - cx - skew * (y - cy)) / scale
            v = -(y - cy) / (scale * squash)
            if (u * u + v * v - 1) ** 3 - u * u * v ** 3 <= 0:
                set_px(x, y, c)


def draw():
    # Morning cafe wall: warm gradient, brighter toward the window.
    for y in range(H):
        t = y / H
        rect(0, y, W, y + 1, (int(252 - 58 * t), int(218 - 68 * t), int(174 - 58 * t)))
    # Arched window with dawn light, upper right.
    ellipse(828, 225, 142, 185, (255, 240, 200))
    rect(686, 225, 970, 425, (255, 240, 200))
    ellipse(880, 148, 40, 40, (255, 206, 112))
    thick_line(828, 42, 828, 422, 7, (150, 96, 60))
    thick_line(690, 232, 966, 232, 7, (150, 96, 60))
    rect(676, 420, 980, 438, (164, 110, 70))            # sill
    # Chalk menu board, upper left (squiggles, no readable words).
    rect(58, 70, 292, 300, (74, 92, 88))
    rect(58, 70, 292, 300, (0, 0, 0), 0.0)
    for i, (x0, x1) in enumerate([(88, 250), (88, 205), (88, 262), (88, 178)]):
        y = 118 + i * 44
        thick_line(x0, y, x1, y + (6 if i % 2 else -4), 5, (238, 240, 230), 0.85)
    heart(240, 262, 17, (250, 214, 190))
    # Hanging lamp between board and owl.
    thick_line(420, 0, 420, 84, 5, (90, 60, 45))
    poly([(358, 150), (482, 150), (448, 82), (392, 82)], (64, 110, 105))
    ellipse(420, 158, 52, 20, (255, 226, 152))
    ellipse(420, 300, 210, 190, (255, 232, 180), 0.16)  # pool of lamplight
    # Counter with plank lines.
    rect(0, 764, W, H, (130, 84, 55))
    rect(0, 764, W, 796, (168, 114, 72))
    for x in range(40, W, 150):
        thick_line(x, 806, x + 34, 1024, 3, (110, 68, 44))
    ellipse(400, 812, 215, 26, (70, 42, 26), 0.30)      # owl's shadow

    # ---- The owl, standing on the counter ----
    body = (152, 106, 74)
    dark = (96, 63, 42)
    face = (247, 228, 192)
    # Short triangular ruffle tufts around the silhouette.
    for (bx, by, tx, ty) in [(262, 470, 196, 428), (292, 408, 248, 330),
                             (508, 408, 558, 332), (540, 478, 608, 440),
                             (238, 600, 168, 585), (562, 600, 632, 578)]:
        dx, dy = tx - bx, ty - by
        poly([(bx - dy * 0.35, by + dx * 0.35), (bx + dy * 0.35, by - dx * 0.35),
              (tx, ty)], body)
    ellipse(400, 590, 188, 218, body)                   # body
    ellipse(400, 648, 132, 152, (241, 218, 180))        # belly
    # Ear tufts: left up, right flopped over with sleepiness.
    poly([(288, 420), (322, 318), (368, 404)], dark)
    poly([(452, 400), (552, 352), (508, 438)], dark)
    ellipse(400, 478, 152, 128, face)                   # face disc
    # Left eye wide and earnest; right eye half-shut under a heavy lid.
    ellipse(338, 466, 53, 59, (255, 252, 244))
    ellipse(341, 472, 30, 34, (52, 36, 28))
    ellipse(352, 457, 11, 11, (255, 255, 255))
    ellipse(464, 466, 53, 59, (255, 252, 244))
    ellipse(464, 484, 28, 19, (52, 36, 28))
    ellipse(473, 477, 8, 6, (255, 255, 255))
    # Curved lid: face-toned feather cap sweeping down over the eye.
    for y in range(404, 492):
        for x in range(406, 524):
            if ((x - 464) / 58) ** 2 + ((y - 466) / 64) ** 2 <= 1 and y < 486 - 0.22 * (x - 406):
                set_px(x, y, (196, 148, 104))
    thick_line(412, 482, 518, 460, 6, dark)             # lid edge
    for lx in (438, 468, 498):                          # three sleepy lashes
        thick_line(lx, 474 - (lx - 438) * 0.2, lx - 4, 492 - (lx - 438) * 0.2, 4, dark)
    # Sleepy "z"s drifting up from the half-shut side.
    for (zx, zy, s) in [(578, 408, 15), (616, 362, 21), (662, 306, 29)]:
        thick_line(zx - s, zy - s, zx + s, zy - s, 6, (112, 92, 132))
        thick_line(zx + s, zy - s, zx - s, zy + s, 6, (112, 92, 132))
        thick_line(zx - s, zy + s, zx + s, zy + s, 6, (112, 92, 132))
    # Beak, slightly open with concentration; tongue peeking in effort.
    poly([(376, 522), (426, 522), (401, 554)], (242, 152, 62))
    poly([(390, 542), (412, 542), (401, 562)], (204, 112, 46))
    ellipse(401, 548, 7, 5, (238, 130, 130))
    ellipse(292, 538, 35, 20, (244, 160, 140), 0.55)    # blush
    ellipse(512, 532, 35, 20, (244, 160, 140), 0.55)
    # Cafe apron: straps, bib, pocket with a tiny straight heart.
    thick_line(332, 596, 362, 518, 10, (64, 104, 98))
    thick_line(468, 596, 442, 518, 10, (64, 104, 98))
    poly([(303, 592), (497, 592), (528, 804), (272, 804)], (86, 130, 122))
    rect(303, 592, 497, 624, (64, 104, 98))
    rect(356, 702, 448, 776, (72, 114, 106))
    heart(402, 739, 19, (250, 240, 220))
    for fx in (328, 466):                               # feet
        for dx in (-27, 0, 27):
            thick_line(fx, 798, fx + dx, 828, 9, (242, 152, 62))
    # Left wing tucked at its side, feather lines showing.
    ellipse(240, 648, 54, 128, dark)
    for i in range(3):
        thick_line(222 + i * 20, 580, 214 + i * 20, 720, 4, (76, 49, 33))
    # Right wing stretched out, tip gripping the pitcher handle.
    thick_line(518, 616, 652, 528, 44, body)
    ellipse(656, 524, 44, 38, body)

    # ---- Milk pitcher, tipped toward the mug ----
    poly([(636, 442), (748, 474), (726, 596), (652, 580)], (206, 213, 219))
    poly([(636, 442), (748, 474), (740, 510), (646, 482)], (238, 243, 247))
    poly([(748, 474), (796, 506), (748, 530)], (192, 200, 207))   # spout
    thick_line(652, 486, 612, 534, 11, (168, 176, 184))           # handle
    thick_line(612, 534, 658, 570, 11, (168, 176, 184))
    ellipse(648, 524, 30, 26, body)                               # wing tip over handle

    # ---- Mug, saucer, beans, and the crooked heart ----
    ellipse(832, 816, 152, 25, (70, 42, 26), 0.35)
    ellipse(832, 802, 146, 24, (250, 246, 238))
    poly([(716, 624), (948, 624), (922, 798), (742, 798)], (216, 86, 76))
    poly([(716, 624), (770, 624), (762, 798), (742, 798)], (232, 110, 98))  # highlight
    thick_line(942, 660, 1002, 706, 16, (216, 86, 76))
    thick_line(1002, 706, 934, 756, 16, (216, 86, 76))
    ellipse(832, 626, 117, 31, (118, 72, 43))           # coffee
    ellipse(832, 624, 105, 26, (148, 96, 59))
    heart(826, 622, 40, (253, 245, 227), skew=0.38, squash=0.52)  # crooked heart
    ellipse(902, 612, 15, 6, (253, 245, 227))           # stray foam blob
    ellipse(764, 636, 11, 5, (253, 245, 227))
    for (bx, by) in [(618, 828), (662, 846), (958, 852)]:          # coffee beans
        ellipse(bx, by, 20, 14, (96, 58, 36))
        thick_line(bx - 14, by, bx + 14, by, 4, (66, 38, 22))
    # Wobbling milk stream: sleepy aim, drawn before the steam.
    for i in range(64):
        t = i / 63
        x = 794 + (832 - 794) * t + 11 * math.sin(t * 8)
        y = 512 + (606 - 512) * t
        ellipse(x, y, 5.5 - 2 * t, 8, (253, 249, 240))
    # Thin steam curls rising either side of the stream.
    for base_x in (762, 898):
        for i in range(52):
            t = i / 51
            x = base_x + 22 * math.sin(t * 6.2)
            y = 592 - 168 * t
            ellipse(x, y, 6, 6, (255, 252, 246), 0.30)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    assert len(png) <= 1024 * 1024
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
    except OSError:
        path = "entry.png"
    print(f"wrote {write_png(path)} bytes to {path}")


if __name__ == "__main__":
    main()
