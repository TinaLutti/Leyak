MENU_ITEMS = ["feed", "sleep", "play", "medicine", "clean", "settings", "OnOff"]
VISIBLE = 3

class Menu:
    def __init__(self):
        self.selected = 0
        self.window_start = 0

    def scroll_right(self):
        self.selected = (self.selected + 1) % len(MENU_ITEMS)
        if self.selected == 0:
            self.window_start = 0
        else:
            cursor = (self.selected - self.window_start) % len(MENU_ITEMS)
            if cursor >= VISIBLE:
                self.window_start = self.selected

    def scroll_left(self):
        self.selected = (self.selected - 1) % len(MENU_ITEMS)
        cursor = (self.selected - self.window_start) % len(MENU_ITEMS)
        if cursor >= VISIBLE:
            self.window_start = self.selected

    def get_cursor(self):
        return (self.selected - self.window_start) % len(MENU_ITEMS)

    def get_visible_items(self):
        return [MENU_ITEMS[(self.window_start + i) % len(MENU_ITEMS)] for i in range(VISIBLE)]

    def get_selected(self):
        return MENU_ITEMS[self.selected]