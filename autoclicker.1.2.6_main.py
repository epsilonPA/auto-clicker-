import platform
import subprocess
import threading
import time
import tkinter as tk
from tkinter import messagebox
from pynput.keyboard import (
    Controller as KeyController,
    Key,
    KeyCode,
    Listener as KeyListener,
)
from pynput.mouse import (
    Button,
    Controller as MouseController,
    Listener as MouseListener,
)


def detect_system_is_dark() -> bool:
    """Détecte si l'appareil utilise actuellement le mode sombre."""
    sys_name = platform.system()
    try:
        if sys_name == "Darwin":
            res = subprocess.run(
                ["defaults", "read", "-g", "AppleInterfaceStyle"],
                capture_output=True,
                text=True,
                timeout=1,
            )
            return res.returncode == 0 and "Dark" in res.stdout
        if sys_name == "Windows":
            import winreg

            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
            )
            val, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            return val == 0
    except Exception:
        pass
    return True


def get_device_theme() -> dict:
    """Construit la palette correspondant à l'apparence par défaut de l'appareil."""
    is_mac = platform.system() == "Darwin"
    if detect_system_is_dark():
        return {
            "bg": "#1C1C1E",
            "card": "#2C2C2E",
            "card_border": "#3A3A3C",
            "input": "#3A3A3C",
            "input_hover": "#48484A",
            "input_disabled": "#242426",
            "border": "#48484A",
            "text": "#F5F5F7",
            "muted": "#98989D",
            "accent": "#0A84FF" if is_mac else "#3B82F6",
            "accent_hover": "#0070E0" if is_mac else "#2563EB",
            "accent_fg": "#FFFFFF",
            "success": "#30D158" if is_mac else "#10B981",
            "success_hover": "#28B84C" if is_mac else "#059669",
            "success_fg": "#FFFFFF",
            "danger": "#FF453A" if is_mac else "#EF4444",
            "danger_hover": "#E0382E" if is_mac else "#DC2626",
            "danger_fg": "#FFFFFF",
            "pill_bg": "#2C2C2E",
            "badge_active_bg": "#1B3826",
            "badge_active_border": "#2A593B",
        }
    return {
        "bg": "#F2F2F7",
        "card": "#FFFFFF",
        "card_border": "#E5E5EA",
        "input": "#EFEFF4",
        "input_hover": "#E5E5EA",
        "input_disabled": "#F7F7FA",
        "border": "#D1D1D6",
        "text": "#1C1C1E",
        "muted": "#6E6E73",
        "accent": "#007AFF" if is_mac else "#2563EB",
        "accent_hover": "#0062CC" if is_mac else "#1D4ED8",
        "accent_fg": "#FFFFFF",
        "success": "#28CD41" if is_mac else "#10B981",
        "success_hover": "#22B338" if is_mac else "#059669",
        "success_fg": "#FFFFFF",
        "danger": "#FF3B30" if is_mac else "#EF4444",
        "danger_hover": "#D93026" if is_mac else "#DC2626",
        "danger_fg": "#FFFFFF",
        "pill_bg": "#E5E5EA",
        "badge_active_bg": "#E3F7E8",
        "badge_active_border": "#A3E4B5",
    }


THEMES = {
    "AutoClicker": {
        "bg": "#16110E",              # Brun expresso profond
        "card": "#211915",            # Brun chaud velouté
        "card_border": "#362821",     # Bordure ambrée discrète
        "input": "#2C211B",           # Brun cacao doux
        "input_hover": "#382A22",
        "input_disabled": "#1A1410",
        "border": "#46342A",
        "text": "#FAF3ED",            # Crème chaud
        "muted": "#B09B8E",           # Taupe doux
        "accent": "#E06D2B",          # Orange cuivré chaleureux
        "accent_hover": "#C95B1D",
        "accent_fg": "#FFFFFF",
        "success": "#D97724",         # Ambre doré (Démarrer)
        "success_hover": "#C06419",
        "success_fg": "#FFFFFF",
        "danger": "#C84630",          # Terre cuite rouge (Arrêter)
        "danger_hover": "#B03925",
        "danger_fg": "#FFFFFF",
        "pill_bg": "#2A201A",
        "badge_active_bg": "#362214",
        "badge_active_border": "#6B3D1E",
    },
    "Sombre": {
        "bg": "#0A0A0C",              # Noir pur
        "card": "#141417",            # Gris anthracite très sombre
        "card_border": "#26262B",
        "input": "#1E1E23",
        "input_hover": "#2A2A31",
        "input_disabled": "#101013",
        "border": "#36363E",
        "text": "#FAFAFA",            # Blanc pur
        "muted": "#8E8E95",
        "accent": "#FFFFFF",
        "accent_hover": "#E4E4E7",
        "accent_fg": "#0A0A0C",
        "success": "#F4F4F5",
        "success_hover": "#DCDCE0",
        "success_fg": "#0A0A0C",
        "danger": "#2C2C32",
        "danger_hover": "#3A3A42",
        "danger_fg": "#FFFFFF",
        "pill_bg": "#1A1A1E",
        "badge_active_bg": "#242429",
        "badge_active_border": "#52525B",
    },
    "Clair": {
        "bg": "#F2F2F5",              # Blanc cassé doux
        "card": "#FFFFFF",            # Blanc pur
        "card_border": "#E2E2E7",
        "input": "#EAEAEF",
        "input_hover": "#DFDFE6",
        "input_disabled": "#F6F6F9",
        "border": "#D0D0D8",
        "text": "#111114",            # Noir profond
        "muted": "#6E6E77",
        "accent": "#111114",
        "accent_hover": "#2A2A30",
        "accent_fg": "#FFFFFF",
        "success": "#18181C",
        "success_hover": "#303036",
        "success_fg": "#FFFFFF",
        "danger": "#D4D4DC",
        "danger_hover": "#C2C2CC",
        "danger_fg": "#111114",
        "pill_bg": "#E6E6EC",
        "badge_active_bg": "#E4E4EA",
        "badge_active_border": "#A1A1AA",
    },
}

CURRENT_THEME = dict(THEMES["AutoClicker"])

MOUSE_BUTTON_OPTIONS = [
    "Gauche",
    "Droit",
    "Milieu",
    "Latéral 1",
    "Latéral 2",
]

ACTION_TYPES = [
    "Appui court",
    "Double",
    "Triple",
    "Appui prolongé",
    "Rester appuyé",
]

SPECIAL_KEYS = {
    "espace": Key.space,
    "space": Key.space,
    "entree": Key.enter,
    "entrée": Key.enter,
    "enter": Key.enter,
    "tab": Key.tab,
    "echap": Key.esc,
    "esc": Key.esc,
    "retour": Key.backspace,
    "backspace": Key.backspace,
    "haut": Key.up,
    "up": Key.up,
    "bas": Key.down,
    "down": Key.down,
    "gauche": Key.left,
    "left": Key.left,
    "droite": Key.right,
    "right": Key.right,
    "shift": Key.shift,
    "ctrl": Key.ctrl,
    "alt": Key.alt,
    "cmd": Key.cmd,
}


def resolve_mouse_button(label: str) -> Button:
    if label == "Gauche":
        return Button.left
    if label == "Droit":
        return Button.right
    if label == "Milieu":
        return Button.middle
    if label == "Latéral 1":
        return getattr(Button, "x1", None) or getattr(Button, "button8", Button.left)
    if label == "Latéral 2":
        return getattr(Button, "x2", None) or getattr(Button, "button9", Button.left)
    return Button.left


def format_mouse_button_name(button: Button) -> str:
    if button == Button.left:
        return "Gauche"
    if button == Button.right:
        return "Droit"
    if button == Button.middle:
        return "Milieu"
    if button in (getattr(Button, "x1", None), getattr(Button, "button8", None)):
        return "Latéral 1"
    if button in (getattr(Button, "x2", None), getattr(Button, "button9", None)):
        return "Latéral 2"
    return str(button).replace("Button.", "")


def draw_round_rect(canvas: tk.Canvas, x1, y1, x2, y2, r=14, **kwargs):
    """Dessine un rectangle aux coins arrondis sur un Canvas Tkinter."""
    r = min(r, (x2 - x1) / 2, (y2 - y1) / 2)
    points = [
        x1 + r, y1,
        x1 + r, y1,
        x2 - r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1 + r,
        x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


class RoundedCard(tk.Canvas):
    """Carte conteneur avec coins arrondis et mise à jour de thème."""

    def __init__(self, parent, parent_bg_key="bg", radius=22, padx=20, pady=18):
        super().__init__(parent, bg=CURRENT_THEME[parent_bg_key], highlightthickness=0, bd=0)
        self.parent_bg_key = parent_bg_key
        self.radius = radius
        self.padx = padx
        self.pady = pady

        self.inner = tk.Frame(self, bg=CURRENT_THEME["card"])
        self.win_id = self.create_window((padx, pady), window=self.inner, anchor="nw")

        self.inner.bind("<Configure>", self._on_inner_configure)
        self.bind("<Configure>", self._on_canvas_configure)

    def _on_inner_configure(self, _event=None):
        w = max(self.winfo_width(), self.inner.winfo_reqwidth() + self.padx * 2)
        h = self.inner.winfo_reqheight() + self.pady * 2
        self.configure(height=h)
        self._redraw(w, h)

    def _on_canvas_configure(self, _event=None):
        w = self.winfo_width()
        h = self.winfo_height()
        if w > self.padx * 2:
            self.itemconfigure(self.win_id, width=w - self.padx * 2)
        self._redraw(w, h)

    def _redraw(self, w=None, h=None):
        w = w or self.winfo_width()
        h = h or self.winfo_height()
        self.delete("card_bg")
        if w > 6 and h > 6:
            draw_round_rect(
                self, 1, 1, w - 1, h - 1,
                r=self.radius,
                fill=CURRENT_THEME["card"],
                outline=CURRENT_THEME["card_border"],
                width=1,
                tags="card_bg",
            )
            self.tag_lower("card_bg")

    def refresh_theme(self):
        self.configure(bg=CURRENT_THEME[self.parent_bg_key])
        self.inner.configure(bg=CURRENT_THEME["card"])
        self._redraw()


class RoundedButton(tk.Canvas):
    """Bouton pilule aux bords arrondis avec curseur par défaut."""

    def __init__(
        self,
        parent,
        text,
        command,
        parent_bg_key="card",
        variant="input",
        radius=15,
        height=36,
        width=110,
        font=("Helvetica", 10, "bold"),
        bordered=False,
    ):
        super().__init__(
            parent,
            bg=CURRENT_THEME[parent_bg_key],
            height=height,
            width=width,
            highlightthickness=0,
            bd=0,
        )
        self.text = text
        self.command = command
        self.parent_bg_key = parent_bg_key
        self.variant = variant
        self.radius = radius
        self.font = font
        self.bordered = bordered
        self.hovered = False
        self.enabled = True

        self.bind("<Configure>", lambda _e: self._redraw())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _resolve_colors(self):
        t = CURRENT_THEME
        if not self.enabled:
            return t["input_disabled"], t["muted"], t["border"] if self.bordered else ""
        if self.variant == "accent":
            bg = t["accent_hover"] if self.hovered else t["accent"]
            return bg, t["accent_fg"], ""
        if self.variant == "success":
            bg = t["success_hover"] if self.hovered else t["success"]
            return bg, t["success_fg"], ""
        if self.variant == "danger":
            bg = t["danger_hover"] if self.hovered else t["danger"]
            return bg, t["danger_fg"], ""
        if self.variant == "ghost":
            bg = t["input"] if self.hovered else t["card"]
            fg = t["text"] if self.hovered else t["muted"]
            return bg, fg, ""
        if self.variant == "badge_idle":
            return t["pill_bg"], t["muted"], t["border"]
        if self.variant == "badge_active":
            return t["badge_active_bg"], t["accent"], t["badge_active_border"]
        bg = t["input_hover"] if self.hovered else t["input"]
        outline = t["accent"] if (self.hovered and self.bordered) else (t["border"] if self.bordered else "")
        return bg, t["text"], outline

    def _redraw(self):
        self.delete("all")
        w = self.winfo_width() or int(self.cget("width"))
        h = self.winfo_height() or int(self.cget("height"))
        if w <= 2 or h <= 2:
            return
        fill, fg, outline = self._resolve_colors()
        draw_round_rect(
            self, 1, 1, w - 1, h - 1,
            r=self.radius,
            fill=fill,
            outline=outline,
            width=1 if outline else 0,
        )
        self.create_text(w / 2, h / 2, text=self.text, fill=fg, font=self.font)

    def _on_enter(self, _e):
        if self.enabled:
            self.hovered = True
            self._redraw()

    def _on_leave(self, _e):
        if self.enabled:
            self.hovered = False
            self._redraw()

    def _on_click(self, _e):
        if self.enabled and self.command:
            self.command()

    def set_text(self, text):
        self.text = text
        self._redraw()

    def set_variant(self, variant: str):
        self.variant = variant
        self._redraw()

    def set_enabled(self, enabled: bool):
        self.enabled = enabled
        self._redraw()

    def refresh_theme(self):
        self.configure(bg=CURRENT_THEME[self.parent_bg_key])
        self._redraw()


class RoundedEntry(tk.Canvas):
    """Champ de saisie aux bords arrondis."""

    def __init__(
        self,
        parent,
        textvariable,
        parent_bg_key="card",
        width=80,
        height=34,
        radius=14,
        justify="center",
        font=("Helvetica", 10),
    ):
        super().__init__(
            parent,
            bg=CURRENT_THEME[parent_bg_key],
            width=width,
            height=height,
            highlightthickness=0,
            bd=0,
        )
        self.parent_bg_key = parent_bg_key
        self.radius = radius
        self.focused = False
        self.enabled = True

        self.entry = tk.Entry(
            self,
            textvariable=textvariable,
            justify=justify,
            bg=CURRENT_THEME["input"],
            fg=CURRENT_THEME["text"],
            insertbackground=CURRENT_THEME["text"],
            disabledbackground=CURRENT_THEME["input_disabled"],
            disabledforeground=CURRENT_THEME["muted"],
            relief="flat",
            bd=0,
            highlightthickness=0,
            font=font,
        )
        self.win_id = self.create_window((width / 2, height / 2), window=self.entry, anchor="center")

        self.bind("<Configure>", self._on_resize)
        self.bind("<Button-1>", self._focus_entry)
        self.entry.bind("<Button-1>", self._focus_entry)
        self.entry.bind("<FocusIn>", lambda _e: self._set_focus(True))
        self.entry.bind("<FocusOut>", lambda _e: self._set_focus(False))

    def _focus_entry(self, _e=None):
        if self.enabled:
            self.winfo_toplevel().focus_force()
            self.entry.focus_set()

    def _on_resize(self, _e=None):
        w = self.winfo_width() or int(self.cget("width"))
        h = self.winfo_height() or int(self.cget("height"))
        self.coords(self.win_id, w / 2, h / 2)
        self.itemconfigure(self.win_id, width=max(10, w - 20))
        self._redraw()

    def _set_focus(self, state: bool):
        self.focused = state
        self._redraw()

    def _redraw(self):
        self.delete("pill")
        w = self.winfo_width() or int(self.cget("width"))
        h = self.winfo_height() or int(self.cget("height"))
        fill = CURRENT_THEME["input"] if self.enabled else CURRENT_THEME["input_disabled"]
        outline = CURRENT_THEME["accent"] if (self.focused and self.enabled) else CURRENT_THEME["border"]
        draw_round_rect(
            self, 1, 1, w - 1, h - 1,
            r=self.radius,
            fill=fill,
            outline=outline,
            width=1,
            tags="pill",
        )
        self.tag_lower("pill")

    def set_enabled(self, enabled: bool):
        self.enabled = enabled
        self.entry.configure(state="normal" if enabled else "disabled")
        self._redraw()

    def refresh_theme(self):
        self.configure(bg=CURRENT_THEME[self.parent_bg_key])
        self.entry.configure(
            bg=CURRENT_THEME["input"],
            fg=CURRENT_THEME["text"],
            insertbackground=CURRENT_THEME["text"],
            disabledbackground=CURRENT_THEME["input_disabled"],
            disabledforeground=CURRENT_THEME["muted"],
        )
        self._redraw()


class CustomDropdown(tk.Canvas):
    """Menu déroulant très arrondi (pilule + liste aux bords lissés)."""

    _active_menu = None
    _active_owner = None

    def __init__(
        self,
        parent,
        variable: tk.StringVar,
        options: list,
        parent_bg_key="card",
        width=165,
        height=34,
        radius=16,
        font=("Helvetica", 10),
        on_change=None,
    ):
        super().__init__(
            parent,
            bg=CURRENT_THEME[parent_bg_key],
            width=width,
            height=height,
            highlightthickness=0,
            bd=0,
        )
        self.parent_bg_key = parent_bg_key
        self.variable = variable
        self.options = options
        self.radius = radius
        self.font = font
        self.on_change = on_change
        self.hovered = False
        self.enabled = True

        self.bind("<Configure>", lambda _e: self._redraw())
        self.bind("<Enter>", lambda _e: self._set_hover(True))
        self.bind("<Leave>", lambda _e: self._set_hover(False))
        self.bind("<Button-1>", self._toggle_menu)

    def _set_hover(self, state: bool):
        self.hovered = state
        self._redraw()

    @classmethod
    def close_active_menu(cls):
        if cls._active_menu is not None:
            try:
                cls._active_menu.destroy()
            except Exception:
                pass
            cls._active_menu = None
            cls._active_owner = None

    def _toggle_menu(self, _e=None):
        if not self.enabled:
            return

        was_same = CustomDropdown._active_owner is self
        CustomDropdown.close_active_menu()
        if was_same:
            return

        root_win = self.winfo_toplevel()
        root_win.update_idletasks()

        item_h = 32
        pad_v = 6
        w = max(self.winfo_width(), int(self.cget("width")))
        h = len(self.options) * item_h + pad_v * 2

        x = self.winfo_rootx() - root_win.winfo_rootx()
        y_below = self.winfo_rooty() - root_win.winfo_rooty() + self.winfo_height() + 5
        root_h = root_win.winfo_height()

        if y_below + h > root_h - 6:
            y = max(6, self.winfo_rooty() - root_win.winfo_rooty() - h - 5)
        else:
            y = y_below

        # Fond extérieur harmonisé avec le conteneur derrière la liste
        backdrop_bg = CURRENT_THEME["card"] if self.parent_bg_key == "card" else CURRENT_THEME["bg"]

        menu_canvas = tk.Canvas(
            root_win,
            width=w,
            height=h,
            bg=backdrop_bg,
            highlightthickness=0,
            bd=0,
        )
        menu_canvas.place(x=x, y=y, width=w, height=h)
        menu_canvas.lift()

        CustomDropdown._active_menu = menu_canvas
        CustomDropdown._active_owner = self

        hovered_idx = [-1]

        def render_items():
            menu_canvas.delete("all")
            draw_round_rect(
                menu_canvas, 1, 1, w - 1, h - 1,
                r=16,
                fill=CURRENT_THEME["input"],
                outline=CURRENT_THEME["accent"],
                width=1,
            )
            for idx, opt in enumerate(self.options):
                iy1 = pad_v + idx * item_h
                iy2 = iy1 + item_h
                is_selected = opt == self.variable.get()
                is_hov = idx == hovered_idx[0]

                if is_hov:
                    draw_round_rect(
                        menu_canvas, 6, iy1 + 1, w - 6, iy2 - 1,
                        r=11,
                        fill=CURRENT_THEME["accent"],
                        outline="",
                    )
                    txt_color = CURRENT_THEME["accent_fg"]
                elif is_selected:
                    txt_color = CURRENT_THEME["accent"]
                else:
                    txt_color = CURRENT_THEME["text"]

                menu_canvas.create_text(
                    14, (iy1 + iy2) / 2,
                    text=opt,
                    anchor="w",
                    fill=txt_color,
                    font=self.font,
                )

        def on_motion(event):
            idx = (event.y - pad_v) // item_h
            new_idx = idx if 0 <= idx < len(self.options) else -1
            if new_idx != hovered_idx[0]:
                hovered_idx[0] = new_idx
                render_items()

        def on_click(event):
            idx = (event.y - pad_v) // item_h
            if 0 <= idx < len(self.options):
                chosen = self.options[idx]
                CustomDropdown.close_active_menu()
                self._select(chosen)
            else:
                CustomDropdown.close_active_menu()

        menu_canvas.bind("<Motion>", on_motion)
        menu_canvas.bind("<Leave>", lambda _e: (hovered_idx.__setitem__(0, -1), render_items()))
        menu_canvas.bind("<Button-1>", on_click)

        render_items()

    def _select(self, value: str):
        self.variable.set(value)
        self._redraw()
        if self.on_change:
            self.on_change(value)

    def _redraw(self):
        self.delete("all")
        w = self.winfo_width() or int(self.cget("width"))
        h = self.winfo_height() or int(self.cget("height"))
        fill = CURRENT_THEME["input"] if self.enabled else CURRENT_THEME["input_disabled"]
        outline = CURRENT_THEME["accent"] if (self.hovered and self.enabled) else CURRENT_THEME["border"]
        fg = CURRENT_THEME["text"] if self.enabled else CURRENT_THEME["muted"]

        draw_round_rect(
            self, 1, 1, w - 1, h - 1,
            r=self.radius,
            fill=fill,
            outline=outline,
            width=1,
        )
        self.create_text(14, h / 2, text=self.variable.get(), anchor="w", fill=fg, font=self.font)
        self.create_text(w - 13, h / 2, text="▾", anchor="e", fill=CURRENT_THEME["muted"], font=self.font)

    def set_enabled(self, enabled: bool):
        self.enabled = enabled
        self._redraw()

    def refresh_theme(self):
        self.configure(bg=CURRENT_THEME[self.parent_bg_key])
        self._redraw()


class ToggleSwitch(tk.Canvas):
    """Interrupteur pilule moderne avec curseur par défaut."""

    def __init__(self, parent, variable: tk.BooleanVar, parent_bg_key="card", command=None):
        super().__init__(
            parent,
            bg=CURRENT_THEME[parent_bg_key],
            width=38,
            height=22,
            highlightthickness=0,
            bd=0,
        )
        self.parent_bg_key = parent_bg_key
        self.variable = variable
        self.command = command
        self.enabled = True
        self.bind("<Button-1>", self._toggle)
        self._redraw()

    def _toggle(self, _e=None):
        if not self.enabled:
            return
        self.variable.set(not self.variable.get())
        self._redraw()
        if self.command:
            self.command()

    def set_enabled(self, enabled: bool):
        self.enabled = enabled
        self._redraw()

    def _redraw(self):
        self.delete("all")
        active = self.variable.get()
        if not self.enabled:
            track_color = CURRENT_THEME["input_disabled"]
            border_color = CURRENT_THEME["border"]
            thumb_color = CURRENT_THEME["muted"]
        elif active:
            track_color = CURRENT_THEME["accent"]
            border_color = CURRENT_THEME["accent"]
            thumb_color = CURRENT_THEME["accent_fg"]
        else:
            track_color = CURRENT_THEME["input"]
            border_color = CURRENT_THEME["border"]
            thumb_color = CURRENT_THEME["muted"]

        draw_round_rect(self, 1, 1, 37, 21, r=10, fill=track_color, outline=border_color, width=1)
        cx = 26 if active else 12
        self.create_oval(cx - 6, 5, cx + 6, 17, fill=thumb_color, outline="")

    def refresh_theme(self):
        self.configure(bg=CURRENT_THEME[self.parent_bg_key])
        self._redraw()


class AutoClickerApp:

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("AutoClicker")
        self.root.configure(
            bg=CURRENT_THEME["bg"],
            highlightthickness=1,
            highlightbackground=CURRENT_THEME["card_border"],
        )

        # Fenêtre sans barre blanche OS
        self.root.overrideredirect(True)

        self.font_family = "SF Pro Display" if platform.system() == "Darwin" else "Segoe UI"

        self.mouse = MouseController()
        self.keyboard = KeyController()
        self.running = False
        self.action_count = 0
        self.target_repeats = None

        self.trigger = ("key", Key.f6)
        self.listening_trigger = False
        self.listen_started_at = 0.0
        self.hold_trigger_active = False
        self._ignore_mouse_events = 0
        self._active_sim_button = None

        self.is_fullscreen = False
        self._windowed_geometry = None
        self._drag_start_x = 0
        self._drag_start_y = 0

        self.mode = tk.StringVar(value="mouse")
        self.complexity = tk.StringVar(value="Pro")
        self.theme_choice = tk.StringVar(value="AutoClicker")

        self._themed_widgets = []
        self._bg_frames = []
        self._card_frames = []
        self._bg_labels = []
        self._card_labels = []
        self._dividers = []

        self._build_ui()
        self._layout_form()
        self._center_window()

        self.root.bind_all("<Button-1>", self._on_global_click, add="+")
        self.root.bind_all("<Escape>", self._on_escape, add="+")
        self.root.bind_all("<F11>", self._toggle_fullscreen, add="+")
        self.root.bind_all("<Command-Control-f>", self._toggle_fullscreen, add="+")
        self.root.bind_all("<Command-q>", lambda _e: self._on_close(), add="+")
        self.root.bind_all("<Command-w>", lambda _e: self._on_close(), add="+")
        self.root.bind_all("<Alt-F4>", lambda _e: self._on_close(), add="+")

        self.key_listener = KeyListener(
            on_press=self._on_key_press,
            on_release=self._on_key_release,
        )
        self.key_listener.daemon = True
        self.key_listener.start()

        self.mouse_listener = MouseListener(on_click=self._on_mouse_click)
        self.mouse_listener.daemon = True
        self.mouse_listener.start()

        self.root.after(50, self.root.focus_force)

    def _f(self, size=10, weight="normal"):
        return (self.font_family, size, weight)

    def _center_window(self):
        self.root.update_idletasks()
        w = self.root.winfo_reqwidth()
        h = self.root.winfo_reqheight()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = max(20, (sw - w) // 2)
        y = max(40, (sh - h) // 3)
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _toggle_fullscreen(self, _event=None):
        CustomDropdown.close_active_menu()
        if not self.is_fullscreen:
            self._windowed_geometry = self.root.geometry()
            self.is_fullscreen = True
            self.root.configure(highlightthickness=0)
            self.body.configure(width=520)
            self._layout_form()
            sw = self.root.winfo_screenwidth()
            sh = self.root.winfo_screenheight()
            self.root.geometry(f"{sw}x{sh}+0+0")
        else:
            self.is_fullscreen = False
            self.root.configure(highlightthickness=1)
            self.body.configure(width=445)
            self._layout_form()
            if self._windowed_geometry:
                self.root.geometry(self._windowed_geometry)
            else:
                self._center_window()

    def _on_escape(self, _event=None):
        if CustomDropdown._active_menu is not None:
            CustomDropdown.close_active_menu()
        elif self.is_fullscreen:
            self._toggle_fullscreen()

    def _start_drag(self, event):
        if self.is_fullscreen:
            return
        CustomDropdown.close_active_menu()
        self._drag_start_x = event.x_root - self.root.winfo_x()
        self._drag_start_y = event.y_root - self.root.winfo_y()

    def _on_drag(self, event):
        if self.is_fullscreen:
            return
        x = event.x_root - self._drag_start_x
        y = event.y_root - self._drag_start_y
        self.root.geometry(f"+{x}+{y}")

    def _reg_widget(self, widget):
        self._themed_widgets.append(widget)
        return widget

    def _bg_frame(self, parent, **kwargs):
        f = tk.Frame(parent, bg=CURRENT_THEME["bg"], **kwargs)
        self._bg_frames.append(f)
        return f

    def _card_frame(self, parent, **kwargs):
        f = tk.Frame(parent, bg=CURRENT_THEME["card"], **kwargs)
        self._card_frames.append(f)
        return f

    def _bg_label(self, parent, text, size=10, weight="normal", muted=False):
        lbl = tk.Label(
            parent,
            text=text,
            bg=CURRENT_THEME["bg"],
            fg=CURRENT_THEME["muted"] if muted else CURRENT_THEME["text"],
            font=self._f(size, weight),
        )
        self._bg_labels.append((lbl, muted))
        return lbl

    def _card_label(self, parent, text, size=10, weight="normal", muted=False):
        lbl = tk.Label(
            parent,
            text=text,
            bg=CURRENT_THEME["card"],
            fg=CURRENT_THEME["muted"] if muted else CURRENT_THEME["text"],
            font=self._f(size, weight),
        )
        self._card_labels.append((lbl, muted))
        return lbl

    def _is_inside_widget(self, target, container) -> bool:
        w = target
        while w is not None:
            if w is container:
                return True
            w = getattr(w, "master", None)
        return False

    def _on_global_click(self, event):
        if CustomDropdown._active_menu is None:
            return
        if self._is_inside_widget(event.widget, CustomDropdown._active_menu):
            return
        if self._is_inside_widget(event.widget, CustomDropdown._active_owner):
            return
        CustomDropdown.close_active_menu()

    def _apply_theme(self, choice: str):
        if choice == "Appareil":
            new_palette = get_device_theme()
        else:
            new_palette = THEMES.get(choice, THEMES["AutoClicker"])

        CURRENT_THEME.clear()
        CURRENT_THEME.update(new_palette)

        self.root.configure(
            bg=CURRENT_THEME["bg"],
            highlightbackground=CURRENT_THEME["card_border"],
        )
        for f in self._bg_frames:
            f.configure(bg=CURRENT_THEME["bg"])
        for f in self._card_frames:
            f.configure(bg=CURRENT_THEME["card"])
        for lbl, muted in self._bg_labels:
            lbl.configure(
                bg=CURRENT_THEME["bg"],
                fg=CURRENT_THEME["muted"] if muted else CURRENT_THEME["text"],
            )
        for lbl, muted in self._card_labels:
            lbl.configure(
                bg=CURRENT_THEME["card"],
                fg=CURRENT_THEME["muted"] if muted else CURRENT_THEME["text"],
            )
        for div in self._dividers:
            div.configure(bg=CURRENT_THEME["card_border"])
        for w in self._themed_widgets:
            w.refresh_theme()

    def _build_ui(self):
        self.wrapper = self._bg_frame(self.root, padx=22, pady=18)
        self.wrapper.pack(fill="both", expand=True)
        self.wrapper.rowconfigure(0, weight=1)
        self.wrapper.columnconfigure(0, weight=1)

        self.body = self._bg_frame(self.wrapper, width=445)
        self.body.grid(row=0, column=0)

        # --- 1. En-tête (Titre + Simple/Pro + Couleur + Statut) ---
        header = self._bg_frame(self.body)
        header.pack(fill="x", pady=(0, 14))
        header.bind("<ButtonPress-1>", self._start_drag)
        header.bind("<B1-Motion>", self._on_drag)
        header.bind("<Double-Button-1>", self._toggle_fullscreen)

        title_lbl = self._bg_label(header, "AutoClicker", size=16, weight="bold")
        title_lbl.pack(side="left")
        title_lbl.bind("<ButtonPress-1>", self._start_drag)
        title_lbl.bind("<B1-Motion>", self._on_drag)
        title_lbl.bind("<Double-Button-1>", self._toggle_fullscreen)

        right_header = self._bg_frame(header)
        right_header.pack(side="right")

        # Sélecteur Simple / Pro juste à côté de la couleur
        self.dropdown_complexity = self._reg_widget(
            CustomDropdown(
                right_header,
                variable=self.complexity,
                options=["Simple", "Pro"],
                parent_bg_key="bg",
                width=82,
                height=30,
                radius=15,
                font=self._f(9, "bold"),
                on_change=self._on_complexity_change,
            )
        )
        self.dropdown_complexity.pack(side="left", padx=(0, 6))

        # Sélecteur de couleur (AutoClicker, Appareil, Sombre, Clair)
        self.dropdown_theme = self._reg_widget(
            CustomDropdown(
                right_header,
                variable=self.theme_choice,
                options=["AutoClicker", "Appareil", "Sombre", "Clair"],
                parent_bg_key="bg",
                width=114,
                height=30,
                radius=15,
                font=self._f(9),
                on_change=self._apply_theme,
            )
        )
        self.dropdown_theme.pack(side="left", padx=(0, 6))

        # Badge de statut
        self.status_badge = self._reg_widget(
            RoundedButton(
                right_header,
                text="● Prêt",
                command=None,
                parent_bg_key="bg",
                variant="badge_idle",
                radius=15,
                height=30,
                width=76,
                font=self._f(9, "bold"),
            )
        )
        self.status_badge.pack(side="right")

        # --- 2. Sélecteur de mode Souris / Clavier ---
        tab_card = self._reg_widget(
            RoundedCard(self.body, parent_bg_key="bg", radius=18, padx=5, pady=5)
        )
        tab_card.pack(fill="x", pady=(0, 12))

        tab_row = self._card_frame(tab_card.inner)
        tab_row.pack(fill="x")

        self.btn_mode_mouse = self._reg_widget(
            RoundedButton(
                tab_row,
                text="Souris",
                command=lambda: self._switch_mode("mouse"),
                parent_bg_key="card",
                variant="accent",
                radius=14,
                height=34,
                width=212,
                font=self._f(10, "bold"),
            )
        )
        self.btn_mode_mouse.pack(side="left", fill="x", expand=True, padx=(0, 3))

        self.btn_mode_key = self._reg_widget(
            RoundedButton(
                tab_row,
                text="Clavier",
                command=lambda: self._switch_mode("keyboard"),
                parent_bg_key="card",
                variant="ghost",
                radius=14,
                height=34,
                width=212,
                font=self._f(10, "bold"),
            )
        )
        self.btn_mode_key.pack(side="right", fill="x", expand=True, padx=(3, 0))

        # --- 3. Carte principale unifiée ---
        self.main_card = self._reg_widget(
            RoundedCard(self.body, parent_bg_key="bg", radius=24, padx=20, pady=18)
        )
        self.main_card.pack(fill="x")
        card = self.main_card.inner

        # Section A : Réglages Souris
        self.section_mouse = self._card_frame(card)
        self._build_mouse_section(self.section_mouse)

        # Section B : Réglages Clavier
        self.section_keyboard = self._card_frame(card)
        self._build_keyboard_section(self.section_keyboard)

        # Séparateur subtil
        self.divider = tk.Frame(card, bg=CURRENT_THEME["card_border"], height=1)
        self._dividers.append(self.divider)

        # Section C : Réglages communs
        self.section_common = self._card_frame(card)
        self._build_common_section(self.section_common)

        # --- 4. Bouton d'action principal ---
        actions = self._bg_frame(self.body)
        actions.pack(fill="x", pady=(14, 12))

        tname = self._get_trigger_label()
        self.btn_toggle = self._reg_widget(
            RoundedButton(
                actions,
                text=f"Démarrer  ·  {tname}",
                command=self.toggle_running,
                parent_bg_key="bg",
                variant="success",
                radius=16,
                height=44,
                width=445,
                font=self._f(11, "bold"),
            )
        )
        self.btn_toggle.pack(fill="x")

        # --- 5. Pied de page minimaliste ---
        footer = self._bg_frame(self.body)
        footer.pack(fill="x")

        self.topmost_var = tk.BooleanVar(value=True)
        self.root.attributes("-topmost", True)

        self.switch_topmost = self._reg_widget(
            ToggleSwitch(
                footer,
                variable=self.topmost_var,
                parent_bg_key="bg",
                command=lambda: self.root.attributes("-topmost", self.topmost_var.get()),
            )
        )
        self.switch_topmost.pack(side="left")

        lbl_top = self._bg_label(footer, "Premier plan", size=9, muted=True)
        lbl_top.pack(side="left", padx=(8, 0))
        lbl_top.bind("<Button-1>", lambda _e: self.switch_topmost._toggle())

        self.counter_label = self._bg_label(footer, "0 clic", size=9, weight="bold", muted=True)
        self.counter_label.pack(side="right")

    def _build_mouse_section(self, parent):
        # Bouton de souris
        self.row_mouse_btn = self._card_frame(parent)
        self._card_label(self.row_mouse_btn, "Bouton", size=10).pack(side="left")

        self.button_var = tk.StringVar(value="Gauche")
        self._reg_widget(
            CustomDropdown(
                self.row_mouse_btn,
                variable=self.button_var,
                options=MOUSE_BUTTON_OPTIONS,
                parent_bg_key="card",
                width=215,
                radius=16,
                font=self._f(10),
            )
        ).pack(side="right")

        # Position du curseur (Pro)
        self.row_mouse_pos = self._card_frame(parent)
        self._card_label(self.row_mouse_pos, "Position", size=10).pack(side="left")

        self.pos_mode = tk.StringVar(value="Curseur libre")
        self._reg_widget(
            CustomDropdown(
                self.row_mouse_pos,
                variable=self.pos_mode,
                options=["Curseur libre", "Position fixe"],
                parent_bg_key="card",
                width=215,
                radius=16,
                font=self._f(10),
                on_change=lambda _v: self._layout_form(),
            )
        ).pack(side="right")

        # Coordonnées (Pro + Position fixe)
        self.row_coords = self._card_frame(parent)
        self.x_var = tk.StringVar(value="0")
        self.y_var = tk.StringVar(value="0")

        self._card_label(self.row_coords, "X", size=9, weight="bold", muted=True).pack(side="left", padx=(0, 5))
        self._reg_widget(
            RoundedEntry(self.row_coords, self.x_var, parent_bg_key="card", width=86, height=32, radius=14, font=self._f(10))
        ).pack(side="left", padx=(0, 12))

        self._card_label(self.row_coords, "Y", size=9, weight="bold", muted=True).pack(side="left", padx=(0, 5))
        self._reg_widget(
            RoundedEntry(self.row_coords, self.y_var, parent_bg_key="card", width=86, height=32, radius=14, font=self._f(10))
        ).pack(side="left")

        self.btn_pick = self._reg_widget(
            RoundedButton(
                self.row_coords,
                text="Cibler",
                command=self._start_pick_location,
                parent_bg_key="card",
                variant="input",
                bordered=True,
                radius=14,
                height=32,
                width=98,
                font=self._f(9, "bold"),
            )
        )
        self.btn_pick.pack(side="right")

    def _build_keyboard_section(self, parent):
        self.row_key_seq_hdr = self._card_frame(parent)
        self._card_label(self.row_key_seq_hdr, "Touches", size=10).pack(side="left")
        self._card_label(self.row_key_seq_hdr, "ex : z, espace, e", size=8, muted=True).pack(side="right")

        self.seq_var = tk.StringVar(value="z, espace, e")
        self.entry_seq = self._reg_widget(
            RoundedEntry(
                parent,
                self.seq_var,
                parent_bg_key="card",
                width=405,
                height=36,
                radius=15,
                justify="left",
                font=self._f(10),
            )
        )

        # Délai entre touches (Pro)
        self.row_key_delay = self._card_frame(parent)
        self._card_label(self.row_key_delay, "Délai entre touches (ms)", size=10).pack(side="left")

        self.key_delay_var = tk.StringVar(value="50")
        self._reg_widget(
            RoundedEntry(
                self.row_key_delay,
                self.key_delay_var,
                parent_bg_key="card",
                width=100,
                height=34,
                radius=14,
                font=self._f(10),
            )
        ).pack(side="right")

    def _build_common_section(self, parent):
        # 1. Activation + Touche clavier/souris à droite (Pro)
        self.row_act = self._card_frame(parent)
        self._card_label(self.row_act, "Activation", size=10).pack(side="left")

        act_right = self._card_frame(self.row_act)
        act_right.pack(side="right")

        self.activation_mode = tk.StringVar(value="Basculer")
        self._reg_widget(
            CustomDropdown(
                act_right,
                variable=self.activation_mode,
                options=["Basculer", "Maintenir"],
                parent_bg_key="card",
                width=116,
                height=34,
                radius=16,
                font=self._f(10),
                on_change=lambda _v: self._refresh_main_button(),
            )
        ).pack(side="left", padx=(0, 6))

        self.btn_trigger = self._reg_widget(
            RoundedButton(
                act_right,
                text=f"⌨  {self._get_trigger_label()}",
                command=self._listen_for_new_trigger,
                parent_bg_key="card",
                variant="input",
                bordered=True,
                radius=15,
                height=34,
                width=93,
                font=self._f(9, "bold"),
            )
        )
        self.btn_trigger.pack(side="right")

        # 1 bis. Raccourci seul (Simple)
        self.row_simple_trigger = self._card_frame(parent)
        self._card_label(self.row_simple_trigger, "Raccourci", size=10).pack(side="left")

        self.btn_trigger_simple = self._reg_widget(
            RoundedButton(
                self.row_simple_trigger,
                text=f"⌨  {self._get_trigger_label()}",
                command=self._listen_for_new_trigger,
                parent_bg_key="card",
                variant="input",
                bordered=True,
                radius=15,
                height=34,
                width=120,
                font=self._f(9, "bold"),
            )
        )
        self.btn_trigger_simple.pack(side="right")

        # 2. Type d'action (Pro)
        self.row_type = self._card_frame(parent)
        self.lbl_action_type = self._card_label(self.row_type, "Type de clic", size=10)
        self.lbl_action_type.pack(side="left")

        self.action_type_var = tk.StringVar(value="Appui court")
        self._reg_widget(
            CustomDropdown(
                self.row_type,
                variable=self.action_type_var,
                options=ACTION_TYPES,
                parent_bg_key="card",
                width=215,
                radius=16,
                font=self._f(10),
                on_change=self._on_action_type_change,
            )
        ).pack(side="right")

        # 2 bis. Durée du maintien (Pro + Appui prolongé)
        self.row_hold = self._card_frame(parent)
        self._card_label(self.row_hold, "Durée du maintien (ms)", size=9, muted=True).pack(side="left")

        self.hold_duration_var = tk.StringVar(value="500")
        self._reg_widget(
            RoundedEntry(
                self.row_hold,
                self.hold_duration_var,
                parent_bg_key="card",
                width=100,
                height=34,
                radius=14,
                font=self._f(10),
            )
        ).pack(side="right")

        # 3. Latence (Simple & Pro)
        self.row_latency = self._card_frame(parent)
        self.lbl_latency = self._card_label(self.row_latency, "Latence entre clics", size=10)
        self.lbl_latency.pack(side="left")

        lat_box = self._card_frame(self.row_latency)
        lat_box.pack(side="right")

        self.latency_var = tk.StringVar(value="100")
        self.entry_latency = self._reg_widget(
            RoundedEntry(
                lat_box,
                self.latency_var,
                parent_bg_key="card",
                width=137,
                height=34,
                radius=14,
                font=self._f(10),
            )
        )
        self.entry_latency.pack(side="left", padx=(0, 6))

        self.latency_unit_var = tk.StringVar(value="ms")
        self.dropdown_unit = self._reg_widget(
            CustomDropdown(
                lat_box,
                variable=self.latency_unit_var,
                options=["ms", "s"],
                parent_bg_key="card",
                width=72,
                height=34,
                radius=16,
                font=self._f(10),
            )
        )
        self.dropdown_unit.pack(side="right")

        # 4. Répétitions + Infini (Pro)
        self.row_repeats = self._card_frame(parent)
        self._card_label(self.row_repeats, "Répétitions", size=10).pack(side="left")

        rep_box = self._card_frame(self.row_repeats)
        rep_box.pack(side="right")

        self.repeat_count_var = tk.StringVar(value="10")
        self.entry_repeats = self._reg_widget(
            RoundedEntry(
                rep_box,
                self.repeat_count_var,
                parent_bg_key="card",
                width=108,
                height=34,
                radius=14,
                font=self._f(10),
            )
        )
        self.entry_repeats.set_enabled(False)
        self.entry_repeats.pack(side="left", padx=(0, 10))

        self.infinite_var = tk.BooleanVar(value=True)
        self.switch_infinite = self._reg_widget(
            ToggleSwitch(
                rep_box,
                variable=self.infinite_var,
                parent_bg_key="card",
                command=self._on_infinite_toggle,
            )
        )
        self.switch_infinite.pack(side="left")

        lbl_inf = self._card_label(rep_box, "Infini", size=9, weight="bold")
        lbl_inf.pack(side="left", padx=(6, 0))
        lbl_inf.bind("<Button-1>", lambda _e: self.switch_infinite._toggle())

    # --- Agencement dynamique (Simple vs Pro / Souris vs Clavier) ---
    def _layout_form(self):
        CustomDropdown.close_active_menu()
        is_pro = self.complexity.get() == "Pro"
        is_mouse = self.mode.get() == "mouse"

        for w in (self.section_mouse, self.section_keyboard, self.divider, self.section_common):
            w.pack_forget()
        for w in self.section_mouse.winfo_children():
            w.pack_forget()
        for w in self.section_keyboard.winfo_children():
            w.pack_forget()
        for w in self.section_common.winfo_children():
            w.pack_forget()

        if is_mouse:
            self.section_mouse.pack(fill="x")
            if is_pro:
                self.row_mouse_btn.pack(fill="x", pady=(0, 12))
                self.row_mouse_pos.pack(fill="x")
                if self.pos_mode.get() == "Position fixe":
                    self.row_coords.pack(fill="x", pady=(12, 0))
            else:
                self.row_mouse_btn.pack(fill="x")
        else:
            self.section_keyboard.pack(fill="x")
            self.row_key_seq_hdr.pack(fill="x", pady=(0, 6))
            if is_pro:
                self.entry_seq.pack(fill="x", pady=(0, 12))
                self.row_key_delay.pack(fill="x")
            else:
                self.entry_seq.pack(fill="x")

        self.divider.pack(fill="x", pady=14)
        self.section_common.pack(fill="x")

        if is_pro:
            self.lbl_action_type.config(text="Type de clic" if is_mouse else "Type d'appui")
            self.lbl_latency.config(text="Latence entre clics" if is_mouse else "Latence entre cycles")

            self.row_act.pack(fill="x", pady=(0, 12))
            self.row_type.pack(fill="x", pady=(0, 12))
            if self.action_type_var.get() == "Appui prolongé":
                self.row_hold.pack(fill="x", pady=(0, 12))
            self.row_latency.pack(fill="x", pady=(0, 12))
            self.row_repeats.pack(fill="x")

            is_continuous = self.action_type_var.get() == "Rester appuyé"
            self.entry_latency.set_enabled(not is_continuous)
            self.dropdown_unit.set_enabled(not is_continuous)
        else:
            self.lbl_latency.config(text="Latence")
            self.entry_latency.set_enabled(True)
            self.dropdown_unit.set_enabled(True)

            self.row_latency.pack(fill="x", pady=(0, 12))
            self.row_simple_trigger.pack(fill="x")

        self.main_card.inner.update_idletasks()
        self.main_card._on_inner_configure()
        self._refresh_main_button()

        if not self.is_fullscreen:
            self.root.update_idletasks()
            w = self.wrapper.winfo_reqwidth()
            h = self.wrapper.winfo_reqheight()
            self.root.geometry(f"{w}x{h}")

    # --- Interactions UI ---
    def _on_complexity_change(self, _val: str):
        if self.running:
            self.stop_running()
        self._layout_form()

    def _on_infinite_toggle(self):
        is_inf = self.infinite_var.get()
        is_continuous = self.action_type_var.get() == "Rester appuyé"
        self.entry_repeats.set_enabled((not is_inf) and (not is_continuous))

    def _on_action_type_change(self, atype: str):
        is_continuous = atype == "Rester appuyé"
        self.switch_infinite.set_enabled(not is_continuous)
        self.entry_repeats.set_enabled((not is_continuous) and (not self.infinite_var.get()))
        self._layout_form()

    def _switch_mode(self, new_mode: str):
        if self.running or self.mode.get() == new_mode:
            return
        self.mode.set(new_mode)
        if new_mode == "mouse":
            self.btn_mode_mouse.set_variant("accent")
            self.btn_mode_key.set_variant("ghost")
        else:
            self.btn_mode_key.set_variant("accent")
            self.btn_mode_mouse.set_variant("ghost")

        self.target_repeats = None
        self._update_counter(0)
        self._layout_form()

    def _is_hold_trigger_mode(self) -> bool:
        return self.complexity.get() == "Pro" and self.activation_mode.get() == "Maintenir"

    def _refresh_main_button(self):
        tname = self._get_trigger_label()
        if self.running:
            self.btn_toggle.set_text(f"Arrêter  ·  {tname}")
            self.btn_toggle.set_variant("danger")
        elif self._is_hold_trigger_mode():
            self.btn_toggle.set_text(f"Maintenir  ·  {tname}")
            self.btn_toggle.set_variant("accent")
        else:
            self.btn_toggle.set_text(f"Démarrer  ·  {tname}")
            self.btn_toggle.set_variant("success")

    def _update_counter(self, count: int):
        unit = "clic" if self.mode.get() == "mouse" else "cycle"
        if self.target_repeats is not None:
            self.counter_label.config(text=f"{count} / {self.target_repeats} {unit}s")
        else:
            plural = "s" if count > 1 else ""
            self.counter_label.config(text=f"{count} {unit}{plural}")

    def _start_pick_location(self):
        self.btn_pick.set_text("Clique...")
        self.listening_trigger = False

        def on_pick(x, y, _button, pressed):
            if pressed:
                self.root.after(0, lambda: self._finish_pick_location(int(x), int(y)))
                return False

        MouseListener(on_click=on_pick).start()

    def _finish_pick_location(self, x: int, y: int):
        self.x_var.set(str(x))
        self.y_var.set(str(y))
        self.btn_pick.set_text("Cibler")

    def _parse_key_sequence(self):
        raw = self.seq_var.get().strip()
        if not raw:
            return []
        tokens = [t.strip() for t in raw.split(",") if t.strip()]
        parsed = []
        for token in tokens:
            low = token.lower()
            if low in SPECIAL_KEYS:
                parsed.append(SPECIAL_KEYS[low])
            elif len(token) == 1:
                parsed.append(token)
            else:
                for ch in token:
                    parsed.append(ch)
        return parsed

    def _get_latency_seconds(self) -> float:
        try:
            val = max(0.0, float(self.latency_var.get() or 0))
            if self.latency_unit_var.get() == "ms":
                val /= 1000.0
            return max(0.005, val)
        except ValueError:
            messagebox.showerror("Erreur", "La latence doit être un nombre valide.")
            return -1

    def _get_trigger_label(self) -> str:
        kind, val = self.trigger
        if kind == "mouse":
            return format_mouse_button_name(val)
        if isinstance(val, Key):
            return val.name.upper()
        if isinstance(val, KeyCode) and val.char:
            return val.char.upper()
        return str(val)

    def _listen_for_new_trigger(self):
        if self.running:
            return
        CustomDropdown.close_active_menu()
        self.listening_trigger = True
        self.listen_started_at = time.monotonic()
        self.btn_trigger.set_text("...")
        self.btn_trigger_simple.set_text("...")

    def _finish_trigger_capture(self, new_trigger):
        self.trigger = new_trigger
        self.listening_trigger = False
        icon = "🖱" if new_trigger[0] == "mouse" else "⌨"
        txt = f"{icon}  {self._get_trigger_label()}"
        self.btn_trigger.set_text(txt)
        self.btn_trigger_simple.set_text(txt)
        self._refresh_main_button()

    # --- Écoute globale Clavier & Souris ---
    def _on_key_press(self, key):
        if self.listening_trigger:
            self.root.after(0, lambda: self._finish_trigger_capture(("key", key)))
            return

        if self.trigger == ("key", key):
            if self._is_hold_trigger_mode():
                if not self.hold_trigger_active:
                    self.hold_trigger_active = True
                    self.root.after(0, lambda: self.start_running(silent_errors=True))
            else:
                self.root.after(0, self.toggle_running)

    def _on_key_release(self, key):
        if self.trigger == ("key", key) and self._is_hold_trigger_mode():
            self.hold_trigger_active = False
            if self.running:
                self.root.after(0, self.stop_running)

    def _on_mouse_click(self, _x, _y, button, pressed):
        if self._active_sim_button == button and self._ignore_mouse_events > 0:
            self._ignore_mouse_events -= 1
            return

        if self.listening_trigger:
            if pressed:
                if button == Button.left and (time.monotonic() - self.listen_started_at) < 0.22:
                    return
                self.root.after(0, lambda: self._finish_trigger_capture(("mouse", button)))
            return

        if self.trigger == ("mouse", button):
            if self._is_hold_trigger_mode():
                if pressed and not self.hold_trigger_active:
                    self.hold_trigger_active = True
                    self.root.after(0, lambda: self.start_running(silent_errors=True))
                elif not pressed and self.hold_trigger_active:
                    self.hold_trigger_active = False
                    if self.running:
                        self.root.after(0, self.stop_running)
            else:
                if pressed:
                    self.root.after(0, self.toggle_running)

    # --- Exécution ---
    def toggle_running(self):
        if self.running:
            self.stop_running()
        else:
            self.start_running()

    def start_running(self, silent_errors=False):
        if self.running:
            return
        CustomDropdown.close_active_menu()

        is_pro = self.complexity.get() == "Pro"
        current_mode = self.mode.get()
        action_type = self.action_type_var.get() if is_pro else "Appui court"
        config = {"mode": current_mode, "action_type": action_type}

        if action_type != "Rester appuyé":
            latency = self._get_latency_seconds()
            if latency < 0:
                return
            config["latency"] = latency

            if (not is_pro) or self.infinite_var.get():
                config["max_repeats"] = None
            else:
                try:
                    reps = int(self.repeat_count_var.get())
                    if reps < 1:
                        raise ValueError
                    config["max_repeats"] = reps
                except ValueError:
                    if not silent_errors:
                        messagebox.showerror("Erreur", "Le nombre de répétitions doit être un entier ≥ 1.")
                    return
        else:
            config["max_repeats"] = None

        if action_type == "Appui prolongé":
            try:
                config["hold_duration"] = max(0.01, float(self.hold_duration_var.get() or 0) / 1000.0)
            except ValueError:
                if not silent_errors:
                    messagebox.showerror("Erreur", "La durée du maintien doit être un nombre valide.")
                return

        if current_mode == "mouse":
            btn = resolve_mouse_button(self.button_var.get())
            config["button"] = btn
            self._active_sim_button = btn
            if is_pro and self.pos_mode.get() == "Position fixe":
                try:
                    config["pos"] = (int(self.x_var.get()), int(self.y_var.get()))
                except ValueError:
                    if not silent_errors:
                        messagebox.showerror("Erreur", "Les coordonnées X et Y doivent être des entiers.")
                    return
            else:
                config["pos"] = None
        else:
            self._active_sim_button = None
            keys = self._parse_key_sequence()
            if not keys:
                if not silent_errors:
                    messagebox.showerror("Erreur", "Entre au moins une touche dans la séquence.")
                return
            if is_pro:
                try:
                    config["seq_delay"] = max(0.0, float(self.key_delay_var.get() or 0) / 1000.0)
                except ValueError:
                    if not silent_errors:
                        messagebox.showerror("Erreur", "Le délai entre les touches doit être un nombre valide.")
                    return
            else:
                config["seq_delay"] = 0.05
            config["keys"] = keys

        self.running = True
        self.action_count = 0
        self.target_repeats = config["max_repeats"]
        self._update_counter(0)

        self.status_badge.set_text("● Actif")
        self.status_badge.set_variant("badge_active")
        self._refresh_main_button()

        threading.Thread(target=self._worker_loop, args=(config,), daemon=True).start()

    def stop_running(self):
        self.running = False
        self._active_sim_button = None
        self.status_badge.set_text("● Prêt")
        self.status_badge.set_variant("badge_idle")
        self._refresh_main_button()

    def _interruptible_sleep(self, duration: float):
        if duration <= 0:
            return
        end = time.perf_counter() + duration
        while self.running and time.perf_counter() < end:
            time.sleep(min(0.02, end - time.perf_counter()))

    def _sim_mouse_click(self, button: Button, count: int):
        self._ignore_mouse_events += count * 2
        self.mouse.click(button, count)

    def _sim_mouse_press(self, button: Button):
        self._ignore_mouse_events += 1
        self.mouse.press(button)

    def _sim_mouse_release(self, button: Button):
        self._ignore_mouse_events += 1
        self.mouse.release(button)

    def _tap_key(self, key, count: int):
        for i in range(count):
            if not self.running:
                break
            self.keyboard.press(key)
            self.keyboard.release(key)
            if i < count - 1:
                self._interruptible_sleep(0.025)

    def _worker_loop(self, cfg: dict):
        mouse_pressed = False
        pressed_keys = []
        button = cfg.get("button", Button.left)
        atype = cfg["action_type"]
        max_reps = cfg["max_repeats"]

        try:
            if atype == "Rester appuyé":
                if cfg["mode"] == "mouse":
                    if cfg["pos"] is not None:
                        self.mouse.position = cfg["pos"]
                    self._sim_mouse_press(button)
                    mouse_pressed = True
                    self.root.after(0, lambda: self.counter_label.config(text="Maintenu"))
                else:
                    for k in cfg["keys"]:
                        self.keyboard.press(k)
                        pressed_keys.append(k)
                    self.root.after(0, lambda: self.counter_label.config(text="Maintenu"))

                while self.running:
                    time.sleep(0.03)
                return

            while self.running:
                if cfg["mode"] == "mouse":
                    if cfg["pos"] is not None:
                        self.mouse.position = cfg["pos"]

                    if atype == "Appui court":
                        self._sim_mouse_click(button, 1)
                    elif atype == "Double":
                        self._sim_mouse_click(button, 2)
                    elif atype == "Triple":
                        self._sim_mouse_click(button, 3)
                    elif atype == "Appui prolongé":
                        self._sim_mouse_press(button)
                        mouse_pressed = True
                        self._interruptible_sleep(cfg["hold_duration"])
                        self._sim_mouse_release(button)
                        mouse_pressed = False

                else:
                    keys = cfg["keys"]
                    for idx, k in enumerate(keys):
                        if not self.running:
                            break
                        if atype == "Appui court":
                            self._tap_key(k, 1)
                        elif atype == "Double":
                            self._tap_key(k, 2)
                        elif atype == "Triple":
                            self._tap_key(k, 3)
                        elif atype == "Appui prolongé":
                            self.keyboard.press(k)
                            pressed_keys.append(k)
                            self._interruptible_sleep(cfg["hold_duration"])
                            self.keyboard.release(k)
                            if k in pressed_keys:
                                pressed_keys.remove(k)

                        if idx < len(keys) - 1:
                            self._interruptible_sleep(cfg["seq_delay"])

                self.action_count += 1
                if self.action_count % 5 == 0 or cfg["latency"] >= 0.05 or max_reps is not None:
                    self.root.after(0, lambda c=self.action_count: self._update_counter(c))

                if max_reps is not None and self.action_count >= max_reps:
                    self.root.after(0, self.stop_running)
                    break

                self._interruptible_sleep(cfg["latency"])

        finally:
            if mouse_pressed:
                self._sim_mouse_release(button)
            for k in pressed_keys:
                try:
                    self.keyboard.release(k)
                except Exception:
                    pass

    def _on_close(self):
        CustomDropdown.close_active_menu()
        self.running = False
        self.key_listener.stop()
        self.mouse_listener.stop()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = AutoClickerApp(root)
    root.mainloop()
