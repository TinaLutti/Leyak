INPUT = "sprites/icons/achievement_ring.bin"
SIZE = 32
RING_Y = 78

data = open(INPUT, "rb").read()
out = bytearray(len(data))

for row in range(SIZE):
    for col in range(SIZE):
        idx = (row * SIZE + col) * 2
        hi, lo = data[idx], data[idx+1]
        if hi == 0xF8 and lo == 0x1F:
            if (RING_Y + row) % 2 == 0:
                out[idx] = 0x03
                out[idx+1] = 0x20
            else:
                out[idx] = 0x00
                out[idx+1] = 0x00
        else:
            out[idx] = hi
            out[idx+1] = lo

open(INPUT, "wb").write(out)
print("Klar!")