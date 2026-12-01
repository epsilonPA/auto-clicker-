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
    "bg": "#121316",          # Fond principal très sombre
    "card": "#1c1e24",        # Fond des blocs
    "input": "#262932",       # Fond des champs de saisie
    "border": "#2e323d",      # Bordures fines
    "text": "#f4f4f5",        # Texte principal
    "muted": "#9ca3af",       # Texte secondaire
    "accent": "#3b82f6",      # Bleu principal
    "accent_hover": "#2563eb",
    "success": "#10b981",     # Vert (Démarrer)
    "danger": "#ef4444",      # Rouge (Arrêter)
}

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
    """Bouton épuré compatible macOS et Windows (respecte toujours les couleurs)."""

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
        self.bind("<Enter>", lambda e: self._set_bg(self.hover_bg))
        self.bind("<Leave>", lambda e: self._set_bg(self.default_bg))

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

        # Police adaptée à l'OS (macOS vs Windows)
        self.font_family = "SF Pro Display" if platform.system() == "Darwin" else "Segoe UI"

        self.mouse = MouseController()
        self.keyboard = KeyController()
        self.running = False
        self.action_count = 0
        self.hotkey = Key.f6
        self.listening_hotkey = False
        self.mode = tk.StringVar(value="mouse")

        self._setup_ttk_styles()
        self._build_ui()

        self.key_listener = KeyListener(on_press=self._on_key_press)
        self.key_listener.daemon = True
        self.key_listener.start()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _setup_ttk_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground=THEME["input"], background=THEME["input"], foreground=THEME["text"])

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

    def _create_entry(self, parent, textvariable, width=7):
        return tk.Entry(
            parent,
            textvariable=textvariable,
            width=width,
            justify="center",
            bg=THEME["input"],
            fg=THEME["text"],
            insertbackground=THEME["text"],
            disabledbackground="#191b20",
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

        # --- En-tête minimaliste ---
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

        # --- Sélecteur de mode (Souris / Clavier) ---
        mode_bar = tk.Frame(
            container,
            bg=THEME["card"],
            highlightbackground=THEME["border"],
            highlightthickness=1,
            padx=4,
            pady=4,
        )
        mode_bar.pack(fill="x", pady=(0, 8))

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
            text="Clavier (Séquence)",
            command=lambda: self._switch_mode("keyboard"),
            bg=THEME["card"],
            fg=THEME["muted"],
            font=(self.font_family, 10, "bold"),
            pady=6,
        )
        self.btn_mode_key.pack(side="right", fill="x", expand=True, padx=(2, 0))

        # --- Carte 1 : Intervalle ---
        card_time = self._create_card(container)
        tk.Label(
            card_time,
            text="INTERVALLE DE RÉPÉTITION",
            bg=THEME["card"],
            fg=THEME["muted"],
            font=(self.font_family, 8, "bold"),
        ).pack(anchor="w", pady=(0, 8))

        grid_time = tk.Frame(card_time, bg=THEME["card"])
        grid_time.pack(fill="x")

        units = [("Heures", "0"), ("Minutes", "0"), ("Secondes", "0"), ("Ms", "150")]
        self.time_vars = []

        for idx, (label, default) in enumerate(units):
            col = tk.Frame(grid_time, bg=THEME["card"])
            col.grid(row=0, column=idx, padx=4, sticky="ew")
            grid_time.columnconfigure(idx, weight=1)

            tk.Label(
                col, text=label, bg=THEME["card"], fg=THEME["muted"], font=(self.font_family, 9)
            ).pack()
            var = tk.StringVar(value=default)
            self.time_vars.append(var)
            self._create_entry(col, var, width=7).pack(pady=(4, 0), ipady=4)

        # --- Conteneur dynamique (Souris OU Clavier) ---
        self.dynamic_area = tk.Frame(container, bg=THEME["bg"])
        self.dynamic_area.pack(fill="x")

        self._build_mouse_card()
        self._build_keyboard_card()
        self.card_keyboard.pack_forget()  # Masqué par défaut

        # --- Boutons d'action principaux ---
        actions = tk.Frame(container, bg=THEME["bg"])
        actions.pack(fill="x", pady=(14, 8))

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

        # --- Pied de page épuré ---
        footer = tk.Frame(container, bg=THEME["bg"])
        footer.pack(fill="x", pady=(4, 0))

        self.topmost_var = tk.BooleanVar(value=True)
        self.root.attributes("-topmost", True)
        tk.Checkbutton(
            footer,
            text="Garder au premier plan",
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
            text="Exécutions : 0",
            bg=THEME["bg"],
            fg=THEME["muted"],
            font=(self.font_family, 9),
        )
        self.counter_label.pack(side="right")

    def _build_mouse_card(self):
        self.card_mouse = self._create_card(self.dynamic_area)
        tk.Label(
            self.card_mouse,
            text="PARAMÈTRES SOURIS",
            bg=THEME["card"],
            fg=THEME["muted"],
            font=(self.font_family, 8, "bold"),
        ).pack(anchor="w", pady=(0, 8))

        row1 = tk.Frame(self.card_mouse, bg=THEME["card"])
        row1.pack(fill="x", pady=3)
        tk.Label(row1, text="Bouton & Type", bg=THEME["card"], fg=THEME["text"], font=(self.font_family, 10)).pack(side="left")

        self.click_type_var = tk.StringVar(value="Simple")
        ttk.Combobox(row1, textvariable=self.click_type_var, values=["Simple", "Double"], state="readonly", width=9).pack(side="right", padx=(6, 0))

        self.button_var = tk.StringVar(value="Gauche")
        ttk.Combobox(row1, textvariable=self.button_var, values=["Gauche", "Droit", "Milieu"], state="readonly", width=9).pack(side="right")

        row2 = tk.Frame(self.card_mouse, bg=THEME["card"])
        row2.pack(fill="x", pady=(10, 0))

        self.pos_mode = tk.StringVar(value="current")
        tk.Radiobutton(
            row2, text="Curseur libre", variable=self.pos_mode, value="current",
            command=self._toggle_pos_inputs, bg=THEME["card"], fg=THEME["text"],
            selectcolor=THEME["input"], activebackground=THEME["card"], font=(self.font_family, 9)
        ).pack(side="left")

        tk.Radiobutton(
            row2, text="Fixe :", variable=self.pos_mode, value="fixed",
            command=self._toggle_pos_inputs, bg=THEME["card"], fg=THEME["text"],
            selectcolor=THEME["input"], activebackground=THEME["card"], font=(self.font_family, 9)
        ).pack(side="left", padx=(8, 4))

        self.x_var = tk.StringVar(value="0")
        self.y_var = tk.StringVar(value="0")
        self.entry_x = self._create_entry(row2, self.x_var, width=5)
        self.entry_x.config(state="disabled")
        self.entry_x.pack(side="left", padx=2, ipady=2)

        self.entry_y = self._create_entry(row2, self.y_var, width=5)
        self.entry_y.config(state="disabled")
        self.entry_y.pack(side="left", padx=2, ipady=2)

        self.btn_pick = FlatButton(
            row2, text="Cibler", command=self._start_pick_location,
            bg=THEME["input"], padx=8, pady=3, font=(self.font_family, 9)
        )
        self.btn_pick.set_state(False)
        self.btn_pick.pack(side="right")

    def _build_keyboard_card(self):
        self.card_keyboard = self._create_card(self.dynamic_area)
        tk.Label(
            self.card_keyboard,
            text="ENCHAÎNEMENT DE TOUCHES",
            bg=THEME["card"],
            fg=THEME["muted"],
            font=(self.font_family, 8, "bold"),
        ).pack(anchor="w", pady=(0, 6))

        self.seq_var = tk.StringVar(value="z, espace, e")
        entry_seq = self._create_entry(self.card_keyboard, self.seq_var, width=32)
        entry_seq.config(justify="left")
        entry_seq.pack(fill="x", ipady=5, pady=(0, 6))

        tk.Label(
            self.card_keyboard,
            text="Sépare par des virgules : a, b, espace, entree, tab, haut...",
            bg=THEME["card"],
            fg=THEME["muted"],
            font=(self.font_family, 8),
        ).pack(anchor="w", pady=(0, 8))

        row_delay = tk.Frame(self.card_keyboard, bg=THEME["card"])
        row_delay.pack(fill="x")
        tk.Label(
            row_delay,
            text="Pause entre chaque touche (ms) :",
            bg=THEME["card"],
            fg=THEME["text"],
            font=(self.font_family, 9),
        ).pack(side="left")

        self.key_delay_var = tk.StringVar(value="50")
        self._create_entry(row_delay, self.key_delay_var, width=6).pack(side="right", ipady=2)

    # --- Navigation & États ---
    def _switch_mode(self, new_mode: str):
        if self.running:
            return
        self.mode.set(new_mode)
        if new_mode == "mouse":
            self.btn_mode_mouse.configure(bg=THEME["accent"], fg="#ffffff")
            self.btn_mode_key.configure(bg=THEME["card"], fg=THEME["muted"])
            self.card_keyboard.pack_forget()
            self.card_mouse.pack(fill="x", pady=6)
        else:
            self.btn_mode_key.configure(bg=THEME["accent"], fg="#ffffff")
            self.btn_mode_mouse.configure(bg=THEME["card"], fg=THEME["muted"])
            self.card_mouse.pack_forget()
            self.card_keyboard.pack(fill="x", pady=6)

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
                # Si l'utilisateur écrit un mot sans virgules (ex: "abc"), tape chaque lettre
                for ch in token:
                    parsed.append(ch)
        return parsed

    def _get_interval_seconds(self) -> float:
        try:
            h, m, s, ms = [max(0, float(v.get() or 0)) for v in self.time_vars]
            return max(0.005, h * 3600 + m * 60 + s + (ms / 1000.0))
        except ValueError:
            messagebox.showerror("Erreur", "L'intervalle doit contenir uniquement des nombres.")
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
        interval = self._get_interval_seconds()
        if interval < 0:
            return

        current_mode = self.mode.get()
        config = {"mode": current_mode, "interval": interval}

        if current_mode == "mouse":
            mapping = {"Gauche": Button.left, "Droit": Button.right, "Milieu": Button.middle}
            config["button"] = mapping.get(self.button_var.get(), Button.left)
            config["clicks"] = 2 if self.click_type_var.get() == "Double" else 1
            if self.pos_mode.get() == "fixed":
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
                config["key_delay"] = max(0, float(self.key_delay_var.get() or 0)) / 1000.0
            except ValueError:
                messagebox.showerror("Erreur", "La pause entre les touches doit être un nombre.")
                return
            config["keys"] = keys

        self.running = True
        self.action_count = 0
        self.counter_label.config(text="Exécutions : 0")
        self.status_label.config(text="● Actif", fg=THEME["success"])
        self.btn_toggle.config(text=f"Arrêter ({self._get_key_name(self.hotkey)})")
        self.btn_toggle.set_colors(THEME["danger"], "#dc2626")

        threading.Thread(target=self._worker_loop, args=(config,), daemon=True).start()

    def stop_running(self):
        self.running = False
        self.status_label.config(text="● Prêt", fg=THEME["muted"])
        self.btn_toggle.config(text=f"Démarrer ({self._get_key_name(self.hotkey)})")
        self.btn_toggle.set_colors(THEME["success"], "#059669")

    def _worker_loop(self, cfg: dict):
        while self.running:
            if cfg["mode"] == "mouse":
                if cfg["pos"] is not None:
                    self.mouse.position = cfg["pos"]
                self.mouse.click(cfg["button"], cfg["clicks"])
            else:
                for k in cfg["keys"]:
                    if not self.running:
                        break
                    self.keyboard.press(k)
                    self.keyboard.release(k)
                    if cfg["key_delay"] > 0:
                        time.sleep(cfg["key_delay"])

            self.action_count += 1
            if self.action_count % 5 == 0 or cfg["interval"] >= 0.05:
                self.root.after(
                    0,
                    lambda c=self.action_count: self.counter_label.config(text=f"Exécutions : {c}"),
                )
            time.sleep(cfg["interval"])

    def _on_close(self):
        self.running = False
        self.key_listener.stop()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = AutoClickerApp(root)
    root.mainloop()
