import os
import struct
import math

def run():
    width, height = 1024, 1024
    fb = bytearray(width * height * 3)

    def set_pixel(x, y, r, g, b):
        if 0 <= x < width and 0 <= y < height:
            idx = (y * width + x) * 3
            fb[idx] = max(0, min(255, r))
            fb[idx+1] = max(0, min(255, g))
            fb[idx+2] = max(0, min(255, b))

    def draw_bg():
        # Warm living-room background: wall and wooden floor
        for y in range(height):
            # Wall gradient
            if y < 650:
                factor = y / 650.0
                r = int(230 - 20 * factor)
                g = int(215 - 25 * factor)
                b = int(190 - 30 * factor)
            else:
                # Wooden floor
                fy = (y - 650) / 374.0
                r = int(180 + 35 * fy)
                g = int(120 + 20 * fy)
                b = int(70 + 10 * fy)
            for x in range(width):
                idx = (y * width + x) * 3
                fb[idx] = r
                fb[idx+1] = g
                fb[idx+2] = b

    def fill_circle(cx, cy, radius, r, g, b):
        r_sq = radius * radius
        x0 = max(0, int(cx - radius - 1))
        x1 = min(width, int(cx + radius + 2))
        y0 = max(0, int(cy - radius - 1))
        y1 = min(height, int(cy + radius + 2))
        for y in range(y0, y1):
            dy = y - cy
            dy2 = dy * dy
            for x in range(x0, x1):
                dx = x - cx
                if dx*dx + dy2 <= r_sq:
                    set_pixel(x, y, r, g, b)

    def fill_ellipse(cx, cy, rx, ry, r, g, b):
        if rx <= 0 or ry <= 0:
            return
        x0 = max(0, int(cx - rx - 1))
        x1 = min(width, int(cx + rx + 2))
        y0 = max(0, int(cy - ry - 1))
        y1 = min(height, int(cy + ry + 2))
        rx2 = rx * rx
        ry2 = ry * ry
        for y in range(y0, y1):
            dy = y - cy
            dy2 = dy * dy
            for x in range(x0, x1):
                dx = x - cx
                if (dx * dx * ry2 + dy2 * rx2) <= rx2 * ry2:
                    set_pixel(x, y, r, g, b)

    def fill_poly(points, r, g, b):
        if not points:
            return
        min_y = max(0, min(p[1] for p in points))
        max_y = min(height - 1, max(p[1] for p in points))
        n = len(points)
        for y in range(int(min_y), int(max_y) + 1):
            nodes = []
            j = n - 1
            for i in range(n):
                xi, yi = points[i]
                xj, yj = points[j]
                if (yi < y and yj >= y) or (yj < y and yi >= y):
                    if yj != yi:
                        node = int(xi + (y - yi) / (yj - yi) * (xj - xi))
                        nodes.append(node)
                j = i
            nodes.sort()
            for i in range(0, len(nodes), 2):
                if i + 1 < len(nodes):
                    x_start = max(0, nodes[i])
                    x_end = min(width - 1, nodes[i+1])
                    for x in range(x_start, x_end + 1):
                        set_pixel(x, y, r, g, b)

    # 1. Background
    draw_bg()

    # Baseboard
    for y in range(630, 650):
        for x in range(width):
            set_pixel(x, y, 120, 80, 50)

    # 2. Wrecked Sofa (Background & Sides)
    # Sofa backrest and frame
    fill_poly([(100, 300), (924, 300), (950, 650), (70, 650)], 130, 90, 60)
    # Cushions area
    fill_poly([(120, 380), (904, 380), (920, 640), (104, 640)], 160, 110, 80)

    # Torn cushion cavities and exposed springs / foam
    # Left torn cushion section
    fill_poly([(140, 420), (380, 420), (360, 600), (130, 600)], 90, 50, 30)
    # Right torn cushion section
    fill_poly([(644, 420), (884, 420), (894, 600), (630, 600)], 90, 50, 30)

    # Exposed Springs
    def draw_spring(sx, sy):
        for i in range(5):
            fill_ellipse(sx, sy + i * 12, 18, 5, 210, 200, 180)
            fill_ellipse(sx, sy + i * 12, 14, 3, 90, 90, 90)
    draw_spring(220, 480)
    draw_spring(300, 470)
    draw_spring(740, 470)
    draw_spring(810, 480)

    # Torn fabric flaps
    fill_poly([(130, 420), (200, 390), (240, 440)], 180, 130, 90)
    fill_poly([(380, 430), (450, 400), (390, 460)], 180, 130, 90)
    fill_poly([(640, 420), (590, 390), (560, 440)], 180, 130, 90)
    fill_poly([(880, 430), (820, 400), (830, 450)], 180, 130, 90)

    # 3. Fluff Clouds & Puffs Everywhere (Exploded Stuffing)
    fluff_clusters = [
        (180, 580, 45), (240, 620, 50), (120, 520, 40), (320, 590, 55),
        (80, 630, 45), (150, 660, 50), (280, 650, 60), (370, 630, 45),
        (700, 580, 45), (760, 620, 55), (840, 520, 40), (890, 600, 50),
        (660, 640, 50), (800, 650, 60), (920, 630, 45), (860, 670, 55),
        # Floating fluff in air around dog
        (250, 350, 35), (320, 280, 30), (180, 250, 40), (110, 320, 35),
        (770, 350, 35), (700, 290, 30), (840, 260, 40), (900, 340, 35),
        (510, 220, 45), (460, 250, 35), (570, 260, 40)
    ]
    for fx, fy, fr in fluff_clusters:
        fill_circle(fx, fy, fr, 245, 242, 235)
        fill_circle(fx - fr*0.3, fy - fr*0.2, fr*0.6, 255, 255, 255)

    # 4. Golden Retriever (Large, Centered, Proud & Smug)
    # Body / Chest (puffed out)
    fill_ellipse(512, 580, 160, 190, 225, 165, 110)
    fill_ellipse(512, 560, 140, 160, 240, 185, 125) # lighter chest puff

    # Hind legs / seated base
    fill_ellipse(390, 720, 90, 60, 215, 155, 100)
    fill_ellipse(634, 720, 90, 60, 215, 155, 100)

    # Front paws planted firmly on fluff / flattened cushion
    fill_ellipse(430, 810, 45, 30, 225, 165, 110)
    fill_ellipse(594, 810, 45, 30, 225, 165, 110)

    # Neck
    fill_poly([(420, 380), (604, 380), (580, 500), (444, 500)], 225, 165, 110)

    # Head
    fill_ellipse(512, 340, 115, 105, 225, 165, 110)

    # Floppy Ears
    # Left Ear
    fill_poly([(400, 280), (370, 350), (380, 430), (420, 410), (430, 330)], 195, 135, 80)
    # Right Ear
    fill_poly([(624, 280), (654, 350), (644, 430), (604, 410), (594, 330)], 195, 135, 80)

    # Muzzle
    fill_ellipse(512, 385, 65, 50, 235, 180, 120)
    # Nose
    fill_ellipse(512, 375, 22, 15, 40, 30, 25)

    # Smug closed eyes (arcs/lines implying blissful innocence)
    # Left eye
    for dx in range(-30, 0):
        dy = int(-6 * math.sin((dx + 30) / 30.0 * math.pi))
        fill_circle(470 + dx, 320 + dy, 4, 50, 35, 25)
    # Right eye
    for dx in range(0, 31):
        dy = int(-6 * math.sin((30 - dx) / 30.0 * math.pi))
        fill_circle(554 + dx, 320 + dy, 4, 50, 35, 25)

    # Smug tiny gentle smile
    for dx in range(-15, 16):
        dy = int(4 * math.cos(dx / 15.0 * (math.pi / 2)))
        set_pixel(512 + dx, 415 + dy, 50, 35, 25)
        set_pixel(512 + dx, 416 + dy, 50, 35, 25)

    # 5. Fluff Stuck On Dog (Head, Nose, Paws, Ears)
    # Fluff on nose/muzzle
    fill_circle(495, 370, 14, 255, 255, 255)
    # Fluff on left ear
    fill_circle(385, 380, 18, 245, 242, 235)
    # Fluff on head top
    fill_circle(520, 245, 22, 245, 242, 235)
    # Fluff on right chest
    fill_circle(590, 540, 25, 245, 242, 235)
    # Fluff on left paw
    fill_circle(425, 800, 16, 255, 255, 255)

    # Write PNG
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True, mode=0o777)
    path = os.path.join(out_dir, 'entry.png')

    # PNG Encoder
    def get_png_data():
        raw_data = bytearray()
        stride = width * 3
        for y in range(height):
            raw_data.append(0) # filter type 0
            start = y * stride
            raw_data.extend(fb[start:start + stride])

        def chunk(tag, data):
            return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', 0) # simplified crc for stub if needed, but standard zlib/struct works

        # Standard CRC32 table implementation
        crc_table = []
        for i in range(256):
            c = i
            for _ in range(8):
                c = (0xedb88320 ^ (c >> 1)) if (c & 1) else (c >> 1)
            crc_table.append(c)

        def calc_crc(data):
            c = 0xffffffff
            for b in data:
                c = crc_table[(c ^ b) & 0xff] ^ (c >> 8)
            return c ^ 0xffffffff

        def make_chunk(tag, data):
            return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', calc_crc(tag + data))

        ihdr = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
        compressed = __import__('zlib').compress(raw_data, 9)

        png = b'\x89PNG\r\n\x1a\n'
        png += make_chunk(b'IHDR', ihdr)
        png += make_chunk(b'IDAT', compressed)
        png += make_chunk(b'IEND', b'')
        return png

    png_bytes = get_png_data()
    with open(path, 'wb') as f:
        f.write(png_bytes)

    print("sofa fluff denial: proud dog, exploded cushion, 1024x1024 entry.png written")

if __name__ == '__main__':
    run()
