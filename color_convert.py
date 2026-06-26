def to_rgb565(hex_color):
    hex_color = hex_color.lstrip('#')
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)

print(hex(to_rgb565("70C6AC")))
print(hex(to_rgb565("017B95")))#
print(hex(to_rgb565("22EBCF")))