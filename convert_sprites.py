from PIL import Image
import os

def get_bbox(img):
    pixels = img.load()
    w, h = img.size
    min_x, min_y, max_x, max_y = w, h, 0, 0
    for y in range(h):
        for x in range(w):
            r, g, b = pixels[x, y]
            if not (r > 200 and g < 50 and b > 200):
                min_x = min(min_x, x)
                min_y = min(min_y, y)
                max_x = max(max_x, x)
                max_y = max(max_y, y)
    return min_x, min_y, max_x, max_y

def convert(img, output_path):
    img = img.resize((128, 128), Image.NEAREST)
    pixels = img.load()
    data = []
    for y in range(128):
        for x in range(128):
            r, g, b = pixels[x, y]
            if r > 200 and g < 50 and b > 200:
                data += [0xF8, 0x1F]
            else:
                rgb = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
                data += [rgb >> 8, rgb & 0xFF]
    with open(output_path, 'wb') as f:
        f.write(bytes(data))

for mood_folder in os.listdir("sprites"):
    folder_path = f"sprites/{mood_folder}"
    if not os.path.isdir(folder_path):
        continue
    pngs = [f for f in os.listdir(folder_path) if f.endswith(".png")]
    if not pngs:
        continue

    # Hitta max bounding box över alla frames
    min_x, min_y, max_x, max_y = 9999, 9999, 0, 0
    for filename in pngs:
        img = Image.open(f"{folder_path}/{filename}").convert('RGB')
        bx1, by1, bx2, by2 = get_bbox(img)
        min_x = min(min_x, bx1)
        min_y = min(min_y, by1)
        max_x = max(max_x, bx2)
        max_y = max(max_y, by2)

    # Konvertera alla frames med samma crop
    for filename in pngs:
        name = filename[:-4]
        img = Image.open(f"{folder_path}/{filename}").convert('RGB')
        img = img.crop((min_x, min_y, max_x + 1, max_y + 1))
        convert(img, f"{folder_path}/{name}.bin")