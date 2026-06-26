from pet_mood import PetMood
import random

class PetState:
    def __init__(self):
        self.hunger = 0
        self.energy = 100
        self.is_sleeping = False
        self.mood = PetMood.IDLE
        self.age = 0
        self.danger_ticks = {
            PetMood.HUNGRY: 0,
            PetMood.SLEEPY: 0,
            PetMood.SICK: 0,
        }
        self.hearts = 5
        self.heart_drain_counter = 0

class GameService:
    def __init__(self):
        self.state = PetState()

    def evaluate_mood(self, fast=False, animation_loops=0):
        if self.state.mood == PetMood.DEAD:
            return
        if self.state.mood == PetMood.HAPPY:
            if animation_loops >= 1:
                self.state.mood = PetMood.IDLE
            return
        if self.state.mood == PetMood.SLEEPING:
            if animation_loops >= 8:
                self.wake_up()
            return
        if self.state.mood == PetMood.PLAYING:
            if animation_loops >= 3:
                self.state.mood = PetMood.HAPPY
            return
        if self.state.mood == PetMood.CLEAN:
            if animation_loops >= 2:
                self.state.mood = PetMood.HAPPY
            return

        if self.state.hunger > 80:
            self.state.danger_ticks[PetMood.HUNGRY] += 1
        else:
            self.state.danger_ticks[PetMood.HUNGRY] = 0

        if self.state.energy < 20:
            self.state.danger_ticks[PetMood.SLEEPY] += 1
        else:
            self.state.danger_ticks[PetMood.SLEEPY] = 0

        if self.state.mood == PetMood.SICK:
            self.state.danger_ticks[PetMood.SICK] += 1
        else:
            self.state.danger_ticks[PetMood.SICK] = 0

        total_danger = sum(self.state.danger_ticks.values())
        if total_danger > 0:
            self.state.heart_drain_counter += 1
            drain_threshold = 20 if fast else 120
            if self.state.heart_drain_counter >= drain_threshold:
                self.state.hearts = max(0, self.state.hearts - 1)
                self.state.heart_drain_counter = 0
        else:
            self.state.heart_drain_counter = 0

        if self.check_death():
            self.state.mood = PetMood.DEAD
            return

        sick_chance  = 0.002 if fast else 0.0003
        dirty_chance = 0.002 if fast else 0.0003

        active_moods = []

        if self.state.mood == PetMood.DIRTY:
            active_moods.append(PetMood.DIRTY)
        elif random.random() < dirty_chance:
            active_moods.append(PetMood.DIRTY)

        if self.state.mood == PetMood.SICK:
            active_moods.append(PetMood.SICK)
        elif random.random() < sick_chance:
            active_moods.append(PetMood.SICK)

        if self.state.hunger > 80:
            active_moods.append(PetMood.HUNGRY)
        if self.state.energy < 20:
            active_moods.append(PetMood.SLEEPY)

        if active_moods:
            if self.state.mood in active_moods:
                pass
            else:
                if PetMood.DIRTY in active_moods:
                    self.state.mood = PetMood.DIRTY
                elif PetMood.SICK in active_moods:
                    self.state.mood = PetMood.SICK
                else:
                    self.state.mood = random.choice(active_moods)
        else:
            self.state.mood = PetMood.IDLE

    def feed(self):
        if self.state.mood == PetMood.DEAD:
            return
        self.state.hunger = 0
        self.state.is_sleeping = False
        self.state.mood = PetMood.HAPPY
        self.state.hearts = 5
        self.state.danger_ticks[PetMood.HUNGRY] = 0
        self.state.danger_ticks[PetMood.SLEEPY] = 0
        self.state.danger_ticks[PetMood.SICK] = 0

    def sleep(self):
        if self.state.mood == PetMood.DEAD:
            return
        self.state.is_sleeping = True
        self.state.energy = 100
        self.state.mood = PetMood.SLEEPING
        self.state.hearts = 5
        self.state.danger_ticks[PetMood.HUNGRY] = 0
        self.state.danger_ticks[PetMood.SLEEPY] = 0
        self.state.danger_ticks[PetMood.SICK] = 0

    def wake_up(self):
        self.state.is_sleeping = False
        self.state.mood = PetMood.IDLE

    def increase_hunger(self, amount=1):
        if self.state.is_sleeping:
            return
        self.state.hunger += amount
        if self.state.hunger > 100:
            self.state.hunger = 100

    def decrease_energy(self, amount=1):
        if self.state.is_sleeping:
            return
        self.state.energy -= amount
        if self.state.energy < 0:
            self.state.energy = 0

    def medicine(self):
        if self.state.mood == PetMood.DEAD:
            return
        self.state.is_sleeping = False
        self.state.mood = PetMood.HAPPY
        self.state.hearts = 5
        self.state.danger_ticks[PetMood.HUNGRY] = 0
        self.state.danger_ticks[PetMood.SLEEPY] = 0
        self.state.danger_ticks[PetMood.SICK] = 0

    def play(self):
        if self.state.mood == PetMood.DEAD:
            return
        self.state.is_sleeping = False
        self.state.mood = PetMood.PLAYING
        self.decrease_energy(random.randint(5, 15))
        self.increase_hunger(random.randint(3, 8))

    def clean(self):
        if self.state.mood == PetMood.DEAD:
            return
        if self.state.mood != PetMood.DIRTY:
            return
        self.state.is_sleeping = False
        self.state.mood = PetMood.CLEAN
        self.state.hearts = 5
        self.state.danger_ticks[PetMood.HUNGRY] = 0
        self.state.danger_ticks[PetMood.SLEEPY] = 0
        self.state.danger_ticks[PetMood.SICK] = 0

    def check_death(self):
        if self.state.hearts <= 0:
            return True
        return False