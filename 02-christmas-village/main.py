import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from PIL import Image
from film import Display, init, render, seconds, sp, F
from music import track
from effects import mix

SCENE = 2
DURATION = seconds[SCENE]
OUTPUT = Path(__file__).parent / "output"


def preview(display, audio):
    import tkinter as tk
    from PIL import ImageTk
    import sys

    window = tk.Tk()
    window.title("Merry Christmas | Esc to close")
    window.bind("<Escape>", lambda event: window.destroy())
    panel = tk.Label(window, borderwidth=0)
    panel.pack()
    w = min(540, int(window.winfo_screenheight() * 0.85 * 9 / 16))
    started = perf_counter()

    def tick():
        t = perf_counter() - started
        if t >= DURATION:
            window.destroy()
            return
        image = Image.frombytes("RGB", (1080, 1920), render(display, t))
        panel.frame = ImageTk.PhotoImage(
            image.resize((w, w * 16 // 9), Image.Resampling.BILINEAR)
        )
        panel.configure(image=panel.frame)
        window.after(1, tick)

    if sys.platform == "win32":
        import winsound

        winsound.PlaySound(str(audio), winsound.SND_FILENAME | winsound.SND_ASYNC)
    try:
        tick()
        window.mainloop()
    finally:
        if sys.platform == "win32":
            winsound.PlaySound(None, 0)


def export(display, audio, fps):
    dest = OUTPUT / "christmas-village.mp4"
    partial = dest.with_suffix(".partial.mp4")
    cmd = [
        F,
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1080x1920",
        "-r",
        str(fps),
        "-i",
        "-",
        "-i",
        str(audio),
        "-c:v",
        "libx264",
        "-threads",
        "5",
        "-crf",
        "13",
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
        str(partial),
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as encoder:
        for i in range(DURATION * fps):
            encoder.stdin.write(render(display, i / fps))
            if i % (fps * 5) == 0:
                print(f"{i // fps}/{DURATION}s", flush=True)
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("FFmpeg failed")
    partial.replace(dest)
    print("Saved:", dest.relative_to(OUTPUT.parent))


def main():
    parser = argparse.ArgumentParser(
        description="Generate an animated ASCII Christmas card."
    )
    parser.add_argument(
        "--fps",
        type=int,
        choices=[6, 24, 30, 60],
        default=60,
        help="Export rate, use 6 for a draft",
    )
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--preview", action="store_true", help="Open live preview (audio on Windows)"
    )
    modes.add_argument(
        "--still", type=float, help="Render one PNG at this timestamp in seconds"
    )
    args = parser.parse_args()
    init(SCENE)
    display = Display()
    OUTPUT.mkdir(exist_ok=True)
    if args.still is not None:
        if not 0 <= args.still < DURATION:
            parser.error("Timestamp outside the scene")
        Image.frombytes("RGB", (1080, 1920), render(display, args.still)).save(
            OUTPUT / "still.png"
        )
        return
    with TemporaryDirectory() as temp:
        music = Path(temp) / "bells.wav"
        audio = Path(temp) / "mix.wav"
        track(SCENE, music)
        mix(SCENE, music, audio)
        if args.preview:
            preview(display, audio)
        else:
            export(display, audio, args.fps)


if __name__ == "__main__":
    main()
