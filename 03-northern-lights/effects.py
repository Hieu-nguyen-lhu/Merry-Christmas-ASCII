import numpy as np, wave
from scipy.signal import butter, sosfilt

R = 44100


def mix(n, source, target):
    rng = np.random.default_rng(n)
    with wave.open(str(source)) as w:
        music = np.frombuffer(w.readframes(w.getnframes()), "h").reshape(-1, 2) / 32768
    fx = music * 0

    def put(t, y, p=0):
        if t <= 4.8:
            t /= 0.6
        elif t < 8:
            t = 8 + ((0.36 + 0.2 * (t - 4.8)) ** 0.5 - 0.6) * 10
        else:
            t += 4
        i = round(t * R)
        l = min(len(y), len(fx) - i)
        if l > 0:
            fx[i : i + l] += y[:l, None] * [1 - p, 1 + p]

    def tone(t, hz, d, v, p=0):
        x = np.arange(round(d * R)) / R
        a = x * hz * 2 * np.pi
        put(
            t,
            (np.sin(a) + 0.29 * np.sin(2.01 * a) + 0.16 * np.sin(3.98 * a))
            * np.exp(-6 * x / d)
            * np.minimum(1, x * 285)
            * v,
            p,
        )

    def whoosh(t, d, v, p=0, lo=320, hi=2360):
        x = np.arange(round(d * R)) / R
        y = sosfilt(
            butter(2, [lo, hi], fs=R, btype="bandpass", output="sos"),
            rng.normal(size=len(x)),
        )
        put(t, y / y.std() * np.sin(x * np.pi / d) ** 2 * v, p)

    def knock(t, p):
        x = np.arange(12000) / R
        put(
            t,
            0.16
            * np.sin(2 * np.pi * (88 * x + 1.48 * (1 - np.exp(-36 * x))))
            * np.exp(-23 * x),
            p,
        )
        whoosh(t, 0.065, 0.034, p, 912, 4576)

    notes = [523, 659, 784, 1047, 1319, 1568, 2093]
    if n == 1:
        whoosh(0.06, 2.1, 0.026)
        for i in range(9):
            tone(4.5 + 0.1 * i, notes[i % 7], 0.73, 0.039, -0.45 + 0.1 * i)
        whoosh(4.12, 0.83, 0.041, 0.45, 93, 1050)
        for i in range(10):
            t = 12.42 + i * 0.395
            knock(t, (i - 5) * 0.095)
            tone(t + 0.09, notes[i % 4], 0.49, 0.041)
    elif n in [2, 4]:
        whoosh(0.1, 2.75, 0.029)
        for i in range(3 if n == 2 else 4):
            knock(3.28 + 1.54 * i if n == 2 else 4.26 + 1.12 * i, (i - 1) * 0.24)
        for t in [13.8, 14.98]:
            tone(t, 392, 3.6, 0.103)
            tone(t, 784, 2.05, 0.063)
        if n == 2:
            for i in range(8):
                t = 15.77 + (i % 3) * 1.42 + (i // 3) * 4.8
                whoosh(t - 0.5, 0.57, 0.021)
                knock(t, 0)
                whoosh(t, 0.81, 0.045, 0, 50, 360)
                for j in range(12):
                    whoosh(t + 0.075 * j, 0.036, 0.029, (j - 6) * 0.08, 1730, 8500)
        else:
            for j in range(15):
                tone(17.53 + j * 0.154, notes[j % 7], 1, 0.034, 0.43 * np.sin(j))
            whoosh(20.91, 1.83, 0.041)
            knock(21.18, 0.03)
    else:
        whoosh(0.16, 1.96, 0.044, -0.25)
        tone(2.05, 988, 2.26, 0.076)
        for i in range(18):
            x = np.arange(10000) / R
            put(
                4.51 + i * 0.334,
                0.066
                * np.sin(6.283 * (x * notes[i % 4] + x * x * 1645))
                * np.exp(-24 * x),
                (i - 9) * 0.048,
            )
    for i in range(7):
        tone([0, 11.46, 11.16, 9.86, 11.86][n] + 0.054 * i, notes[i], 1.29, 0.048)
    for i in range(16):
        tone(
            [0, 15.98, 16.53, 17.78, 21.08][n] + 0.215 * i,
            notes[i % 7],
            0.71,
            0.024,
            (i % 8 - 4) * 0.101,
        )
    for j in range(10):
        tone(
            len(music) / R - 7.19 + j * 0.19,
            notes[(j * 2) % 7] * 1.5,
            0.82,
            0.018,
            0.4 * np.sin(j),
        )
    mixed = music * 0.92 + fx
    with wave.open(str(target), "wb") as w:
        w.setparams((2, 2, R, 0, "NONE", ""))
        w.writeframes((np.tanh(mixed * 1.11) * 30200).astype("h").tobytes())
