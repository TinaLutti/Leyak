from PIL import Image
import os

BG_PATH = "sprites/background/background_00.bin"
SPRITE_X, SPRITE_Y = 56, 100
BG_W, BG_H = 240, 320

bg_data = open(BG_PATH, "rb").read()
expected = BG_W * BG_H * 2
if len(bg_data) != expected:
    raise ValueError(f"background_00.bin är {len(bg_data)} bytes, förväntade {expected}. Kör convert_background.py först!")

def get_bg_pixel(x, y):
    offset = (y * BG_W + x) * 2
    return bg_data[offset], bg_data[offset + 1]

def composite_folder(folder):
    for filename in os.listdir(folder):
        if not filename.endswith(".bin"):
            continue
        path = f"{folder}/{filename}"
        data = open(path, "rb").read()
        out = bytearray(128 * 128 * 2)
        for row in range(128):
            for col in range(128):
                i = (row * 128 + col) * 2
                hi, lo = data[i], data[i+1]
                if hi == 0xF8 and lo == 0x1F:
                    hi, lo = get_bg_pixel(SPRITE_X + col, SPRITE_Y + row)
                out[i] = hi
                out[i+1] = lo
        open(path, "wb").write(out)
        print(f"Composited {path}")

for mood in os.listdir("sprites"):
    folder = f"sprites/{mood}"
    if os.path.isdir(folder) and mood not in ["background", "hearts", "icons"]:
        composite_folder(folder)