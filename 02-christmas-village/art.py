import cv2 as cv, numpy as np, random, sys
from math import *

cv.setNumThreads(2)
W, H = 720, 1280
rng = random.Random(234)
rand = rng.uniform
opening = ending = []
scene = np.zeros((H, W, 3), "B")
lights = []
cream = (255, 212, 117)
ruby = (248, 39, 57)
pine = (22, 113, 78)


def dot(x, y, r, c):
    cv.circle(scene, (int(x), int(y)), r, c, -1, cv.LINE_AA)


def line(x, y, X, Y, c, w):
    cv.line(scene, (int(x), int(y)), (int(X), int(Y)), c, w, cv.LINE_AA)


def box(x, y, w, h, c, r):
    cv.rectangle(scene, (x, y - h), (x + w, y), c, -1)
    line(x + w // 2, y - h, x + w // 2, y, r, w // 7)
    line(x, y - h + 8, x + w, y - h + 8, r, 9)
    for i in [-1, 1]:
        cv.ellipse(
            scene, (x + w // 2 + i * 12, y - h - 7), (14, 8), i * 25, 0, 360, r, 5
        )


def rect(x, y, w, h, c):
    cv.rectangle(scene, (x, y), (x + w, y + h), c, -1)


def star(x, y, r, c):
    cv.fillPoly(
        scene,
        [
            np.array(
                [
                    (
                        x + sin(i * pi / 5) * r * (1 if i % 2 == 0 else 0.47),
                        y - cos(i * pi / 5) * r * (1 if i % 2 == 0 else 0.47),
                    )
                    for i in range(10)
                ],
                "i",
            )
        ],
        c,
    )


def garland(x, y):
    for j in range(16):
        dot(x + rand(-12, 12), y + rand(-12, 12), 5, (13, rand(58, 152), 54))


def lamp(x, y, c=cream):
    dot(x, y, 6, c)
    lights.append((int(x), int(y), c))


gold = (255, 187, 63)
ice = (166, 226, 255)
white = (243, 245, 255)
pink = (255, 66, 136)


def poly(pts, c):
    cv.fillPoly(scene, [np.array(pts, "i")], c, cv.LINE_AA)


def oval(x, y, w, h, c, th=-1):
    cv.ellipse(scene, (int(x), int(y)), (int(w), int(h)), 0, 0, 360, c, th, cv.LINE_AA)


def pinecone(x, y, h, c, snow=True):
    w = 0.28 * h
    for j in range(6):
        p = j / 6
        yy = y - h + h * p * 0.91
        d = w * (0.32 + 0.68 * p)
        poly(
            [
                (x, yy),
                (x - d, yy + 0.32 * h),
                (x, yy + 0.275 * h),
                (x + d, yy + 0.32 * h),
            ],
            c,
        )
        if snow:
            line(x, yy, x - d * 0.77, yy + 0.24 * h, ice, max(2, int(h * 0.024)))
            line(
                x,
                yy,
                x + d * 0.76,
                yy + 0.24 * h,
                (96, 160, 198),
                max(2, int(h * 0.018)),
            )


def tree(x, y, h, theme):
    for i in range(10):
        r = (0.071 + 0.021 * i) * h
        v = y - h + (0.12 + i * 0.092) * h
        for j in range(104):
            u = rand(-1, 1)
            a = x + r * u
            b = v - (1 - abs(u)) * 0.135 * h + rand(-10, 10)
            c = (
                (12, rand(36, 122), rand(54, 105))
                if theme != 3
                else (24, rand(48, 137), rand(128, 206))
            )
            line(a, b, a + 0.115 * r * u, b + 0.069 * h, c, max(4, int(h / 78)))
        for j in range(13):
            u = j / 6 - 1
            a = x + r * u
            b = v + h * (0.036 - 0.056 * u * u + 0.016 * u * (-1) ** i)
            if j % 4 == 1:
                dot(a, b, int(h * 0.023), [ruby, pink, gold][(j + i) % 3])
                dot(a - 2, b - 3, 4, white)
            else:
                lamp(a, b, [gold, cream, ice][(j + i) % 3])
    star(x, y - h - 4, int(h * 0.088), cream)
    lamp(x, y - h, white)


def house(x, y, w, h, c):
    roof = y - h
    wall = roof + int(h * 0.35)
    rect(x - w // 2, wall, w, y - wall, c)
    rect(x + w // 5, roof + 11, 16, 52, (139, 53, 37))
    poly([(x - w * 0.61, wall), (x, roof), (x + w * 0.61, wall)], (109, 33, 42))
    for i in (-1, 1):
        line(x, roof, x + i * w * 0.6, wall, white, 12)
        for j in range(4):
            lamp(x + i * w * j * 0.14, roof + j * h * 0.081 + 9, gold)
        xx = x + i * w // 4
        for k in (-1, 1):
            rect(int(xx + k * 7) - 5, wall + 19, 10, 28, cream)
    rect(x - 10, y - 41, 20, 41, (58, 17, 27))
    dot(x, wall - 6, 10, gold)
    line(x - w // 2, y, x + w // 2, y, ice, 9)


def tower(x, y, h):
    r = y - h
    rect(x - 46, r + 90, 92, h - 90, (130, 48, 44))
    for dx in [-44, 44]:
        line(x + dx, r + 85, x + dx, y, gold, 6)
    poly([(x - 67, r + 102), (x, r - 16), (x + 67, r + 102)], (57, 107, 149))
    for i in [-1, 1]:
        line(x, r - 16, x + i * 66, r + 101, ice, 9)
    star(x, r - 19, 21, gold)
    dot(x, r + 158, 45, gold)
    dot(x, r + 158, 38, (31, 29, 62))
    line(x, r + 158, x - 19, r + 138, white, 5)
    line(x, r + 158, x + 22, r + 146, white, 5)
    for j in range(12):
        dot(x + 33 * sin(j * pi / 6), r + 158 + 33 * cos(j * pi / 6), 3, cream)
    for k in range(3):
        rect(x - 30 + 24 * k, r + 223, 12, 56, cream)


def lampstand(x, y):
    line(x, y, x, y - 156, (211, 143, 61), 8)
    oval(x, y, 24, 8, gold)
    rect(x - 15, y - 169, 30, 46, cream)
    poly([(x - 30, y - 171), (x, y - 205), (x + 30, y - 171)], ice)
    lamp(x, y - 147)


def mountains(base):
    for j, (x, y, w) in enumerate(
        [
            (90, 598, 260),
            (602, 476, 260),
            (375, 556, 230),
            (8, 487, 170),
            (731, 625, 183),
        ]
    ):
        poly([(x - w, base), (x, y), (x + w, base)], (42, 66 + 9 * j, 119 + 8 * j))
        poly([(x, y), (x - w, base), (x - 29, y + 126), (x + 16, y + 88)], (30, 39, 83))
        poly(
            [
                (x - w * 0.43, y + 0.43 * (base - y)),
                (x, y),
                (x + w * 0.41, y + 0.41 * (base - y)),
                (x + 20, y + 72),
                (x + 3, y + 91),
                (x - 18, y + 54),
            ],
            ice,
        )


def design(n):
    global lights
    scene.fill(0)
    lights = []
    rng.seed(500 + n)
    stages = []
    pts = opening.copy()
    last = 27.6

    def show(end, x, y, way="up"):
        nonlocal last
        pts.append([last + 0.12, x, y])
        if end - last > 1.35 and y > 570 and (end < 42.4 or y > 850):
            # Follow the brush stroke through each object before travelling onward.
            x1, y1 = {
                "up": (x, max(345, y - 277)),
                "down": (x, y + 146),
                "left": (104, y - 32),
                "right": (620, y + 31),
            }[way]
            pts.append([end - 0.41, x1, y1])
        stages.append((last, end, scene.copy(), len(lights), way))
        last = end

    if n == 1:
        for j in range(9):
            y = 966 + 26 * j
            line(0, y, 720, y, (105, 55, 29), 18)
        poly([(300, 928), (423, 928), (702, 1190), (10, 1190)], (144, 13, 34))
        for x, u in [(270, 0), (453, 720)]:
            line(x, 942, u, 1190, gold, 7)
        show(29.7, 136, 1080, "right")
        for x in [118, 361, 604]:
            rect(x - 92, 426, 184, 486, (19, 41, 86))
            oval(x, 426, 92, 116, (19, 41, 86))
            for dx in [-92, 0, 92]:
                line(x + dx, 429, x + dx, 936, (144, 78, 37), 10)
            for y in [464, 571, 678]:
                line(x - 91, y, x + 91, y, (148, 78, 42), 7)
            cv.ellipse(scene, (x, 429), (94, 121), 0, 180, 360, gold, 9)
        show(31.8, 643, 894)
        for x in range(0, 720, 6):
            y = int(339 + 78 * abs(sin(pi * x / 360)))
            if 215 < x < 505:
                continue
            garland(x, y)
            if x % 24 == 0:
                lamp(x, y)
            if x % 72 == 0:
                line(x, y, x, y + 31, gold, 3)
                dot(x, y + 42, 14, ruby)
        for side in [-1, 1]:
            for i in range(13):
                x = int(360 + side * (155 + i * 14))
                y = int(938 - 15 * i - i * i * 0.87)
                line(x, y, x + side * 170, y, (174, 51, 35), 19)
                line(x, y - 8, x + side * 170, y - 8, gold, 4)
                line(x, y, x, y - 89, (202, 120, 58), 6)
                lamp(x, y - 89)
                if i:
                    line(px, py - 89, x, y - 89, gold, 9)
                px, py = x, y
        show(33.95, 57, 790)
        rect(473, 796, 236, 195, (166, 61, 33))
        rect(506, 832, 167, 147, (34, 9, 5))
        oval(588, 847, 82, 56, (34, 9, 5))
        for yy in [785, 991]:
            line(454, yy, 716, yy, gold, 15)
        for x in range(465, 712, 16):
            garland(x, 785)
            lamp(x, 787)
        show(35.9, 591, 947)
        line(357, 317, 357, 405, gold, 5)
        for k in range(3):
            w = 128 - k * 39
            yy = 388 + k * 42
            oval(357, yy, w, 19, gold, 5)
            for j in range(-4, 5):
                x = 357 + int(j * w / 4)
                line(x, yy - 32, x, yy + 23, cream, 5)
                lamp(x, yy - 32)
                dot(x, yy + 28, 7, ice)
        show(38.15, 356, 352, "down")
        tree(332, 962, 448, n)
        show(42.5, 333, 978)
        for k in range(10):
            x = 93 + k * 52
            y = 991 + k % 2 * 40
            box(
                x,
                y,
                54,
                rng.randint(48, 89),
                [ruby, cream, (31, 151, 116)][k % 3],
                [gold, ruby, white][k % 3],
            )
            show(43.2 + 0.75 * k, x + 20, y - 32)
        pts.append([50.35, 619, 549])
    elif n in [2, 4]:
        globe = n == 4
        for i in range(9):
            oval(
                360,
                998 + i * 9,
                505 - i * 12,
                98,
                (24 + i * 7, 45 + i * 9, 96 + i * 11),
            )
        for j in range(11):
            oval(
                rng.randint(0, 720),
                rng.randint(960, 1114),
                rng.randint(30, 126),
                8,
                ice,
            )
        show(29.6, 186, 1054, "right")
        for x in range(0, 780, 56):
            pinecone(x, 914, rng.randint(172, 358), (21, 79, 110))
        show(31.7, 651, 841, "left")
        tower(341 if globe else 255, 929, 456 if globe else 483)
        show(34.7, 337 if globe else 252, 871)
        houses = (
            [
                (97, 920, 159, 185),
                (219, 940, 120, 168),
                (553, 930, 174, 218),
                (691, 975, 126, 169),
            ]
            if globe
            else [(87, 924, 148, 197), (371, 944, 132, 173), (635, 921, 177, 229)]
        )
        for j, (x, y, w, h) in enumerate(houses):
            house(
                x,
                y,
                w,
                h,
                [(150, 40, 48), (45, 102, 143), (169, 66, 35), (66, 111, 100)][j],
            )
            show(36 + j * 1.48, x, y - 40)
        tree(433 if globe else 473, 985, 354 if globe else 433, n)
        show(43.6, 439 if globe else 505, 982)
        for j, x in enumerate([238, 649]):
            lampstand(x, 1064)
            show(44.7 + j * 1.21, x, 1029)
        if globe:
            for j in range(17):
                u = j * pi / 8
                pts.append([46.55 + j * 0.24, 360 + 322 * sin(u), 703 + 319 * cos(u)])
        else:
            pts.extend(
                [[46.7, 594, 633], [47.8, 152, 381], [49.1, 510, 371], [50.3, 653, 460]]
            )
    else:
        for y in range(890, 1194, 7):
            line(0, y, W, y, (14, 41, 83), 6)
        show(29.8, 109, 1100, "right")
        mountains(837)
        show(32.3, 670, 717, "left")
        for x in range(0, 783, 48):
            pinecone(x, 865, rng.randint(115, 278), (12, 72, 92))
        oval(368, 866, 505, 54, (118, 187, 216))
        show(34.8, 80, 810, "right")
        for x in [26, 671, 593]:
            pinecone(x, 950, 358, (16, 79, 100))
        oval(379, 960, 266, 53, (157, 218, 247))
        show(36.8, 624, 934)
        tree(389, 956, 401, n)
        show(40.73, 397, 891)
        dot(558, 395, 58, (220, 244, 255))
        dot(576, 377, 55, (5, 12, 32))
        show(42.5, 559, 402)
        pts.extend(
            [
                [43, 388, 378],
                [44.28, 75, 478],
                [45.7, 364, 353],
                [47, 661, 471],
                [48.5, 359, 905],
                [50.1, 175, 605],
            ]
        )
    return stages, lights.copy()
