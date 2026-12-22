"""Music box, strings, glockenspiel, sleigh bells and a clockwork waltz."""

from pathlib import Path
import numpy as np, wave
from scipy.signal import butter, sosfilt
from park import BURSTS, IMPACT, LAMPS, STORES, CROWN, HUB

R = 48000


def score(path):
    b = np.zeros((60 * R, 2), dtype=np.float32)
    gen = np.random.default_rng(5140)

    def when(t, d):
        i = round(t * R)
        return i, np.arange(min(len(b) - i, round(d * R))) / R

    def put(i, y, p=0):
        b[i : i + len(y), 0] += y * (1 - p)
        b[i : i + len(y), 1] += y * (1 + p)

    def note(t, m, d, g, pan=0, kind="bell"):
        i, x = when(t, d)
        f = 440 * 2 ** ((m - 69) / 12)
        w = x * f * np.pi * 2
        if kind == "bell":
            y = (
                np.sin(w)
                + 0.27 * np.sin(2.002 * w)
                + np.exp(-6 * x) * (0.13 * np.sin(4.095 * w) + 0.06 * np.sin(5.37 * w))
                + 0.19 * np.sin(w * 1.003)
            ) * np.exp(-4 * x / d)
            attack = 0.006
        elif kind == "harp":
            y = (
                np.sin(w)
                + 0.36 * np.sin(2 * w)
                + 0.14 * np.sin(3.01 * w)
                + 0.08 * np.sin(5 * w)
            ) * np.exp(-5 * x / d)
            attack = 0.012
        elif kind == "bass":
            y = (np.sin(w) + 0.37 * np.sin(w * 2) + 0.14 * np.sin(w * 3)) * np.exp(
                -3.8 * x / d
            )
            attack = 0.023
        elif kind == "organ":
            w = w + 0.064 * np.sin(x * 30)
            y = (
                np.sin(w)
                + 0.15 * np.sin(w * 2)
                + 0.1 * np.sin(w * 3)
                + 0.13 * np.cos(1.003 * w)
            ) * np.exp(-0.85 * x / d)
            attack = 0.053
        else:
            w = w + 0.13 * np.sin(x * 31)
            y = (
                np.sin(w)
                + 0.5 * np.sin(w * 0.997)
                + 0.32 * np.cos(w * 1.005)
                + 0.24 * np.sin(2.004 * w)
                + 0.15 * np.sin(3 * w)
                + 0.052 * np.sin(6 * w)
            ) * np.exp(-1.32 * x / d)
            attack = 0.31
        put(
            i,
            y
            * g
            * np.minimum(1, x / attack)
            * np.minimum(1, (d - x) / min(0.21, d * 0.27)),
            pan,
        )

    def air(t, d, lo, hi, g, p=0, peak=0.1):
        i, x = when(t, d)
        y = sosfilt(
            butter(2, [lo, hi], fs=R, btype="bandpass", output="sos"),
            gen.normal(size=len(x)),
        )
        env = (
            np.minimum(1, x / (d * peak))
            * np.exp(-4 * np.maximum(0, x / d - peak))
            * np.minimum(1, (d - x) * 26)
        )
        put(i, env * g * y / y.std(), p)

    def arpeggio(t, seq, step, g):
        for j, m in enumerate(seq):
            note(t + j * step, m, 2.1, g, np.sin(j * 2) * 0.32)

    chords = {
        "C": [48, 55, 60, 64],
        "F": [41, 53, 57, 60],
        "G": [43, 55, 59, 62],
        "A": [45, 52, 57, 60],
        "D": [50, 57, 60, 65],
        "E": [40, 52, 55, 59],
    }

    def pad(t, ch, d, g):
        for j, m in enumerate(chords[ch]):
            note(
                t + j * 0.016,
                m,
                d,
                g * (1.15 if not j else 0.74),
                0.23 * (-1) ** j,
                "strings",
            )

    # Opening lullaby in six, increasing the density as the park takes shape.
    for bar, ch in enumerate("CCGCFCCG"):
        t = bar * 2.75
        pad(t, ch, 4.5, 0.025 + 0.0015 * bar)
        for j, k in enumerate([0, 1, 2, 3, 2, 1]):
            note(
                t + 0.4583 * j,
                chords[ch][k] + (12 if j else 0),
                2,
                0.033,
                (-1) ** j * 0.23,
                "harp",
            )
    for t, m in [
        (0.26, 79),
        (1.17, 81),
        (1.62, 79),
        (2.08, 76),
        (3.03, 79),
        (3.94, 81),
        (4.39, 79),
        (4.85, 76),
        (5.77, 86),
        (6.67, 86),
        (7.34, 83),
        (8.5, 84),
        (9.37, 84),
        (10.12, 79),
        (11.18, 81),
        (12.07, 81),
        (12.65, 84),
        (13.13, 83),
        (13.84, 81),
        (14.4, 79),
        (15.1, 81),
        (15.6, 79),
        (16.49, 76),
        (17.1, 79),
        (18, 76),
        (19, 74),
        (20.15, 71),
        (21, 74),
    ]:
        note(t, m, 2.42, 0.092, 0.09)
        note(t + 0.02, m - 12, 1.28, 0.028, -0.25, "organ")
    arpeggio(IMPACT - 0.04, [60, 64, 67, 72, 76, 79, 84, 88], 0.126, 0.043)
    air(IMPACT - 0.91, 3.13, 155, 1050, 0.05, 0, 0.29)
    air(0, 11, 100, 552, 0.018, -0.18, 0.33)
    for j in range(5):
        air(9 + 2.45 * j, 2.3, 924, 5183, 0.009, 0.4 * (-1) ** j, 0.44)
        arpeggio(
            9.8 + 2.45 * j,
            [84, 88, 91, 96] if j % 2 == 0 else [83, 86, 91, 95],
            0.164,
            0.019,
        )
    # Electrical cues with relay clicks and a rising cascade of bells.
    for j, ch in enumerate("CFDG"):
        pad(22 + j * 2, ch, 3.3, 0.043)
        for k in range(8):
            note(
                22 + 2 * j + k * 0.25,
                chords[ch][[0, 1, 2, 3, 1, 2, 3, 2][k]] + 12,
                1.5,
                0.058,
                0.16 * np.sin(k),
            )

    # Stagger stereo relays with the lights. Restrict the buzz to the failed starts.
    def relay(t, p, g, idx):
        spread = 1 + 0.096 * np.sin(2.41 * idx)
        for dt, level, duration in [
            (0, 0.72, 0.165),
            (0.29, 1, 0.212),
            (0.665, 0.63, 0.32),
        ]:
            when_on = t + dt * spread
            air(when_on, 0.064, 1000, 5600, 0.028 * g * level, p, 0.03)
            air(when_on + 0.013, 0.091, 210, 760, 0.04 * g * level, p, 0.04)
            i, z = when(when_on, duration)
            env = np.sin(np.pi * z / duration) ** 1.6
            wavelet = 2 * np.pi * z * 100
            hum = (
                np.sin(wavelet)
                + 0.43 * np.sin(wavelet * 2)
                + 0.21 * np.sin(wavelet * 7)
            )
            put(i, 0.041 * g * level * env * hum, p)
            air(when_on, duration, 2010, 6050, 0.011 * g * level, p, 0.18)

    for j, t in enumerate(LAMPS):
        relay(t, (-0.55, 0.55)[j], 1.28, j)
    for j, t in enumerate(STORES):
        relay(t, -0.38 + j * 0.25, 0.85, j)
    for t, p, g, idx in [
        (16.22, -0.46, 0.78, 0),
        (18.48, 0.49, 0.79, 7),
        (CROWN, -0.23, 1.14, 0),
        (22.74, -0.23, 0.67, 4),
        (24.09, -0.23, 0.75, 8),
        (HUB, 0.36, 1.12, 0),
        (27.2, 0.42, 0.61, 1),
        (28.91, 0.32, 0.68, 17),
        (30.27, 0.38, 0.55, 33),
    ]:
        relay(t, p, g, idx)
    for j, t in enumerate(
        [21.05, 21.71, 22.74, 23.74, 24.68, 26.45, 27.2, 28.91, 30.27, 31.61]
    ):
        note(
            t + 0.76,
            [72, 76, 79, 81, 84, 89, 86, 89, 91, 96][j],
            1.6,
            0.057,
            -0.26 if j < 5 else 0.36,
        )
    for t, p in [(26.1, -0.25), (33, 0.34)]:
        i, z = when(t, 3.8)
        rotor = 2 * np.pi * (46 * z + 7 * z * z)
        put(
            i,
            0.025
            * (np.sin(rotor) + 0.25 * np.sin(3 * rotor))
            * np.sin(np.pi * z / 3.8) ** 2,
            p,
        )
        air(t, 2.7, 102, 528, 0.016, p, 0.43)
    air(28.53, 2.2, 338, 2220, 0.029, 0, 0.54)
    # We Wish You a Merry Christmas, 16 bars with a pickup.
    melody = [
        "72:2 72 74 72 71",
        "69:2 69:2 69:2",
        "74:2 74 76 74 72",
        "71:2 67:2 67:2",
        "76:2 76 77 76 74",
        "72:2 69:2 67 67",
        "69:2 74:2 71:2",
        "72:4 67:2",
        "72:2 72:2 72:2",
        "71:4 71:2",
        "72:2 71:2 69:2",
        "67:4 67:2",
        "76:2 74:2 72:2",
        "79:2 67:2 67 67",
        "69:2 74:2 71:2",
        "72:5",
    ]
    note(29.5, 67, 1.6, 0.12)
    for j, ch in enumerate("CFDGC FGC CGFG CFGC".replace(" ", "")):
        t = 30 + j * 1.5
        pad(t, ch, 2.25, 0.034)
        for k in [0, 1, 2]:
            a = t + k * 0.5
            if k == 0:
                note(a, chords[ch][0] - 12, 1.18, 0.127, 0, "bass")
                air(a, 0.31, 50, 108, 0.032)
            else:
                for m in chords[ch][1:]:
                    note(a, m, 0.57, 0.039, -0.19, "harp")
            air(a, 0.17, 6302, 12732, 0.012, 0.26 * (-1) ** k)
            for h in range(4):
                note(a + 0.016 * h, 98 + 3 * h, 0.115, 0.004, 0.23)
            if j > 4:
                air(a + 0.253, 0.11, 7623, 15010, 0.006, -0.21)
        a = t
        for tok in melody[j].split():
            m = int(tok.split(":")[0])
            l = 0.25 * (int(tok.split(":")[1]) if ":" in tok else 1)
            note(a, m, 1.72, 0.093, -0.11)
            note(a + 0.012, m, l + 0.055, 0.07, 0.12, "organ")
            note(a + 0.02, m + 12, 1.25, 0.027, 0.35)
            a += l
    for t in [35.1, 35.88, 50.13, 50.87]:
        for m in [67, 71, 74]:
            note(t, m, 0.78, 0.035, -0.33, "organ")
    for t in [35, 50]:
        for j in range(27):
            air(t + j * 0.331, 0.155, 122, 968, 0.012, (j / 26 - 0.5) * 0.91)
    for t, x, _, _, _ in BURSTS:
        p = (x - 0.5) * 0.85
        air(t - 0.89, 1.09, 620, 1860, 0.014, p, 0.59)
        air(t, 1.46, 38, 178, 0.081, p, 0.012)
        note(t, 35, 1.46, 0.088, p, "bass")
        for j in range(12):
            air(
                t + 0.28 + j * 0.076,
                0.084,
                2100,
                8900,
                0.019 * (1 - j / 14),
                p + 0.1 * np.cos(j),
            )
    pad(54, "F", 3.2, 0.042)
    pad(55.57, "G", 2.56, 0.032)
    pad(56.94, "C", 3.05, 0.041)
    for i, t in enumerate([51.89, 53.66, 55.93, 57.08]):
        arpeggio(
            t,
            [
                [72, 76, 79, 84],
                [69, 72, 77, 81],
                [71, 74, 79, 83],
                [60, 67, 72, 76, 79, 84, 88, 91],
            ][i],
            0.16,
            0.058,
        )
    for lag, g in [(0.105, 0.108), (0.179, 0.085), (0.253, 0.064), (0.367, 0.052)]:
        n = int(lag * R)
        b[n:] += g * b[:-n, ::-1]
    b[: R // 3] *= np.linspace(0, 1, R // 3)[:, None]
    b[-2 * R :] *= np.linspace(1, 0, 2 * R)[:, None]
    data = 0.88 * np.tanh(b * 2.02)
    print("peak, RMS", np.max(abs(data)), np.std(data))
    with wave.open(str(path), "wb") as f:
        f.setparams((2, 2, R, 0, "NONE", ""))
        f.writeframes(np.int16(data * 32767).tobytes())


if __name__ == "__main__":
    d = Path(__file__).resolve().parent / "renders"
    d.mkdir(exist_ok=True)
    score(d / "Wonderland.wav")
