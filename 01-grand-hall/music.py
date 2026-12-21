import numpy as np, wave

R = 44100
seconds = [0, 34, 32, 40, 36]


def track(n, path):
    length = seconds[n]
    mix = np.zeros((R * length, 2))

    def ring(t, m, d, g, pan=0, pad=0):
        i = int(t * R)
        x = np.arange(min(int(R * d), len(mix) - i)) / R
        if len(x) == 0:
            return
        w = 2 * np.pi * 440 * 2 ** ((m - 69) / 12) * x
        if pad:
            a = (
                (np.sin(w) + 0.34 * np.sin(w * 1.003) + 0.19 * np.sin(w * 2))
                * np.minimum(1, x * 5)
                * np.exp(-2 * x / d)
            )
        else:
            a = (
                (
                    np.sin(w)
                    + 0.32 * np.sin(w * 2.003)
                    + 0.095 * np.sin(w * 4.13) * np.exp(-6 * x)
                    + 0.08 * np.sin(w * 3)
                )
                * np.minimum(1, x * 120)
                * np.exp(-4.6 * x / d)
            )
        mix[i : i + len(x)] += (
            g * (a * np.minimum(1, (d - x) * 5))[:, None] * np.array([1 - pan, 1 + pan])
        )

    # Melodies are entered as pitch and duration, then performed with layered bells and strings.
    if n == 1:
        tune = (
            "79:3 77 76:2 74:2 72:2 74:2 76:2 72:2 74 76 77 74 76:3 74 72:2 71:2 72:4"
        )
        theme = (
            tune
            + " "
            + tune
            + " 74:3 76 77:2 74:2 76:3 77 79:2 74:2 76 78 79:2 81 83 84:2 83:2 81:2 79:4 "
            + tune
        )
        chords = "CCGC CCGC GCDG CCGC"
        shift = -2
    if n == 2:
        part = "76 76 76:2 76 76 76:2 76 79 72:1 74 76:4 77 77 77 77 77 76 76 76 "
        theme = part + "76 74 74 76 74:2 79:2 " + part + "79 79 77 74 72:4"
        chords = "CCCC FCGG CCCC FCGC"
        shift = 2
    if n == 3:
        part = "67:3 69 67:2 64:6 67:3 69 67:2 64:6 74:4 74:2 71:6 72:4 72:2 67:6 "
        theme = (
            part
            + "69:4 69:2 72:3 71 69:2 67:3 69 67:2 64:6 74:4 74:2 77:3 74 71:2 72:6 76:6 72:2 67:2 64:2 67:3 65 62:2 60:12"
        )
        chords = "CCCC GGCC FFCC GGCC CGCC"
        shift = 3
    if n == 4:
        part = "67:2 72:2 72 74 72 71 69:2 69:2 69:2 74:2 74 76 74 72 71:2 67:2 67:2 76:2 76 77 76 74 72:2 69:2 67 67 69:2 74:2 71:2 72:4"
        theme = part + " " + part
        chords = "CFDGC FGC CFDGC FGC"
        shift = 0
    chords = chords.replace(" ", "").upper()
    seq = [
        (int(x.split(":")[0]), int(x.split(":")[1]) if ":" in x else 1)
        for x in theme.split()
    ]
    unit = (length - 8.2) / sum(d for _, d in seq)
    beat = unit * (6 if n > 2 else 8 if n == 1 else 4)
    t = 5.42
    for j, (m, d) in enumerate(seq):
        ring(t, m + shift, 1.55 + d * unit, 0.138, 0.07 * np.sin(j))
        ring(t + 0.009, m + shift + 12, 1.67, 0.035 if n == 3 else 0.056, -0.15)
        t += d * unit
    for i, c in enumerate(chords):
        t = 5.42 + i * beat
        if t > length - 3:
            break
        notes = {
            "C": [48, 55, 60, 64, 67],
            "G": [43, 55, 59, 62, 67],
            "F": [41, 53, 57, 60, 65],
            "D": [50, 57, 62, 66, 69],
        }[c]
        for j, m in enumerate(notes):
            ring(t, m + shift, beat * 1.85, 0.051 if j else 0.081, 0.26 * np.cos(j), 1)
        for j in range(6):
            ring(
                t + j * beat / 6,
                notes[[0, 2, 3, 4, 3, 2][j]] + shift,
                1.52,
                0.062,
                0.3 * np.sin(i + j),
            )
    for j, m in enumerate([48, 55, 60, 64]):
        ring(0.08 * j, m + shift, 7, 0.052, (-1) ** j * 0.19, 1)
    for j, m in enumerate([67, 72, 76, 79, 84, 79, 76, 72]):
        ring(0.42 + j * 0.52, m + shift, 2.35, 0.069, 0.24 * np.sin(j))
    for t in [4, length - 3]:
        for j, m in enumerate([60, 67, 72, 76, 79, 84, 88, 91]):
            ring(t + 0.142 * j, m + shift, 2.44, 0.044, 0.35 * np.sin(j))
    for i, d in enumerate([0.113, 0.2, 0.305, 0.41]):
        mix += np.roll(mix[:, ::-1], int(R * d), axis=0) * (0.128 / (i + 1))
    mix[: R // 2] *= np.linspace(0, 1, R // 2)[:, None]
    mix[-R * 2 :] *= np.linspace(1, 0, 2 * R)[:, None]
    with wave.open(str(path), "wb") as w:
        w.setparams((2, 2, R, 0, "NONE", ""))
        w.writeframes((np.tanh(mix * 1.95) * 30100).astype("h").tobytes())
