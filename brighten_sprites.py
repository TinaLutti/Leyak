from PIL import Image, ImageEnhance
        
def brighten(input_path, output_path, factor):
    img = Image.open(input_path)
    enhancer = ImageEnhance.Brightness(img) 
    img = enhancer.enhance(factor)
    img.save(output_path)

for i in range(0, 5):
     factor =  1.0 + i * 0.5
     brighten(f"sprites/dead/dead_{i:02d}.png", f"sprites/dead/dead_{i:02d}_bright.png", factor)
