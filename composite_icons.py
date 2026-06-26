from PIL import Image
import os

BG_PATH = "sprites/background/background_00.bin"
ICON_X, ICON_Y = 185, 5
BG_W, BG_H = 240, 320

bg_data = open(BG_PATH, "rb").read()

def get_bg_pixel(x, y):
    offset = (y * BG_W + x) * 2
    return bg_data[offset], bg_data[offset + 1]

def composite_icons():
    folder = "sprites/icons"
    for filename in os.listdir(folder):
        if not filename.endswith(".bin"):
            continue
        path = f"{folder}/{filename}"
        data = open(path, "rb").read()
        out = bytearray(40 * 40 * 2)
        for row in range(40):
            for col in range(40):
                i = (row * 40 + col) * 2
                hi, lo = data[i], data[i+1]
                if hi == 0xF8 and lo == 0x1F:
                    hi, lo = get_bg_pixel(ICON_X + col, ICON_Y + row)
                out[i] = hi
                out[i+1] = lo
        open(path, "wb").write(out)
        print(f"Composited {path}")

composite_icons()