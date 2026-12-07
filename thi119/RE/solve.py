import struct

# =========================
# Configuration
# =========================

WIDTH = 120
HEIGHT = 82
BRUSH_R = 10

# =========================
# Read points from ELF
# =========================

with open("etchasketch", "rb") as f:
    data = f.read()

# points nằm tại ELF virtual address 0x2020.
# Vì section .rodata bắt đầu từ file offset tương ứng,
# với binary này points cũng nằm tại offset 0x2020.
points_data = data[0x2020:0x2020 + 325 * 4]

points = struct.unpack("<325I", points_data)

# =========================
# Canvas
# =========================

canvas = [
    [0 for _ in range(WIDTH)]
    for _ in range(HEIGHT)
]


# =========================
# dab(x, y)
# =========================

def dab(x, y):
    for dy in range(-BRUSH_R, BRUSH_R + 1):
        for dx in range(-BRUSH_R, BRUSH_R + 1):

            xx = x + dx
            yy = y + dy

            if 0 <= xx < WIDTH and 0 <= yy < HEIGHT:
                canvas[yy][xx] = 1


# =========================
# line(x1,y1,x2,y2)
# Bresenham
# =========================

def line(x1, y1, x2, y2):

    dx = abs(x2 - x1)
    sx = 1 if x1 < x2 else -1

    dy = -abs(y2 - y1)
    sy = 1 if y1 < y2 else -1

    err = dx + dy

    while True:

        dab(x1, y1)

        if x1 == x2 and y1 == y2:
            break

        e2 = 2 * err

        if e2 >= dy:
            err += dy
            x1 += sx

        if e2 <= dx:
            err += dx
            y1 += sy


# =========================
# Reproduce main()
# =========================

prev = -1

for p in points:

    x = p & 0xffff
    y = (p >> 16) & 0xffff

    # sentinel -2
    if x == 0xfffe:
        break

    # separator (-1,-1)
    if x != 0xffff and y != 0xffff:

        if prev != -1:

            px = prev & 0xffff
            py = (prev >> 16) & 0xffff

            line(px, py, x, y)

    prev = p


# =========================
# Print canvas
# =========================

for row in canvas:
    print(
        ''.join('#' if cell else ' ' for cell in row)
    )