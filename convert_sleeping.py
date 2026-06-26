from PIL import Image
import os

INPUT_FOLDER = "sprites/sleeping"
OUTPUT_FOLDER = "sprites/sleeping"
FRAMES = 4
OUTPUT_SIZE = 128

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

for i in range(FRAMES):
    png_path = f"{INPUT_FOLDER}/sleeping_{i:02d}.png"
    img = Image.open(png_path).convert("RGB")

    if img.size != (OUTPUT_SIZE, OUTPUT_SIZE):
        raise ValueError(f"{png_path} är {img.size}, men måste vara {(OUTPUT_SIZE, OUTPUT_SIZE)}")

    out = bytearray(OUTPUT_SIZE * OUTPUT_SIZE * 2)

    for row in range(OUTPUT_SIZE):
        for col in range(OUTPUT_SIZE):
            r, g, b = img.getpixel((col, row))

            r5 = (r >> 3) & 0x1F
            g6 = (g >> 2) & 0x3F
            b5 = (b >> 3) & 0x1F

            val = (r5 << 11) | (g6 << 5) | b5
            idx = (row * OUTPUT_SIZE + col) * 2

            out[idx] = (val >> 8) & 0xFF
            out[idx + 1] = val & 0xFF

    out_path = f"{OUTPUT_FOLDER}/sleeping_{i:02d}.bin"

    with open(out_path, "wb") as f:
        f.write(out)

    print(f"Sparad: {out_path}")

print("Klart!")