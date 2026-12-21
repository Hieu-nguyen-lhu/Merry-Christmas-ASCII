from art import *
from music import seconds
from display import Display
import imageio_ffmpeg as ff, subprocess as sp
from PIL import Image

F = ff.get_ffmpeg_exe()
titles = ["", "Dai-Sanh-Co-Tich", "Lang-Giang-Sinh", "Dem-Cuc-Quang", "Qua-Cau-Tuyet"]


def smooth(x):
    k = max(0, min(1, x))
    return k * k * (3 - 2 * k)


def ease(t, a, b):
    return smooth((t - a) / (b - a))


def pt(x, y):
    return round(x), round(y)


def stroke(b, x, y, X, Y, c, w=3):
    cv.line(b, pt(x, y), pt(X, Y), c, w, cv.LINE_AA)


def starburst(b, x, y, r, c):
    for dx, dy in [(r, 0), (0, 1.38 * r), (0.41 * r, 0.41 * r), (0.41 * r, -0.41 * r)]:
        stroke(b, x - dx, y - dy, x + dx, y + dy, c, 3)


def flake(b, x, y, r, c):
    for i in range(6):
        u = i * pi / 3
        stroke(b, x, y, x + r * cos(u), y + r * sin(u), c, 3)
        for j in [-1, 1]:
            a = x + 0.62 * r * cos(u)
            d = y + 0.62 * r * sin(u)
            stroke(b, a, d, a + 0.31 * r * cos(u + j), d + 0.31 * r * sin(u + j), c, 2)


Y, X = np.mgrid[:256, :144].astype("f") * 5
wy, wx = np.mgrid[:201, :720].astype("f")


def init(n):
    global N, stages, lights, stars, storm, rr, base
    N = n
    stages, lights = design(n)
    rr = random.Random(349 + n)
    stars = [
        (rr.randrange(720), rr.randrange(60, 688), rr.random() * 6.28)
        for i in range(150)
    ]
    storm = [
        (
            rr.randrange(720),
            rr.randrange(1280),
            rr.uniform(26, 102),
            rr.uniform(0.4, 1.4),
        )
        for i in range(225)
    ]
    base = np.zeros((H, W, 3), np.uint8)
    if n == 1:
        for x in range(0, 720, 32):
            stroke(base, x, 320, x, 1030, (46, 13, 11), 16)
    else:
        for y in range(1230):
            base[y] = [
                int(k * (0.15 + 0.78 * exp(-(((y - 714) / 310) ** 2))))
                for k in [(10, 24, 55), (23, 13, 68), (26, 18, 61)][n - 2]
            ]
    prepare()


def glow(b, x, y, r, c, k=1):
    if k <= 0:
        return
    a = max(0, int(x - r))
    z = min(W, int(x + r) + 1)
    d = max(0, int(y - r))
    f = min(H, int(y + r) + 1)
    if z <= a or f <= d:
        return
    h = max(1, int(r / 5))
    u = np.linspace(-1, 1, 2 * h + 1, dtype="f")
    m = np.exp(-4 * (u[:, None] ** 2 + u**2))
    patch = cv.resize(
        (m[:, :, None] * np.array(c) * k).clip(0, 255).astype("B"),
        (2 * r + 1, 2 * r + 1),
    )
    i = d - int(y) + r
    j = a - int(x) + r
    b[d:f, a:z] = cv.add(b[d:f, a:z], patch[i : i + f - d, j : j + z - a])


def prepare():
    global sprites, embers, writing
    sprites = []
    old = np.zeros_like(base)
    for lo, hi, src, cnt, way in stages:
        changes = cv.inRange(cv.absdiff(src, old), (0, 0, 0), (0, 0, 0)) == 0
        x, y, w, h = cv.boundingRect(changes.astype("B"))
        crop = np.s_[y : y + h, x : x + w]
        rgba = np.dstack(
            (src[crop] * changes[crop][:, :, None], 255 * changes[crop].astype("B"))
        )
        sprites.append((x, y, w, h, rgba))
        old = src
    r = random.Random(N * 237)
    embers = [(r.random(), r.random(), r.random()) for _ in range(185)]


def put(b, p, sx=1.0, sy=1.0, dx=0, dy=0, angle=0, pivot=0.5, part=None):
    x, y, w, h, pix = p
    if sx <= 0.001 or sy <= 0.001:
        return
    if part is not None:
        a, z = part
        pix = pix[a:z]
        h = len(pix)
        y += a
    if min(h, w) == 0:
        return
    if max(abs(sx - 1), abs(sy - 1), abs(dx), abs(dy), abs(angle)) < 0.001:
        cv.copyTo(pix[:, :, :3], pix[:, :, 3], b[y : y + h, x : x + w])
        return
    m = cv.getRotationMatrix2D((w / 2, h * pivot), angle, 1)
    m[:, 0] *= sx
    m[:, 1] *= sy
    m[:, 2] = [x + w * 0.5 + dx, y + h * pivot + dy] - m[:, :2] @ np.array(
        [w * 0.5, h * pivot]
    )
    corners = m @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]])
    l, r = max(0, int(corners[0].min()) - 1), min(W, int(corners[0].max()) + 2)
    top, bot = max(0, int(corners[1].min()) - 1), min(H, int(corners[1].max()) + 2)
    if r <= l or bot <= top:
        return
    m[:, 2] -= [l, top]
    pic = cv.warpAffine(pix, m, (r - l, bot - top))
    dest = b[top:bot, l:r]
    dest[:] = cv.add(
        pic[:, :, :3],
        cv.multiply(
            dest, cv.cvtColor(255 - pic[:, :, 3], cv.COLOR_GRAY2RGB), scale=1 / 255
        ),
    )


def pop(t):
    return (
        0 if t <= 0 else (1 if t >= 1 else 1 + (t - 1) ** 2 * (3.22 * (t - 1) + 2.22))
    )


def burst(b, x, y, age, r, c, num=24):
    if not 0 < age < 1:
        return
    for u, v, z in embers[:num]:
        rad = (1 - (1 - age) ** 3) * r * (0.4 + 0.6 * z)
        xx = x + rad * cos(6.28 * u)
        yy = y + rad * sin(6.28 * u) + r * 0.51 * age * age
        cv.circle(
            b,
            pt(xx, yy),
            1 + int(v * 6 * (1 - age)),
            tuple(int(i * (1 - age**2)) for i in c),
            -1,
        )


def conifer(b, t, n, begin, end):
    # Branch tiers expand from the rooted trunk. Bright ornaments land after the needles unfold.
    x, y, h = [
        None,
        (332, 962, 448),
        (473, 985, 433),
        (389, 956, 401),
        (433, 985, 354),
    ][n]
    span = end - begin
    u = (t - begin) / span
    stroke(b, x, y, x, y - h * ease(u, 0, 0.72), (113, 61, 18), 11)
    for j in range(9, -1, -1):
        q = (u - (9 - j) * 0.059) / 0.29
        f = pop(q)
        if f < 0.01:
            continue
        w = (0.06 + 0.024 * j) * h * f
        yy = y - h + (0.14 + j * 0.087) * h
        wind = sin(t * 1.72 + j * 0.54) * 3
        cv.fillPoly(
            b,
            [
                np.int32(
                    [
                        (x - w, yy + 27 * f),
                        (x, yy - 63 * f),
                        (x + w, yy + 27 * f),
                        (x, yy + 13 * f),
                    ]
                )
            ],
            (6, 69, 69 if N == 3 else 39),
        )
        for k in range(34):
            v = 2 * k / 33 - 1
            a = x + w * v + wind
            z = yy + h * (abs(v) - 1) * 0.112 * f + 6 * sin(31 * k + j)
            tone = round(85 + 41 * cos(k * 13 + j) + 20 * sin(t * 2 + j))
            stroke(
                b,
                a,
                z,
                a + 0.13 * w * v,
                z + f * (26 + 9 * sin(k * 11 + j + t * 2)),
                (9, tone, round(tone * (1.43 if n == 3 else 0.69))),
                9,
            )
        if q > 1:
            for k in range(11):
                v = k / 5 - 1
                xx = x + wind + w * v
                z = yy + h * (0.038 - 0.047 * v * v + 0.014 * v * (-1) ** j)
                dt = t - (begin + span * (0.42 + 0.032 * (9 - j) + 0.013 * k))
                if dt < 0:
                    continue
                if k % 4 == 1:
                    if dt < 0.59:
                        z -= min(380, yy - 275) * (1 - (dt / 0.59) ** 2)
                        xx += sin(dt * 6 + j) * 44 * (1 - dt / 0.59)
                    else:
                        z -= abs(sin((dt - 0.59) * 13)) * 14 * exp(-6 * (dt - 0.59))
                        burst(b, xx, z, (dt - 0.59) * 3, 27, gold, 6)
                    cv.circle(b, pt(xx, z), 10, [ruby, pink, gold][(k + j) % 3], -1)
                    cv.circle(b, pt(xx - 2, z - 4), 3, white, -1)
                else:
                    col = [cream, ice, gold][(j + k) % 3]
                    p = 0.5 + 0.5 * sin(t * 4 + j * 2 + k)
                    cv.circle(b, pt(xx, z), round(4 + p * 3), col, -1)
                    if p > 0.82:
                        starburst(b, xx, z, 12 * p, col)
    if u > 0.83:
        f = pop((u - 0.83) / 0.17)
        a = pi * 0.8 * (1 - min(1, (u - 0.83) / 0.17))
        cv.fillPoly(
            b,
            [
                np.array(
                    [
                        (
                            x + sin(a + i * pi / 5) * f * (38 if i % 2 == 0 else 15),
                            y
                            - h
                            - cos(a + i * pi / 5) * f * (38 if i % 2 == 0 else 15),
                        )
                        for i in range(10)
                    ],
                    "i",
                )
            ],
            cream,
        )
        burst(b, x, y - h, (t - end + 0.2) / 1.16, 124, gold, 43)


def layer(t):
    b = base.copy()
    if N == 1:
        put(b, sprites[0])
        put(b, sprites[1])
        put(b, sprites[2], dy=230 * (1 - pop((t - 0.48) / 2.55)))
        put(b, sprites[3], sy=pop((t - 2.52) / 1.3), pivot=1)
        q = pop((t - 1.36) / 3.32)
        put(
            b,
            sprites[4],
            dy=-528 * (1 - q),
            angle=sin(2.82 * t) * (1.5 + 7 * exp(-max(0, t - 3))),
            pivot=0,
        )
        for j in range(21):
            x = 144 + j * 22
            dt = t - 3.04 - 0.05 * j
            if dt > 0:
                yy = 858 - 1.96 * (abs(356 - x) - 155)
                if abs(356 - x) > 145:
                    starburst(b, x, yy, 8 + 3 * sin(t * 3 + j), gold)
        for j in range(9):
            x = 229 + j * 32
            if t > 4.5 + 0.1 * j:
                starburst(b, x, 351, 12 + 5 * sin(j + 4 * t), cream)
        conifer(b, t, 1, 5.62, 11.6)
        for j in range(10):
            obj = sprites[6 + j]
            x, y, w, h, _ = obj
            age = t - (11.64 + j * 0.395)
            u = min(1, max(0, age / 0.78))
            if age < 0:
                continue
            delta = age - 0.78
            bounce = 0 if delta < 0 else abs(sin(delta * 13)) * 73 * exp(-5 * delta)
            squash = 0 if delta < 0 else 0.19 * cos(27 * delta) * exp(-9 * delta)
            put(
                b,
                obj,
                1 + squash,
                1 - squash,
                (-1) ** j * 82 * (1 - u),
                -(y + 100) * (1 - u * u) - bounce,
                (-1) ** j * 43 * (1 - u),
                1,
            )
            burst(b, x + w / 2, y + h, delta * 1.8, 69, cream, 17)
    elif N in (2, 4):
        put(b, sprites[0])
        put(b, sprites[1], sy=pop(t / 1.6), pivot=1)
        g = N == 4
        start = 1.82 if g else 0.68
        q = pop((t - start) / 1.85)
        put(b, sprites[2], sy=q, pivot=1)
        cx, cy = (341, 631) if g else (255, 604)
        if q == 1:
            cv.circle(b, (cx, cy), 35, (29, 24, 58), -1)
            a = 2 * pi * (1 - ease(t, start + 2, 13.8))
            for r, z in [(31, a * 3), (21, a * 0.28)]:
                stroke(b, cx, cy, cx - r * sin(z), cy - r * cos(z), cream, 5)
            burst(b, cx, cy, (t - 13.82) / 1.2, 98, cream)
        for j in range(4 if g else 3):
            p = sprites[3 + j]
            x, y, w, h, pix = p
            age = t - ((3.25 + j * 1.12) if g else (2.27 + j * 1.54))
            if age < 0:
                continue
            cut = int(h * 0.39)
            put(b, p, sy=pop(age / 0.86), pivot=1, part=(cut, h))
            if age > 0.24:
                r = min(1, (age - 0.24) / 0.77)
                put(
                    b,
                    p,
                    dy=-340 * (1 - r * r)
                    - 10 * abs(sin((age - 1.01) * 16)) * exp(-7 * max(0, age - 1.01)),
                    angle=(1 - r) * (26 if j % 2 else -26),
                    part=(0, cut),
                )
            burst(b, x + w * 0.5, y + cut, (age - 1.01) / 0.65, w * 0.6, ice)
            if age < 1.44:
                for k in range(2):
                    if age < 1.23 + 0.18 * k:
                        xx = int(x + w * (0.29 + 0.42 * k))
                        yy = y + h - pop(age / 0.86) * (h * 0.52)
                        cv.rectangle(
                            b,
                            pt(xx - 15, yy),
                            pt(xx + 15, yy + 30 * pop(age / 0.86)),
                            (34, 22, 42),
                            -1,
                        )
        conifer(b, t, N, 7.8 if g else 6.6, 12 if g else 11.3)
        for j in range(2):
            put(b, sprites[(-2 + j)], sy=pop((t - 11.55 - 0.68 * j) / 1.08), pivot=1)
    else:
        for j in range(4):
            put(
                b,
                sprites[j],
                dy=(1 - ease(t, 0.48 * j, 0.48 * j + 2)) * [0, 220, 185, 240][j],
            )
        put(b, sprites[5], dx=121 * (1 - ease(t, 1, 9)), dy=185 * (1 - ease(t, 1, 9)))
        conifer(b, t, 3, 4.3, 10)
    return b


def motion(b, t):
    if N == 1:
        # Travelling footlights down the red carpet
        for i in range(16):
            for side in [-1, 1]:
                y = 976 + 14 * i
                x = 353 + side * (101 + 14 * i)
                g = 0.5 + 0.5 * cos(5 * t - 0.7 * i)
                starburst(b, x, y, 4 + g * 9, gold)
        if 4.18 < t < 5.6:
            burst(b, 584, 896, (t - 4.18) / 1.42, 154, gold, 64)
    if N == 2:
        if t < 3.7:
            q = ease(t, 0, 3.7)
            for u, v, j in embers:
                z = (j + q * 0.84) % 1
                scale = 1 + 3.8 * z**3
                x = 350 + scale * (u - 0.5) * 642
                y = 661 + scale * (v - 0.5) * 680
                if 0 < x < 720 and 278 < y < 1167:
                    flake(b, x, y, (6 + z**5 * 29) * (1 - q), white)
        if 14 < t < 23.5:
            for u, v, j in embers[:67]:
                x = 951 - 105 * (t - 14) + 33 + u * 184
                cv.circle(
                    b,
                    pt(x, 424 + 29 * sin(t * 1.2 - u) + v * 52 * u),
                    round(4 * (1 - u)),
                    gold,
                    -1,
                )
    if N == 3:
        if 0.26 < t < 2.64:
            for j in range(52):
                q = (t - 0.26 - j * 0.011) / 1.79
                if 0 < q < 1:
                    x = -32 + 620 * q
                    y = 371 + 118 * q * q
                    cv.circle(
                        b,
                        pt(x, y + sin(j * 11) * j * 0.29),
                        round(8 * (1 - j / 52)),
                        (168, 239, 255),
                        -1,
                    )
                    if not j:
                        starburst(b, x, y, 38, white)
        burst(b, 588, 489, (t - 2.05) / 1.4, 198, ice, 91)
        for j in range(18):
            dt = t - 4.51 - j * 0.334
            if 0 < dt < 1.71:
                x = round(135 + j * 27)
                y = 1030 + round(84 * sin(41 * j) ** 2)
                cv.ellipse(
                    b,
                    (x, y),
                    (int(86 * dt), int(17 * dt)),
                    0,
                    0,
                    360,
                    tuple(int(c * (1 - dt / 1.71)) for c in ice),
                    3,
                )
                q = ease(dt, 0, 1.4)
                xx = x + (389 + 76 * sin(j * 17) - x) * q + 86 * sin(pi * q) * sin(j)
                yy = y + (881 - j * 16 - y) * q
                starburst(b, xx, yy, 11 + 5 * sin(pi * q), cream)
                burst(b, xx, yy, (dt - 1.38) * 3.2, 35, white, 10)
        for j in range(34):
            f = (t - 6.3 - j * 0.21) / 1.7
            if 0 < f < 1:
                cv.circle(
                    b,
                    pt(
                        389 + sin(j * 2) * 111 + 13 * sin(f * 8),
                        650 + j % 5 * 47 + 213 * f * f,
                    ),
                    4,
                    ice,
                    -1,
                )
    if N == 4:
        if t < 5.65:
            for i, (u, v, j) in enumerate(embers):
                p = ease(t, 0, 2.58)
                a = 6.283 * u + (1 - p) * 4.8
                r = 310 + (1 - p) * (v - 0.3) * 760 - 315 * ease(t, 3, 5.6)
                x = 351 + r * cos(a)
                y = 680 + r * sin(a)
                if 0 < x < 720 and 270 < y < 1160:
                    cv.circle(
                        b,
                        pt(x, y),
                        round((3 + 6 * j) * (1 - ease(t, 3, 5.62))),
                        ice,
                        -1,
                    )
        if 0 < t < 4.3:
            for j in range(45):
                q = ease(t, 0.013 * j, 2.3 + j * 0.018)
                u = 2 * pi * j / 45 + 3.2 * (1 - q)
                x = 350 + (311 + 120 * (1 - q)) * cos(u)
                y = 680 + (311 + 120 * (1 - q)) * sin(u)
                length = 43 * q * (1 - ease(t, 3, 4.25))
                if length > 1:
                    stroke(b, x, y, x - length * sin(u), y + length * cos(u), ice, 6)
        if t > 17.4:
            for j in range(35):
                p = ease(t, 17.4 + j * 0.056, 19.4 + j * 0.056)
                if p == 0:
                    continue
                u = 0.18 * j + (1 - p) * 1.4
                r = 304 + 335 * (1 - p)
                xx = 347 + r * cos(u)
                yy = 698 + r * sin(u)
                if 0 < xx < 720:
                    stroke(b, xx, yy, xx - 41 * sin(u), yy + 41 * cos(u), ice, 5)
                    if p < 1:
                        starburst(b, xx, yy, 14, gold)
        if t > 21:
            age = t - 21
            v = sin(age * 15) * exp(-1.84 * age)
            m = cv.getRotationMatrix2D((347, 1060), 6 * v, 1)
            b[:] = cv.warpAffine(b, m, (720, 1280))
            for u, q, j in embers:
                p = age / (3.2 + 3.1 * q)
                if p > 1:
                    continue
                x = 345 + (u - 0.5) * 465 + 24 * sin(p * 11 + j * 4)
                y = 931 - 4 * p * (1 - p) * (292 + 210 * j)
                if (x - 347) ** 2 + (y - 698) ** 2 < 290**2:
                    cv.circle(b, pt(x, y), int(2 + j * 3), white, -1)
        if t > 21.2:
            a = 3.16 + (t - 21.2) * 0.71
            starburst(b, 347 + 281 * cos(a), 698 + 281 * sin(a), 29, white)


def snowfall(b, t, indoor=False):
    for i, (x, y, v, s) in enumerate(storm):
        xx = int((x + sin(t * 0.8 + y) * 22 + v * t * 0.18) % 720)
        yy = int((y + t * v) % 1280)
        if indoor and (yy > 677 or yy < 350 or b[yy, xx, 2] != 86):
            continue
        if not indoor and (yy < 360 or yy > 1152):
            continue
        if i % 28 == 0 and not indoor:
            flake(b, xx, yy, 10 * s, ice)
        else:
            cv.circle(b, (xx, yy), round(1.7 * s + v * 0.016), ice, -1, cv.LINE_AA)


def interior(b, t):
    snowfall(b, t, True)
    # Velvet drapes part, uncovering the hall.
    k = 1 - ease(t, 0, 2.84)
    for side in [-1, 1]:
        for j in range(22):
            x = (720 if side == 1 else 0) - side * (j / 21) * (38 + 346 * k)
            stroke(
                b,
                x,
                316,
                x * 0.96 + 15,
                1008,
                (int(81 + 58 * cos(j * 1.87)), 9, 27),
                max(3, int(25 * k)),
            )
        for h in range(3):
            x = 360 + side * (314 - 342 * k)
            stroke(
                b,
                x + h * side * 6,
                317,
                x + h * side * 6,
                998,
                gold if h == 0 else (132, 66, 14),
                4,
            )
    if t > 4.2:
        f = ease(t, 4.2, 6)
        for j in range(52):
            u = (t * (0.7 + j % 8 * 0.048) + j * 0.61) % 1
            x = 586 + 45 * sin(j * 7) * (1 - 0.53 * u) + 9 * sin(6 * t + u * 5)
            y = 967 - f * u * (96 + 27 * sin(j * 3 + t * 5))
            cv.circle(
                b,
                pt(x, y),
                int((17 - 14 * u) * f),
                (255, round(123 + 111 * (1 - u)), 28),
                -1,
            )
        glow(b, 588, 941, 142, cream, f * (0.64 + 0.14 * sin(8 * t)))
        for j in range(17):
            u = (j * 0.42 + t * 0.45) % 1
            cv.circle(
                b, pt(578 + 65 * sin(20 * j + u * 4), 942 - u * f * 170), 3, gold, -1
            )
    if t > 7.4:
        for j in range(17):
            x = 228 + 16 * j
            y = 399 + 49 * sin(pi * j / 16) + 7 * sin(2 * t + j)
            stroke(b, x, y - 18, x, y, cream, 2)
            cv.circle(b, pt(x, y), 5, ice, -1)
        glow(b, 352, 406, 162, gold, 0.22 + 0.12 * sin(2 * t))
    if t > 12:
        for j in range(5):
            x = 53 + j * 26
            y = 1003 - j % 3 * 29
            cv.rectangle(b, (x - 9, y), (x + 10, 1037), cream, -1)
            cv.ellipse(
                b, pt(x + 3 * sin(t * 4 + j), y - 13), (5, 12), 0, 0, 360, gold, -1
            )
        glow(b, 109, 991, 99, gold, 0.39 + 0.13 * sin(7 * t))
    for j in range(78):
        x = 50 + j * 8
        y = 1086 + (j * 37) % 113
        stroke(b, x, y, x + 9, y, (int(78 + 38 * sin(j + t * 2)), 29, 13), 3)


def village(b, t):
    snowfall(b, t)
    if N == 2:
        for j, (x, y, c) in enumerate(
            [(130, 476, gold), (491, 379, pink), (607, 520, ice)]
        ):
            if t < 15 + 1.42 * j:
                continue
            u = ((t - 15 - 1.42 * j) / 4.8) % 1
            if u < 0.16:
                yy = y + 315 * (1 - u / 0.16)
                stroke(b, x, yy, x, yy + 40, cream, 4)
            elif u < 0.86:
                k = (u - 0.16) / 0.7
                for m in range(34):
                    p = pi * m / 17

                    def spark(h):
                        r = (1 - (1 - h) ** 4) * (103 + 34 * sin(m * 41))
                        return pt(x + r * sin(p), y + r * cos(p) + 124 * h * h)

                    cv.line(
                        b,
                        spark(max(0, k - 0.17)),
                        spark(k),
                        tuple(int(q * (1 - k) ** 0.66) for q in c),
                        4,
                    )
                    if k < 0.68:
                        cv.circle(b, spark(k), 3, white, -1)
                glow(b, x, y, 101, c, 0.56 * (1 - k) ** 4)
        if 14 < t < 24:
            x = 951 - 105 * (t - 14)
            y = 424 + 27 * sin(1.2 * t)
            for j in range(3):
                u = x - 194 + j * 58
                v = y - 10 + 9 * sin(5 * t + j)
                cv.ellipse(b, pt(u, v), (22, 10), 0, 0, 360, gold, -1)
                cv.circle(b, pt(u - 23, v - 15), 9, cream, -1)
                for h in [-1, 1]:
                    stroke(b, u - 21, v - 16, u - 21 + h * 9, v - 36, gold, 4)
                    stroke(
                        b,
                        u + h * 11,
                        v,
                        u + h * 18 + 10 * sin(7 * t + h),
                        v + 20,
                        cream,
                        5,
                    )
                stroke(b, u, v - 1, u - 21, v - 12, gold, 7)
            stroke(b, x - 182, y, x, y, gold, 2)
            cv.ellipse(b, pt(x, y), (39, 19), 0, 0, 180, ruby, -1)
            cv.circle(b, pt(x, y - 13), 15, ruby, -1)
            cv.circle(b, pt(x - 9, y - 14), 9, white, -1)
            stroke(b, x - 39, y + 21, x + 42, y + 21, gold, 5)
            for j in range(28):
                cv.circle(b, pt(x + 46 + j * 7, y + 15 * sin(j + t * 4)), 3, gold, -1)
    for j, (x, y) in enumerate(
        [(115, 762), (405, 796), (673, 732)]
        if N == 2
        else [(129, 759), (243, 798), (584, 731)]
    ):
        if t < 4.9 + j * 1.41:
            continue
        for i in range(8):
            u = (t * 0.34 + i / 8) % 1
            cv.circle(
                b,
                pt(x + 15 * sin(u * 5 + t), y - u * 108),
                int(4 + 8 * u),
                tuple(int(q * (1 - u)) for q in (93, 114, 141)),
                -1,
            )
    if t > 13.4 or (N == 4 and t > 10):
        for x in [238, 649]:
            glow(b, x, 913, 79, gold, 0.46 + 0.07 * sin(3 * t + x))


def aurora(b, t):
    k = ease(t, 2.05, 6.5)
    if k:
        curtains = np.zeros((*Y.shape, 3), "f")
        for j, c in enumerate([(14, 222, 160), (113, 42, 243), (14, 159, 255)]):
            axis = (
                402
                + j * 38
                + 81 * np.sin(X * 0.009 + t * 0.59 + j * 0.8)
                + 29 * np.cos(X * 0.021 + t * 0.91)
            )
            power = np.exp(-abs(Y - axis) / np.where(Y < axis, 73, 14)) * (
                0.62 + 0.24 * np.cos(X * 0.046 + t) + 0.14 * np.cos(X * 0.36 + t * 1.4)
            )
            curtains += power[:, :, None] * np.array(c)
        curtains *= np.clip((Y - 280) / 107, 0, 1)[:, :, None] * k
        sky = cv.resize(curtains[:155].clip(0, 255).astype("B"), (W, 775))
        mask = cv.inRange(b[:775], (0, 0, 0), (24, 16, 70))
        cv.add(b[:775], sky, b[:775], mask)
    for j in range(97):
        u = (t * 0.21 + j * 0.62) % 1
        if t > 10 + j * 0.083:
            x = 383 + (100 + 211 * u) * sin(j * 75 + u * 2)
            cv.circle(b, pt(x, 934 - 590 * u), int(4 * sin(pi * u)), cream, -1)
    reflect = cv.resize(b[381:942][::-1], (W, 201), interpolation=cv.INTER_AREA)
    r = cv.remap(
        reflect,
        wx + 5 * np.sin(wy * 0.33 + t * 3) + 3 * np.cos(wy * 0.8 + t * 4),
        wy + 2 * np.sin(wx * 0.06 + t * 2 + wy * 0.1),
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REFLECT,
    )
    b[991:1192] = cv.addWeighted(b[991:1192], 0.34, r, 0.72, 0)
    for j in range(63):
        x = 354 + 255 * sin(j * 22.31) + 11 * sin(t * 1.85 + j)
        y = 1000 + (j * 37) % 176
        stroke(b, x, y, x + 17 + 11 * sin(j + t * 3), y, (41, 103, 140), 2)
    snowfall(b, t)


def sphere(b, t):
    k = ease(t, 12.1, 21.13)
    if not k:
        return b
    r = round(716 - 408 * k)
    cx = 347
    cy = 698
    side = cv.copyMakeBorder(b, 0, 0, 200, 200, cv.BORDER_REFLECT)
    m = cv.getRotationMatrix2D((560, 751), 0, 1 - 0.35 * k)
    m[:, 2] += np.array([cx - 560 + (360 - cx) * (1 - k), (cy - 751) * k])
    g = cv.warpAffine(side, m, (720, 1280))
    outer = np.zeros_like(g)
    for j in range(37):
        x = (j * 83 + 24) % 720
        y = (j * 321) % 1178
        cv.circle(outer, (x, y), int(4 + 2 * sin(t + j)), (78, 53, 36), -1)
    mask = np.zeros((1280, 720), "B")
    cv.circle(mask, (cx, cy), r, 255, -1)
    cv.copyTo(g, mask, outer)
    for d, c, w in [(0, ice, 6), (-10, (38, 91, 158), 5), (-23, (20, 45, 82), 5)]:
        cv.circle(outer, (cx, cy), r + d, c, w, cv.LINE_AA)
    for a, h in [(192, 242), (295, 337), (12, 43)]:
        cv.ellipse(outer, (cx, cy), (r - 38, r - 38), 0, a, h, ice, 6)
    for j in range(25):
        u = j * pi / 12.5 + t * 0.104
        starburst(
            outer,
            cx + r * cos(u),
            cy + r * sin(u),
            4 + 16 * max(0, sin(t * 2.8 + j)) ** 10,
            cream,
        )
    y = cy + r - 60
    for i in range(12):
        cv.ellipse(
            outer,
            (cx, y + i * 10),
            (224 + i * 4, 44),
            0,
            0,
            360,
            [gold, (118, 36, 30), (135, 46, 23), (70, 13, 28)][i % 4],
            -1,
        )
    cv.ellipse(outer, (cx, y), (221, 40), 0, 0, 360, cream, 7)
    for j in range(13):
        cv.circle(outer, (cx - 204 + j * 34, y + 98), 7, cream, -1)
    for j in [-1, 0, 1]:
        flake(outer, cx + j * 57, y + 53, 22, cream)
    return outer


def finish(b, t):
    # Animated garlands follow catenary curves with staggered light pulses.
    if N in (1, 2):
        amount = ease(t, 2.1, 5.8) if N == 1 else ease(t, 6, 10.8)
        for sign in [-1, 1]:
            old = None
            for j in range(1, 68):
                u = j / 67
                if u > amount:
                    break
                if N == 1:
                    x = 357 + sign * (346 - 211 * u)
                    y = (
                        461
                        + 316 * u
                        + 62 * sin(2 * pi * u) ** 2
                        + 4 * sin(2 * t + 11 * u)
                    )
                else:
                    x = 360 + sign * (365 - 354 * u)
                    y = 415 + 33 * u + 105 * sin(pi * u) + 4 * sin(t * 1.77 + u * 5)
                if old:
                    cv.line(
                        b,
                        old,
                        pt(x, y),
                        (26, 103, 67) if N == 1 else (128, 69, 40),
                        10 if N == 1 else 3,
                    )
                old = pt(x, y)
                if j % 5 == 0:
                    power = 0.5 + 0.5 * cos(6 * t - j * 0.38)
                    cv.circle(
                        b,
                        pt(x, y + 6),
                        round(5 + power * 3),
                        [gold, ruby, ice][j % 3],
                        -1,
                    )
                    if power > 0.72:
                        starburst(b, x, y + 6, 11 * power, cream)
                if N == 1 and j % 20 == 0:
                    xx = x + 6 * sin(t * 2 + j)
                    stroke(b, x, y, xx, y + 28, gold)
                    cv.circle(b, pt(xx, y + 34), 13, ruby, -1)
                    cv.circle(b, pt(xx - 4, y + 30), 4, white, -1)
    if N == 1:
        for j in range(110):
            u, v, k = embers[j]
            age = (t * 0.16 + k) % 1
            if 5 < t and v < 0.68:
                x = 592 + 76 * sin(u * 24 + age * 3)
                y = 953 - 215 * age
                cv.circle(b, pt(x, y), round(3 * (1 - age)), (233, 118, 41), -1)
        if t > 4:
            for side in [-1, 1]:
                xx = 338 + side * 115
                for j in range(6):
                    y = 1018 + j * 19
                    starburst(b, xx + side * 28 * j, y, 5 + 5 * sin(j - t * 3), gold)
    elif N == 2:
        for j in range(25):
            age = (t * 0.39 + j * 0.31) % 1
            if t > 13.81 and age < 0.55:
                theta = 2 * pi * j / 25
                x = 255 + sin(theta) * (57 + 74 * age)
                y = 604 + cos(theta) * (57 + 74 * age)
                cv.circle(b, pt(x, y), round(4 * (1 - age)), cream, -1)
        for j in range(11):
            p = (t - 2 * j) % 5
            if t > 10 + j * 0.45 and p < 1.21:
                x = 45 + (j * 153) % 628
                starburst(b, x, 1027 + 32 * sin(j), 16 * sin(p * 2.59), ice)
    elif N == 3:
        for i in range(4):
            u = (t - 8 - 6 * i) / 1.72
            if 0 < u < 1:
                x = 622 - 420 * u
                y = 375 + 130 * u * u
                for k in range(20):
                    stroke(
                        b,
                        x + 6 * k,
                        y - 2 * k,
                        x + 6 * k + 6,
                        y - 2 * k - 2,
                        tuple(int(v * (1 - k / 20)) for v in ice),
                        4,
                    )
                starburst(b, x, y, 21 * sin(pi * u), white)
        if t > 7:
            for i in range(6):
                p = (t * 0.34 + i * 0.34) % 1
                xx = 182 + 73 * i
                cv.ellipse(
                    b,
                    (xx, 1032 + int(56 * sin(12 * i))),
                    (int(105 * p), int(13 * p)),
                    0,
                    0,
                    360,
                    tuple(int(c * (1 - p) * 0.74) for c in ice),
                    3,
                )
    else:
        if t > 19.6:
            k = ease(t, 19.6, 21.3)
            for j in range(2):
                a = 194 + j * 94 + 18 * sin(1.49 * t + j)
                cv.ellipse(
                    b,
                    (347, 698),
                    (274, 277),
                    0,
                    a,
                    a + 26,
                    tuple(int(q * k) for q in ice),
                    7,
                )
            for j in range(7):
                xx = 347 + (j - 3) * 76
                yy = 1077 + int(7 * cos(j))
                starburst(b, xx, yy, k * (6 + 4 * cos(t * 4 + j)), gold)
    # Near-field snowfall has a faster drift and a different focus plane.
    if N != 1:
        for j in range(16):
            u, v, z = embers[j]
            y = int(1240 * ((t * (0.058 + z * 0.051) + u) % 1))
            x = int(v * 720 + 44 * sin(j + t * 0.81))
            if 355 < y < 1130:
                radius = (10 + 12 * z) * min(1, (y - 355) / 80, (1130 - y) / 80)
                for i in range(3):
                    a = t * 0.69 + j + i * pi / 3
                    stroke(
                        b,
                        x + radius * sin(a),
                        y + radius * cos(a),
                        x - radius * sin(a),
                        y - radius * cos(a),
                        ice,
                        3,
                    )


def timeline(clock):
    if clock < 8:
        return clock * 0.6
    if clock < 12:
        h = clock - 8
        return 4.8 + 0.6 * h + 0.05 * h * h
    return clock - 4


def image(t):
    b = layer(t)
    if N != 1:
        for x, y, u in stars:
            if b[y, x, 2] < 71 and y > 318:
                cv.circle(b, (x, y), round(2 + 1.7 * sin(t * 1.54 + u)), ice, -1)
    if N == 1:
        interior(b, t)
    elif N == 3:
        aurora(b, t)
    else:
        village(b, t)
    for i, (x, y, start) in enumerate(
        [(332, 510, 11.6), (473, 548, 11.3), (389, 551, 10), (433, 649, 8.4)]
    ):
        if i == N - 1 and t > start:
            k = ease(t, start, start + 0.6) * (0.65 + 0.33 * sin(t * 3))
            glow(b, x, y, 84, cream, k * 0.74)
            starburst(b, x, y, 31 + 22 * k, white)
    if N == 4:
        b = sphere(b, t)
    else:
        scale = [
            0,
            1.096 - 0.075 * ease(t, 1, 19),
            1.04 + 0.026 * cos(t * 0.24) + 0.52 * (1 - ease(t, 0, 3.66)),
            1.035 + 0.025 * sin(0.16 * t),
            0,
        ][N]
        m = cv.getRotationMatrix2D((348, 719), 0, scale)
        m[:, 2] += [8 * sin(0.29 * t), 5 * cos(t * 0.42)]
        b = cv.warpAffine(b, m, (W, H), borderMode=cv.BORDER_REFLECT)
    motion(b, t)
    finish(b, t)
    # Dark falloff keeps the greeting and app overlays legible.
    b[:436] = cv.multiply(b[:436], fadeTop, dtype=cv.CV_8U)
    b[1010:] = cv.multiply(b[1010:], fadeBottom, dtype=cv.CV_8U)
    off = [0, 15.8, 16.35, 17.6, 20.9][N]
    # A changing canopy above the horizon gives way to the calligraphy
    release = ease(t, off - 2, off + 0.25)
    for i in range(76):
        x = int(12 + (i * 251 + 12 * sin(t + i)) % 694)
        y = int(36 + (i * 183 + 14 * cos(t * 0.5 + i)) % 280)
        if release < 0.95 or x < 60 or x > 636:
            starburst(
                b,
                x,
                y,
                (2 + 9 * max(0, cos(i * 22 + t * 1.76)) ** 9) * (1 - 0.78 * release),
                cream if N == 1 else ice,
            )
    if N == 1:
        for i in range(11):
            x = 36 + 64 * i
            y = int((132 + 101 * sin(i * 2.6) ** 2) * (1 - release) + 37)
            u = x + 11 * sin(t * 1.41 + i)
            stroke(b, x, 0, u, y, (142, 100, 43), 2)
            if i % 2:
                flake(b, u, y, 24 + 4 * sin(t + i), gold)
            else:
                cv.circle(b, pt(u, y), 17, ruby, -1)
                stroke(b, u - 15, y, u + 15, y, cream, 4)
    elif release < 1:
        if N == 2:
            for i in range(3):
                f = (t * 0.26 + i * 0.32) % 1
                x = int(739 - 824 * f)
                y = 100 + i * 41 + 112 * f
                if 0.08 < f < 0.94:
                    stroke(b, x, y, x + 69, y - 12, (122, 143, 181), 3)
                    starburst(b, x, y, 10, cream)
        elif N == 3:
            for j in range(8):
                x = j * 91 + 34
                y = 185 + 54 * sin(t * 0.65 + j)
                starburst(b, x, y, 14 + 4 * sin(0.72 * t + j), ice)
        else:
            for j in range(5):
                x = 83 + j * 138 + 17 * sin(t + j)
                y = 98 + 120 * sin(0.4 * t + j) ** 2
                flake(b, x, y, (1 - release) * (21 + 9 * sin(0.7 * t + j)), ice)
    if t > off:
        for j in range(27):
            u = (t * 0.36 + j * 0.618) % 1
            x = 67 + (j * 193) % 562
            y = 113 + (j * 127) % 269 - 45 * u
            if (t - off) > 0.005 * x:
                starburst(b, x, y, 11 * max(0, sin(u * pi)) ** 8, cream)
    return b


def grad(v):
    return np.broadcast_to(v.astype("f")[:, None, None], (len(v), 720, 3)).copy()


fadeTop = grad(
    np.interp(np.arange(436), [0, 257, 319, 404, 436], [0, 0.04, 0.22, 0.95, 1])
)
fadeBottom = grad(np.interp(np.arange(270), [0, 108, 210, 269], [1, 0.58, 0.08, 0]))


def render(d, clock):
    t = timeline(clock)
    left = seconds[N] - clock
    off = [0, 15.8, 16.35, 17.6, 20.9][N]
    alpha = ease(clock, 0, 0.74) * ease(left, 0, 1.07)
    return d.draw(
        image(t),
        clock,
        t - off,
        alpha,
        [
            (1, 0.8, 0.36),
            (1, 0.77, 0.33),
            (1, 0.79, 0.44),
            (0.58, 1, 0.91),
            (1, 0.82, 0.49),
        ][N],
        left,
        (clock - 5.42) / [1, 0.68, 0.74, 1.59, 0.87][N],
        N == 3,
    )
