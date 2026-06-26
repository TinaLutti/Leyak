# Leyak — A Handmade Digital Pet

A custom-built handheld virtual pet inspired by Tamagotchi, built from scratch as a one-of-a-kind wedding gift. Leyak is a creature from Balinese mythology — a spirit that floats through the night and needs your care to survive.

---

## Hardware

- **Microcontroller**: Waveshare ESP32-C3 Zero
- **Display**: 2.4" ILI9341 TFT SPI (240×320)
- **Battery**: LiPo 3.7V 750mAh with JST-PH connector
- **Charging**: USB-C LiPo charger module
- **Audio**: Passive piezo buzzer
- **Input**: 3 tactile buttons
- **Enclosure**: 120×70×50mm project box

## Wiring

| Component | Pin |
|---|---|
| Display DIN | GPIO6 |
| Display CLK | GPIO2 |
| Display CS | GPIO7 |
| Display DC | GPIO9 |
| Display RST | GPIO8 |
| Display BL | GPIO20 |
| Button A (left) | GPIO5 |
| Button B (middle) | GPIO3 |
| Button C (right) | GPIO1 |
| Buzzer + | GPIO4 |
| Battery/charger OUT+ | ESP32 5V |
| Battery/charger OUT− | ESP32 GND |

---

## Software

Written in MicroPython. Requires the `ili9341` driver library on the device.

### File structure

```
main.py         — Main game loop
game.py         — Pet state and game logic
pet_mood.py     — PetMood enum
display.py      — Display rendering
menu.py         — Menu navigation
buttons.py      — Button input handling
buzzer.py       — Sound effects
settings.py     — Mute setting persistence
power.py        — Save/load game state
sprites/        — Binary sprite and icon files
```

### Sprites

All sprites are pre-converted 16-bit RGB565 binary files. Transparent color is magenta (0xF81F). Convert from PNG using the included conversion script.

---

## How to play

- **Button A** — scroll menu left
- **Button B** — confirm / select action
- **Button C** — scroll menu right
- **OnOff icon in menu** — put Leyak to sleep (power save mode)
- **Button A (press)** — wake Leyak up

Keep Leyak fed, rested, clean and healthy. If all hearts are lost, Leyak dies. Use the Revive option in settings to start over.

---

## Moods

| Mood | Trigger |
|---|---|
| Idle | Default state |
| Happy | After feeding, playing, sleeping |
| Hungry | Hunger > 80 |
| Sleepy | Energy < 20 |
| Sick | Random chance |
| Dirty | Random chance |
| Sleeping | After sleep action |
| Dead | All hearts lost |

---

## Charging

Charge via the USB-C port on the side of the device. A full charge takes approximately 2 hours. Battery life is approximately 6–10 hours of active use.

---

## Notes

This project was built by a first-time hardware builder. It is entirely handmade — every solder joint, every line of code, every pixel of every sprite was made with care. It is not perfect, but it is one of a kind.

> *"P.S. I'm a noob. So don't sue me if the hardware catches fire."*
> — In-game disclaimer, page 2 of How To Play

---

## License

This project is not affiliated with or endorsed by Bandai Namco or any Tamagotchi trademark holder. All code, artwork, and hardware design are original works created for personal, non-commercial use.

Certain sprite artwork is inspired by or derived from Abiotic Factor 
(© Deep Field Games). Used for personal, non-commercial purposes only. 
No copyright infringement intended.