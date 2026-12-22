import winter as w
import subprocess as sp, imageio_ffmpeg as ff, sys, time
from pathlib import Path
from PIL import Image
from music import track
from sound import effects

base = Path(__file__).parent
out = base / "renders"
out.mkdir(exist_ok=True)


def render(n, wide, sample):
    tag = ["", "Express", "Crystal", "Workshop", "Stardust"][n] + (
        "-wide" if wide else "-tall"
    )
    w.init(n, wide)
    size = w.W * 2, w.H * 2
    if sample:
        for t in [3, 9, 17.5]:
            im = Image.frombytes("RGB", size, w.frame(t))
            im.resize((w.W, w.H)).save(out / f"{tag}-{t}.jpg", quality=96)
        return
    wav = out / f"{tag}.wav"
    track(n, wav)
    effects(n, wav)
    file = out / f"{tag}.mp4"
    start = time.time()
    cmd = [
        ff.get_ffmpeg_exe(),
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "%dx%d" % size,
        "-r",
        "60",
        "-i",
        "-",
        "-i",
        str(wav),
        "-c:v",
        "libx264",
        "-threads",
        "4",
        "-crf",
        "15",
        "-preset",
        "veryfast",
        "-pix_fmt",
        "yuv420p",
        "-color_primaries",
        "bt709",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-vf",
        "scale=out_color_matrix=bt709",
        "-c:a",
        "aac",
        "-b:a",
        "224k",
        "-movflags",
        "+faststart",
        str(file),
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as p:
        for i in range(1320):
            p.stdin.write(w.frame(i / 60))
            if i % 240 == 0:
                print(tag, i, round(time.time() - start, 1), flush=True)
        p.stdin.close()
        if p.wait():
            raise RuntimeError("encoding failed")
    print(tag, "done", time.time() - start)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        if arg.isdigit():
            for wide in [False, True]:
                render(int(arg), wide, "sample" in sys.argv)
