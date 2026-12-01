import platform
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

# ==========================================
# PALETTE DE COULEURS (Modifiable librement)
# ==========================================
THEME = {
    "bg": "#0B0D12",              # Fond principal (Obsidian)
    "card": "#13161F",            # Fond de la carte centrale
    "card_border": "#1F2433",     # Bordure fine de la carte
    "input": "#1A1E2B",           # Fond des champs & pilules
    "input_disabled": "#11141D",  # Fond quand désactivé
    "border": "#272D40",          # Bordure des champs
    "text": "#F8FAFC",            # Texte principal
    "muted": "#7C859E",           # Texte secondaire
    "accent": "#6366F1",          # Indigo (onglet actif, focus)
    "accent_hover": "#4F46E5",
    "success": "#10B981",         # Émeraude (Démarrer)
    "success_hover": "#059669",
    "danger": "#F43F5E",          # Rose-rouge (Arrêter)
    "danger_hover": "#E11D48",
    "pill_bg": "#1D2230",         # Fond du badge de statut
}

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


def draw_round_rect(canvas: tk.Canvas, x1, y1, x2, y2, r=14, **kwargs):
    """Dessine un rectangle aux coins lissés sur un Canvas Tkinter."""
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
    """Carte conteneur avec coins arrondis et redimensionnement automatique."""

    def __init__(self, parent, bg_parent, card_bg, border_color, radius=20, padx=20, pady=18):
        super().__init__(parent, bg=bg_parent, highlightthickness=0, bd=0)
        self.card_bg = card_bg
        self.border_color = border_color
        self.radius = radius
        self.padx = padx
        self.pady = pady

        self.inner = tk.Frame(self, bg=card_bg)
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

    def _redraw(self, w, h):
        self.delete("card_bg")
        if w > 6 and h > 6:
            draw_round_rect(
                self, 1, 1, w - 1, h - 1,
                r=self.radius,
                fill=self.card_bg,
                outline=self.border_color,
                width=1,
                tags="card_bg",
            )
            self.tag_lower("card_bg")


class RoundedButton(tk.Canvas):
    """Bouton pilule aux bords arrondis avec effet de survol."""

    def __init__(
        self,
        parent,
        text,
        command,
        parent_bg,
        bg,
        hover_bg=None,
        fg="#FFFFFF",
        border_color="",
        radius=12,
        height=38,
        width=110,
        font=("Helvetica", 10, "bold"),
    ):
        super().__init__(
            parent,
            bg=parent_bg,
            height=height,
            width=width,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self.text = text
        self.command = command
        self.default_bg = bg
        self.current_bg = bg
        self.hover_bg = hover_bg or bg
        self.fg = fg
        self.border_color = border_color
        self.radius = radius
        self.font = font
        self.enabled = True

        self.bind("<Configure>", lambda _e: self._redraw())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _redraw(self):
        self.delete("all")
        w = self.winfo_width() or int(self.cget("width"))
        h = self.winfo_height() or int(self.cget("height"))
        if w <= 2 or h <= 2:
            return
        fill = self.current_bg if self.enabled else THEME["input_disabled"]
        fg = self.fg if self.enabled else THEME["muted"]
        draw_round_rect(
            self, 1, 1, w - 1, h - 1,
            r=self.radius,
            fill=fill,
            outline=self.border_color,
            width=1 if self.border_color else 0,
        )
        self.create_text(w / 2, h / 2, text=self.text, fill=fg, font=self.font)

    def _on_enter(self, _e):
        if self.enabled:
            self.current_bg = self.hover_bg
            self._redraw()

    def _on_leave(self, _e):
        if self.enabled:
            self.current_bg = self.default_bg
            self._redraw()

    def _on_click(self, _e):
        if self.enabled and self.command:
            self.command()

    def set_text(self, text):
        self.text = text
        self._redraw()

    def set_style(self, bg=None, hover_bg=None, fg=None, border_color=None):
        if bg is not None:
            self.default_bg = bg
            self.current_bg = bg
        if hover_bg is not None:
            self.hover_bg = hover_bg
        if fg is not None:
            self.fg = fg
        if border_color is not None:
            self.border_color = border_color
        self._redraw()

    def set_enabled(self, enabled: bool):
        self.enabled = enabled
        self.configure(cursor="hand2" if enabled else "arrow")
        self._redraw()


class RoundedEntry(tk.Canvas):
    """Champ de saisie aux bords arrondis avec halo au focus."""

    def __init__(
        self,
        parent,
        textvariable,
        parent_bg,
        width=80,
        height=34,
        radius=10,
        justify="center",
        font=("Helvetica", 10),
    ):
        super().__init__(
            parent,
            bg=parent_bg,
            width=width,
            height=height,
            highlightthickness=0,
            bd=0,
        )
        self.radius = radius
        self.focused = False
        self.enabled = True

        self.entry = tk.Entry(
            self,
            textvariable=textvariable,
            justify=justify,
            bg=THEME["input"],
            fg=THEME["text"],
            insertbackground=THEME["text"],
            disabledbackground=THEME["input_disabled"],
            disabledforeground=THEME["muted"],
            relief="flat",
            bd=0,
            highlightthickness=0,
            font=font,
        )
        self.win_id = self.create_window((width / 2, height / 2), window=self.entry, anchor="center")

        self.bind("<Configure>", self._on_resize)
        self.bind("<Button-1>", lambda _e: self.entry.focus_set())
        self.entry.bind("<FocusIn>", lambda _e: self._set_focus(True))
        self.entry.bind("<FocusOut>", lambda _e: self._set_focus(False))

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
        fill = THEME["input"] if self.enabled else THEME["input_disabled"]
        outline = THEME["accent"] if (self.focused and self.enabled) else THEME["border"]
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


class RoundedDropdown(tk.Canvas):
    """Sélecteur en pilule arrondie ouvrant un menu épuré."""

    def __init__(
        self,
        parent,
        variable: tk.StringVar,
        options: list,
        parent_bg,
        width=145,
        height=34,
        radius=10,
        font=("Helvetica", 10),
        on_change=None,
    ):
        super().__init__(
            parent,
            bg=parent_bg,
            width=width,
            height=height,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self.variable = variable
        self.options = options
        self.radius = radius
        self.font = font
        self.on_change = on_change
        self.hovered = False
        self.enabled = True

        self.menu = tk.Menu(
            self,
            tearoff=0,
            bg=THEME["input"],
            fg=THEME["text"],
            activebackground=THEME["accent"],
            activeforeground="#FFFFFF",
            bd=0,
            font=font,
        )
        for opt in options:
            self.menu.add_command(label=opt, command=lambda v=opt: self._select(v))

        self.bind("<Configure>", lambda _e: self._redraw())
        self.bind("<Enter>", lambda _e: self._set_hover(True))
        self.bind("<Leave>", lambda _e: self._set_hover(False))
        self.bind("<Button-1>", self._open_menu)

    def _set_hover(self, state: bool):
        self.hovered = state
        self._redraw()

    def _open_menu(self, _e):
        if not self.enabled:
            return
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height() + 4
        self.menu.tk_popup(x, y)

    def _select(self, value: str):
        self.variable.set(value)
        self._redraw()
        if self.on_change:
            self.on_change(value)

    def _redraw(self):
        self.delete("all")
        w = self.winfo_width() or int(self.cget("width"))
        h = self.winfo_height() or int(self.cget("height"))
        fill = THEME["input"] if self.enabled else THEME["input_disabled"]
        outline = THEME["accent"] if (self.hovered and self.enabled) else THEME["border"]
        fg = THEME["text"] if self.enabled else THEME["muted"]

        draw_round_rect(
            self, 1, 1, w - 1, h - 1,
            r=self.radius,
            fill=fill,
            outline=outline,
            width=1,
        )
        self.create_text(14, h / 2, text=self.variable.get(), anchor="w", fill=fg, font=self.font)
        self.create_text(w - 13, h / 2, text="▾", anchor="e", fill=THEME["muted"], font=self.font)

    def set_enabled(self, enabled: bool):
        self.enabled = enabled
        self.configure(cursor="hand2" if enabled else "arrow")
        self._redraw()


class ToggleSwitch(tk.Canvas):
    """Interrupteur pilule moderne (On/Off)."""

    def __init__(self, parent, variable: tk.BooleanVar, parent_bg, command=None):
        super().__init__(
            parent,
            bg=parent_bg,
            width=36,
            height=20,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self.variable = variable
        self.command = command
        self.bind("<Button-1>", self._toggle)
        self._redraw()

    def _toggle(self, _e=None):
        self.variable.set(not self.variable.get())
        self._redraw()
        if self.command:
            self.command()

    def _redraw(self):
        self.delete("all")
        active = self.variable.get()
        track_color = THEME["accent"] if active else THEME["input"]
        border_color = THEME["accent"] if active else THEME["border"]
        thumb_color = "#FFFFFF" if active else THEME["muted"]

        draw_round_rect(self, 1, 1, 35, 19, r=9, fill=track_color, outline=border_color, width=1)
        cx = 25 if active else 11
        self.create_oval(cx - 6, 4, cx + 6, 16, fill=thumb_color, outline="")


class AutoClickerApp:

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("AutoClicker")
        self.root.configure(bg=THEME["bg"])
        self.root.resizable(False, False)

        self.font_family = "SF Pro Display" if platform.system() == "Darwin" else "Segoe UI"

        self.mouse = MouseController()
        self.keyboard = KeyController()
        self.running = False
        self.action_count = 0
        self.hotkey = Key.f6
        self.listening_hotkey = False
        self.mode = tk.StringVar(value="mouse")

        self._build_ui()

        self.key_listener = KeyListener(on_press=self._on_key_press)
        self.key_listener.daemon = True
        self.key_listener.start()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _f(self, size=10, weight="normal"):
        return (self.font_family, size, weight)

    def _build_ui(self):
        # Conteneur principal à largeur fixe et hauteur souple
        wrapper = tk.Frame(self.root, bg=THEME["bg"], padx=24, pady=20)
        wrapper.pack(fill="both", expand=True)

        body = tk.Frame(wrapper, bg=THEME["bg"], width=360)
        body.pack()

        # --- 1. En-tête épuré ---
        header = tk.Frame(body, bg=THEME["bg"])
        header.pack(fill="x", pady=(0, 14))

        tk.Label(
            header,
            text="AutoClicker",
            bg=THEME["bg"],
            fg=THEME["text"],
            font=self._f(17, "bold"),
        ).pack(side="left")

        self.status_badge = RoundedButton(
            header,
            text="●  Prêt",
            command=None,
            parent_bg=THEME["bg"],
            bg=THEME["pill_bg"],
            fg=THEME["muted"],
            border_color=THEME["border"],
            radius=13,
            height=26,
            width=84,
            font=self._f(9, "bold"),
        )
        self.status_badge.configure(cursor="arrow")
        self.status_badge.pack(side="right")

        # --- 2. Sélecteur Souris / Clavier en pilule ---
        tab_card = RoundedCard(
            body,
            bg_parent=THEME["bg"],
            card_bg=THEME["card"],
            border_color=THEME["card_border"],
            radius=15,
            padx=5,
            pady=5,
        )
        tab_card.pack(fill="x", pady=(0, 12))

        tab_row = tk.Frame(tab_card.inner, bg=THEME["card"])
        tab_row.pack(fill="x")

        self.btn_mode_mouse = RoundedButton(
            tab_row,
            text="Souris",
            command=lambda: self._switch_mode("mouse"),
            parent_bg=THEME["card"],
            bg=THEME["accent"],
            hover_bg=THEME["accent_hover"],
            fg="#FFFFFF",
            radius=11,
            height=34,
            width=168,
            font=self._f(10, "bold"),
        )
        self.btn_mode_mouse.pack(side="left", fill="x", expand=True, padx=(0, 3))

        self.btn_mode_key = RoundedButton(
            tab_row,
            text="Clavier",
            command=lambda: self._switch_mode("keyboard"),
            parent_bg=THEME["card"],
            bg=THEME["card"],
            hover_bg=THEME["input"],
            fg=THEME["muted"],
            radius=11,
            height=34,
            width=168,
            font=self._f(10, "bold"),
        )
        self.btn_mode_key.pack(side="right", fill="x", expand=True, padx=(3, 0))

        # --- 3. Carte principale unifiée ---
        self.main_card = RoundedCard(
            body,
            bg_parent=THEME["bg"],
            card_bg=THEME["card"],
            border_color=THEME["card_border"],
            radius=20,
            padx=20,
            pady=18,
        )
        self.main_card.pack(fill="x")
        card = self.main_card.inner

        # Section A : Réglages Souris
        self.section_mouse = tk.Frame(card, bg=THEME["card"])
        self.section_mouse.pack(fill="x")
        self._build_mouse_section(self.section_mouse)

        # Section B : Réglages Clavier (masquée par défaut)
        self.section_keyboard = tk.Frame(card, bg=THEME["card"])
        self._build_keyboard_section(self.section_keyboard)

        # Séparateur subtil
        tk.Frame(card, bg=THEME["card_border"], height=1).pack(fill="x", pady=14)

        # Section C : Réglages communs (Type d'action + Latence)
        self.section_common = tk.Frame(card, bg=THEME["card"])
        self.section_common.pack(fill="x")
        self._build_common_section(self.section_common)

        # --- 4. Boutons d'action ---
        actions = tk.Frame(body, bg=THEME["bg"])
        actions.pack(fill="x", pady=(14, 12))

        self.btn_toggle = RoundedButton(
            actions,
            text=f"Démarrer  ·  {self._get_key_name(self.hotkey)}",
            command=self.toggle_running,
            parent_bg=THEME["bg"],
            bg=THEME["success"],
            hover_bg=THEME["success_hover"],
            fg="#FFFFFF",
            radius=14,
            height=44,
            width=250,
            font=self._f(11, "bold"),
        )
        self.btn_toggle.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.btn_hotkey = RoundedButton(
            actions,
            text=f"⌨  {self._get_key_name(self.hotkey)}",
            command=self._listen_for_new_hotkey,
            parent_bg=THEME["bg"],
            bg=THEME["card"],
            hover_bg=THEME["input"],
            fg=THEME["text"],
            border_color=THEME["card_border"],
            radius=14,
            height=44,
            width=96,
            font=self._f(10, "bold"),
        )
        self.btn_hotkey.pack(side="right")

        # --- 5. Pied de page minimaliste ---
        footer = tk.Frame(body, bg=THEME["bg"])
        footer.pack(fill="x")

        self.topmost_var = tk.BooleanVar(value=True)
        self.root.attributes("-topmost", True)

        self.switch_topmost = ToggleSwitch(
            footer,
            variable=self.topmost_var,
            parent_bg=THEME["bg"],
            command=lambda: self.root.attributes("-topmost", self.topmost_var.get()),
        )
        self.switch_topmost.pack(side="left")

        lbl_top = tk.Label(
            footer,
            text="Premier plan",
            bg=THEME["bg"],
            fg=THEME["muted"],
            font=self._f(9),
            cursor="hand2",
        )
        lbl_top.pack(side="left", padx=(8, 0))
        lbl_top.bind("<Button-1>", lambda _e: self.switch_topmost._toggle())

        self.counter_label = tk.Label(
            footer,
            text="0 clic",
            bg=THEME["bg"],
            fg=THEME["muted"],
            font=self._f(9, "bold"),
        )
        self.counter_label.pack(side="right")

    def _build_mouse_section(self, parent):
        # Bouton de souris
        row_btn = tk.Frame(parent, bg=THEME["card"])
        row_btn.pack(fill="x", pady=(0, 12))

        tk.Label(
            row_btn, text="Bouton", bg=THEME["card"], fg=THEME["text"], font=self._f(10)
        ).pack(side="left")

        self.button_var = tk.StringVar(value="Gauche")
        RoundedDropdown(
            row_btn,
            variable=self.button_var,
            options=["Gauche", "Droit", "Milieu"],
            parent_bg=THEME["card"],
            width=155,
            font=self._f(10),
        ).pack(side="right")

        # Position du curseur
        row_pos = tk.Frame(parent, bg=THEME["card"])
        row_pos.pack(fill="x")

        tk.Label(
            row_pos, text="Position", bg=THEME["card"], fg=THEME["text"], font=self._f(10)
        ).pack(side="left")

        self.pos_mode = tk.StringVar(value="Curseur libre")
        RoundedDropdown(
            row_pos,
            variable=self.pos_mode,
            options=["Curseur libre", "Position fixe"],
            parent_bg=THEME["card"],
            width=155,
            font=self._f(10),
            on_change=self._on_pos_mode_change,
        ).pack(side="right")

        # Sous-ligne coordonnées (affichée uniquement si "Position fixe")
        self.row_coords = tk.Frame(parent, bg=THEME["card"])
        self.x_var = tk.StringVar(value="0")
        self.y_var = tk.StringVar(value="0")

        tk.Label(
            self.row_coords, text="X", bg=THEME["card"], fg=THEME["muted"], font=self._f(9, "bold")
        ).pack(side="left", padx=(0, 5))
        RoundedEntry(
            self.row_coords, self.x_var, parent_bg=THEME["card"], width=68, height=32, font=self._f(10)
        ).pack(side="left", padx=(0, 12))

        tk.Label(
            self.row_coords, text="Y", bg=THEME["card"], fg=THEME["muted"], font=self._f(9, "bold")
        ).pack(side="left", padx=(0, 5))
        RoundedEntry(
            self.row_coords, self.y_var, parent_bg=THEME["card"], width=68, height=32, font=self._f(10)
        ).pack(side="left")

        self.btn_pick = RoundedButton(
            self.row_coords,
            text="Cibler",
            command=self._start_pick_location,
            parent_bg=THEME["card"],
            bg=THEME["input"],
            hover_bg=THEME["accent"],
            fg=THEME["text"],
            border_color=THEME["border"],
            radius=10,
            height=32,
            width=82,
            font=self._f(9, "bold"),
        )
        self.btn_pick.pack(side="right")

    def _build_keyboard_section(self, parent):
        tk.Label(
            parent,
            text="Séquence de touches",
            bg=THEME["card"],
            fg=THEME["text"],
            font=self._f(10),
        ).pack(anchor="w", pady=(0, 6))

        self.seq_var = tk.StringVar(value="z, espace, e")
        RoundedEntry(
            parent,
            self.seq_var,
            parent_bg=THEME["card"],
            width=320,
            height=36,
            justify="left",
            font=self._f(10),
        ).pack(fill="x", pady=(0, 5))

        tk.Label(
            parent,
            text="Ex : a, b, espace, entree, tab, haut, shift",
            bg=THEME["card"],
            fg=THEME["muted"],
            font=self._f(8),
        ).pack(anchor="w", pady=(0, 12))

        row_delay = tk.Frame(parent, bg=THEME["card"])
        row_delay.pack(fill="x")

        tk.Label(
            row_delay,
            text="Délai entre les touches (ms)",
            bg=THEME["card"],
            fg=THEME["text"],
            font=self._f(10),
        ).pack(side="left")

        self.key_delay_var = tk.StringVar(value="50")
        RoundedEntry(
            row_delay,
            self.key_delay_var,
            parent_bg=THEME["card"],
            width=85,
            height=34,
            font=self._f(10),
        ).pack(side="right")

    def _build_common_section(self, parent):
        # Type d'action
        row_type = tk.Frame(parent, bg=THEME["card"])
        row_type.pack(fill="x", pady=(0, 12))

        self.lbl_action_type = tk.Label(
            row_type,
            text="Type de clic",
            bg=THEME["card"],
            fg=THEME["text"],
            font=self._f(10),
        )
        self.lbl_action_type.pack(side="left")

        self.action_type_var = tk.StringVar(value="Appui court")
        RoundedDropdown(
            row_type,
            variable=self.action_type_var,
            options=ACTION_TYPES,
            parent_bg=THEME["card"],
            width=155,
            font=self._f(10),
            on_change=self._on_action_type_change,
        ).pack(side="right")

        # Durée du maintien (affichée uniquement si "Appui prolongé")
        self.row_hold = tk.Frame(parent, bg=THEME["card"])
        tk.Label(
            self.row_hold,
            text="Durée du maintien (ms)",
            bg=THEME["card"],
            fg=THEME["muted"],
            font=self._f(9),
        ).pack(side="left")

        self.hold_duration_var = tk.StringVar(value="500")
        RoundedEntry(
            self.row_hold,
            self.hold_duration_var,
            parent_bg=THEME["card"],
            width=95,
            height=34,
            font=self._f(10),
        ).pack(side="right")

        # Latence
        self.row_latency = tk.Frame(parent, bg=THEME["card"])
        self.row_latency.pack(fill="x")

        self.lbl_latency = tk.Label(
            self.row_latency,
            text="Latence entre chaque clic",
            bg=THEME["card"],
            fg=THEME["text"],
            font=self._f(10),
        )
        self.lbl_latency.pack(side="left")

        lat_box = tk.Frame(self.row_latency, bg=THEME["card"])
        lat_box.pack(side="right")

        self.latency_var = tk.StringVar(value="100")
        self.entry_latency = RoundedEntry(
            lat_box,
            self.latency_var,
            parent_bg=THEME["card"],
            width=82,
            height=34,
            font=self._f(10),
        )
        self.entry_latency.pack(side="left", padx=(0, 6))

        self.latency_unit_var = tk.StringVar(value="ms")
        self.dropdown_unit = RoundedDropdown(
            lat_box,
            variable=self.latency_unit_var,
            options=["ms", "s"],
            parent_bg=THEME["card"],
            width=66,
            height=34,
            font=self._f(10),
        )
        self.dropdown_unit.pack(side="right")

    # --- Interactions UI ---
    def _on_pos_mode_change(self, value: str):
        if value == "Position fixe":
            self.row_coords.pack(fill="x", pady=(12, 0))
        else:
            self.row_coords.pack_forget()

    def _on_action_type_change(self, atype: str):
        if atype == "Appui prolongé":
            self.row_hold.pack(fill="x", pady=(0, 12), before=self.row_latency)
        else:
            self.row_hold.pack_forget()

        is_continuous = atype == "Rester appuyé"
        self.entry_latency.set_enabled(not is_continuous)
        self.dropdown_unit.set_enabled(not is_continuous)

    def _switch_mode(self, new_mode: str):
        if self.running or self.mode.get() == new_mode:
            return
        self.mode.set(new_mode)
        if new_mode == "mouse":
            self.btn_mode_mouse.set_style(bg=THEME["accent"], hover_bg=THEME["accent_hover"], fg="#FFFFFF")
            self.btn_mode_key.set_style(bg=THEME["card"], hover_bg=THEME["input"], fg=THEME["muted"])
            self.section_keyboard.pack_forget()
            self.section_mouse.pack(fill="x", before=self.section_common.master.winfo_children()[2])
            self.lbl_action_type.config(text="Type de clic")
            self.lbl_latency.config(text="Latence entre chaque clic")
            self._update_counter(0)
        else:
            self.btn_mode_key.set_style(bg=THEME["accent"], hover_bg=THEME["accent_hover"], fg="#FFFFFF")
            self.btn_mode_mouse.set_style(bg=THEME["card"], hover_bg=THEME["input"], fg=THEME["muted"])
            self.section_mouse.pack_forget()
            self.section_keyboard.pack(fill="x", before=self.section_common.master.winfo_children()[2])
            self.lbl_action_type.config(text="Type d'appui")
            self.lbl_latency.config(text="Latence entre chaque cycle")
            self._update_counter(0)

    def _update_counter(self, count: int):
        unit = "clic" if self.mode.get() == "mouse" else "cycle"
        plural = "s" if count > 1 else ""
        self.counter_label.config(text=f"{count} {unit}{plural}")

    def _start_pick_location(self):
        self.btn_pick.set_text("Clique...")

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

    def _get_key_name(self, key) -> str:
        if isinstance(key, Key):
            return key.name.upper()
        if isinstance(key, KeyCode) and key.char:
            return key.char.upper()
        return str(key)

    def _listen_for_new_hotkey(self):
        if self.running:
            return
        self.listening_hotkey = True
        self.btn_hotkey.set_text("...")

    def _on_key_press(self, key):
        if self.listening_hotkey:
            self.hotkey = key
            self.listening_hotkey = False
            self.root.after(0, self._update_hotkey_ui)
            return
        if key == self.hotkey:
            self.root.after(0, self.toggle_running)

    def _update_hotkey_ui(self):
        kname = self._get_key_name(self.hotkey)
        self.btn_hotkey.set_text(f"⌨  {kname}")
        action = "Arrêter" if self.running else "Démarrer"
        self.btn_toggle.set_text(f"{action}  ·  {kname}")

    # --- Exécution ---
    def toggle_running(self):
        if self.running:
            self.stop_running()
        else:
            self.start_running()

    def start_running(self):
        current_mode = self.mode.get()
        action_type = self.action_type_var.get()
        config = {"mode": current_mode, "action_type": action_type}

        if action_type != "Rester appuyé":
            latency = self._get_latency_seconds()
            if latency < 0:
                return
            config["latency"] = latency

        if action_type == "Appui prolongé":
            try:
                config["hold_duration"] = max(0.01, float(self.hold_duration_var.get() or 0) / 1000.0)
            except ValueError:
                messagebox.showerror("Erreur", "La durée du maintien doit être un nombre valide.")
                return

        if current_mode == "mouse":
            mapping = {"Gauche": Button.left, "Droit": Button.right, "Milieu": Button.middle}
            config["button"] = mapping.get(self.button_var.get(), Button.left)
            if self.pos_mode.get() == "Position fixe":
                try:
                    config["pos"] = (int(self.x_var.get()), int(self.y_var.get()))
                except ValueError:
                    messagebox.showerror("Erreur", "Les coordonnées X et Y doivent être des entiers.")
                    return
            else:
                config["pos"] = None
        else:
            keys = self._parse_key_sequence()
            if not keys:
                messagebox.showerror("Erreur", "Entre au moins une touche dans la séquence.")
                return
            try:
                config["seq_delay"] = max(0.0, float(self.key_delay_var.get() or 0) / 1000.0)
            except ValueError:
                messagebox.showerror("Erreur", "Le délai entre les touches doit être un nombre valide.")
                return
            config["keys"] = keys

        self.running = True
        self.action_count = 0
        self._update_counter(0)

        kname = self._get_key_name(self.hotkey)
        self.status_badge.set_text("●  Actif")
        self.status_badge.set_style(bg="#112B26", fg=THEME["success"], border_color="#1D4D42")
        self.btn_toggle.set_text(f"Arrêter  ·  {kname}")
        self.btn_toggle.set_style(bg=THEME["danger"], hover_bg=THEME["danger_hover"])

        threading.Thread(target=self._worker_loop, args=(config,), daemon=True).start()

    def stop_running(self):
        self.running = False
        kname = self._get_key_name(self.hotkey)
        self.status_badge.set_text("●  Prêt")
        self.status_badge.set_style(bg=THEME["pill_bg"], fg=THEME["muted"], border_color=THEME["border"])
        self.btn_toggle.set_text(f"Démarrer  ·  {kname}")
        self.btn_toggle.set_style(bg=THEME["success"], hover_bg=THEME["success_hover"])

    def _interruptible_sleep(self, duration: float):
        if duration <= 0:
            return
        end = time.perf_counter() + duration
        while self.running and time.perf_counter() < end:
            time.sleep(min(0.02, end - time.perf_counter()))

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

        try:
            if atype == "Rester appuyé":
                if cfg["mode"] == "mouse":
                    if cfg["pos"] is not None:
                        self.mouse.position = cfg["pos"]
                    self.mouse.press(button)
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
                        self.mouse.click(button, 1)
                    elif atype == "Double":
                        self.mouse.click(button, 2)
                    elif atype == "Triple":
                        self.mouse.click(button, 3)
                    elif atype == "Appui prolongé":
                        self.mouse.press(button)
                        mouse_pressed = True
                        self._interruptible_sleep(cfg["hold_duration"])
                        self.mouse.release(button)
                        mouse_pressed = False

                    self.action_count += 1
                    if self.action_count % 5 == 0 or cfg["latency"] >= 0.05:
                        self.root.after(0, lambda c=self.action_count: self._update_counter(c))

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
                    self.root.after(0, lambda c=self.action_count: self._update_counter(c))

                self._interruptible_sleep(cfg["latency"])

        finally:
            if mouse_pressed:
                self.mouse.release(button)
            for k in pressed_keys:
                try:
                    self.keyboard.release(k)
                except Exception:
                    pass

    def _on_close(self):
        self.running = False
        self.key_listener.stop()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = AutoClickerApp(root)
    root.mainloop()
