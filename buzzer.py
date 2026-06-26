from machine import Pin, PWM
import time

class Buzzer:
    def __init__(self, pin=0):
        self.pwm = PWM(Pin(pin))
        self.pwm.duty(0)
        self.volume = 512
        self.muted = False

    def set_mute(self, muted):
        self.muted = muted

    def play(self, frequency, duration_ms):
        if self.muted:
            return
        self.pwm.freq(frequency)
        self.pwm.duty(self.volume)
        time.sleep_ms(duration_ms)
        self.pwm.duty(0)
        time.sleep_ms(20)

    def off(self):
        self.pwm.duty(0)

    def intro_sound(self):
        if self.muted:
            return
        melody = [
            (2000, 200), (2500, 150), (2000, 300),
            (3000, 100), (3500, 100), (3000, 200),
            (1500, 400),
        ]
        for freq, dur in melody:
            self.play(freq, dur)
            time.sleep_ms(40)
        for _ in range(8):
            for f in [1500, 2000, 3000, 4000]:
                self.pwm.freq(f)
                self.pwm.duty(300)
                time.sleep_ms(15)
        self.pwm.duty(0)

    def feed_sound(self):
        self.play(3000, 80)
        self.play(3500, 80)
        self.play(4000, 150)

    def sleep_sound(self):
        self.play(3500, 200)
        self.play(3000, 200)
        self.play(2500, 400)

    def sleeping_sound(self):
        if self.muted:
            return
        self.play(3000, 300)
        self.play(2800, 300)
        self.play(2500, 300)
        self.play(2000, 500)

    def happy_sound(self):
        if self.muted:
            return
        self.play(3500, 80)
        self.play(4000, 80)
        self.play(4500, 80)
        self.play(5000, 200)

    def wakeup_sound(self):
        if self.muted:
            return
        self.play(2500, 100)
        self.play(3000, 100)
        self.play(3500, 100)
        self.play(4000, 200)

    def play_sound(self):
        self.play(3500, 60)
        self.play(4000, 60)
        self.play(4500, 60)
        self.play(5000, 150)

    def medicine_sound(self):
        self.play(3000, 100)
        self.play(4000, 100)
        self.play(5000, 200)

    def dead_sound(self):
        self.play(3000, 200)
        self.play(2500, 200)
        self.play(2000, 200)
        self.play(1500, 200)
        self.play(1000, 400)

    def clean_sound(self):
        self.play(2500, 80)
        self.play(3000, 80)
        self.play(3500, 80)
        self.play(4000, 150)

    def alert_sound(self):
        self.play(5000, 60)
        self.play(2500, 60)
        self.play(5000, 60)
        self.play(2500, 60)
        self.play(5000, 60)
        self.play(4000, 200)

    def achievement_sound(self):
        if self.muted:
            return
        self.play(3000, 100)
        self.play(3500, 100)
        self.play(4000, 100)
        self.play(5000, 80)
        self.play(4000, 80)
        self.play(5000, 300)
