from PIL import Image

input_file = "sprites/icons/achievement_ring.png"
output_file = "sprites/icons/achievement_ring.bin"

img = Image.open(input_file).convert("RGB")

out = bytearray()
for y in range(32):
    for x in range(32):
        r, g, b = img.getpixel((x, y))
        rgb565 = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
        out.append((rgb565 >> 8) & 0xFF)
        out.append(rgb565 & 0xFF)

open(output_file, "wb").write(out)
print(f"Klar! {len(out)} bytes")