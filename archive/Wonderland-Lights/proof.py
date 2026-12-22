import sys, park
from PIL import Image
from pathlib import Path

Path("renders").mkdir(exist_ok=True)

for wide in (False, True):
    park.init(wide)
    for t in map(float, sys.argv[1:]):
        Image.frombytes("RGB", (park.W * 2, park.H * 2), park.frame(t)).resize(
            (park.W, park.H)
        ).save(f"renders/{int(wide)}-{int(t)}.jpg", quality=98)

