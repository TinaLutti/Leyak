SETTINGS_FILE = "settings.txt"

def load_mute():
    try:
        with open(SETTINGS_FILE, "r") as f:
            return f.read().strip() == "1"
    except:
        return False

def save_mute(muted):
    with open(SETTINGS_FILE, "w") as f:
        f.write("1" if muted else "0")