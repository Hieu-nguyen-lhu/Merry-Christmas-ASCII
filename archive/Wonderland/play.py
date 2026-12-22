"""Live preview that skips frames to keep time with the soundtrack."""

import tkinter as tk
import sys, tempfile, time, argparse
from pathlib import Path
from PIL import Image, ImageTk
from music import score
import park


def preview(wide):
    park.init(wide)
    w, h = park.W, park.H
    with tempfile.TemporaryDirectory() as tmp:
        audio = Path(tmp) / "music.wav"
        if sys.platform == "win32":
            import winsound

            score(audio)
        win = tk.Tk()
        win.title("Christmas Wonderland | Esc")
        win.bind("<Escape>", lambda event: win.destroy())
        s = min(
            0.85 * win.winfo_screenheight() / h, 0.9 * win.winfo_screenwidth() / w, 1.5
        )
        panel = tk.Label(win, borderwidth=0)
        panel.pack()

        def tick():
            t = time.perf_counter() - start
            if t >= 60:
                win.destroy()
                return
            im = Image.frombytes("RGB", (2 * w, 2 * h), park.frame(t))
            panel.img = ImageTk.PhotoImage(
                im.resize((int(s * w), int(s * h)), Image.Resampling.BILINEAR)
            )
            panel.configure(image=panel.img)
            win.after(1, tick)

        try:
            if sys.platform == "win32":
                winsound.PlaySound(
                    str(audio), winsound.SND_ASYNC | winsound.SND_FILENAME
                )
            start = time.perf_counter()
            tick()
            win.mainloop()
        finally:
            if sys.platform == "win32":
                winsound.PlaySound(None, 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--wide", action="store_true")
    args = parser.parse_args()
    preview(args.wide)
