from pathlib import Path
import cv2 as cv, numpy as np, subprocess as sp, imageio_ffmpeg as ff

F = ff.get_ffmpeg_exe()
root = Path("renders")
names = ["Express", "Crystal", "Workshop", "Stardust"]
args = []
filters = ""
groups = []
for i, name in enumerate(names):
    pair = []
    for j, aspect in enumerate(["wide", "tall"]):
        tag = name + "-" + aspect
        args += ["-threads", "2", "-i", str(root / (tag + ".mp4"))]
        k = 2 * i + j
        filters += (
            f"[{k}:v]scale={640 if not j else 202}:360:flags=area,setsar=1[v{k}];"
        )
        img = cv.imread(str(root / (tag + "-final.jpg")))
        pair.append(
            cv.resize(img, (640 if not j else 202, 360), interpolation=cv.INTER_AREA)
        )
    groups.append(np.hstack([pair[0], np.zeros((360, 6, 3), "B"), pair[1]]))
cv.imwrite("Winterlight.jpg", np.vstack(groups), [1, 96])
filters += (
    "".join(f"[v{i}]" for i in range(8))
    + "xstack=inputs=8:layout=0_0|644_0|852_0|1496_0|0_366|644_366|852_366|1496_366:fill=black[result]"
)
sp.run(
    [
        F,
        "-v",
        "error",
        "-y",
        *args,
        "-filter_complex_threads",
        "4",
        "-filter_complex",
        filters,
        "-map",
        "[result]",
        "-map",
        "0:a",
        "-c:v",
        "libx264",
        "-crf",
        "16",
        "-preset",
        "veryfast",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "copy",
        "-movflags",
        "+faststart",
        "Winterlight.mp4",
    ],
    check=True,
)
sp.run(
    [F, "-v", "error", "-xerror", "-i", "Winterlight.mp4", "-f", "null", "-"],
    check=True,
)
print("ok")
