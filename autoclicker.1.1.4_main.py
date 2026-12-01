import platform
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk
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
    "bg": "#111215",          # Fond principal
    "card": "#191b20",        # Fond des cartes
    "input": "#23262e",       # Champs de saisie
    "border": "#2c303a",      # Bordures fines
    "text": "#f3f4f6",        # Texte principal
    "muted": "#8b92a5",       # Texte secondaire
    "accent": "#3b82f6",      # Couleur d'accentuation
    "success": "#10b981",     # Démarrer
    "danger": "#ef4444",      # Arrêter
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


class FlatButton(tk.Label):
    """Bouton plat compatible macOS et Windows."""

    def __init__(self, parent, text, command, bg, fg="#ffffff", hover_bg=None, **kwargs):
        super().__init__(
            parent,
            text=text,
            bg=bg,
            fg=fg,
            cursor="hand2",
            padx=kwargs.pop("padx", 14),
            pady=kwargs.pop("pady", 8),
            font=kwargs.pop("font", ("Helvetica", 10, "bold")),
            **kwargs,
        )
        self.command = command
        self.default_bg = bg
        self.hover_bg = hover_bg or bg
        self.enabled = True

        self.bind("<Button-1>", self._on_click)
        self.bind("<Enter>", lambda _e: self._set_bg(self.hover_bg))
        self.bind("<Leave>", lambda _e: self._set_bg(self.default_bg))

    def _set_bg(self, color):
        if self.enabled:
            self.configure(bg=color)

    def _on_click(self, _event):
        if self.enabled and self.command:
            self.command()

    def set_colors(self, bg, hover_bg=None):
        self.default_bg = bg
        self.hover_bg = hover_bg or bg
        self.configure(bg=bg)

    def set_state(self, enabled: bool):
        self.enabled = enabled
        self.configure(
            fg="#ffffff" if enabled else THEME["muted"],
            cursor="hand2" if enabled else "arrow",
        )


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

        self._setup_styles()
        self._build_ui()

        self.key_listener = KeyListener(on_press=self._on_key_press)
        self.key_listener.daemon = True
        self.key_listener.start()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TCombobox",
            fieldbackground=THEME["input"],
            background=THEME["input"],
            foreground=THEME["text"],
            arrowcolor=THEME["text"],
            bordercolor=THEME["border"],
        )

    def _create_card(self, parent):
        frame = tk.Frame(
            parent,
            bg=THEME["card"],
            highlightbackground=THEME["border"],
            highlightthickness=1,
            padx=16,
            pady=14,
        )
        frame.pack(fill="x", pady=6)
        return frame

    def _create_entry(self, parent, textvariable, width=7, justify="center"):
        return tk.Entry(
            parent,
            textvariable=textvariable,
            width=width,
            justify=justify,
            bg=THEME["input"],
            fg=THEME["text"],
            insertbackground=THEME["text"],
            disabledbackground="#15171c",
            disabledforeground=THEME["muted"],
            relief="flat",
            highlightthickness=1,
            highlightbackground=THEME["border"],
            highlightcolor=THEME["accent"],
            font=(self.font_family, 10),
        )

    def _build_ui(self):
        container = tk.Frame(self.root, bg=THEME["bg"], padx=22, pady=18)
        container.pack(fill="both", expand=True)

        # --- En-tête ---
        header = tk.Frame(container, bg=THEME["bg"])
        header.pack(fill="x", pady=(0, 12))

        tk.Label(
            header,
            text="AutoClicker",
            bg=THEME["bg"],
            fg=THEME["text"],
            font=(self.font_family, 16, "bold"),
        ).pack(side="left")

        self.status_label = tk.Label(
            header,
            text="● Prêt",
            bg=THEME["bg"],
            fg=THEME["muted"],
            font=(self.font_family, 10, "bold"),
        )
        self.status_label.pack(side="right")

        # --- Onglets Souris / Clavier ---
        mode_bar = tk.Frame(
            container,
            bg=THEME["card"],
            highlightbackground=THEME["border"],
            highlightthickness=1,
            padx=4,
            pady=4,
        )
        mode_bar.pack(fill="x", pady=(0, 6))

        self.btn_mode_mouse = FlatButton(
            mode_bar,
            text="Souris",
            command=lambda: self._switch_mode("mouse"),
            bg=THEME["accent"],
            font=(self.font_family, 10, "bold"),
            pady=6,
        )
        self.btn_mode_mouse.pack(side="left", fill="x", expand=True, padx=(0, 2))

        self.btn_mode_key = FlatButton(
            mode_bar,
            text="Clavier",
            command=lambda: self._switch_mode("keyboard"),
            bg=THEME["card"],
            fg=THEME["muted"],
            font=(self.font_family, 10, "bold"),
            pady=6,
        )
        self.btn_mode_key.pack(side="right", fill="x", expand=True, padx=(2, 0))

        # --- Zone spécifique au mode choisi ---
        self.dynamic_area = tk.Frame(container, bg=THEME["bg"])
        self.dynamic_area.pack(fill="x")

        self._build_mouse_card()
        self._build_keyboard_card()
        self.card_keyboard.pack_forget()

        # --- Carte commune : Type d'action & Latence (Souris + Clavier) ---
        self._build_common_timing_card(container)

        # --- Boutons principaux ---
        actions = tk.Frame(container, bg=THEME["bg"])
        actions.pack(fill="x", pady=(12, 8))

        self.btn_toggle = FlatButton(
            actions,
            text=f"Démarrer ({self._get_key_name(self.hotkey)})",
            command=self.toggle_running,
            bg=THEME["success"],
            hover_bg="#059669",
            font=(self.font_family, 11, "bold"),
            pady=10,
        )
        self.btn_toggle.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.btn_hotkey = FlatButton(
            actions,
            text="Touche",
            command=self._listen_for_new_hotkey,
            bg=THEME["input"],
            hover_bg=THEME["border"],
            font=(self.font_family, 10),
            pady=10,
        )
        self.btn_hotkey.pack(side="right")

        # --- Pied de page ---
        footer = tk.Frame(container, bg=THEME["bg"])
        footer.pack(fill="x", pady=(2, 0))

        self.topmost_var = tk.BooleanVar(value=True)
        self.root.attributes("-topmost", True)
        tk.Checkbutton(
            footer,
            text="Toujours au premier plan",
            variable=self.topmost_var,
            command=lambda: self.root.attributes("-topmost", self.topmost_var.get()),
            bg=THEME["bg"],
            fg=THEME["muted"],
            selectcolor=THEME["input"],
            activebackground=THEME["bg"],
            activeforeground=THEME["text"],
            font=(self.font_family, 9),
        ).pack(side="left")

        self.counter_label = tk.Label(
            footer,
            text="Clics : 0",
            bg=THEME["bg"],
            fg=THEME["muted"],
            font=(self.font_family, 9),
        )
        self.counter_label.pack(side="right")

    def _build_mouse_card(self):
        self.card_mouse = self._create_card(self.dynamic_area)

        # Bouton de la souris
        row_btn = tk.Frame(self.card_mouse, bg=THEME["card"])
        row_btn.pack(fill="x", pady=(0, 10))
        tk.Label(
            row_btn, text="Bouton de souris", bg=THEME["card"], fg=THEME["text"], font=(self.font_family, 10)
        ).pack(side="left")

        self.button_var = tk.StringVar(value="Gauche")
        ttk.Combobox(
            row_btn,
            textvariable=self.button_var,
            values=["Gauche", "Droit", "Milieu"],
            state="readonly",
            width=15,
        ).pack(side="right")

        # Position du curseur
        row_pos = tk.Frame(self.card_mouse, bg=THEME["card"])
        row_pos.pack(fill="x")

        self.pos_mode = tk.StringVar(value="current")
        tk.Radiobutton(
            row_pos,
            text="Curseur libre",
            variable=self.pos_mode,
            value="current",
            command=self._toggle_pos_inputs,
            bg=THEME["card"],
            fg=THEME["text"],
            selectcolor=THEME["input"],
            activebackground=THEME["card"],
            font=(self.font_family, 9),
        ).pack(side="left")

        tk.Radiobutton(
            row_pos,
            text="Fixe :",
            variable=self.pos_mode,
            value="fixed",
            command=self._toggle_pos_inputs,
            bg=THEME["card"],
            fg=THEME["text"],
            selectcolor=THEME["input"],
            activebackground=THEME["card"],
            font=(self.font_family, 9),
        ).pack(side="left", padx=(8, 4))

        self.x_var = tk.StringVar(value="0")
        self.y_var = tk.StringVar(value="0")
        self.entry_x = self._create_entry(row_pos, self.x_var, width=5)
        self.entry_x.config(state="disabled")
        self.entry_x.pack(side="left", padx=2, ipady=2)

        self.entry_y = self._create_entry(row_pos, self.y_var, width=5)
        self.entry_y.config(state="disabled")
        self.entry_y.pack(side="left", padx=2, ipady=2)

        self.btn_pick = FlatButton(
            row_pos,
            text="Cibler",
            command=self._start_pick_location,
            bg=THEME["input"],
            padx=8,
            pady=3,
            font=(self.font_family, 9),
        )
        self.btn_pick.set_state(False)
        self.btn_pick.pack(side="right")

    def _build_keyboard_card(self):
        self.card_keyboard = self._create_card(self.dynamic_area)
        tk.Label(
            self.card_keyboard,
            text="Enchaînement de touches",
            bg=THEME["card"],
            fg=THEME["text"],
            font=(self.font_family, 10),
        ).pack(anchor="w", pady=(0, 6))

        self.seq_var = tk.StringVar(value="z, espace, e")
        entry_seq = self._create_entry(self.card_keyboard, self.seq_var, width=32, justify="left")
        entry_seq.pack(fill="x", ipady=5, pady=(0, 4))

        tk.Label(
            self.card_keyboard,
            text="Sépare par des virgules : a, b, espace, entree, tab, haut...",
            bg=THEME["card"],
            fg=THEME["muted"],
            font=(self.font_family, 8),
        ).pack(anchor="w", pady=(0, 10))

        row_delay = tk.Frame(self.card_keyboard, bg=THEME["card"])
        row_delay.pack(fill="x")
        tk.Label(
            row_delay,
            text="Délai entre touches de la séquence (ms)",
            bg=THEME["card"],
            fg=THEME["text"],
            font=(self.font_family, 9),
        ).pack(side="left")

        self.key_delay_var = tk.StringVar(value="50")
        self._create_entry(row_delay, self.key_delay_var, width=7).pack(side="right", ipady=2)

    def _build_common_timing_card(self, parent):
        self.card_timing = self._create_card(parent)

        # Ligne 1 : Type de clic / d'appui
        row_type = tk.Frame(self.card_timing, bg=THEME["card"])
        row_type.pack(fill="x", pady=(0, 10))

        self.lbl_action_type = tk.Label(
            row_type,
            text="Type de clic",
            bg=THEME["card"],
            fg=THEME["text"],
            font=(self.font_family, 10),
        )
        self.lbl_action_type.pack(side="left")

        self.action_type_var = tk.StringVar(value="Appui court")
        combo_type = ttk.Combobox(
            row_type,
            textvariable=self.action_type_var,
            values=ACTION_TYPES,
            state="readonly",
            width=15,
        )
        combo_type.pack(side="right")
        combo_type.bind("<<ComboboxSelected>>", self._on_action_type_change)

        # Ligne 1 bis (conditionnelle) : Durée d'appui prolongé
        self.row_hold = tk.Frame(self.card_timing, bg=THEME["card"])
        tk.Label(
            self.row_hold,
            text="Durée du maintien (ms)",
            bg=THEME["card"],
            fg=THEME["muted"],
            font=(self.font_family, 9),
        ).pack(side="left")

        self.hold_duration_var = tk.StringVar(value="500")
        self.entry_hold = self._create_entry(self.row_hold, self.hold_duration_var, width=8)
        self.entry_hold.pack(side="right", ipady=3)

        # Ligne 2 : Latence entre chaque clic / cycle
        self.row_latency = tk.Frame(self.card_timing, bg=THEME["card"])
        self.row_latency.pack(fill="x")

        self.lbl_latency = tk.Label(
            self.row_latency,
            text="Latence entre chaque clic",
            bg=THEME["card"],
            fg=THEME["text"],
            font=(self.font_family, 10),
        )
        self.lbl_latency.pack(side="left")

        lat_controls = tk.Frame(self.row_latency, bg=THEME["card"])
        lat_controls.pack(side="right")

        self.latency_var = tk.StringVar(value="100")
        self.entry_latency = self._create_entry(lat_controls, self.latency_var, width=7)
        self.entry_latency.pack(side="left", padx=(0, 6), ipady=3)

        self.latency_unit_var = tk.StringVar(value="ms")
        self.combo_lat_unit = ttk.Combobox(
            lat_controls,
            textvariable=self.latency_unit_var,
            values=["ms", "s"],
            state="readonly",
            width=4,
        )
        self.combo_lat_unit.pack(side="right")

    # --- Interactions UI ---
    def _on_action_type_change(self, _event=None):
        atype = self.action_type_var.get()

        if atype == "Appui prolongé":
            self.row_hold.pack(fill="x", pady=(0, 10), before=self.row_latency)
        else:
            self.row_hold.pack_forget()

        if atype == "Rester appuyé":
            self.entry_latency.config(state="disabled")
            self.combo_lat_unit.config(state="disabled")
        else:
            self.entry_latency.config(state="normal")
            self.combo_lat_unit.config(state="readonly")

    def _switch_mode(self, new_mode: str):
        if self.running:
            return
        self.mode.set(new_mode)
        if new_mode == "mouse":
            self.btn_mode_mouse.configure(bg=THEME["accent"], fg="#ffffff")
            self.btn_mode_key.configure(bg=THEME["card"], fg=THEME["muted"])
            self.card_keyboard.pack_forget()
            self.card_mouse.pack(fill="x", pady=6)
            self.lbl_action_type.config(text="Type de clic")
            self.lbl_latency.config(text="Latence entre chaque clic")
            self.counter_label.config(text=f"Clics : {self.action_count}")
        else:
            self.btn_mode_key.configure(bg=THEME["accent"], fg="#ffffff")
            self.btn_mode_mouse.configure(bg=THEME["card"], fg=THEME["muted"])
            self.card_mouse.pack_forget()
            self.card_keyboard.pack(fill="x", pady=6)
            self.lbl_action_type.config(text="Type d'appui")
            self.lbl_latency.config(text="Latence entre chaque cycle")
            self.counter_label.config(text=f"Cycles : {self.action_count}")

    def _toggle_pos_inputs(self):
        is_fixed = self.pos_mode.get() == "fixed"
        state = "normal" if is_fixed else "disabled"
        self.entry_x.config(state=state)
        self.entry_y.config(state=state)
        self.btn_pick.set_state(is_fixed)

    def _start_pick_location(self):
        if self.pos_mode.get() != "fixed":
            return
        self.btn_pick.config(text="Clique...")

        def on_pick(x, y, _button, pressed):
            if pressed:
                self.root.after(0, lambda: self._finish_pick_location(int(x), int(y)))
                return False

        MouseListener(on_click=on_pick).start()

    def _finish_pick_location(self, x: int, y: int):
        self.x_var.set(str(x))
        self.y_var.set(str(y))
        self.btn_pick.config(text="Cibler")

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
        self.btn_hotkey.config(text="Appuie...")

    def _on_key_press(self, key):
        if self.listening_hotkey:
            self.hotkey = key
            self.listening_hotkey = False
            self.root.after(0, self._update_hotkey_ui)
            return
        if key == self.hotkey:
            self.root.after(0, self.toggle_running)

    def _update_hotkey_ui(self):
        self.btn_hotkey.config(text="Touche")
        action = "Arrêter" if self.running else "Démarrer"
        self.btn_toggle.config(text=f"{action} ({self._get_key_name(self.hotkey)})")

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
            if self.pos_mode.get() == "fixed":
                try:
                    config["pos"] = (int(self.x_var.get()), int(self.y_var.get()))
                except ValueError:
                    messagebox.showerror("Erreur", "Les coordonnées X et Y doivent être des nombres entiers.")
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
        label_prefix = "Clics" if current_mode == "mouse" else "Cycles"
        self.counter_label.config(text=f"{label_prefix} : 0")
        self.status_label.config(text="● Actif", fg=THEME["success"])
        self.btn_toggle.config(text=f"Arrêter ({self._get_key_name(self.hotkey)})")
        self.btn_toggle.set_colors(THEME["danger"], "#dc2626")

        threading.Thread(target=self._worker_loop, args=(config,), daemon=True).start()

    def stop_running(self):
        self.running = False
        self.status_label.config(text="● Prêt", fg=THEME["muted"])
        self.btn_toggle.config(text=f"Démarrer ({self._get_key_name(self.hotkey)})")
        self.btn_toggle.set_colors(THEME["success"], "#059669")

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
            # --- Cas 1 : Maintien continu jusqu'à l'arrêt ---
            if atype == "Rester appuyé":
                if cfg["mode"] == "mouse":
                    if cfg["pos"] is not None:
                        self.mouse.position = cfg["pos"]
                    self.mouse.press(button)
                    mouse_pressed = True
                    self.root.after(0, lambda: self.counter_label.config(text="Bouton maintenu"))
                else:
                    for k in cfg["keys"]:
                        self.keyboard.press(k)
                        pressed_keys.append(k)
                    self.root.after(0, lambda: self.counter_label.config(text="Touches maintenues"))

                while self.running:
                    time.sleep(0.03)
                return

            # --- Cas 2 : Répétition avec latence ---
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
                        self.root.after(
                            0,
                            lambda c=self.action_count: self.counter_label.config(text=f"Clics : {c}"),
                        )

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
                    self.root.after(
                        0,
                        lambda c=self.action_count: self.counter_label.config(text=f"Cycles : {c}"),
                    )

                self._interruptible_sleep(cfg["latency"])

        finally:
            # Sécurité : relâche toujours la souris et les touches à l'arrêt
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
