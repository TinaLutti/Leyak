import os

ICONS_PATH = "sprites/icons"
ICON_Y = 270
SIZE = 40
DG_HI = 0x03
DG_LO = 0x20

for filename in os.listdir(ICONS_PATH):
    if not filename.endswith(".bin"):
        continue
    path = f"{ICONS_PATH}/{filename}"
    data = open(path, "rb").read()
    if len(data) != SIZE * SIZE * 2:
        print(f"Skippar {filename} - fel storlek {len(data)}")
        continue
    out = bytearray(len(data))
    for row in range(SIZE):
        for col in range(SIZE):
            idx = (row * SIZE + col) * 2
            hi, lo = data[idx], data[idx+1]
            if hi == 0xF8 and lo == 0x1F:
                if (ICON_Y + row) % 2 == 0:
                    out[idx] = DG_HI
                    out[idx+1] = DG_LO
                else:
                    out[idx] = 0x00
                    out[idx+1] = 0x00
            else:
                out[idx] = hi
                out[idx+1] = lo
    open(path, "wb").write(out)
    print(f"Fixad: {filename}")