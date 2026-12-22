from pathlib import Path
import cv2 as cv, numpy as np, sys, subprocess as sp, imageio_ffmpeg as ff, time

root = Path("renders")
F = ff.get_ffmpeg_exe()
names = ["Express", "Crystal", "Workshop", "Stardust"]
for name in names:
    for aspect in ["tall", "wide"]:
        tag = name + "-" + aspect
        if len(sys.argv) > 1 and name not in sys.argv:
            continue
        f = root / (tag + ".mp4")
        wide = aspect == "wide"
        cap = cv.VideoCapture(str(f))
        assert [cap.get(k) for k in (3, 4, 5, 7)] == (
            [1920, 1080, 60, 1320] if wide else [1080, 1920, 60, 1320]
        ), tag
        aud = np.frombuffer(
            sp.check_output(
                [F, "-v", "error", "-xerror", "-i", str(f), "-vn", "-f", "f32le", "-"]
            ),
            "f",
        )
        assert 21.99 < len(aud) / 88200 < 22.1 and 0.15 < max(abs(aud)) < 1.01
        shots = []
        for i in range(1320):
            assert cap.grab()
            if i in (135, 329, 481, 593, 852, 1050, 1188):
                frame = cap.retrieve()[1]
                shots.append(
                    cv.resize(
                        frame,
                        (320, 180) if wide else (153, 272),
                        interpolation=cv.INTER_AREA,
                    )
                )
                if i == 1050:
                    cv.imwrite(
                        str(root / (tag + "-final.jpg")),
                        cv.resize(
                            frame,
                            (640, 360) if wide else (270, 480),
                            interpolation=cv.INTER_AREA,
                        ),
                        [1, 97],
                    )
        cap.release()
        cv.imwrite(str(root / (tag + "-proof.jpg")), np.hstack(shots), [1, 95])
        print(tag, round(abs(aud).max(), 3), round(np.std(aud), 3), "ok", flush=True)
