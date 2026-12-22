"""Check sequential decoding, frame counts, presentation rhythm and audio alignment."""

from pathlib import Path
import json, wave, struct
import numpy as np, cv2 as cv
import imageio_ffmpeg as ff, subprocess as sp
from scipy.signal import correlate

out = Path(__file__).resolve().parent / "renders"
F = ff.get_ffmpeg_exe()


def save_jpg(filename, pixels, params):
    ok, data = cv.imencode(".jpg", pixels, params)
    assert ok
    Path(filename).write_bytes(data.tobytes())


def boxes(data):
    i = 0
    while i + 8 <= len(data):
        size, key = struct.unpack_from(">I4s", data, i)
        if size < 8:
            break
        yield key, data[i + 8 : i + size]
        i += size


def rate(path):
    with path.open("rb") as f:
        while True:
            size, key = struct.unpack(">I4s", f.read(8))
            if key == b"moov":
                break
            f.seek(size - 8, 1)
        meta = f.read(size - 8)
    for name, data in boxes(meta):
        if name != b"trak":
            continue
        mdia = dict(boxes(dict(boxes(data))[b"mdia"]))
        if mdia[b"hdlr"][8:12] != b"vide":
            continue
        scale = struct.unpack_from(">I", mdia[b"mdhd"], 12)[0]
        stbl = dict(boxes(dict(boxes(mdia[b"minf"]))[b"stbl"]))
        n, count, delta = struct.unpack_from(">III", stbl[b"stts"], 4)
        assert n == 1 and count == 3600 and scale == 60 * delta
        pts = np.arange(count) * delta
        if b"ctts" in stbl:
            offset = stbl[b"ctts"]
            pairs = np.frombuffer(offset[8:], dtype=">u4").reshape(-1, 2)
            pts += np.repeat(pairs[:, 1], pairs[:, 0].astype(int))
        assert np.all(np.diff(np.sort(pts)) == delta)
        return scale / delta
    raise AssertionError("Missing video")


def check(wide):
    name = "wide" if wide else "tall"
    path = out / f"Christmas-Wonderland-{name}.mp4"
    fps = rate(path)
    audio = sp.check_output(
        [
            F,
            "-v",
            "error",
            "-xerror",
            "-i",
            str(path),
            "-vn",
            "-ac",
            "2",
            "-ar",
            "48000",
            "-f",
            "f32le",
            "-",
        ]
    )
    audio = np.frombuffer(audio, "f").reshape(-1, 2)
    with wave.open(str(out / "Wonderland.wav")) as f:
        src = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2) / 32768
    assert abs(len(audio) - len(src)) <= 1024 and 0.2 < abs(audio).max() < 0.99
    delays = []
    for sec in [1, 8, 22, 31, 42, 52, 58]:
        i = sec * 48000
        d = correlate(
            audio[i - 8000 : i + 56000, 0],
            src[i : i + 48000, 0],
            mode="valid",
            method="fft",
        )
        delays.append(int(np.argmax(d)) - 8000)
    assert max(map(abs, delays)) <= 48
    cap = cv.VideoCapture(str(path))
    w, h = [int(cap.get(k)) for k in (3, 4)]
    assert (w, h) == ((1920, 1080) if wide else (1080, 1920))
    shots = []
    frame_before = None
    for j in range(3600):
        assert cap.grab(), j
        if j in [180, 625, 1000, 1316, 1470, 1700, 1880, 2160, 2360, 2740, 3003, 3420]:
            pic = cap.retrieve()[1]
            shots.append(
                cv.resize(
                    pic, (288, 162) if wide else (162, 288), interpolation=cv.INTER_AREA
                )
            )
            if j in [2160, 3003, 3420]:
                save_jpg(
                    str(out / f"{name}-{j}.jpg"),
                    cv.resize(
                        pic,
                        (768, 432) if wide else (432, 768),
                        interpolation=cv.INTER_AREA,
                    ),
                    [1, 97],
                )
    assert not cap.grab()
    cap.release()
    k = 3 if wide else 6
    save_jpg(
        str(out / f"proof-{name}.jpg"),
        np.vstack([np.hstack(shots[j : j + k]) for j in range(0, 12, k)]),
        [1, 96],
    )
    report = dict(
        file=path.name,
        width=w,
        height=h,
        frames=3600,
        fps=fps,
        seconds=60,
        audio_delay_samples=delays,
        peak=float(np.max(abs(audio))),
        rms=float(audio.std()),
        mb=round(path.stat().st_size / 1e6, 1),
    )
    print(report, flush=True)
    return report


if __name__ == "__main__":
    (out / "checks.json").write_text(json.dumps([check(False), check(True)], indent=2))
