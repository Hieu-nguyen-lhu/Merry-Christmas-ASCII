import cv2 as cv, numpy as np, random
from math import *
from screen import Screen, Message

cv.setNumThreads(2)


def E(t, a, b):
    u = max(0, min(1, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def P(x, y):
    return round(x), round(y)


def L(b, x, y, u, v, c, d=1):
    cv.line(b, P(x, y), P(u, v), c, d, 16)


def D(b, x, y, r, c):
    cv.circle(b, P(x, y), max(0, round(r)), c, -1, 16)


def R(b, x, y, w, h, c):
    cv.rectangle(b, P(x, y), P(x + w, y + h), c, -1)


def oval(b, x, y, w, h, c, d=-1, a=0, lo=0, hi=360):
    cv.ellipse(b, P(x, y), P(w, h), a, lo, hi, c, d, 16)


def poly(b, p, c):
    cv.fillPoly(b, [np.int32(p)], c, 16)


def path(b, p, c, d=1):
    cv.polylines(b, [np.int32(p)], False, c, d, 16)


def col(c, k):
    return tuple(min(255, max(0, int(x * k))) for x in c)


gold = (255, 164, 48)
lemon = (255, 233, 144)
ice = (147, 228, 255)
white = (255, 251, 232)
rose = (255, 55, 73)
dark = (10, 9, 27)


def spark(b, x, y, r, c=lemon):
    if r < 1:
        return
    L(b, x - r, y, x + r, y, c, 2)
    L(b, x, y - r * 1.45, x, y + r * 1.45, c, 2)
    if r > 6:
        for i in [-1, 1]:
            L(b, x - r * 0.44, y + i * r * 0.44, x + r * 0.44, y - i * r * 0.44, c)
        D(b, x, y, r * 0.27, white)


def star(b, x, y, r, c=lemon, a=0):
    poly(
        b,
        [
            (
                x + sin(i * pi / 5 + a) * r * (0.45 if i % 2 else 1),
                y - cos(i * pi / 5 + a) * r * (0.45 if i % 2 else 1),
            )
            for i in range(10)
        ],
        c,
    )


def halo(b, x, y, r, c):
    r = int(r)
    x, y = P(x, y)
    l = max(0, x - r)
    m = min(W, x + r)
    u = max(0, y - r)
    v = min(H, y + r)
    if m <= l or v <= u:
        return
    tile = cv.resize(np.uint8(blob[:, :, None] * np.array(c)), (2 * r, 2 * r))
    area = b[u:v, l:m]
    cv.add(area, tile[u - y + r : v - y + r, l - x + r : m - x + r], area)


def pine(b, x, y, h, c, snow=True):
    L(b, x, y, x, y - h, c, max(2, int(h / 22)))
    for j in range(9):
        w = h * (0.056 + j * 0.023)
        v = y - h + j * h * 0.09
        poly(
            b,
            [(x, v), (x - w, v + h * 0.23), (x, v + h * 0.18), (x + w, v + h * 0.23)],
            c,
        )
        if snow:
            path(
                b,
                [
                    (x - w * 0.8, v + h * 0.19),
                    (x, v + h * 0.09),
                    (x + w * 0.8, v + h * 0.19),
                ],
                col(ice, 0.31 + j * 0.02),
                max(1, int(h / 40)),
            )


def init(n, wide):
    global \
        W, \
        H, \
        C, \
        Y, \
        N, \
        A, \
        B, \
        sky, \
        stars, \
        snow, \
        blob, \
        rng, \
        screen, \
        msg, \
        wideview, \
        dx, \
        dy
    N = n
    wideview = wide
    W, H = (960, 540) if wide else (540, 960)
    C = int(W * (0.66 if wide else 0.5))
    Y = int(H * (0.82 if wide else 0.792))
    rng = random.Random(491 + n)
    screen = Screen(W, H)
    msg = Message(W, H, n)
    dy, dx = np.mgrid[:48, :96].astype("f")
    blob = np.exp(-((dx - 48) ** 2 / 420 + (dy - 24) ** 2 / 105))
    sky = np.zeros((H, W, 3), "B")
    for y in range(H):
        k = exp(-(((y / H - 0.61) / 0.26) ** 2))
        sky[y] = np.array([4, 5, 19]) + k * np.array(
            [(25, 61, 91), (42, 31, 99), (57, 13, 10), (26, 6, 51)][n - 1]
        )
    stars = [(rng.random() * W, rng.random() * H, rng.random() * 9) for i in range(285)]
    snow = [
        (rng.random() * W, rng.random() * H, rng.random(), rng.random() * 6)
        for i in range(185)
    ]
    A = sky * 0
    B = A.copy()
    [rail_init, palace_init, toys_init, space_init][n - 1]()


def night(t):
    b = sky.copy()
    if N in (1, 2):
        a = dx * 0.083 + t * 0.31
        v = dy - 20 - 3 * np.sin(a) - 2 * np.cos(a * 2 + t * 0.31)
        z = (
            np.exp(-abs(v) * np.where(v < 0, 0.145, 0.64))
            * (0.5 + 0.45 * np.sin(3 * a + t * 0.21) ** 2)
            * (0.8 + 0.2 * np.cos(a * 14))
        )
        curtain = np.uint8(
            z[:, :, None] * np.array([12, 94, 77] if N == 1 else [36, 75, 119])
        )
        cv.add(b, cv.resize(curtain, (W, H)), b)
    for i, (x, y, p) in enumerate(stars):
        q = 0.5 + 0.5 * sin(t * 1.85 + p)
        if i % 13 == 0:
            spark(b, x, y, 2 + q**6 * 6, white)
        else:
            D(b, x, y, 1 + q, col(ice if i % 2 else lemon, 0.37 + 0.6 * q))
    return b


def drift(b, t):
    for i, (x, y, z, a) in enumerate(snow):
        x = (x + sin(t * 1.1 + a) * 18 + z * 24 * t) % W
        y = (y + (19 + z * z * 58) * t + 4 * sin(a + t)) % H
        if i % 19 == 0:
            for j in range(3):
                u = 6 * cos(t + a + j * pi / 3)
                v = 6 * sin(t + a + j * pi / 3)
                L(b, x - u, y - v, x + u, y + v, ice)
        else:
            D(b, x, y, 0.7 + z * z * 2, col(white, 0.31 + 0.52 * z))


def water(b, t):
    h = H - Y
    m = cv.flip(b[Y - h : Y], 0)
    y = np.arange(h, dtype="f")[:, None]
    x = np.arange(W, dtype="f")[None, :]
    a = (
        2 * np.sin(y * 0.8 + t * 2)
        + 3 * np.sin(y * 0.16 - t * 2.3)
        + 1.3 * np.sin(y * 2.13 + t)
    )
    b[Y:] = cv.convertScaleAbs(
        cv.remap(m, x + a, np.broadcast_to(y, (h, W)), cv.INTER_LINEAR), alpha=0.53
    )
    for i in range(65):
        v = (i * 71.33) % h
        u = (i * 138.752 + sin(i + t) * 13) % W
        L(
            b,
            u,
            Y + v,
            u + 7 + 8 * sin(i),
            Y + v,
            col(ice, 0.21 + 0.17 * sin(t * 2 + i)),
        )


def show(b, src, dx=0, dy=0):
    if dx or dy:
        src = cv.warpAffine(src, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H))
    cv.copyTo(src, src[:, :, 0].copy(), b)


def mountains(b):
    for j in range(3):
        for x in range(-90, W + 90, 103):
            y = Y - int(H * (0.39 - 0.09 * j) * rng.uniform(0.68, 1))
            poly(
                b,
                [(x - 164, Y), (x, y), (x + 185, Y)],
                [(47, 86, 138), (22, 57, 98), (10, 25, 56)][j],
            )
            poly(
                b,
                [(x, y), (x - 163, Y), (x - 20, y + 80), (x + 17, y + 71)],
                [(78, 135, 172), (50, 105, 148), (20, 48, 86)][j],
            )
            path(
                b,
                [(x - 41, y + (Y - y) * 0.25), (x, y), (x + 40, y + (Y - y) * 0.22)],
                ice,
                3,
            )
    for x in range(0, W, 13):
        pine(b, x, Y, rng.randrange(114, 193), (7, 34, 53))


def rail_init():
    global rail, track
    rail = Y - (105 if wideview else 156)
    mountains(A)
    for i in range(15):
        x = rng.randrange(W)
        y = rail - rng.randrange(48, 130)
        R(A, x - 24, y, 48, 64, (75, 32, 48))
        poly(A, [(x - 30, y), (x, y - 32), (x + 30, y)], (135, 63, 55))
        path(A, [(x - 30, y), (x, y - 32), (x + 30, y)], white, 5)
        for u in [-13, 9]:
            R(A, x + u, y + 7, 9, 18, gold)
    for x in range(0, W, 34):
        pine(A, x, rail + 41, rng.randrange(51, 139), (9, 38, 55))
    for x in range(-75, W + 108, 145):
        oval(B, x, rail + 122, 75, 107, (16, 21, 44), 21, 0, 180, 360)
        oval(B, x, rail + 122, 64, 97, (175, 95, 46), 4, 0, 180, 360)
        R(B, x + 61, rail, 23, 180, (24, 24, 51))
        for i in range(15):
            D(
                B,
                x + 63 * cos(pi * i / 14),
                rail + 122 - 97 * sin(pi * i / 14),
                3,
                lemon,
            )
    R(B, 0, rail, W, 20, (38, 36, 65))
    R(B, 0, rail, W, 4, ice)
    for x in range(0, W, 11):
        D(B, x, rail + 12, 2, gold)


def train(b, t):
    r = rail
    x = (
        C
        + 125
        - (C + 320) * (1 - E(t, -2, 10))
        + 30 * sin((t - 9) * 0.16)
        + E(t, 18, 25) * W * 0.77
    )
    for i in range(30):
        a = i / 30
        u = x - 28 - 154 * a - 112 * a * a + 17 * sin(a * 12 - t * 2)
        v = r - 119 - 140 * a + 15 * sin(12 * a - t * 2)
        halo(
            b,
            u,
            v,
            24 + 57 * a,
            col((31, 34, 41), (1 - a) * (0.71 + 0.29 * sin(t * 4 - a * 19))),
        )
    for i in range(24):
        a = (i / 24 + t * 0.35) % 1
        D(
            b,
            x - 26 - a * 263 + 14 * cos(i),
            r - 120 - 141 * a + 17 * sin(i + t),
            2,
            col(lemon, 1 - a),
        )
    poly(b, [(x, r - 56), (x + 225, r - 104), (x + 255, r - 16)], (77, 77, 53))
    for i in range(5):
        u = x - 330 - i * 188
        R(b, u - 86, r - 95, 177, 70, (153, 24, 37))
        R(b, u - 91, r - 103, 187, 13, ice)
        for j in range(5):
            v = u - 76 + j * 34
            R(b, v, r - 84, 24, 36, gold)
            R(b, v + 3, r - 82, 18, 25, lemon)
            L(b, v + 12, r - 84, v + 12, r - 47, (80, 39, 33), 3)
        L(b, u - 86, r - 36, u + 91, r - 36, gold, 4)
        R(b, u - 98, r - 27, 200, 8, (31, 22, 34))
    R(b, x - 241, r - 123, 101, 91, (196, 24, 38))
    R(b, x - 249, r - 131, 118, 12, white)
    for i in [0, 1]:
        R(b, x - 231 + i * 44, r - 108, 33, 47, lemon)
    R(b, x - 143, r - 89, 138, 61, (14, 90, 77))
    R(b, x - 143, r - 79, 138, 9, (36, 168, 134))
    R(b, x - 122, r - 109, 32, 24, (200, 62, 30))
    oval(b, x - 106, r - 109, 16, 8, gold)
    for j in range(4):
        R(b, x - 139 + j * 42, r - 89, 6, 62, gold)
    poly(
        b,
        [(x - 43, r - 88), (x - 53, r - 128), (x - 5, r - 128), (x - 15, r - 88)],
        (159, 30, 42),
    )
    R(b, x - 55, r - 132, 52, 8, gold)
    R(b, x - 239, r - 39, 239, 11, (226, 39, 42))
    poly(b, [(x - 8, r - 35), (x + 24, r - 6), (x - 6, r - 6)], rose)
    for j in range(17):
        D(b, x - 231 + j * 14, r - 46, 3, lemon)
    for j in range(14):
        v = (
            x - [45, 112, 180, 220][j]
            if j < 4
            else x - 265 - (j - 4) // 2 * 188 - (j % 2) * 127
        )
        rad = 29 if j < 3 else 17
        D(b, v, r - rad, rad, dark)
        oval(b, v, r - rad, rad - 2, rad - 2, gold, 3)
        for k in range(8):
            a = x / rad + k * pi / 4
            L(
                b,
                v,
                r - rad,
                v + cos(a) * (rad - 4),
                r - rad + sin(a) * (rad - 4),
                rose,
                3,
            )
        D(b, v, r - rad, 5, lemon)
    L(
        b,
        x - 180 + 14 * cos(x / 29),
        r - 29 + 14 * sin(x / 29),
        x - 45 + 14 * cos(x / 29),
        r - 29 + 14 * sin(x / 29),
        lemon,
        5,
    )
    for j in range(17):
        a = j * 2 * pi / 17
        D(b, x - 191 + 17 * cos(a), r - 77 + 17 * sin(a), 6, (9, 115, 59))
        if j % 3 == 0:
            D(b, x - 191 + 17 * cos(a), r - 77 + 17 * sin(a), 3, rose)
    star(b, x - 191, r - 77, 10)
    halo(b, x, r - 55, 72, (216, 143, 44))
    spark(b, x, r - 55, 22 + 4 * sin(4 * t), white)


def rail_scene(t):
    b = night(t)
    x = W * 0.72 if not wideview else W * 0.84
    y = rail - (236 if wideview else 264)
    halo(b, x, y, 123, (57, 88, 122))
    D(b, x, y, 51, (255, 234, 172))
    for i in range(4):
        oval(b, x - 28 + i * 11, y - 15 + i * 9, 6, 4, (234, 212, 146))
    show(b, A, 9 * sin(0.25 * t))
    show(b, B)
    train(b, t)
    for i in [0, W]:
        for j in range(3):
            pine(
                b,
                i + (1 if i == 0 else -1) * (j * 26 - 24 + 12 * sin(t * 0.37)),
                Y,
                244 - j * 49,
                (5, 23, 38),
            )
    water(b, t)
    return b


def frame(t):
    b = [rail_scene, palace, toys, space][N - 1](t)
    if N <= 2:
        drift(b, t)
    s = 1 + 0.147 * (1 - E(t, 0, 10)) + 0.026 * E(t, 12, 22)
    M = cv.getRotationMatrix2D(
        (float(C), H * 0.56), 0.58 * sin(t * 0.29) * (1 - E(t, 10, 20)), s
    )
    b = cv.warpAffine(b, M, (W, H), borderMode=cv.BORDER_REFLECT)
    msg.paint(b, t, spark)
    return screen.draw(b, E(t, 0, 1.1) * (1 - E(t, 20.5, 22)))


def palace_init():
    global frost, windows, summit
    windows = []
    mountains(A)
    summit = Y - (376 if wideview else 432)

    def tower(x, h, r):
        y = Y - h
        e = y + int(h * 0.34)
        R(B, x - r, e, 2 * r, Y - e, (52, 91, 158))
        R(B, x - r, e, r * 0.63, Y - e, (93, 189, 239))
        R(B, x + r * 0.48, e, r * 0.52, Y - e, (74, 45, 126))
        for i in [-1, 1]:
            L(B, x + i * r, e, x + i * r, Y, ice, 3)
        for j in range(3):
            z = e + (Y - e) * j / 3
            R(B, x - r - 3, z, r * 2 + 6, 5, ice)
            L(B, x - r, z + 7, x + r, z + 7, (121, 86, 211), 3)
            for i in [-1, 0, 1]:
                v = x + i * r * 0.57
                k = 14 + r * 0.35
                oval(B, v, z + 23, 4, k * 0.5, dark)
                R(B, v - 4, z + 23, 8, k * 0.6, dark)
                windows.append((v, z + 23, k))
        poly(B, [(x - r - 7, e), (x, y), (x + r + 7, e)], (42, 65, 176))
        poly(B, [(x - r - 7, e), (x, y), (x - r * 0.22, e)], (90, 218, 255))
        poly(B, [(x, e), (x, y), (x + r * 0.5, e)], (155, 114, 233))
        for i in [-1, 1]:
            L(B, x, y, x + i * (r + 7), e, ice, 3)
        for j in range(4):
            s = 0.41 + j * 0.16
            L(
                B,
                x - (r + 5) * s,
                y + (e - y) * s,
                x + (r + 5) * s,
                y + (e - y) * s,
                ice,
                1,
            )
        L(B, x, y, x, y - 14, gold, 2)
        star(B, x, y - 15, 8)

    for i in [-1, 1]:
        tower(C + i * 80, int((Y - summit) * 0.82), 26)
        tower(C + i * 144, 219, 22)
    tower(C, Y - summit, 42)
    for i in [-1, 1]:
        tower(C + i * 56, 220, 29)
        tower(C + i * 116, 164, 28)
        tower(C + i * 171, 139, 23)
    tower(C, 173, 49)
    oval(B, C, Y - 40, 26, 44, dark)
    R(B, C - 26, Y - 40, 52, 40, dark)
    oval(B, C, Y - 40, 26, 44, lemon, 4, 0, 180, 360)
    for j in range(12):
        a = pi * j / 6
        L(B, C, Y - 61, C + 18 * cos(a), Y - 61 + 18 * sin(a), gold, 2)
    for i in [-1, 1]:
        L(B, C + i * 26, Y - 41, C + i * 26, Y, lemon, 4)
        for j in range(5):
            x = C + i * (184 + 14 * j)
            h = rng.randint(30, 112)
            poly(B, [(x - 16, Y), (x + i * 27, Y - h), (x + 15, Y)], (77, 130, 217))
            L(B, x, Y, x + i * 27, Y - h, ice, 4)
    R(B, C - 204, Y - 8, 408, 9, ice)
    for j in range(7):
        R(B, C - 25 - j * 6, Y - 31 + 5 * j, 50 + j * 12, 3, lemon)
    yy, xx = np.mgrid[:H, :W]
    x = xx - C
    frost = np.float32(
        np.maximum(
            0.1,
            (
                (Y - yy)
                + 0.35 * abs(x)
                + 24 * np.sin(0.096 * x)
                + 11 * np.cos(x * 0.197)
                + 10 * np.sin(0.09 * yy + 0.07 * x)
            )
            / (Y - summit)
            * 7.6
            + 1.1,
        )
    )


def fireworks(b, t, x, y, r, c):
    if not -1 < t < 3.1:
        return
    if t < 0:
        spark(b, x, y - t * 220, 6, white)
        for j in range(15):
            D(b, x + sin(j) * 2, y - t * 220 + j * 4, 2, col(c, 1 - j / 15))
        return
    f = 1 - E(t, 0.6, 3)
    halo(b, x, y, 115, col(c, 0.68 * exp(-5 * t)))
    for i in range(72):
        a = i * 2.4
        u = r * (0.64 + 0.36 * cos(i * 1.62))
        for j in range(5):
            age = max(0, t - j * 0.057)
            s = (1 - exp(-2.2 * age)) * u
            D(
                b,
                x + cos(a) * s,
                y + sin(a) * s + age * age * 19,
                3.45 - j * 0.41,
                col(c, f * (1 - j * 0.16) * (0.82 + 0.18 * sin(14 * t + i))),
            )


def palace(t):
    b = night(t)
    show(b, A, 7 * sin(t * 0.4), 61)
    for j, q in enumerate([9.4, 12.3, 16.4, 18.9]):
        x = C + (-1 if j % 2 else 1) * (177 if not wideview else 216)
        fireworks(
            b,
            t - q,
            x,
            summit + 75 + 32 * (j % 2),
            92 if not wideview else 118,
            [lemon, (255, 101, 173), ice, lemon][j],
        )
    palace_layer = B.copy()
    for j, (x, y, k) in enumerate(windows):
        f = E(t, 6.7 + (Y - y) / 83, 7.52 + (Y - y) / 83)
        if f and B[int(y), int(x), 0] < 25 and (abs(x - C) > 26 or y < Y - 97):
            L(
                palace_layer,
                x,
                y - k * 0.26,
                x,
                y + k * 0.44,
                col(lemon, f * (0.86 + 0.14 * sin(t * 2 + j))),
                4,
            )
    if t < 11:
        mask = cv.compare(frost, t, cv.CMP_LT)
        rim = cv.inRange(frost, t - 0.33, t)
        cv.add(palace_layer, (131, 167, 169, 0), palace_layer, mask=rim)
        cv.copyTo(
            palace_layer, cv.bitwise_and(mask, cv.compare(B[:, :, 0], 0, cv.CMP_GT)), b
        )
        for j in range(94):
            x = C + int(202 * sin(j * 11 + t * 0.23))
            y = round(
                Y
                - (t - 1.1) * (Y - summit) / 7.6
                + 0.35 * abs(x - C)
                + 24 * sin(0.096 * (x - C))
                + 11 * cos((x - C) * 0.197)
                + 33 * sin(4 * t + j)
            )
            if summit < y < Y:
                spark(b, x, y, 3 + 3 * cos(j + t * 6), ice)
    else:
        show(b, palace_layer)
    for i in [-1, 1]:
        for j in range(4):
            pine(b, C + i * (206 + j * 38), Y, 90 + j * 39, (14, 51, 87))
    for i in range(3):
        a = t * 0.8 + i * 2 * pi / 3
        x = C + 180 * cos(a)
        y = Y - 44 - (0.5 + 0.5 * sin(a)) * (Y - summit - 76)
        halo(b, x, y, 42, (62, 102, 134))
        spark(b, x, y, 11, ice)
        for j in range(24):
            s = a - j * 0.019
            D(
                b,
                C + 180 * cos(s),
                Y - 44 - (0.5 + 0.5 * sin(s)) * (Y - summit - 76),
                2,
                col(ice, 1 - j / 24),
            )
    halo(b, C, summit - 14, 72, col(lemon, 0.72 * E(t, 8, 9.4)))
    spark(b, C, summit - 14, E(t, 8, 9.5) * (23 + 6 * sin(t * 4)), white)
    water(b, t)
    return b


def gear(b, x, y, r, a):
    c = (179, 90, 36)
    for j in range(16):
        u = j * pi / 8 + a
        L(
            b,
            x + r * 0.85 * cos(u),
            y + r * 0.85 * sin(u),
            x + r * 1.08 * cos(u),
            y + r * 1.08 * sin(u),
            c,
            int(r * 0.17),
        )
        if j % 2 == 0:
            L(b, x, y, x + r * 0.87 * cos(u), y + r * 0.87 * sin(u), c, int(r * 0.11))
    oval(b, x, y, r * 0.86, r * 0.86, c, int(0.16 * r))
    oval(b, x, y, r * 0.78, r * 0.78, gold, 2)
    D(b, x, y, 0.31 * r, c)
    D(b, x, y, 0.17 * r, lemon)


def gift(b, x, y, r, c):
    R(b, x - r, y - 1.46 * r, 2 * r, 1.46 * r, c)
    R(b, x - r * 1.1, y - 1.68 * r, 2.2 * r, r * 0.38, col(c, 1.23))
    R(b, x - r * 0.13, y - 1.68 * r, 0.26 * r, 1.68 * r, lemon)
    for i in [-1, 1]:
        oval(b, x + i * r * 0.34, y - r * 1.85, 0.42 * r, 0.18 * r, gold, 4, -i * 22)


def toys_init():
    global belt, clock
    belt = Y - 7
    clock = (C, belt - (264 if wideview else 309))
    A[:] = (42, 12, 20)
    for x in range(0, W, 33):
        L(A, x, 0, x, H, (21, 12, 25), 6)
        L(A, x + 5, 0, x + 5, H, (102, 44, 27), 2)
    for y in [belt - 261, belt - 135, belt]:
        for x in range(12, W, 73):
            gift(
                A,
                x,
                y,
                rng.randint(21, 34),
                rng.choice([(139, 19, 31), (10, 86, 68), (121, 69, 24)]),
            )
        R(A, 0, y, W, 17, (109, 47, 23))
        R(A, 0, y, W, 4, gold)
    x, y = clock
    for r, c in [
        (155, (46, 21, 21)),
        (149, gold),
        (143, (101, 52, 18)),
        (130, lemon),
        (125, (10, 30, 53)),
    ]:
        D(A, x, y, r, c)
    for i in range(26):
        pine(A, x + rng.randint(-90, 90), y + 70, rng.randint(34, 102), (12, 73, 82))
    for u in [-1, 1]:
        for j in range(4):
            L(
                A,
                x + u * 10,
                y - 122 + j * 60,
                x + u * 10,
                y - 121 + j * 60,
                (128, 56, 22),
                4,
            )
    L(A, x - 125, y, x + 125, y, (154, 80, 42), 8)
    L(A, x, y - 125, x, y + 125, (154, 80, 42), 8)
    for j in range(24):
        a = j * pi / 12
        D(A, x + 138 * sin(a), y + 138 * cos(a), 5 if j % 2 else 7, lemon)
    for i in range(2):
        for j in range(13):
            v = C + (i * 2 - 1) * (j * 29)
            D(A, v, H - 15, 39, (11, 71, 58))
            D(A, v, H - 38, 14, rose if j % 2 else gold)


def bear(b, x, y, t):
    # Breathing, glances, blinking and a waving paw
    a = sin(2.6 * t) * 0.095
    v = y + 5 * cos(2 * t)
    fur = (203, 108, 44)
    cream = (255, 196, 117)
    choc = (41, 15, 16)
    oval(b, x, v + 115, 86, 106, fur)
    oval(b, x, v + 119, 57, 72, cream)
    for i in [-1, 1]:
        u = x + i * 98
        h = v + 78 - 70 * E(t, 9.5, 11) if i == 1 else v + 84
        if i == 1:
            u += (43 + 23 * sin(5 * t)) * E(t, 9.5, 11)
            h += 16 * sin(t * 5 + 0.7)
        L(b, x + i * 59, v + 111, u, h, choc, 53)
        L(b, x + i * 59, v + 111, u, h, fur, 44)
        D(b, u, h, 37, choc)
        D(b, u, h, 32, fur)
        D(b, u, h + 6, 14, (220, 74, 60))
        for j in [-1, 0, 1]:
            D(b, u + j * 13, h - 12 + 4 * abs(j), 5, cream)
    x += a * 85
    for i in [-1, 1]:
        D(b, x + i * 72, v - 50 + i * a * 82, 32, fur)
        D(b, x + i * 72, v - 50 + i * a * 82, 20, (255, 158, 111))
    oval(b, x, v, 93, 78, fur, -1, a * 57)
    oval(b, x, v + 25, 45, 32, cream)
    oval(b, x, v + 12, 17, 11, choc)
    D(b, x - 4, v + 9, 3, white)
    L(b, x, v + 18, x, v + 29, choc, 4)
    for i in [-1, 1]:
        oval(b, x + i * 10, v + 27, 10, 8, choc, 4, 0, 0, 180)
        u = x + i * 42
        h = v - 5 + i * a * 33
        blink = max(0, cos(2.7 * t)) ** 86
        oval(b, u, h, 11, 15 - 13 * blink, choc)
        if blink < 0.55:
            D(b, u - 3, h - 6, 4, white)
        oval(b, x + i * 65, v + 18, 14, 8, (255, 99, 91))
    # floppy hat
    u = x + 107 + 9 * sin(2 * t)
    poly(
        b,
        [
            (x - 77, v - 47),
            (x - 49, v - 104),
            (x + 19, v - 124),
            (x + 72, v - 108),
            (u, v - 61),
            (x + 53, v - 84),
            (x + 67, v - 49),
        ],
        (230, 25, 39),
    )
    for j in range(13):
        D(b, x - 75 + j * 12, v - 52 - 10 * sin(j * pi / 12), 14, white)
    D(b, u, v - 61, 19, white)
    for i in [-1, 1]:
        oval(b, x + i * 29, v + 92, 34, 19, (19, 135, 94), -1, i * 13)
    D(b, x, v + 92, 14, gold)


def toys(t):
    b = A.copy()
    x, y = clock
    for i, (u, v, z, a) in enumerate(snow[:120]):
        u = (u + 5 * t) % 244 - 122
        v = (v + 24 * t) % 243 - 122
        if u * u + v * v < 13800:
            D(b, x + u, y + v, 1 + z, ice)
    for i in [-1, 1]:
        gear(b, C + 204 * i, belt - 221, 64, i * t * 0.55)
        gear(b, C + 191 * i, belt - 112, 43, -i * t * 0.83)
        gear(b, C + 323 * i, belt - 183, 54, -i * t * 0.72)
    for j in range(62):
        x = j * 17
        y = H * (0.05 if wideview else 0.29) + 32 * sin(x * 0.013 + t * 0.19)
        D(b, x, y, 13, (12, 84, 55))
        D(b, x, y + 8, 5, lemon if j % 3 else rose)
        if j % 6 == 2:
            u = x + 9 * sin(t * 1.5 + j)
            L(b, x, y + 9, u, y + 52, lemon, 2)
            D(b, u, y + 57, 14, rose)
            D(b, u - 4, y + 52, 5, lemon)
    R(b, 0, belt, W, 54, (23, 13, 30))
    R(b, 0, belt, W, 5, gold)
    s = E(t, -1, 6.5)
    x = C - (C + 168) * (1 - s)
    for j in range(-1, W // 50 + 2):
        u = 50 * j + x % 50
        D(b, u, belt + 28, 18, (128, 64, 25))
        D(b, u, belt + 28, 10, dark)
        L(b, u, belt + 28, u + 10 * sin(x / 18), belt + 28 - 10 * cos(x / 18), gold, 4)
    R(b, 0, belt + 53, W, 6, gold)
    for j in [-2, -1, 1, 2]:
        gift(b, x + j * 279, belt, 55, (13, 144, 92))
    y = belt - 124
    R(b, x - 111, y, 222, 124, (102, 18, 22))
    u = E(t, 5.6, 8.1)
    z = E(t, 7.05, 10.1)
    if u:
        halo(b, x, y, 183, col((213, 118, 25), u))
        for j in range(42):
            a = (t * 0.36 + j * 0.618) % 1
            spark(
                b,
                x + sin(j * 81 + t) * (98 + a * 81),
                y - 312 * a * u,
                6 * (1 - a),
                lemon,
            )
    if z:
        tmp = B.copy()
        bear(tmp, x, belt + 104 - ((329 if wideview else 352) * z), t)
        tmp[int(y) :] = 0
        show(b, tmp)
    R(b, x - 114, y, 228, 124, (183, 18, 38))
    R(b, x - 114, y, 27, 124, (127, 16, 43))
    for j in range(8):
        for k in range(3):
            star(b, x - 94 + j * 27, y + 24 + k * 34, 6, (252, 95, 49))
    R(b, x - 14, y, 28, 123, gold)
    R(b, x - 114, y + 45, 228, 20, gold)
    for j in [-1, 1]:
        oval(b, x + j * 34, y + 51, 37, 16, lemon, 7, -j * 24)
    star(b, x, y + 57, 24, lemon)
    a = -1.79 * u

    def at(i, j):
        return x - 114 + i * cos(a) - j * sin(a), y + i * sin(a) + j * cos(a)

    poly(
        b,
        [at(i, j) for i, j in [(0, 0), (234, 0), (234, -31), (0, -31)]],
        (222, 32, 44),
    )
    L(b, *at(0, -29), *at(234, -29), gold, 5)
    L(b, *at(114, 0), *at(114, -31), lemon, 23)
    return b


def space_init():
    global field, power, nebula, treeh
    g = np.random.default_rng(636)
    treeh = 363 if wideview else 416
    field = g.random((7, 12100)).astype("f")
    power = np.array(
        [
            [58, 247, 197],
            [65, 160, 255],
            [198, 118, 255],
            [255, 105, 161],
            [255, 202, 69],
            [247, 253, 209],
        ],
        "f",
    )
    nebula = np.zeros((H, W, 3), "B")
    for j in range(130):
        x = rng.randrange(W)
        y = int(0.72 * H - x * 0.34 + 57 * sin(x * 0.01) + rng.gauss(0, 59))
        halo(
            nebula,
            x,
            y,
            rng.randint(32, 135),
            rng.choice([(9, 3, 12), (4, 5, 14), (13, 3, 7)]),
        )


def planet(b, x, y, r, c, t):
    halo(b, x, y, round(2.4 * r), col(c, 0.43))
    oval(b, x, y, r * 1.74, r * 0.39, col(c, 0.66), 4, -24, 180, 360)
    D(b, x, y, r, c)
    D(b, x + 0.17 * r, y + 0.065 * r, r * 0.9, col(c, 0.48))
    for j in range(5):
        s = (j * 0.38 + t * 0.05) % 1
        oval(
            b,
            x + r * 0.16,
            y + 0.09 * r,
            r * 0.85,
            r * 0.85,
            col(c, 0.81),
            2,
            0,
            152 + s * 110,
            163 + s * 110,
        )
    oval(b, x, y, r * 1.74, r * 0.39, lemon, 4, -24, 0, 180)
    spark(b, x - r * 0.67, y - r * 0.68, 10, white)


def space(t):
    b = night(t)
    cv.add(b, nebula, b)
    top = Y - treeh
    cy = Y - 0.44 * treeh
    planet(
        b,
        C - (236 if wideview else 181) + sin(0.37 * t) * 22,
        cy + (97 if wideview else -69) + 18 * sin(0.51 * t),
        41,
        (214, 94, 187),
        t,
    )
    planet(
        b,
        C + (208 if wideview else 181) + 9 * sin(0.61 * t),
        top + 76 + 21 * cos(0.6 * t),
        31,
        (52, 154, 213),
        t,
    )
    for j in range(6):
        a = (j * 0.16667 + t * 0.13) % 1
        u = (W + 260) * a - 75
        v = H * (0.34 + 0.21 * cos(j * 14)) + (a - 0.5) * H * 0.35
        for k in range(15):
            D(b, u - k * 4, v - k * 4 * 0.35 * H / (W + 260), 1.8, col(ice, 1 - k / 15))
        spark(b, u, v, 5, white)
    q, a, r, z, k, p, m = field
    grow = np.clip((t - 1 - 5.6 * (1 - q) - r * 0.76) / 3.2, 0, 1)
    grow = grow * grow * (3 - 2 * grow)
    angle = q * 37 + a * 2 * pi + t * 0.65 + 4 * (1 - grow)
    rad = (q**0.87 * 162 + 7) * (0.44 + 0.56 * np.sqrt(r)) * (0.58 + 0.42 * (q * 6 % 1))
    radius = rad * grow + (67 + 360 * p) * (1 - grow)
    phase = angle + (1 - grow) * (a * 1.75 + 1.65 * t + 6 * p)
    xx = C + radius * np.cos(phase)
    yy = (
        cy
        + (top + treeh * q - cy) * grow
        + radius * np.sin(phase) * (0.47 - 0.25 * grow)
        + (z - 0.5) * (14 + 99 * (1 - grow))
        - 0.31 * (xx - C) * (1 - grow)
    )
    mask = (xx >= 1) & (xx < W - 1) & (yy >= 1) & (yy < H - 1)
    tone = np.int32(
        np.where(m > 0.83, 4 + k * 1.97, np.where(grow > 0.67, k * 2.24, k * 4))
    )
    rgba = (
        power[tone]
        * (1 - 0.29 * grow[:, None])
        * (0.56 + 0.44 * np.sin(3 * t + 32 * p) ** 2)[:, None]
    )
    cloud = B.copy()
    ix = xx[mask].astype(int)
    iy = yy[mask].astype(int)
    cloud[iy, ix] = np.uint8(rgba[mask])
    cloud = cv.dilate(cloud, np.ones((3, 3), "B"))
    cv.add(b, cloud, b)
    for j in range(0, len(q), 83):
        if mask[j]:
            spark(b, xx[j], yy[j], 7 * max(0, sin(j + 3 * t)) ** 6, white)
    for j in range(3):
        u = np.linspace(0, 1, 340)
        theta = u * pi * 9 - t * 1.49 + j * pi * 0.13
        rad = u * 181 + 9
        x = C + rad * np.cos(theta)
        y = top + u * treeh + 0.2 * rad * np.sin(theta) + j * 4
        lit = t - 2.3 - (1 - u) * 7.36
        for i in range(0, len(x), 2):
            if lit[i] < 0 or (sin(theta[i]) < -0.13 and j > 0):
                continue
            glow = E(lit[i], 0, 1) * (0.74 + 0.26 * cos(i * 0.08 - t * 3))
            if sin(theta[i]) < -0.13:
                glow *= 0.39
            D(
                b,
                x[i],
                y[i],
                4 if j == 0 else 3,
                col([lemon, (255, 116, 34), rose][j], glow),
            )
            if i % 22 == 0 and j == 0 and lit[i] > 0.54:
                spark(b, x[i], y[i], 6 + 5 * sin(t * 3 + i), white)
    for j in range(3):
        u = t * 0.81 + j * 2 * pi / 3
        if sin(u) < -0.04:
            continue
        x = C + 200 * cos(u)
        y = Y - 36 + 66 * sin(u)
        D(b, x, y, 13, [gold, rose, ice][j])
        D(b, x - 4, y - 4, 5, white)
        for k in range(41):
            D(
                b,
                C + 200 * cos(u - k * 0.016),
                Y - 36 + 66 * sin(u - k * 0.016),
                2,
                col(lemon, (1 - k / 41) ** 2),
            )
    for j in range(52):
        h = 0.15 + 0.83 * (j * 0.618 % 1)
        a = t * 0.65 + j * 7.27
        v = E(t, 8 - 4 * h, 10 - 4 * h) * E(sin(a), 0, 0.46)
        if v > 0:
            u = C + h * 148 * cos(a)
            q = top + h * treeh + h * 32 * sin(a)
            D(b, u, q, v * 8, [rose, gold, (246, 65, 182)][j % 3])
            D(b, u - 2, q - 2, 2, white)
    f = E(t, 8.45, 10.2)
    y = top - 16 + 4 * sin(2 * t)
    halo(b, C, y, 141, col((176, 102, 25), f * (0.73 + 0.27 * sin(t * 3))))
    if f:
        for i in range(16):
            a = i * pi / 8 + t * 0.23
            r = f * (44 + 26 * (i % 2) + 65 * exp(-(((t - 10.2) * 2) ** 2)))
            L(b, C, y, C + cos(a) * r, y + sin(a) * r, col(gold, 0.69 * f), 2)
        star(b, C, y, 36 * f, lemon, 0.13 * sin(2 * t))
        spark(b, C, y, 21 * f, white)
    return b
