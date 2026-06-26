import json
from pet_mood import PetMood

STATE_FILE = "pet_state.json"

_MOOD_TO_INT = {
    PetMood.IDLE: 0, PetMood.HAPPY: 1, PetMood.HUNGRY: 2, PetMood.SLEEPY: 3,
    PetMood.DEAD: 4, PetMood.SLEEPING: 5, PetMood.SICK: 6,
    PetMood.PLAYING: 7, PetMood.DIRTY: 8, PetMood.CLEAN: 9,
}

_INT_TO_MOOD = {v: k for k, v in _MOOD_TO_INT.items()}

def save_state(game, tick_count, next_hunger_tick, next_energy_tick,
               hunger_interval, energy_interval, fast_mode,
               fast_hunger_tick, fast_energy_tick, fast_hunger_interval, fast_energy_interval):
    data = {
        "hunger": game.state.hunger,
        "energy": game.state.energy,
        "is_sleeping": game.state.is_sleeping,
        "mood": _MOOD_TO_INT.get(game.state.mood, 0),
        "age": game.state.age,
        "dt_hungry": game.state.danger_ticks[PetMood.HUNGRY],
        "dt_sleepy": game.state.danger_ticks[PetMood.SLEEPY],
        "dt_sick": game.state.danger_ticks[PetMood.SICK],
        "hearts": game.state.hearts,
        "heart_drain_counter": game.state.heart_drain_counter,
        "tick_count": tick_count,
        "next_hunger_tick": next_hunger_tick,
        "next_energy_tick": next_energy_tick,
        "hunger_interval": hunger_interval,
        "energy_interval": energy_interval,
        "fast_mode": fast_mode,
        "fast_hunger_tick": fast_hunger_tick,
        "fast_energy_tick": fast_energy_tick,
        "fast_hunger_interval": fast_hunger_interval,
        "fast_energy_interval": fast_energy_interval,
    }
    with open(STATE_FILE, "w") as f:
        json.dump(data, f)

def load_state(game):
    try:
        with open(STATE_FILE, "r") as f:
            data = json.load(f)
    except:
        return None
    game.state.hunger = data["hunger"]
    game.state.energy = data["energy"]
    game.state.is_sleeping = data["is_sleeping"]
    game.state.mood = _INT_TO_MOOD.get(data["mood"], PetMood.IDLE)
    game.state.age = data["age"]
    game.state.danger_ticks[PetMood.HUNGRY] = data["dt_hungry"]
    game.state.danger_ticks[PetMood.SLEEPY] = data["dt_sleepy"]
    game.state.danger_ticks[PetMood.SICK] = data["dt_sick"]
    game.state.hearts = data["hearts"]
    game.state.heart_drain_counter = data["heart_drain_counter"]
    return (
        data["tick_count"],
        data["next_hunger_tick"],
        data["next_energy_tick"],
        data["hunger_interval"],
        data["energy_interval"],
        data["fast_mode"],
        data["fast_hunger_tick"],
        data["fast_energy_tick"],
        data["fast_hunger_interval"],
        data["fast_energy_interval"],
    )

def clear_saved_state():
    try:
        import os
        os.remove(STATE_FILE)
    except:
        pass