from PIL import Image

def convert_background(input_path, output_path, width=240, height=320):
    img = Image.open(input_path).convert('RGB')
    img = img.resize((width, height), Image.NEAREST)
    pixels = img.load()
    rgb565_data = []
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            rgb = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
            rgb565_data.append(rgb >> 8)
            rgb565_data.append(rgb & 0xFF)
    with open(output_path, 'wb') as f:
        f.write(bytes(rgb565_data))

convert_background(
    "sprites/background/background_00.png",
    "sprites/background/background_00.bin"
)