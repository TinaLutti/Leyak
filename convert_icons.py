from PIL import Image
import os

def convert_icon(input_path, output_path, size=20):
    img = Image.open(input_path).convert('RGB')
    img = img.resize((size, size), Image.NEAREST)
    pixels = img.load()
    rgb565_data = []
    for y in range(size):
        for x in range(size):
            r, g, b = pixels[x, y]
            if r > 200 and g < 50 and b > 200:
                rgb565_data.append(0xF8)
                rgb565_data.append(0x1F)
            else:
                rgb = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
                rgb565_data.append(rgb >> 8)
                rgb565_data.append(rgb & 0xFF)
    with open(output_path, 'wb') as f:
        f.write(bytes(rgb565_data))

convert_icon("sprites/hearts/heart_full.png", "sprites/hearts/heart_full.bin")
convert_icon("sprites/hearts/heart_empty.png", "sprites/hearts/heart_empty.bin")

for filename in os.listdir("sprites/icons"):
    if filename.endswith(".png"):
        name = filename[:-4]
        convert_icon(f"sprites/icons/{filename}", f"sprites/icons/{name}.bin", size=40)