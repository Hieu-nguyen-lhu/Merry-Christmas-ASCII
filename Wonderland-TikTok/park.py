"""A clock-driven winter fair. All coordinates use the half-resolution drawing plane."""

import cv2 as cv, numpy as np, random
from math import pi, sin, cos, exp, sqrt, atan2
from screen import Screen, Message

cv.setNumThreads(2)
TAU = pi * 2
gold = (255, 161, 42)
lemon = (255, 224, 131)
white = (255, 251, 226)
ice = (131, 219, 255)
ruby = (207, 22, 48)
pink = (255, 74, 99)
mint = (31, 232, 182)
sky = (65, 152, 255)
navy = (12, 14, 40)
teal = (8, 94, 91)
plum = (79, 21, 56)
wood = (102, 47, 42)


def E(t, a, b):
    u = min(1, max(0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def travel(t, start, duration):
    # Integral of smoothstep. Speed and acceleration are continuous at both ends.
    x = t - start
    if x <= 0:
        return 0
    if x >= duration:
        return x - duration * 0.5
    u = x / duration
    return duration * u * u * u * (1 - 0.5 * u)


def col(c, f):
    return tuple(int(min(255, max(0, h * f))) for h in c)


def P(x, y):
    return round(x * 8), round(y * 8)


def line(b, x, y, X, Y, c, w=1):
    cv.line(b, P(x, y), P(X, Y), c, w, 16, 3)


def dot(b, x, y, r, c):
    cv.circle(b, P(x, y), max(1, int(r * 8)), c, -1, 16, 3)


def rect(b, x, y, w, h, c):
    cv.rectangle(b, P(x, y), P(x + w, y + h), c, -1, 16, 3)


def ov(b, x, y, w, h, c, d=-1, a=0, start=0, end=360):
    cv.ellipse(b, P(x, y), P(w, h), a, start, end, c, d, 16, 3)


def poly(b, p, c):
    cv.fillPoly(b, [np.int32(np.array(p) * 8)], c, 16, 3)


def path(b, p, c, w=1):
    cv.polylines(b, [np.int32(np.array(p) * 8)], False, c, w, 16, 3)


def star(b, x, y, r, c=lemon, a=0):
    poly(
        b,
        [
            (
                x + sin(a + i * pi / 5) * r * (0.45 if i % 2 else 1),
                y - cos(a + i * pi / 5) * r * (0.45 if i % 2 else 1),
            )
            for i in range(10)
        ],
        c,
    )


def spark(b, x, y, r, c=white):
    if r < 1:
        return
    line(b, x - r, y, x + r, y, c, 2)
    line(b, x, y - 1.34 * r, x, y + 1.34 * r, c, 2)
    if r > 6:
        for h in [-1, 1]:
            line(b, x - r * 0.39, y + h * r * 0.39, x + r * 0.39, y - h * r * 0.39, c)
        dot(b, x, y, r * 0.25, white)


V, U = np.mgrid[-1:1:36j, -1:1:36j]
blur = np.exp(-4.6 * (U**2 + V**2))


def glow(b, x, y, r, c, ry=None):
    r = int(r)
    ry = int(ry or r)
    x = round(x)
    y = round(y)
    l = max(0, x - r)
    m = min(W, x + r)
    u = max(0, y - ry)
    v = min(H, y + ry)
    if m <= l or v <= u:
        return
    tile = cv.resize(np.uint8(blur[:, :, None] * np.array(c)), (2 * r, 2 * ry))
    area = b[u:v, l:m]
    cv.add(area, tile[u - y + ry : v - y + ry, l - x + r : m - x + r], area)


def wheel(b, t):
    x, y, r = FX, FY, F
    turn = travel(t, 33.0, 4.8) * TAU / 25
    for side in [-1, 1]:
        a = x + side * r * 0.57
        line(b, x, y, a, y + r + 48, navy, 19)
        line(b, x, y, a, y + r + 48, (160, 68, 55), 11)
        line(b, x, y, a, y + r + 48, lemon, 3)
        rect(b, a - 19, y + r + 36, 38, 14, teal)
        for j in range(12):
            dot(b, x + side * j * r * 0.046, y + j * (r + 48) * 0.081, 3, white)
    for f, c, d in [
        (1, plum, 10),
        (1, gold, 3),
        (0.88, (21, 101, 148), 6),
        (0.88, ice, 2),
        (0.32, teal, 5),
        (0.32, lemon, 2),
    ]:
        ov(b, x, y, r * f, r * f, c, d)

    def polar(a, s):
        return (x + s * cos(a), y + s * sin(a))

    for i in range(16):
        a = i * TAU / 16 + turn
        line(b, x, y, *polar(a, r), sky, 3)
        line(b, *polar(a, 0.32 * r), *polar(a + TAU / 16, r * 0.88), teal, 2)
        line(b, *polar(a, 0.32 * r), *polar(a - TAU / 16, r * 0.88), teal, 2)
        for j in range(4):
            u = a + j * pi / 32
            line(b, *polar(u, r), *polar(u + pi / 64, r * 0.88), gold, 2)
            line(b, *polar(u + pi / 64, r * 0.88), *polar(u + pi / 32, r), gold, 2)
            f = 0.68 + 0.32 * cos(t * 3 - i * 0.78 - j * 0.26)
            dot(b, *polar(u, r * 0.95), 3.3, col(white, f))
            dot(b, *polar(u + pi / 64, r * 0.88), 2.2, col(mint, f))
        for j in range(6):
            s = j * 0.092 + 0.35
            dot(
                b,
                *polar(a, s * r),
                2.6,
                col(lemon, 0.52 + 0.48 * sin(j * 0.78 - t * 3 + i * 0.46) ** 2),
            )
        # The hinge revolves with the rim, the gondola hangs below it.
        u, v = polar(a, r)
        v += 1
        q = gold if i % 2 else ice
        c = [ruby, teal, (82, 67, 177), ruby][i % 4]
        line(b, u, v, u, v + 10, q, 3)
        dot(b, u, v, 4, white)
        rect(b, u - 12, v + 11, 24, 19, navy)
        rect(b, u - 9, v + 12, 18, 11, q)
        line(b, u, v + 12, u, v + 23, navy, 3)
        ov(b, u, v + 12, 15, 6, c, -1, 0, 180, 360)
        ov(b, u, v + 24, 13, 9, c, -1, 0, 0, 180)
        line(b, u - 13, v + 12, u + 13, v + 12, lemon, 2)
        line(b, u - 10, v + 31, u + 10, v + 31, q, 2)
    for i in range(8):
        a = turn + i * pi / 4
        p = polar(a, 0.34 * r)
        u = polar(a - 0.27, 0.16 * r)
        v = polar(a + 0.27, 0.16 * r)
        poly(b, [(x, y), u, p, v], ruby)
        path(b, [u, p, v], lemon, 3)
    if t > 33:
        for i in range(8):
            a = turn + i * pi / 4
            spark(
                b,
                *polar(a, r * 0.95),
                12 * max(0, sin(3 * t + i * 4)) ** 4 * E(t, 33, 34),
                white,
            )
    dot(b, x, y, 24, navy)
    ov(b, x, y, 23, 23, gold, 3)
    star(b, x, y, 20, white, -turn)
    if t > 32:
        glow(b, x, y, 73, col((111, 56, 15), E(t, 32, 33) * (0.8 + 0.2 * sin(4 * t))))


def horse(b, x, y, k, facing, i, phase):
    # Articulated forelegs, hocks and a swept tail, projected onto a rotating platform.
    sx = k * facing
    coat = [(255, 232, 173), (143, 224, 232), (255, 178, 155), white][i % 4]
    mane = [ruby, (97, 43, 83), teal, (176, 56, 31)][i % 4]

    def pt(u, v):
        return (x + u * sx, y + v * k)

    def shape(p, c):
        poly(b, [pt(*a) for a in p], c)

    def stroke(p, c, d):
        path(b, [pt(*a) for a in p], c, max(1, round(d * k)))

    sw = sin(phase) * 4
    shape(
        [
            (-17, -6),
            (-31, -12),
            (-41, -6 + sw),
            (-50, 9 + sw),
            (-39, 6 + sw),
            (-47, 17 + sw),
            (-31, 11),
            (-28, 1),
            (-19, 3),
        ],
        mane,
    )
    stroke([(-21, -4), (-34, -2), (-42, 8 + sw)], gold, 2)
    for j, (a, h, d, e, f, g) in enumerate(
        [
            (-10, 5, -14, 16, -8, 27),
            (14, 3, 28, 9, 31, 19),
            (-16, 4, -23, 17, -34, 23),
            (15, 4, 27, 0, 38, 10),
        ]
    ):
        f += sw * (1 if j < 2 else -0.8)
        stroke([(a, h), (d, e), (f, g)], col(coat, 0.7 if j < 2 else 1), 6)
        stroke([(f, g), (f + 2, g + 4)], wood, 6)
    ov(b, x, y, max(11 * k, 24 * abs(sx)), 12 * k, coat)
    shape(
        [
            (1, -5),
            (12, -23),
            (19, -33),
            (29, -33),
            (36, -24),
            (46, -18),
            (44, -11),
            (36, -11),
            (28, -16),
            (21, 4),
        ],
        coat,
    )
    shape([(19, -30), (23, -42), (28, -31), (31, -38), (32, -26)], coat)
    shape(
        [
            (-2, -6),
            (8, -23),
            (18, -34),
            (27, -35),
            (17, -24),
            (15, -15),
            (9, -17),
            (7, -8),
        ],
        mane,
    )
    ov(b, *pt(32, -22), max(6 * k, 10 * abs(sx)), 8 * k, coat)
    dot(b, *pt(31, -24), 2.7 * k, navy)
    stroke([(38, -21), (35, -13), (15, -4)], ruby, 2)
    shape([(-14, -9), (7, -9), (5, 4), (-4, 8), (-12, 4)], mane)
    stroke([(-14, -9), (7, -9)], gold, 4)
    dot(b, *pt(-4, 0), 3 * k, gold)


def carousel(b, t):
    x, y, r = CX, CY, CR
    angle = travel(t, 26.1, 3.8) * TAU / 11.6 + 0.21
    bob = travel(t, 26.1, 3) * TAU / 2.85
    for j, c in enumerate([wood, ruby, lemon, plum]):
        ov(b, x, y + 20 - j * 6, r + 4, 29, c)
    for j in range(38):
        a = j * pi / 37
        dot(
            b,
            x + r * cos(a),
            y + 14 + 28 * sin(a),
            3,
            col(white, 0.76 + 0.24 * cos(t * 3 - j * 0.59)),
        )

    def post(i, a, z):
        v = x + 0.81 * r * cos(a)
        q = y + z * 22
        line(b, v, y - 137, v, q, wood, 5)
        line(b, v, y - 137, v, q, lemon, 2)
        dot(b, v, q, 4, gold)
        h = bob + i * pi * 0.75
        horse(b, v, q - 56 + 10 * sin(h) * E(t, 26.1, 29), 0.94 + 0.29 * z, -z, i, h)

    seats = sorted([(sin(angle + i * pi / 3), i, angle + i * pi / 3) for i in range(6)])
    for z, i, a in seats:
        if z < 0:
            post(i, a, z)
    rect(b, x - 26, y - 149, 52, 150, (52, 15, 48))
    for i in range(8):
        a = angle + i * pi / 4
        if sin(a) > 0:
            v = x + 25 * cos(a)
            line(b, v, y - 142, v, y, (123, 54, 23), 5)
            line(b, v, y - 132, v, y - 11, (197, 114, 58), 2)
    for j in range(4):
        ov(b, x, y - j * 36, 30, 5, (168, 85, 42))
    inner = b[y - 129 : y + 4, x - r + 7 : x + r - 6]
    cv.convertScaleAbs(inner, inner, alpha=0.36, beta=0)
    for z, i, a in seats:
        if z >= 0:
            # Ease into the front lights as the horse crosses the side of the platform.
            if z < 0.20:
                crop = b[y - 138 : y + 6, x - r : x + r]
                before = crop.copy()
            post(i, a, z)
            if z < 0.20:
                mix = 0.36 + 0.64 * E(z, 0, 0.20)
                cv.addWeighted(crop, mix, before, 1 - mix, 0, crop)
    # Scalloped velvet canopy. Each gore follows the same ellipsoidal rim.
    e = y - 148
    top = e - 80
    ov(b, x, e, r + 3, 24, plum)
    for i in range(16):

        def at(q):
            a = pi * q / 16
            return (x + r * cos(a), e + 19 * sin(a))

        p = [at(i + j * 0.25) for j in range(5)]
        poly(
            b,
            [(x, top)] + p,
            [(177, 19, 44), (251, 176, 88), (226, 33, 44), (255, 217, 130)][i % 4],
        )
        line(b, x, top, *at(i), lemon, 2)
        if i % 2:
            a, v = at(i + 0.5)
            star(b, x + (a - x) * 0.74, top + (v - top) * 0.74, 6, ruby)
    for j, c in [(24, wood), (18, lemon), (14, ruby)]:
        path(
            b,
            [
                (x + r * cos(i * pi / 50), e + 19 * sin(i * pi / 50) + j)
                for i in range(51)
            ],
            c,
            8 if j != 18 else 6,
        )
    for j in range(16):
        a = (j + 0.5) * pi / 16
        u = x + r * cos(a)
        v = e + 19 * sin(a)
        ov(b, u, v + 18, 3 + 14 * sin(a), 13, ruby)
        ov(b, u, v + 18, 3 + 14 * sin(a), 13, gold, 2, 0, 0, 180)
        dot(b, u, v + 23, 3, lemon)
    for j in range(45):
        a = j * pi / 44
        dot(
            b,
            x + r * cos(a),
            e + 19 * sin(a) + 6,
            3,
            col(white, 0.73 + 0.27 * sin(t * 5 - j * 0.5)),
        )
    line(b, x, top - 34, x, top + 3, gold, 4)
    dot(b, x, top, 9, gold)
    star(b, x, top - 25, 18, lemon)
    for side in [-1, 1]:
        line(b, x + side * r, e, x + side * r, e - 35, gold, 3)
        u = x + side * r
        poly(b, [(u, e - 35), (u + 23, e - 29 + 3 * sin(3 * t)), (u, e - 20)], ruby)
        dot(b, u, e - 36, 4, lemon)


def fir(b, x, y, h, c, frost):
    line(b, x, y, x, y - h, wood, max(2, int(0.046 * h)))
    for j in range(9):
        w = h * (0.065 + 0.027 * j)
        v = y - h + j * h * 0.088
        poly(
            b,
            [(x, v), (x - w, v + h * 0.25), (x, v + h * 0.2), (x + w, v + h * 0.25)],
            c,
        )
        path(
            b,
            [
                (x - w * 0.93, v + h * 0.23),
                (x - 0.44 * w, v + h * 0.155),
                (x, v + h * 0.14),
                (x + w * 0.82, v + h * 0.21),
            ],
            frost,
            max(1, int(h * 0.028)),
        )


def tree(b, x, y, h, t):
    fir(b, x, y, h, (8, 85, 63), (23, 145, 105))
    for j in range(6):
        u = 0.22 + 0.13 * j
        w = h * 0.254 * u
        path(
            b,
            [
                (x - w + 2 * w * k / 24, y - h * (1 - u) + 13 * sin(k * pi / 24))
                for k in range(25)
            ],
            gold,
            2,
        )
        for i in range(4 + j):
            v = i / (3 + j)
            f = 0.72 + 0.28 * sin(3 * t + i - j)
            dot(
                b,
                x + w * (2 * v - 1),
                y - h * (1 - u) + 13 * sin(v * pi),
                3.3,
                col(white, f),
            )
        for i in range(2 + j // 2):
            a = (i + 0.35) / (2 + j // 2)
            dot(
                b,
                x + w * (2 * a - 1),
                y - h * (1 - u) + 23 + 5 * sin(i),
                5.4,
                [pink, sky, ruby, gold][(i + j) % 4],
            )
    star(b, x, y - h, 19, gold)
    star(b, x, y - h, 11, white)


def grove(b, t):
    for x, y, h in trees:
        tree(b, x, y, h, t)


def kiosks(b, t):
    for j, (x, y, w) in enumerate(shops):
        c = teal if j % 2 else ruby
        rect(b, x - w, y - 74, w * 2, 74, wood)
        for i in range(5):
            rect(b, x - w + 6 + i * w * 0.38, y - 62, w * 0.285, 35, lemon)
            dot(b, x - w + 11 + i * w * 0.38, y - 34, 6, [ruby, teal, gold][i % 3])
        rect(b, x - w - 4, y - 27, 2 * w + 8, 7, gold)
        for i in range(6):
            a = x - w - 9 + i * (2 * w + 18) / 6
            poly(
                b,
                [(x, y - 108), (a, y - 59), (a + (2 * w + 18) / 6, y - 59)],
                c if i % 2 else white,
            )
            ov(b, a + (w + 9) / 6, y - 59, (w + 9) / 6, 8, c if i % 2 else white)
        star(b, x, y - 110, 10, lemon)
        for i in range(8):
            dot(b, x - w + 2 * w * i / 7, y - 18, 2.7, lemon)


def base(b, t):
    for j in range(-35, W + 37, 24):
        x = j
        v = lane(x)
        h = slope(x)
        line(b, x + h * 13, v - 13, x - h * 13, v + 13, (69, 48, 56), 6)
    for h in [-8, 8]:
        path(b, [(x, lane(x) + h) for x in range(-8, W + 15, 6)], (33, 51, 80), 5)
        path(
            b, [(x, lane(x) + h - 2) for x in range(-8, W + 15, 6)], (122, 164, 191), 2
        )


def lane(x):
    return (
        H - (46 if wide else 115) - (0.00029 if wide else 0.00062) * (x - W * 0.46) ** 2
    )


def slope(x):
    return -(0.00058 if wide else 0.00124) * (x - W * 0.46)


def train(b, t):
    if t < 34:
        return
    s = (t - 34) / 13.5 if t < 49 else (t - 49) / 11.7
    head = -108 + (W + 570) * s
    if head > W + 520:
        return
    for i in range(4, -1, -1):
        x = head - 95 * i
        if not -80 < x < W + 80:
            continue
        y = lane(x) - 10
        ang = atan2(slope(x), 1)

        def at(u, v):
            return (x + u * cos(ang) - v * sin(ang), y + v * cos(ang) + u * sin(ang))

        def box(u, v, w, h, c):
            poly(b, [at(u, v), at(u + w, v), at(u + w, v + h), at(u, v + h)], c)

        box(-54, -15, 100, 6, wood)
        if i:
            box(-42, -54, 84, 39, [teal, ruby][i % 2])
            for j in range(4):
                box(-37 + 20 * j, -49, 14, 22, lemon)
            box(-46, -59, 92, 7, white)
        else:
            box(-44, -71, 40, 58, ruby)
            box(-39, -64, 29, 29, lemon)
            box(-50, -76, 52, 7, gold)
            box(-5, -46, 47, 33, teal)
            for j in range(3):
                box(12 * j, -45, 4, 30, lemon)
            box(22, -66, 15, 23, ruby)
            box(18, -71, 23, 6, gold)
            for j in range(17):
                p = (j / 17 + t * 0.63) % 1
                u, v = at(29, -77)
                glow(
                    b,
                    u - 114 * p + 8 * sin(p * 11 - 3 * t),
                    v - 71 * p,
                    12 + 22 * p,
                    col((24, 28, 35), 1 - p),
                )
            u, v = at(43, -32)
            glow(b, u, v, 57, (245, 164, 59))
            spark(b, u, v, 11)
        for j in [-25, 24]:
            u, v = at(j, -8)
            dot(b, u, v, 14, navy)
            ov(b, u, v, 13, 13, gold, 2)
            for z in range(4):
                a = z * pi / 2 + x / 13
                line(b, u, v, u + 12 * cos(a), v + 12 * sin(a), pink, 3)
            dot(b, u, v, 4, white)


def gifts(b, x, y, w, c):
    rect(b, x - w, y - w * 1.5, 2 * w, w * 1.5, c)
    rect(b, x - w * 1.12, y - w * 1.62, w * 2.24, w * 0.4, col(c, 1.28))
    rect(b, x - w * 0.12, y - w * 1.62, w * 0.24, w * 1.62, lemon)
    for i in [-1, 1]:
        ov(b, x + i * 0.37 * w, y - 1.85 * w, w * 0.43, w * 0.22, gold, 3, -i * 28)


def gate(b, t):
    g = H - (19 if wide else 56)
    # Curved entrance railings and a pair of lanterns
    for side in [-1, 1]:
        x = 48 if side == -1 else W - 46
        for j in range(5):
            a = x + side * 21 * j
            line(b, a, g - 42, a, g + 26, wood, 7)
            dot(b, a, g - 42, 6, gold)
        line(b, x, g - 32, x + side * 100, g - 32, gold, 3)
        line(b, x, g + 16, x + side * 100, g + 16, teal, 9)
        rect(b, x - 7, g - 141, 14, 164, wood)
        rect(b, x - 3, g - 129, 6, 128, gold)
        rect(b, x - 19, g - 157, 38, 48, plum)
        rect(b, x - 14, g - 154, 28, 42, lemon)
        poly(b, [(x - 24, g - 156), (x, g - 182), (x + 24, g - 156)], ruby)
        line(b, x, g - 155, x, g - 109, wood, 3)
        star(b, x, g - 178, 9, lemon)
        for i in range(8):
            dot(b, x + 8 * sin(i * 2), g - i * 12, 4, [ruby, teal, gold][i % 3])
    if not wide:
        for j in range(52):
            a = j * 11
            v = H - 19 + 12 * sin(j * 0.32)
            dot(b, a, v, 12, (7, 60, 47))
            if j % 2 == 0:
                dot(b, a, v, 4, [lemon, ruby, mint][j % 3])
    # Snowman
    x = W - (126 if wide else 99)
    y = g + (-23 if wide else 10)
    for h, r in [(0, 36), (-48, 29)]:
        dot(b, x, y + h, r, (122, 186, 209))
        dot(b, x - 4, y + h - 4, r - 4, (222, 241, 235))
    for j in [-1, 1]:
        line(b, x + 24 * j, y - 6, x + 49 * j, y - 33, wood, 5)
        line(b, x + 40 * j, y - 22, x + 53 * j, y - 21, wood, 3)
        dot(b, x + 10 * j, y - 52, 4, navy)
    for i in range(3):
        dot(b, x, y - 8 + i * 12, 3, navy)
    poly(b, [(x - 1, y - 49), (x - 21, y - 41), (x + 4, y - 40)], (250, 100, 20))
    rect(b, x - 23, y - 99, 46, 33, (27, 47, 75))
    rect(b, x - 25, y - 80, 50, 10, ruby)
    rect(b, x - 34, y - 71, 68, 7, teal)
    ov(b, x, y - 26, 31, 8, ruby)
    path(
        b,
        [(x + 12, y - 27), (x + 21, y - 11), (x + 30 + 6 * sin(t * 3), y - 9)],
        ruby,
        9,
    )
    for j in range(3):
        gifts(b, 77 + 37 * j, g + 16, 21 - j * 3, [teal, ruby, (127, 63, 134)][j])


def balloon(b, t):
    x = 116 if wide else 60
    y = H - (179 if wide else 268)
    for i in range(4):
        a = x + 26 * (i - 1.5) + 9 * sin(t * 1.56 + i)
        v = y - 53 - (i % 2) * 48 + 6 * sin(t * 2 + i)
        line(b, x, y + 50, a, v, lemon, 1)
        ov(b, a, v, 16, 23, [pink, mint, gold, ruby][i])
        ov(b, a - 6, v - 6, 4, 7, white)
        poly(b, [(a, v + 21), (a - 4, v + 28), (a + 4, v + 28)], gold)


def init(landscape):
    global \
        W, \
        H, \
        wide, \
        CX, \
        CY, \
        CR, \
        FX, \
        FY, \
        F, \
        trees, \
        shops, \
        stars, \
        snow, \
        ground, \
        horizon, \
        skybox, \
        screen, \
        msg, \
        layers, \
        xx, \
        yy, \
        back
    wide = landscape
    W, H = (960, 540) if wide else (540, 960)
    FX, FY, F = (668, 196, 163) if wide else (305, 395, 156)
    CX, CY, CR = (329, 389, 167) if wide else (219, 691, 168)
    trees = (
        [(77, 344, 170), (465, 348, 122), (878, 390, 256)]
        if wide
        else [(64, 553, 248), (465, 680, 236)]
    )
    shops = (
        [(164, 366, 53), (476, 403, 47), (548, 402, 42), (788, 413, 46)]
        if wide
        else [(136, 569, 46), (411, 566, 48), (453, 735, 47)]
    )
    horizon = H * (0.61 if wide else 0.582)
    screen = Screen(W, H)
    msg = Message(W, H, 1)
    rng = random.Random(469)
    stars = [
        (rng.random() * W, rng.random() * horizon, rng.uniform(0, TAU))
        for i in range(173)
    ]
    snow = [
        (rng.random() * W, rng.random() * H, rng.random(), rng.random() * TAU)
        for i in range(235)
    ]
    yy, xx = np.mgrid[:H, :W].astype("f")
    skybox = np.zeros((H, W, 3), "B")
    for y in range(H):
        v = y / horizon
        skybox[y] = (
            np.uint8([4 + 32 * v**3, 5 + 38 * v**2, 24 + 65 * v])
            if v <= 1
            else (14, 39, 77)
        )
    ground = skybox * 0
    for j in range(3):
        for x in range(-104, W + 160, 104):
            y = horizon - (138 if not wide else 84) * rng.uniform(0.5, 1.5) + 27 * j
            poly(
                ground,
                [(x - 177, horizon), (x, y), (x + 167, horizon)],
                [(38, 83, 132), (26, 56, 96), (17, 42, 77)][j],
            )
            poly(
                ground,
                [
                    (x, y),
                    (x - 137, horizon),
                    (x - 19, y + 41),
                    (x + 9, y + 39),
                    (x + 32, y + 56),
                ],
                [(67, 130, 169), (45, 85, 140), (23, 58, 94)][j],
            )
    for x in range(-8, W + 20, 12):
        fir(ground, x, horizon + 12, rng.uniform(44, 115), (9, 31, 61), (34, 81, 115))
    for y in range(int(horizon), H):
        v = (y - horizon) / (H - horizon)
        ground[y] = np.uint8([19 + 18 * (1 - v), 35 + 37 * (1 - v), 62 + 54 * (1 - v)])
    for j in range(1060):
        x = rng.randrange(W)
        y = rng.uniform(horizon, H)
        ov(
            ground,
            x,
            y,
            rng.uniform(2, 16),
            rng.uniform(0.2, 1.8),
            col(ice, rng.uniform(0.2, 0.5)),
        )
    for x, y in [(CX, CY + 41), (FX, FY + F + 35)] + [(x, y) for x, y, h in trees]:
        glow(ground, x, y, 181, (18, 32, 55), 53)

    # The full park is present under moonlight from the first frame.
    layers = []
    for fn in (base, wheel, grove, kiosks, carousel, balloon, gate):
        lit = np.zeros_like(ground)
        fn(lit, 0)
        mask = cv.cvtColor(lit, cv.COLOR_RGB2GRAY)
        x, y, w, h = cv.boundingRect(mask)
        box = np.s_[y : y + h, x : x + w]
        u, v = xx[box], yy[box]
        lit = lit[box].copy()
        mask = mask[box].copy()
        moon = cv.transform(
            lit,
            np.float32([[0.19, 0.045, 0.06], [0.041, 0.24, 0.12], [0.09, 0.13, 0.36]]),
        )
        moon = cv.add(moon, (5, 10, 20, 0))
        starts, groups = circuits(fn, u, v)
        # Keep painted surfaces much steadier than the warm bulbs.
        emitter = (lit[:, :, 0] > 182) & (lit[:, :, 1] > 103)
        if fn == wheel:
            emitter |= lit[:, :, 2] > 145
        level = np.where(emitter, 1.0, 0.38)
        if fn in (base, balloon):
            level.fill(0.0)
        labels = np.uint8(groups * 2 + (level > 0.6))
        layers.append((fn, box, mask, lit, moon, starts, labels))


IMPACT = 8.6
LAMPS = (9.35, 10.78)
STORES = (12.18, 13.31, 14.48, 15.54)
CROWN = 21.05
HUB = 26.45


def circuits(fn, u, v):
    # Separate circuits for each lantern, storefront, garland, spoke and cabin.
    if fn == gate:
        return [*LAMPS, 11.36], np.where(
            abs(u - W * 0.5) < W * 0.5 - 72, 2, (u > W * 0.5).astype(int)
        )
    if fn == base:
        return [10.25], np.zeros_like(u)
    if fn == balloon:
        return [15.84], np.zeros_like(u)
    if fn == kiosks:
        g = np.zeros_like(u)
        for i, (x, y, w) in enumerate(shops):
            g[(abs(u - x) <= w + 11) & (v >= y - 121) & (v <= y + 2)] = i
        return STORES[: len(shops)], g
    if fn == grove:
        g = np.zeros_like(u)
        times = []
        for i, (x, y, h) in enumerate(trees):
            start = 16.22 + i * 2.26 / (len(trees) - 1)
            times.extend(start + j * 0.185 for j in range(7))
            take = (abs(u - x) < h * 0.34) & (v >= y - h - 22) & (v < y + 10)
            segment = np.clip(np.floor(6.12 * (y - v) / h), 0, 6)
            segment[v <= y - h + 19] = 6
            g[take] = i * 7 + segment[take]
        return times, g
    if fn == carousel:
        # Finial, canopy, valance, poles and footlights.
        angle = np.clip((u - CX) / CR, -1, 1)
        g = np.where(
            v < CY - 204,
            0,
            np.where(
                v < CY - 148,
                1 + np.floor((angle + 1) * 1.45),
                np.where(
                    v < CY - 97,
                    4 + np.floor((angle + 1) * 1.45),
                    np.where(v < CY - 17, 7, 8 + np.floor((angle + 1) * 1.45)),
                ),
            ),
        )
        return [
            CROWN,
            21.71,
            22.00,
            22.29,
            22.74,
            23.01,
            23.28,
            23.74,
            24.09,
            24.39,
            24.68,
        ], g
    angle = np.arctan2(v - FY, u - FX)
    dist = np.hypot(v - FY, u - FX)
    spoke = (np.rint(angle * 16 / TAU) + 4) % 16
    g = np.where(dist < 0.35 * F, 0, np.where(dist < 0.865 * F, 1 + spoke, 17 + spoke))
    # Cabin windows hang below their hinge, including along the lower arc.
    for i in range(16):
        a = i * TAU / 16 - pi / 2
        x = FX + F * cos(a)
        y = FY + F * sin(a)
        g[(abs(u - x) < 16) & (v >= y + 5) & (v < y + 36)] = 33 + i
    return [HUB] + [27.20 + i * 0.106 for i in range(16)] + [
        28.91 + i * 0.085 for i in range(16)
    ] + [30.27 + i * 0.091 for i in range(16)], g


def ignition(t, index=0):
    # Two short failed starts followed by a sustained rise. Only local lamps pulse.
    spread = 1 + 0.096 * sin(2.41 * index)
    u = t / spread
    weak = 0.41 * E(u, 0, 0.068) * (1 - E(u, 0.093, 0.187))
    second = 0.69 * E(u, 0.29, 0.37) * (1 - E(u, 0.418, 0.54))
    return weak + second + E(u, 0.665, 1.028)


def power(t, starts, labels):
    lut = np.zeros(256, "B")
    for j, s in enumerate(starts):
        a = t - s
        level = ignition(a, j)
        lut[2 * j] = round(255 * (0.32 * level + 0.68 * E(a, 0.49, 1.15)))
        lut[2 * j + 1] = round(255 * level)
    return cv.LUT(labels, lut)


def layers_at(b, t):
    for fn, box, mask, lit, moon, starts, labels in layers:
        sub = b[box]
        end = max(starts) + 1.16
        if t < min(starts):
            cv.copyTo(moon, mask, sub)
        elif t < end:
            w = cv.cvtColor(power(t, starts, labels), cv.COLOR_GRAY2RGB)
            tmp = cv.add(
                cv.multiply(lit, w, scale=1 / 255),
                cv.multiply(moon, 255 - w, scale=1 / 255),
            )
            cv.copyTo(tmp, mask, sub)
        elif fn in (kiosks, grove, base):
            cv.copyTo(lit, mask, sub)
        elif fn in (gate, balloon):
            fn(b, travel(t, end, 1.3))
        else:
            # Feather the handoff from the unpowered sprite to the moving ride.
            blend = E(t, end, end + 0.44)
            if blend < 1:
                stationary = sub.copy()
                cv.copyTo(lit, mask, stationary)
            fn(b, t)
            if blend < 1:
                cv.addWeighted(sub, blend, stationary, 1 - blend, 0, sub)
        if fn == gate:
            for j, x in enumerate([48, W - 46]):
                f = ignition(t - LAMPS[j], j)
                if f > 0:
                    y = H - (153 if wide else 190)
                    glow(b, x, y, 92, col((215, 124, 36), f))
                    spark(b, x, y, 13 * f, lemon)
        if fn == kiosks:
            for i, (x, y, w) in enumerate(shops):
                f = ignition(t - STORES[i], i)
                if f > 0:
                    glow(b, x, y - 46, w + 17, col((97, 51, 8), f), 47)
        if fn == grove:
            for i, (x, y, h) in enumerate(trees):
                f = ignition(t - starts[7 * i + 6], 7 * i + 6)
                if f > 0:
                    spark(b, x, y - h, f * (19 + 6 * cos(t * 3 + x)), lemon)
                    glow(b, x, y - h, 59, col((102, 59, 12), f))
                for j in range(10):
                    d = 0.25 + 0.07 * j
                    a = t * 2 + d * 27
                    if sin(a) > 0 and f > 0:
                        spark(
                            b,
                            x + 0.245 * h * d * cos(a),
                            y - h + h * d + 6 * sin(a),
                            f * 7 * sin(a),
                            white,
                        )
        if fn == carousel:
            f = ignition(t - CROWN)
            if f > 0:
                glow(b, CX, CY - 253, 61, col((104, 51, 10), f))
                spark(b, CX, CY - 253, 13 * f, white)
        if fn == wheel:
            f = ignition(t - HUB) * (1 - E(t, 32, 33))
            if f > 0:
                glow(b, FX, FY, 77, col((143, 66, 19), f))
        if fn == balloon:
            train(b, t)


def night(t):
    b = skybox.copy()
    u = U * 3.5 + 0.27 * t
    v = (
        V
        + (0.53 if wide else 0.38)
        + 0.14 * np.sin(u)
        + 0.06 * np.cos(u * 2 + t * 0.24)
    )
    z = np.exp(-abs(v) * np.where(v < 0, 5, 21)) * (
        0.55 + 0.45 * np.cos(u * 4 - t * 0.5) ** 2
    )
    band = np.uint8(z[:, :, None] * np.array([9, 78, 75]))
    cv.add(b, cv.resize(band, (W, H)), b)
    for i, (x, y, a) in enumerate(stars):
        f = 0.5 + 0.5 * cos(a + 1.86 * t)
        if i % 14 == 0:
            spark(b, x, y, 2 + 6 * f**4, ice)
        else:
            dot(b, x, y, 1.55, col(white, 0.25 + 0.65 * f))
    x, y = (395, 87) if wide else (92, 250)
    glow(b, x, y, 116, (46, 66, 91))
    ov(b, x, y, 34, 34, (255, 225, 153))
    dot(b, x + 13, y - 10, 32, (19, 34, 64))
    cv.copyTo(ground, ground[:, :, 0].copy(), b)

    for x, on in [(48, LAMPS[0]), (W - 46, LAMPS[1])]:
        if t > on:
            glow(
                b,
                x,
                H - (32 if wide else 78),
                116,
                col((89, 48, 13), ignition(t - on, int(x > W / 2))),
                42,
            )
    for x, y, on in [(CX, CY + 45, 24.3), (FX, FY + F + 45, 30.71)] + [
        (x, y, 16.6 + j * 2.26 / (len(trees) - 1)) for j, (x, y, h) in enumerate(trees)
    ]:
        if t > on:
            glow(b, x, y, 225, col((108, 52, 15), E(t, on, on + 2)), 67)
    return b


def drift(b, t):
    for i, (x, y, z, a) in enumerate(snow):
        x = (x + sin(t * 0.82 + a) * 17 + z * 18 * t + 14 * cos(0.43 * t + z)) % W
        y = (y + (17 + z * z * 55) * t + 4 * sin(a + t)) % H
        if i % 31 == 0:
            for j in range(3):
                u = 5 * cos(t + a + j * pi / 3)
                v = 5 * sin(t + a + j * pi / 3)
                line(b, x - u, y - v, x + u, y + v, ice)
        else:
            dot(b, x, y, 0.61 + z * z * 1.76, col(white, 0.34 + 0.52 * z))


def crystal(b, x, y, r, a, power):
    # Sixfold branching, with a rotating inner hexagon
    for j in range(6):
        q = a + j * pi / 3

        def arm(s, d=0):
            return x + r * (cos(q) * s - sin(q) * d), y + r * (sin(q) * s + cos(q) * d)

        line(b, x, y, *arm(1), col(ice, power), max(1, int(r * 0.058)))
        line(
            b, *arm(0.29), *arm(0.145, 0.251), col(white, power), max(1, int(r * 0.046))
        )
        for h in [-1, 1]:
            for s in [0.46, 0.68]:
                line(
                    b,
                    *arm(s),
                    *arm(s + 0.19, h * 0.2),
                    col(white, power),
                    max(1, int(r * 0.042)),
                )
            dot(b, *arm(0.32, h * 0.235), r * 0.043, col(ice, power))
        dot(b, *arm(0.98), r * 0.053, col(white, power))
    spark(b, x, y, r * 0.23 * power, white)


def awakening(b, t):
    if t < 1.48 or t > 11.48:
        return
    lights = np.zeros_like(b)
    q = E(t, 1.58, IMPACT)
    x = W * 0.5 + W * 0.14 * sin((t - 1.5) * 0.99) * sin(pi * q)
    y = H * 0.07 + (lane(W * 0.5) - H * 0.07) * q
    if t < IMPACT + 0.26:
        f = E(t, 1.48, 2.49) * (1 - E(t, 8.32, 8.86))
        r = (22 + 42 * sin(pi * q)) * (1 - E(t, 7.27, 8.8)) * E(t, 1.48, 2.49)
        glow(lights, x, y, round(114 + r), col((41, 85, 136), f))
        crystal(lights, x, y, r, 0.88 * t + 0.34 * cos(t * 1.63), f)
        for j in range(54):
            h = (j / 54 + t * 0.43) % 1
            a = h * 10 + t * 2.33
            dot(
                lights,
                x + cos(a) * r * (0.58 + h * 0.88),
                y + sin(a) * r * 0.72 - h * 103,
                2 * (1 - h),
                col(ice, f * (1 - h)),
            )
    age = t - IMPACT
    if age > 0:
        glow(
            lights,
            x,
            y,
            176,
            col((144, 211, 242), E(age, 0, 0.133) * exp(-3.4 * max(0, age - 0.08))),
        )
        r = 8 + W * 0.49 * (1 - exp(-age * 1.89))
        oval_strength = 1 - E(age, 0.47, 1.8)
        ov(lights, x, y, r, 0.177 * r, col(ice, oval_strength), 2)
        for j in range(94):
            a = j * 2.4
            d = r * (0.72 + 0.28 * cos(j)) * 0.66
            dot(
                lights,
                x + cos(a) * d,
                y + sin(a) * d * 0.28 - age * 42 * (1 + cos(j)),
                2,
                col(ice, oval_strength * 0.85),
            )
        for side, end in enumerate(LAMPS):
            xx = 48 if side == 0 else W - 46
            target = H - (153 if wide else 190)
            for k in range(37):
                h = (t - IMPACT - 0.009 * k) / (end - IMPACT)
                if not 0 < h < 1:
                    continue
                u = x + (xx - x) * E(h, 0, 0.84)
                v = lane(u) + (target - lane(u)) * E(h, 0.63, 1) - 19 * sin(h * pi)
                dot(
                    lights,
                    u,
                    v,
                    3 - 0.066 * k,
                    col(lemon, (1 - k / 37) * (1 - E(h, 0.91, 1))),
                )
                if not k:
                    spark(lights, u, v, 10 * sin(h * pi))
    cv.add(b, lights, b)


BURSTS = [
    (41.4, 0.17, 0.227, 85, lemon),
    (42.65, 0.76, 0.171, 102, pink),
    (44.7, 0.42, 0.143, 119, ice),
    (46.4, 0.18, 0.297, 88, (255, 137, 183)),
    (47.15, 0.79, 0.163, 99, lemon),
    (49.25, 0.49, 0.157, 123, (255, 103, 76)),
    (50.15, 0.17, 0.134, 77, mint),
    (50.45, 0.84, 0.117, 83, ice),
    (55.96, 0.84, 0.207, 82, gold),
    (57.18, 0.17, 0.308, 65, pink),
]


def fireworks(b, t):
    for i, (at, u, v, r, c) in enumerate(BURSTS):
        age = t - at
        if not -1.18 < age < 3:
            continue
        if wide:
            u = [0.23, 0.86, 0.47, 0.1, 0.75, 0.39, 0.16, 0.91, 0.89, 0.49][i]
            v = [0.17, 0.19, 0.24, 0.24, 0.18, 0.22, 0.18, 0.16, 0.16, 0.19][i]
        x = W * u
        y = H * v
        if age < 0:
            for j in range(21):
                q = age - 0.018 * j
                a = x + q * q * 45
                h = y + q * q * (horizon - y) * 0.68
                dot(b, a, h, 2.6 - 0.095 * j, col(white, 1 - j / 21))
                if j == 0:
                    spark(b, a, h, 7)
            continue
        f = 1 - E(age, 1.03, 2.84)
        glow(
            b,
            x,
            y,
            r * 2,
            col(c, 0.67 * E(age, 0, 0.105) * exp(-max(age - 0.05, 0) * 4)),
        )
        for j in range(116):
            a = 2.4 * j
            d = r * (0.55 + 0.46 * cos(j * 3.72) ** 2)
            if i in [2, 5]:
                # Heart-shaped peony shells
                dx = r * sin(a) ** 3
                dy = (
                    -r
                    * (13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a))
                    / 16
                )
            else:
                dx = d * cos(a)
                dy = d * sin(a)
            for k in range(5):
                q = max(0, age - k * 0.066)
                s = 1 - exp(-2.2 * q)
                X = x + s * dx
                Y = y + s * dy + q * q * 19
                dot(
                    b,
                    X,
                    Y,
                    3.15 - 0.46 * k,
                    col(c, f * (1 - 0.17 * k) * (0.79 + 0.21 * sin(q * 17 + j * 3))),
                )
                if k == 0 and j % 7 == 0:
                    spark(b, X, Y, f * 7 * max(0, sin(11 * age + j)), white)


def frame(t):
    b = night(t)
    if t >= 40:
        illumination = np.zeros_like(b)
        fireworks(illumination, t)
        cv.add(b, illumination, b)
    layers_at(b, t)
    awakening(b, t)
    drift(b, t)
    msg.paint(b, t - 40.5, spark)
    return screen.draw(b, 1 - E(t, 58.83, 60))
