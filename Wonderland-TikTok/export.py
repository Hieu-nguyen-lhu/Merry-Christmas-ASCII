"""Render both landscape versions directly from the ASCII animation."""

from pathlib import Path
import subprocess as sp, imageio_ffmpeg as ff, time, sys
import park

root = Path(__file__).resolve().parent
FF = ff.get_ffmpeg_exe()


def path(fps):
    return root / f"Wonderland-Wide-{fps}fps.mp4"


def output(fps, preview):
    return [
        "-map",
        f"[v{fps}]",
        "-map",
        "1:a:0",
        "-c:v",
        "libx264",
        "-profile:v",
        "high",
        "-level:v",
        "4.2" if fps == 60 else "4.1",
        "-preset",
        "fast",
        "-threads",
        "4",
        "-crf",
        "18",
        "-maxrate",
        "18M" if fps == 60 else "14M",
        "-bufsize",
        "50M" if fps == 60 else "40M",
        "-x264-params",
        "intra-refresh=0:open-gop=0:ref=2:bframes=2:ipratio=1.35:aq-mode=2:aq-strength=0.8",
        "-g",
        str(fps * (2 if preview else 5)),
        "-keyint_min",
        str(fps),
        "-sc_threshold",
        "0",
        "-pix_fmt",
        "yuv420p",
        "-color_primaries",
        "bt709",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-r",
        str(fps),
        "-fps_mode",
        "cfr",
        "-video_track_timescale",
        "60000",
        "-c:a",
        "copy",
        "-movflags",
        "+faststart",
        *(["-t", "4.5"] if preview else []),
        str(root / f"alt{fps}.mp4" if preview else path(fps)),
    ]


def render(preview=False):
    audio = root / "sound.m4a"
    if not audio.exists():
        from music import score

        score(root / "audio.wav")
        sp.run(
            [
                FF,
                "-y",
                "-v",
                "error",
                "-i",
                str(root / "audio.wav"),
                "-c:a",
                "aac",
                "-b:a",
                "256k",
                str(audio),
            ],
            check=True,
        )
    park.init(True)
    # Pair a shutter interval of two source frames for each frame of the 30 fps export.
    graph = "[0:v]scale=out_color_matrix=bt709,format=yuv420p,setsar=1,split=2[v60][even];[even]tmix=frames=2:weights='1 1',select='mod(n,2)',setpts=N/(30*TB)[v30]"
    cmd = [
        FF,
        "-v",
        "error",
        "-y",
        "-filter_complex_threads",
        "2",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1920x1080",
        "-framerate",
        "60",
        "-i",
        "-",
        "-i",
        str(audio),
        "-filter_complex",
        graph,
        *output(60, preview),
        *output(30, preview),
    ]
    start = time.perf_counter()
    with sp.Popen(cmd, stdin=sp.PIPE) as proc:
        for i in range(270 if preview else 3600):
            proc.stdin.write(park.frame(i / 60 + (36 if preview else 0)))
            if i % 300 == 0:
                print(i, round(time.perf_counter() - start, 2), flush=True)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Export failed")
    print("done", round(time.perf_counter() - start, 2), flush=True)


if __name__ == "__main__":
    render("--trial" in sys.argv)
