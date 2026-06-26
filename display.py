from machine import SPI, Pin
from ili9341 import Display as ILI9341Display
import random


class Display:
    CACHE_X = 34
    CACHE_W = 174
    MAX_Y   = 26

    def __init__(self):
        spi = SPI(1, baudrate=60000000, sck=Pin(2), mosi=Pin(6))
        self.screen = ILI9341Display(spi, dc=Pin(9), cs=Pin(7), rst=Pin(8))
        self.bl = Pin(20, Pin.OUT)
        self.bl.value(1)
        self.current_frame = 0
        self.current_mood = "idle"
        self.frame_direction = 1
        self.frame_counter = 0
        self.current_speed = 8
        self.animation_loops = 0
        self.prev_sway_y = 0
        self.prev_sway_x = 0
        self._last_frame = -1
        self._last_mood = ""
        self._sleep_chunk_buf = bytearray(240 * 44 * 2)
        self._last_sway_y = -999
        self._last_sway_x = -999
        self.frame_speed_ranges = {
            "idle":     (8, 22),
            "happy":    (2, 4),
            "hungry":   (4, 8),
            "sleepy":   (3, 6),
            "sleeping": (1, 2),
            "sick":     (4, 8),
            "dead":     (4, 7),
            "play":     (1, 2),
            "dirty":    (4, 8),
            "clean":    (3, 6)
        }
        self.sway_y = 0
        self.sway_x = 0
        self.sway_counter_y = 0
        self.sway_counter_x = 0
        self.sway_dir_y = 1
        self.sway_dir_x = 1
        self.sway_speed_y = 3
        self.sway_speed_x = 6
        self.sway_ranges = {
            "idle":     (20,  2, 14,  8),
            "happy":    (25,  1, 18,  2),
            "hungry":   ( 8,  1,  5,  3),
            "sleepy":   (18,  5,  4, 15),
            "sleeping": ( 0,  1,  0,  1),
            "sick":     (10,  2,  8,  4),
            "dead":     ( 0,  1,  0,  1),
            "play":     ( 0,  1,  0,  1),
            "dirty":    ( 0,  1,  0,  1),
            "clean":    (14,  2, 10,  4)
        }
        self._sprite_buf     = bytearray(128 * 128 * 2)
        self._strip_buf      = bytearray(128 * 20 * 2)
        self._alert_area_buf = bytearray(48 * 48 * 2)
        self._bg_border_cache = {}
        self._cache_bg_borders()

    def _cache_bg_borders(self):
        with open("sprites/background/background_00.bin", "rb") as f:
            for sy in range(100 - self.MAX_Y, 228 + self.MAX_Y):
                if 0 <= sy < 320:
                    f.seek((sy * 240 + self.CACHE_X) * 2)
                    self._bg_border_cache[sy] = bytes(f.read(self.CACHE_W * 2))
            for row in range(48):
                f.seek(((1 + row) * 240 + 181) * 2)
                data = f.read(96)
                self._alert_area_buf[row * 96:(row + 1) * 96] = data

    def update_sway(self):
        max_y, speed_y, max_x, speed_x = self.sway_ranges.get(self.current_mood, (2, 4, 1, 6))
        if max_y > 0:
            self.sway_counter_y += 1
            if self.sway_counter_y >= self.sway_speed_y:
                self.sway_counter_y = 0
                self.sway_y += self.sway_dir_y
                if self.sway_y >= max_y or self.sway_y <= -max_y:
                    self.sway_dir_y *= -1
                    v = max(1, speed_y // 3)
                    self.sway_speed_y = random.randint(max(1, speed_y - v), speed_y + v)
        else:
            self.sway_y = 0
        if max_x > 0:
            self.sway_counter_x += 1
            if self.sway_counter_x >= self.sway_speed_x:
                self.sway_counter_x = 0
                self.sway_x += self.sway_dir_x
                if self.sway_x >= max_x or self.sway_x <= -max_x:
                    self.sway_dir_x *= -1
                    v = max(1, speed_x // 3)
                    self.sway_speed_x = random.randint(max(1, speed_x - v), speed_x + v)
        else:
            self.sway_x = 0

    def next_frame(self, max_frames):
        self.frame_counter += 1
        if self.frame_counter < self.current_speed:
            return
        self.frame_counter = 0

        if self.current_mood == "idle":
            self.current_frame += 1
            if self.current_frame >= max_frames:
                self.current_frame = 0
                lo, hi = self.frame_speed_ranges["idle"]
                self.current_speed = random.randint(lo, hi)
            else:
                self.current_speed = 2

        elif self.current_mood in ("sleeping", "play", "happy", "clean"):
            self.current_frame += 1
            if self.current_frame >= max_frames:
                self.current_frame = 0
                self.animation_loops += 1
            lo, hi = self.frame_speed_ranges.get(self.current_mood, (4, 8))
            self.current_speed = random.randint(lo, hi)

        elif self.current_mood in ("hungry", "sleepy"):
            if self.current_frame < max_frames - 1:
                self.current_frame += 1
            lo, hi = self.frame_speed_ranges.get(self.current_mood, (4, 8))
            self.current_speed = random.randint(lo, hi)

        else:
            self.current_frame += 1
            if self.current_frame >= max_frames:
                self.current_frame = 0
            lo, hi = self.frame_speed_ranges.get(self.current_mood, (4, 8))
            self.current_speed = random.randint(lo, hi)

    def show_sprite(self):
        if (self.sway_y == self._last_sway_y and
            self.sway_x == self._last_sway_x and
            self.current_frame == self._last_frame and
            self.current_mood == self._last_mood):
            return

        path = f"sprites/{self.current_mood}/{self.current_mood}_{self.current_frame:02d}.bin"
        base_y = 100 + self.sway_y
        base_x = 56  + self.sway_x
        cache_len = self.CACHE_W * 2
        buf = self._sprite_buf
        x_off = (base_x - self.CACHE_X) * 2

        with open(path, "rb") as f:
            f.readinto(buf)

        for row in range(128):
            sy = base_y + row
            if sy in self._bg_border_cache:
                cache = self._bg_border_cache[sy]
                offset = row * 256
                for px in range(0, 256, 2):
                    idx = offset + px
                    if buf[idx] == 0xF8 and buf[idx + 1] == 0x1F:
                        ci = x_off + px
                        if 0 <= ci < cache_len - 1:
                            buf[idx]     = cache[ci]
                            buf[idx + 1] = cache[ci + 1]

        diff_y = self.sway_y - self.prev_sway_y
        diff_x = self.sway_x - self.prev_sway_x

        self.screen.block(base_x, base_y, base_x + 127, base_y + 127, buf)

        if diff_y > 0:
            for sy in range(base_y - diff_y, base_y):
                if sy in self._bg_border_cache:
                    self.screen.block(self.CACHE_X, sy,
                                      self.CACHE_X + self.CACHE_W - 1, sy,
                                      self._bg_border_cache[sy])
        elif diff_y < 0:
            for sy in range(base_y + 128, base_y + 128 - diff_y):
                if sy in self._bg_border_cache:
                    self.screen.block(self.CACHE_X, sy,
                                      self.CACHE_X + self.CACHE_W - 1, sy,
                                      self._bg_border_cache[sy])

        if diff_x != 0:
            abs_diff = abs(diff_x)
            strip_x = (56 + self.prev_sway_x) if diff_x > 0 else (184 + self.sway_x)
            col_off_start = (strip_x - self.CACHE_X) * 2
            sbuf = self._strip_buf
            for row in range(128):
                sy = base_y + row
                if sy in self._bg_border_cache:
                    cache = self._bg_border_cache[sy]
                    for c in range(abs_diff):
                        co = col_off_start + c * 2
                        bi = (row * abs_diff + c) * 2
                        sbuf[bi]     = cache[co]
                        sbuf[bi + 1] = cache[co + 1]
            self.screen.block(strip_x, base_y, strip_x + abs_diff - 1, base_y + 127,
                              sbuf[:128 * abs_diff * 2])

        self.prev_sway_y = self.sway_y
        self.prev_sway_x = self.sway_x
        self._last_sway_y = self.sway_y
        self._last_sway_x = self.sway_x
        self._last_frame = self.current_frame
        self._last_mood = self.current_mood

    def show_sleeping_background(self):
        self.screen.fill_rectangle(0, 0, 240, 35, 0x0000)
        self.screen.fill_rectangle(0, 35, 240, 223, 0x0000)

    def show_background(self):
        self.screen.draw_image("sprites/background/background_00.bin", 0, 0, 240, 320)

    def show_hearts(self, hearts):
        for i in range(5):
            path = "sprites/hearts/heart_full.bin" if i < hearts else "sprites/hearts/heart_empty.bin"
            self.screen.draw_image_transparent(path, 20 + i * 24, 10, 20, 20)

    def show_menu(self, visible_items, selected_index=0):
        GREEN = 0x07E0
        DARK_GREEN = 0x0320
        BLACK = 0x0000
        panel_y = 258
        panel_h = 62
        self.screen.fill_rectangle(0, panel_y, 240, panel_h, BLACK)
        for y in range(panel_y, panel_y + panel_h, 2):
            self.screen.fill_rectangle(0, y, 240, 1, DARK_GREEN)
        self.screen.fill_rectangle(0, panel_y, 240, 2, GREEN)
        self.screen.fill_rectangle(0, 319, 240, 1, GREEN)
        for i, item in enumerate(visible_items):
            x = 24 + i * 74
            y = 270
            self.screen.draw_image_transparent(f"sprites/icons/{item}.bin", x, y, 40, 40)
            if i == selected_index:
                self.screen.draw_rectangle(x - 4, y - 4, 48, 48, GREEN)
                self.screen.draw_rectangle(x - 2, y - 2, 44, 44, DARK_GREEN)

    def show_settings(self, selected_index, muted, fast_mode):
        GREEN = 0x07E0
        DARK_GREEN = 0x0320
        BLACK = 0x0000
        self.screen.fill_rectangle(0, 35, 240, 223, BLACK)
        for y in range(35, 258, 2):
            self.screen.fill_rectangle(0, y, 240, 1, DARK_GREEN)
        self.screen.fill_rectangle(0, 35, 240, 2, GREEN)
        self.screen.fill_rectangle(0, 257, 240, 2, GREEN)
        all_items = [
            ("mute" if muted else "unmute",           "SOUND: OFF" if muted else "SOUND: ON"),
            ("fastforward" if fast_mode else "rewind", "SPEED:DAMP-BARN" if fast_mode else "SPEED:NORMAL"),
            ("info",        "INFO"),
            ("revive",      "REVIVE"),
            ("achievement", "ACHIEVEMENT"),
            ("close",       "CLOSE"),
        ]
        start = max(0, min(selected_index - 1, len(all_items) - 3))
        visible = all_items[start:start + 3]
        for i, (icon_name, label) in enumerate(visible):
            actual_index = start + i
            row_y = 55 + i * 65
            if actual_index == selected_index:
                self.screen.draw_rectangle(8, row_y - 6, 224, 52, GREEN)
                self.screen.draw_rectangle(10, row_y - 4, 220, 48, DARK_GREEN)
            with open(f"sprites/icons/{icon_name}.bin", "rb") as f:
                raw = f.read(40 * 40 * 2)
            self.screen.block(20, row_y, 59, row_y + 39, bytes(raw))
            self.screen.draw_text8x8(75, row_y + 16, label, GREEN)

    def show_confirm(self, selected_index):
        GREEN = 0x07E0
        DARK_GREEN = 0x0320
        BLACK = 0x0000
        self.screen.fill_rectangle(0, 35, 240, 223, BLACK)
        for y in range(35, 258, 2):
            self.screen.fill_rectangle(0, y, 240, 1, DARK_GREEN)
        self.screen.fill_rectangle(0, 35, 240, 2, GREEN)
        self.screen.fill_rectangle(0, 257, 240, 2, GREEN)
        self.screen.draw_text8x8(68, 80, "ARE YOU SURE?", GREEN)
        self.screen.draw_text8x8(68, 105, "LEYAK WILL BE", GREEN)
        self.screen.draw_text8x8(92, 125, "REBORN!", GREEN)
        options = ["YES", "NO"]
        for i, label in enumerate(options):
            x = 50 + i * 110
            y = 175
            if i == selected_index:
                self.screen.draw_rectangle(x - 8, y - 8, 72, 40, GREEN)
                self.screen.draw_rectangle(x - 6, y - 6, 68, 36, DARK_GREEN)
            text_x = x + 12 if label == "YES" else x + 16
            self.screen.draw_text8x8(text_x, y + 8, label, GREEN)

    def show_achievement(self):
        GREEN = 0x07E0
        DARK_GREEN = 0x0320
        BLACK = 0x0000
        self.screen.fill_rectangle(0, 35, 240, 223, BLACK)
        for y in range(35, 258, 2):
            self.screen.fill_rectangle(0, y, 240, 1, DARK_GREEN)
        self.screen.fill_rectangle(0, 35, 240, 2, GREEN)
        self.screen.fill_rectangle(0, 257, 240, 2, GREEN)
        self.screen.draw_text8x8(56, 48, "* ACHIEVEMENT *", GREEN)
        self.screen.draw_text8x8(76, 64, "UNLOCKED!", GREEN)
        self.screen.draw_image_transparent("sprites/icons/achievement_ring.bin", 98, 84, 32, 32)
        self.screen.draw_text8x8(56, 126, "[ PERMANENT DUO ]", GREEN)
        self.screen.draw_text8x8(56, 154, "EMMA & BRANDON", GREEN)
        self.screen.draw_text8x8(44, 182, "CO-OP FOREVER MODE", GREEN)
        self.screen.draw_text8x8(76, 214, "2026-06-13", GREEN)

    def show_alert(self, mood):
        DARK_GREEN = 0x07E0
        alert_map = {"hungry": "feed", "sleepy": "sleep", "sick": "medicine", "dirty": "clean"}
        icon = alert_map.get(mood)
        if icon:
            x, y, size = 185, 5, 40
            self.screen.draw_image_transparent(f"sprites/icons/{icon}.bin", x, y, size, size)
            self.screen.draw_rectangle(x - 3, y - 3, size + 6, size + 6, DARK_GREEN)

    def clear_alert(self):
        self.screen.block(181, 1, 228, 48, self._alert_area_buf)

    def show_info(self, page=1):
        GREEN = 0x07E0
        DARK_GREEN = 0x0320
        BLACK = 0x0000
        self.screen.fill_rectangle(0, 35, 240, 223, BLACK)
        for y in range(35, 258, 2):
            self.screen.fill_rectangle(0, y, 240, 1, DARK_GREEN)
        self.screen.fill_rectangle(0, 35, 240, 2, GREEN)
        self.screen.fill_rectangle(0, 257, 240, 2, GREEN)
        if page == 1:
            self.screen.draw_text8x8(77, 44, "HOW TO PLAY", GREEN)
            self.screen.draw_text8x8(76, 44, "HOW TO PLAY", GREEN)
            self.screen.draw_text8x8(56, 70, "PRESS THE BUTTON", GREEN)
            self.screen.draw_text8x8(72, 84, "MATCHING THE", GREEN)
            self.screen.draw_text8x8(52, 98, "ALERT ICON IN THE", GREEN)
            self.screen.draw_text8x8(52, 112, "TOP RIGHT CORNER.", GREEN)
            self.screen.draw_text8x8(52, 136, "KEEP LEYAK ALIVE.", GREEN)
            self.screen.draw_text8x8(56, 160, "EASY AS PANCAKE.", GREEN)
            self.screen.draw_text8x8(96, 246, "1/2", DARK_GREEN)
            self.screen.draw_text8x8(136, 246, "v", GREEN)
        elif page == 2:
            self.screen.draw_text8x8(64, 44, "MADE FOR SHITS", GREEN)
            self.screen.draw_text8x8(72, 58, "AND GIGGLES.", GREEN)
            self.screen.draw_text8x8(56, 82, "NO LIABILITY FOR", GREEN)
            self.screen.draw_text8x8(72, 96, "DEAD LEYAKS,", GREEN)
            self.screen.draw_text8x8(64, 110, "BROKEN SCREENS", GREEN)
            self.screen.draw_text8x8(64, 124, "OR LOST SLEEP.", GREEN)
            self.screen.draw_text8x8(68, 148, "YOU HAVE BEEN", GREEN)
            self.screen.draw_text8x8(48, 162, "WARNED. GOOD LUCK.", GREEN)
            self.screen.draw_text8x8(56, 186, "P.S. IM A NOOB.", GREEN)
            self.screen.draw_text8x8(60, 200, "SO DONT SUE ME", GREEN)
            self.screen.draw_text8x8(60, 214, "IF THE HARDWARE", GREEN)
            self.screen.draw_text8x8(68, 228, "CATCHES FIRE.", GREEN)
            self.screen.draw_text8x8(68, 246, "2/2", DARK_GREEN)

    def show_death_message(self, age):
        GREEN = 0x07E0
        line1 = "LEYAK DIED"
        line2 = "AT AGE " + str(age)
        x1 = (240 - len(line1) * 8) // 2
        x2 = (240 - len(line2) * 8) // 2
        self.screen.draw_text8x8(x1, 50, line1, GREEN)
        self.screen.draw_text8x8(x2, 66, line2, GREEN)

    def show_age(self, age):
        GREEN = 0x07E0
        self.screen.block(181, 1, 228, 48, self._alert_area_buf)
        age_str = str(age)
        num_x = 205 - (len(age_str) * 8) // 2
        self.screen.draw_text8x8(193, 10, "AGE", GREEN)
        self.screen.draw_text8x8(num_x, 24, age_str, GREEN)
