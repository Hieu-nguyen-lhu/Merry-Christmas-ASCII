import wave, numpy as np
from scipy.signal import butter, sosfilt


def effects(n, wav):
    r = 44100
    with wave.open(str(wav)) as f:
        b = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2) / 32768.0
    gen = np.random.default_rng(n)

    def sound(t, d, hz, v, pan=0, noise=0, attack=0.03):
        i = int(t * r)
        x = np.arange(min(int(d * r), len(b) - i)) / r
        a = x / d
        if noise:
            y = sosfilt(
                butter(2, [hz, noise], fs=r, btype="bandpass", output="sos"),
                gen.normal(size=len(x)),
            )
            y /= y.std()
        else:
            w = 2 * np.pi * hz * x + 0.33 * np.sin(31 * x)
            y = np.sin(w) + 0.21 * np.sin(w * 2.003) + 0.06 * np.sin(4 * w)
        b[i : i + len(x)] += (
            v
            * (
                y
                * np.minimum(1, a / attack)
                * np.exp(-4 * a)
                * np.minimum(1, (1 - a) * 10)
            )[:, None]
            * [1 - pan, 1 + pan]
        )

    sound(0, 22, 83, 0.053, 0, 609, 0.17)
    if n == 1:
        t = 0
        while t < 21:
            p = 0.46 * np.tanh((t - 4) / 4)
            sound(t, 0.23, 106, 0.052, p)
            sound(t, 0.42, 380, 0.026, p, 1720)
            t += 0.215 + 0.25 * min(1, t / 11)
        for t in [2.6, 3.48, 18.5]:
            for f in [392, 493.88, 587.33]:
                sound(t, 2, f, 0.076, -0.18, 0, 0.11)
    if n == 2:
        for j in range(29):
            sound(
                1 + j * 0.29,
                1.34,
                [1046, 1568, 2093, 2349, 2637][j % 5],
                0.043,
                np.sin(j) * 0.5,
            )
        for t in [9.4, 12.3, 16.4, 18.9]:
            sound(t, 2, 58, 0.16)
            sound(t, 2, 72, 0.13, 0, 318)
            sound(t + 0.32, 2.6, 2056, 0.024, 0, 7284)
    if n == 3:
        for j in range(39):
            sound(j * 0.54, 0.14, 854 if j % 2 else 612, 0.034, 0, 2680)
        for t in [5.6, 7.2, 9.7]:
            sound(t, 0.9, 230, 0.08, 0, 1320)
            for j, h in enumerate([523, 659, 784, 1047]):
                sound(t + j * 0.096, 0.93, h, 0.082)
    if n == 4:
        for j in range(36):
            sound(
                1 + j * 0.27,
                2.6,
                [523, 784, 1046, 1318, 1568, 2093][j % 6],
                0.046,
                np.cos(j * 0.41) * 0.7,
            )
        sound(8.3, 5, 135, 0.16, 0, 1020, 0.32)
    for t in [11.5, 13.25, 15.86]:
        sound(t, 2, 860, 0.05, 0, 4270, 0.24)
        for j, f in enumerate([1047, 1318, 1568, 2093]):
            sound(t + 0.12 * j, 1.86, f, 0.062)
    b[-r:] *= np.linspace(1, 0, r)[:, None]
    with wave.open(str(wav), "wb") as f:
        f.setparams((2, 2, r, 0, "NONE", ""))
        f.writeframes(np.int16(30500 * np.tanh(b * 1.07)).tobytes())
