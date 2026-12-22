"""Render full-resolution frames, synthesize the score, and mux at timestamp zero."""

from pathlib import Path
import argparse, time, subprocess as sp
import imageio_ffmpeg as ff
import park

root = Path(__file__).resolve().parent
out = root / "renders"
out.mkdir(exist_ok=True)
FF = ff.get_ffmpeg_exe()


def draw(wide, dest, first_frame=0):
    park.init(wide)
    clock = time.perf_counter()
    cmd = [
        FF,
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{park.W * 2}x{park.H * 2}",
        "-framerate",
        "60",
        "-i",
        "-",
        "-an",
        "-vf",
        "scale=out_color_matrix=bt709",
        "-c:v",
        "libx264",
        "-profile:v",
        "high",
        "-level",
        "4.2",
        "-crf",
        "19",
        # Refresh narrow bands over time to avoid repainting the ASCII grid at once.
        "-x264-params",
        "intra-refresh=1:b-pyramid=none:ref=1:ipratio=1.1",
        "-maxrate",
        "16M" if not wide else "20M",
        "-bufsize",
        "24M",
        "-preset",
        "veryfast",
        "-threads",
        "4",
        "-g",
        "120",
        "-keyint_min",
        "120",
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
        "-fps_mode",
        "cfr",
        "-video_track_timescale",
        "60000",
        str(dest),
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as enc:
        for i in range(first_frame, 3600):
            enc.stdin.write(park.frame(i / 60))
            if i % 300 == 0:
                print(i, round(time.perf_counter() - clock, 1), flush=True)
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("Encoding failed")
    print("Video complete", round(time.perf_counter() - clock, 1), flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "format", choices=["tall", "wide", "both"], default="both", nargs="?"
    )
    p.add_argument("--step", choices=["video", "mux", "all"], default="all")
    args = p.parse_args()
    audio = out / "Wonderland.wav"
    if args.step == "all":
        from music import score

        score(audio)
    for name in ["tall", "wide"] if args.format == "both" else [args.format]:
        dest = out / f"{name}.silent.mp4"
        if args.step != "mux":
            draw(name == "wide", dest)
        if args.step != "video":
            final = out / f"Wonderland-Smooth-{name}.mp4"
            sp.run(
                [
                    FF,
                    "-v",
                    "error",
                    "-y",
                    "-i",
                    str(dest),
                    "-i",
                    str(audio),
                    "-map",
                    "0:v:0",
                    "-map",
                    "1:a:0",
                    "-c:v",
                    "copy",
                    "-c:a",
                    "aac",
                    "-ar",
                    "48000",
                    "-b:a",
                    "256k",
                    "-movflags",
                    "+faststart",
                    "-video_track_timescale",
                    "60000",
                    str(final),
                ],
                check=True,
            )
            print("Saved", final.name)


if __name__ == "__main__":
    main()
