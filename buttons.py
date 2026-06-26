from machine import Pin
import time

class Button:
    def __init__(self, pin_number):
        self.pin = Pin(pin_number, Pin.IN, Pin.PULL_UP)
        self._pressed = False
        self._last_press_time = 0
        self.pin.irq(trigger=Pin.IRQ_FALLING, handler=self._handler)

    def _handler(self, pin):
        now = time.ticks_ms()
        if time.ticks_diff(now, self._last_press_time) > 10:
            self._pressed = True
            self._last_press_time = now

    def was_pressed(self):
        if self._pressed:
            self._pressed = False
            return True
        return False