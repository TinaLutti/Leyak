from game import GameService, PetState
from pet_mood import PetMood
from display import Display
from settings import load_mute, save_mute
import os
import random
from menu import Menu
from buttons import Button
from buzzer import Buzzer
import power
import machine

random.seed(int.from_bytes(os.urandom(4), 'big'))

try:
    import utime as time
except:
    import time

game = GameService()
tick_count = 0
death_played = False
in_settings = False
in_confirm = False
in_achievement = False
in_info = False
info_page = 1
settings_selected = 0
confirm_selected = 0
fast_mode = False

next_hunger_tick = 0
next_energy_tick = 0
hunger_interval = random.randint(140, 220)
energy_interval = random.randint(200, 280)
fast_hunger_tick = 0
fast_energy_tick = 0
fast_hunger_interval = random.randint(3, 6)
fast_energy_interval = random.randint(5, 9)

saved = power.load_state(game)
if saved:
    (tick_count, next_hunger_tick, next_energy_tick, hunger_interval, energy_interval,
     fast_mode, fast_hunger_tick, fast_energy_tick, fast_hunger_interval, fast_energy_interval) = saved

display = Display()
buzzer = Buzzer(4)
buzzer.set_mute(load_mute())
display.show_background()
display.show_hearts(game.state.hearts)
previous_mood = "idle"
previous_age_shown = -1
previous_hearts_shown = game.state.hearts
previous_alert_shown = None
menu = Menu()
previous_selected = -1
btn_a = Button(5)
btn_b = Button(3)
btn_c = Button(1)

MOOD_FRAMES = {
    "idle": 4,
    "dead": 3,
    "hungry": 4,
    "sleepy": 3,
    "happy": 3,
    "sleeping": 4,
    "sick": 1,
    "play": 3,
    "dirty": 3,
    "clean": 1
}
buzzer.intro_sound()

def drain_buttons():
    btn_a.was_pressed()
    btn_b.was_pressed()
    btn_c.was_pressed()

def do_power_off():
    power.save_state(
        game, tick_count,
        next_hunger_tick, next_energy_tick, hunger_interval, energy_interval,
        fast_mode, fast_hunger_tick, fast_energy_tick, fast_hunger_interval, fast_energy_interval
    )
    display.bl.value(0)
    buzzer.sleep_sound()
    time.sleep_ms(500)
    wake_pin = machine.Pin(5, machine.Pin.IN, machine.Pin.PULL_UP)
    while wake_pin.value() == 1:
        machine.lightsleep(500)
    machine.reset()

while True:
    if in_info:
        if btn_a.was_pressed() or btn_b.was_pressed() or btn_c.was_pressed():
            if info_page == 1:
                info_page = 2
                display.show_info(2)
                drain_buttons()
            else:
                in_info = False
                info_page = 1
                display.show_settings(settings_selected, buzzer.muted, fast_mode)
                drain_buttons()
        time.sleep_ms(400)
        continue

    if in_achievement:
        if btn_a.was_pressed() or btn_b.was_pressed() or btn_c.was_pressed():
            in_achievement = False
            display.show_settings(settings_selected, buzzer.muted, fast_mode)
            drain_buttons()
        time.sleep_ms(400)
        continue

    if in_confirm:
        if btn_a.was_pressed():
            confirm_selected = (confirm_selected - 1) % 2
            display.show_confirm(confirm_selected)
            drain_buttons()
        elif btn_c.was_pressed():
            confirm_selected = (confirm_selected + 1) % 2
            display.show_confirm(confirm_selected)
            drain_buttons()
        elif btn_b.was_pressed():
            if confirm_selected == 0:
                power.clear_saved_state()
                game = GameService()
                death_played = False
                tick_count = 0
                next_hunger_tick = 0
                next_energy_tick = 0
                fast_hunger_tick = 0
                fast_energy_tick = 0
                fast_hunger_interval = random.randint(3, 6)
                fast_energy_interval = random.randint(5, 9)
                hunger_interval = random.randint(140, 220)
                energy_interval = random.randint(200, 280)
                display.current_mood = "idle"
                display.current_frame = 0
                display.animation_loops = 0
                display.sway_y = 0
                display.sway_x = 0
                display.prev_sway_y = 0
                display.prev_sway_x = 0
                display.sway_counter_y = 0
                display.sway_counter_x = 0
                display.sway_dir_y = 1
                display.sway_dir_x = 1
                display.sway_speed_y = 3
                display.sway_speed_x = 6
                previous_mood = "idle"
                previous_age_shown = -1
                previous_hearts_shown = -1
                previous_alert_shown = None
                in_confirm = False
                in_settings = False
                display.show_background()
                display.show_hearts(game.state.hearts)
                previous_hearts_shown = game.state.hearts
                previous_selected = -1
                drain_buttons()
            else:
                in_confirm = False
                display.show_settings(settings_selected, buzzer.muted, fast_mode)
                drain_buttons()
        time.sleep_ms(400)
        continue

    if in_settings:
        if btn_a.was_pressed():
            settings_selected = (settings_selected - 1) % 6
            display.show_settings(settings_selected, buzzer.muted, fast_mode)
            drain_buttons()
        elif btn_c.was_pressed():
            settings_selected = (settings_selected + 1) % 6
            display.show_settings(settings_selected, buzzer.muted, fast_mode)
            drain_buttons()
        elif btn_b.was_pressed():
            if settings_selected == 0:
                muted = not buzzer.muted
                buzzer.set_mute(muted)
                save_mute(muted)
                display.show_settings(settings_selected, buzzer.muted, fast_mode)
                drain_buttons()
            elif settings_selected == 1:
                fast_mode = not fast_mode
                display.show_settings(settings_selected, buzzer.muted, fast_mode)
                drain_buttons()
            elif settings_selected == 2:
                in_info = True
                info_page = 1
                display.show_info(1)
                drain_buttons()
            elif settings_selected == 3:
                in_confirm = True
                confirm_selected = 0
                display.show_confirm(confirm_selected)
                drain_buttons()
            elif settings_selected == 4:
                in_achievement = True
                display.show_achievement()
                buzzer.achievement_sound()
                drain_buttons()
            elif settings_selected == 5:
                in_settings = False
                if display.current_mood == "sleeping":
                    display.show_sleeping_background()
                    previous_hearts_shown = -1
                else:
                    display.show_background()
                    display.show_hearts(game.state.hearts)
                    previous_hearts_shown = game.state.hearts
                previous_selected = -1
                previous_age_shown = -1
                previous_alert_shown = None
                drain_buttons()
        time.sleep_ms(400)
        continue

    if btn_a.was_pressed():
        menu.scroll_right()

    if btn_b.was_pressed():
        selected = menu.get_selected()
        if selected == "feed":
            display.animation_loops = 0
            game.feed()
            buzzer.feed_sound()
        elif selected == "sleep":
            display.animation_loops = 0
            game.sleep()
            buzzer.sleep_sound()
        elif selected == "play":
            display.animation_loops = 0
            game.play()
            buzzer.play_sound()
        elif selected == "medicine":
            display.animation_loops = 0
            game.medicine()
            buzzer.medicine_sound()
        elif selected == "clean":
            display.animation_loops = 0
            game.clean()
            buzzer.clean_sound()
        elif selected == "settings":
            in_settings = True
            settings_selected = 0
            display.show_settings(settings_selected, buzzer.muted, fast_mode)
            drain_buttons()
            continue
        elif selected == "OnOff":
            do_power_off()

    if btn_c.was_pressed():
        menu.scroll_left()

    if game.state.mood != PetMood.DEAD:
        tick_count += 1
        if fast_mode:
            fast_hunger_tick += 1
            fast_energy_tick += 1
            if fast_hunger_tick >= fast_hunger_interval:
                game.increase_hunger(1)
                fast_hunger_tick = 0
                fast_hunger_interval = random.randint(3, 6)
            if fast_energy_tick >= fast_energy_interval:
                game.decrease_energy(1)
                fast_energy_tick = 0
                fast_energy_interval = random.randint(5, 9)
        else:
            next_hunger_tick += 1
            next_energy_tick += 1
            if next_hunger_tick >= hunger_interval:
                game.increase_hunger(1)
                next_hunger_tick = 0
                hunger_interval = random.randint(140, 220)
            if next_energy_tick >= energy_interval:
                game.decrease_energy(1)
                next_energy_tick = 0
                energy_interval = random.randint(200, 280)
        game.evaluate_mood(fast_mode, display.animation_loops)

    if game.state.mood == PetMood.IDLE:
        display.current_mood = "idle"
    elif game.state.mood == PetMood.DEAD:
        display.current_mood = "dead"
    elif game.state.mood == PetMood.HUNGRY:
        display.current_mood = "hungry"
    elif game.state.mood == PetMood.SLEEPY:
        display.current_mood = "sleepy"
    elif game.state.mood == PetMood.HAPPY:
        display.current_mood = "happy"
    elif game.state.mood == PetMood.SLEEPING:
        display.current_mood = "sleeping"
    elif game.state.mood == PetMood.SICK:
        display.current_mood = "sick"
    elif game.state.mood == PetMood.PLAYING:
        display.current_mood = "play"
    elif game.state.mood == PetMood.DIRTY:
        display.current_mood = "dirty"
    elif game.state.mood == PetMood.CLEAN:
        display.current_mood = "clean"

    if display.current_mood != previous_mood:
        if previous_mood == "sleeping":
            display.show_background()
            previous_selected = -1
            previous_hearts_shown = -1
            buzzer.wakeup_sound()
        if display.current_mood == "sleeping":
            display.show_sleeping_background()
            previous_hearts_shown = -1
            display.prev_sway_y = 0
            display.prev_sway_x = 0
        display.current_frame = 0
        display.animation_loops = 0
        display.sway_y = 0
        display.sway_x = 0
        display.sway_counter_y = 0
        display.sway_counter_x = 0
        display.sway_dir_y = 1
        display.sway_dir_x = 1
        previous_age_shown = -1
        previous_alert_shown = None
        if display.current_mood != "sleeping":
            display.clear_alert()
        if display.current_mood in ("hungry", "sleepy", "sick", "dirty"):
            buzzer.alert_sound()
        elif display.current_mood == "sleeping":
            buzzer.sleeping_sound()
        elif display.current_mood == "happy":
            buzzer.happy_sound()
        previous_mood = display.current_mood

    if game.state.mood == PetMood.DEAD:
        if not death_played:
            for i in range(MOOD_FRAMES["dead"]):
                display.current_frame = i
                display.show_sprite()
                time.sleep_ms(500)
            death_played = True
            display.show_death_message(game.state.age)
            buzzer.dead_sound()
            previous_selected = -1
        display.current_frame = MOOD_FRAMES["dead"] - 1
        display.show_sprite()
        display.show_hearts(game.state.hearts)
        if menu.selected != previous_selected:
            display.show_menu(menu.get_visible_items(), menu.get_cursor())
            previous_selected = menu.selected
        continue

    display.show_sprite()
    display.next_frame(MOOD_FRAMES[display.current_mood])
    display.update_sway()

    if game.state.hearts != previous_hearts_shown:
        display.show_hearts(game.state.hearts)
        previous_hearts_shown = game.state.hearts

    is_alert = display.current_mood in ("hungry", "sleepy", "sick", "dirty")
    if is_alert:
        if display.current_mood != previous_alert_shown:
            display.show_alert(display.current_mood)
            previous_alert_shown = display.current_mood
            previous_age_shown = -1
    else:
        previous_alert_shown = None
        if game.state.age != previous_age_shown:
            if display.current_mood != "sleeping":
                display.show_age(game.state.age)
            previous_age_shown = game.state.age

    if menu.selected != previous_selected:
        display.show_menu(menu.get_visible_items(), menu.get_cursor())
        previous_selected = menu.selected

    if fast_mode:
        if tick_count % 240 == 0:
            game.state.age += 1
    else:
        if tick_count % 14400 == 0:
            game.state.age += 1

    if tick_count % 40 == 0:
        power.save_state(
            game, tick_count,
            next_hunger_tick, next_energy_tick, hunger_interval, energy_interval,
            fast_mode, fast_hunger_tick, fast_energy_tick, fast_hunger_interval, fast_energy_interval
        )

    if tick_count % 4 == 0:
        print(f"Mood: {game.state.mood} | Hunger: {game.state.hunger} | Energy: {game.state.energy} | Hearts: {game.state.hearts} | Age: {game.state.age} | Fast: {fast_mode}")

    time.sleep_ms(250)
