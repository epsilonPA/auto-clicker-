import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk
from pynput.keyboard import Key, KeyCode, Listener as KeyListener
from pynput.mouse import Button, Controller as MouseController, Listener as MouseListener


class AutoClickerApp:

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("AutoClicker Pro")
        self.root.geometry("420x470")
        self.root.resizable(False, False)

        # Contrôleur souris & état
        self.mouse = MouseController()
        self.running = False
        self.click_count = 0
        self.hotkey = Key.f6
        self.listening_hotkey = False

        # Palette de couleurs (thème sombre moderne)
        self.bg_color = "#1e1e2e"
        self.card_color = "#2a2a3c"
        self.fg_color = "#cdd6f4"
        self.accent_color = "#89b4fa"
        self.green_color = "#a6e3a1"
        self.red_color = "#f38ba8"

        self.root.configure(bg=self.bg_color)
        self._setup_styles()
        self._build_ui()

        # Écouteur clavier global en arrière-plan
        self.key_listener = KeyListener(on_press=self._on_key_press)
        self.key_listener.daemon = True
        self.key_listener.start()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=self.bg_color)
        style.configure(
            "Card.TFrame", background=self.card_color, relief="flat"
        )
        style.configure(
            "TLabel",
            background=self.card_color,
            foreground=self.fg_color,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Title.TLabel",
            background=self.bg_color,
            foreground=self.fg_color,
            font=("Segoe UI", 14, "bold"),
        )
        style.configure(
            "Section.TLabel",
            background=self.card_color,
            foreground=self.accent_color,
            font=("Segoe UI", 10, "bold"),
        )
        style.configure(
            "TRadiobutton",
            background=self.card_color,
            foreground=self.fg_color,
            font=("Segoe UI", 10),
        )
        style.configure(
            "TCheckbutton",
            background=self.bg_color,
            foreground=self.fg_color,
            font=("Segoe UI", 9),
        )
        style.configure("TCombobox", font=("Segoe UI", 10))

    def _build_ui(self):
        # --- En-tête & Statut ---
        header = ttk.Frame(self.root, style="TFrame")
        header.pack(fill="x", padx=20, pady=(15, 10))

        ttk.Label(header, text="AutoClicker", style="Title.TLabel").pack(
            side="left"
        )

        self.status_label = tk.Label(
            header,
            text="● ARRÊTÉ",
            bg=self.bg_color,
            fg=self.red_color,
            font=("Segoe UI", 10, "bold"),
        )
        self.status_label.pack(side="right")

        # --- Carte 1 : Intervalle de clic ---
        card_interval = ttk.Frame(self.root, style="Card.TFrame", padding=12)
        card_interval.pack(fill="x", padx=20, pady=6)

        ttk.Label(
            card_interval, text="Intervalle entre les clics", style="Section.TLabel"
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))

        labels = ["Heures", "Minutes", "Secondes", "Millisecondes"]
        defaults = ["0", "0", "0", "100"]
        self.time_vars = []

        for idx, (text, default) in enumerate(zip(labels, defaults)):
            ttk.Label(card_interval, text=text).grid(row=1, column=idx, padx=5)
            var = tk.StringVar(value=default)
            self.time_vars.append(var)
            entry = tk.Entry(
                card_interval,
                textvariable=var,
                width=8,
                justify="center",
                bg="#181825",
                fg=self.fg_color,
                insertbackground=self.fg_color,
                relief="flat",
                font=("Segoe UI", 10),
            )
            entry.grid(row=2, column=idx, padx=5, pady=4, ipady=3)

        # --- Carte 2 : Options de clic ---
        card_options = ttk.Frame(self.root, style="Card.TFrame", padding=12)
        card_options.pack(fill="x", padx=20, pady=6)

        ttk.Label(
            card_options, text="Options de clic", style="Section.TLabel"
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

        ttk.Label(card_options, text="Bouton de la souris :").grid(
            row=1, column=0, sticky="w", pady=4
        )
        self.button_var = tk.StringVar(value="Gauche")
        combo_btn = ttk.Combobox(
            card_options,
            textvariable=self.button_var,
            values=["Gauche", "Droit", "Milieu"],
            state="readonly",
            width=15,
        )
        combo_btn.grid(row=1, column=1, sticky="e", padx=(20, 0), pady=4)

        ttk.Label(card_options, text="Type de clic :").grid(
            row=2, column=0, sticky="w", pady=4
        )
        self.click_type_var = tk.StringVar(value="Simple")
        combo_type = ttk.Combobox(
            card_options,
            textvariable=self.click_type_var,
            values=["Simple", "Double"],
            state="readonly",
            width=15,
        )
        combo_type.grid(row=2, column=1, sticky="e", padx=(20, 0), pady=4)

        # --- Carte 3 : Position du curseur ---
        card_pos = ttk.Frame(self.root, style="Card.TFrame", padding=12)
        card_pos.pack(fill="x", padx=20, pady=6)

        ttk.Label(
            card_pos, text="Position du curseur", style="Section.TLabel"
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 6))

        self.pos_mode = tk.StringVar(value="current")
        ttk.Radiobutton(
            card_pos,
            text="Position actuelle",
            variable=self.pos_mode,
            value="current",
            command=self._toggle_pos_inputs,
        ).grid(row=1, column=0, columnspan=2, sticky="w")

        ttk.Radiobutton(
            card_pos,
            text="Position fixe :",
            variable=self.pos_mode,
            value="fixed",
            command=self._toggle_pos_inputs,
        ).grid(row=2, column=0, sticky="w", pady=(4, 0))

        self.x_var = tk.StringVar(value="0")
        self.y_var = tk.StringVar(value="0")

        pos_inputs = ttk.Frame(card_pos, style="Card.TFrame")
        pos_inputs.grid(row=2, column=1, columnspan=3, sticky="e", pady=(4, 0))

        ttk.Label(pos_inputs, text="X:").pack(side="left", padx=(5, 2))
        self.entry_x = tk.Entry(
            pos_inputs,
            textvariable=self.x_var,
            width=6,
            state="disabled",
            bg="#181825",
            fg=self.fg_color,
            disabledbackground="#232334",
            relief="flat",
        )
        self.entry_x.pack(side="left")

        ttk.Label(pos_inputs, text="Y:").pack(side="left", padx=(8, 2))
        self.entry_y = tk.Entry(
            pos_inputs,
            textvariable=self.y_var,
            width=6,
            state="disabled",
            bg="#181825",
            fg=self.fg_color,
            disabledbackground="#232334",
            relief="flat",
        )
        self.entry_y.pack(side="left")

        self.btn_pick = tk.Button(
            pos_inputs,
            text="Cibler",
            command=self._start_pick_location,
            state="disabled",
            bg="#45475a",
            fg=self.fg_color,
            relief="flat",
            padx=8,
            cursor="hand2",
        )
        self.btn_pick.pack(side="left", padx=(8, 0))

        # --- Contrôles & Compteur ---
        controls_frame = ttk.Frame(self.root, style="TFrame")
        controls_frame.pack(fill="x", padx=20, pady=(12, 5))

        self.btn_toggle = tk.Button(
            controls_frame,
            text=f"Démarrer ({self._get_key_name(self.hotkey)})",
            command=self.toggle_clicking,
            bg=self.green_color,
            fg="#11111b",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            pady=8,
            cursor="hand2",
        )
        self.btn_toggle.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self.btn_hotkey = tk.Button(
            controls_frame,
            text="Raccourci",
            command=self._listen_for_new_hotkey,
            bg="#45475a",
            fg=self.fg_color,
            font=("Segoe UI", 10),
            relief="flat",
            pady=8,
            padx=12,
            cursor="hand2",
        )
        self.btn_hotkey.pack(side="right")

        # --- Pied de page (Always on top + compteur) ---
        footer = ttk.Frame(self.root, style="TFrame")
        footer.pack(fill="x", padx=20, pady=(6, 10))

        self.topmost_var = tk.BooleanVar(value=True)
        self.root.attributes("-topmost", True)
        ttk.Checkbutton(
            footer,
            text="Toujours au premier plan",
            variable=self.topmost_var,
            command=lambda: self.root.attributes(
                "-topmost", self.topmost_var.get()
            ),
        ).pack(side="left")

        self.counter_label = tk.Label(
            footer,
            text="Clics : 0",
            bg=self.bg_color,
            fg="#a6adc8",
            font=("Segoe UI", 9),
        )
        self.counter_label.pack(side="right")

    # --- Logique de l'interface ---
    def _toggle_pos_inputs(self):
        state = "normal" if self.pos_mode.get() == "fixed" else "disabled"
        self.entry_x.config(state=state)
        self.entry_y.config(state=state)
        self.btn_pick.config(state=state)

    def _start_pick_location(self):
        self.btn_pick.config(text="Cliquez...")

        def on_pick(x, y, button, pressed):
            if pressed:
                self.root.after(0, lambda: self._finish_pick_location(int(x), int(y)))
                return False  # Arrête l'écouteur après le premier clic

        listener = MouseListener(on_click=on_pick)
        listener.start()

    def _finish_pick_location(self, x: int, y: int):
        self.x_var.set(str(x))
        self.y_var.set(str(y))
        self.btn_pick.config(text="Cibler")

    def _get_interval_seconds(self) -> float:
        try:
            h, m, s, ms = [max(0, float(v.get() or 0)) for v in self.time_vars]
            total = h * 3600 + m * 60 + s + (ms / 1000.0)
            # Sécurité : minimum 1 ms (1000 clics/sec) pour éviter de bloquer l'OS
            return max(0.001, total)
        except ValueError:
            messagebox.showerror(
                "Erreur", "Veuillez entrer des valeurs numériques valides pour l'intervalle."
            )
            return -1

    def _get_mouse_button(self) -> Button:
        mapping = {
            "Gauche": Button.left,
            "Droit": Button.right,
            "Milieu": Button.middle,
        }
        return mapping.get(self.button_var.get(), Button.left)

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
        self.btn_hotkey.config(text="Appuyez sur une touche...")

    def _on_key_press(self, key):
        if self.listening_hotkey:
            self.hotkey = key
            self.listening_hotkey = False
            self.root.after(0, self._update_hotkey_ui)
            return

        if key == self.hotkey:
            self.root.after(0, self.toggle_clicking)

    def _update_hotkey_ui(self):
        key_name = self._get_key_name(self.hotkey)
        self.btn_hotkey.config(text="Raccourci")
        action = "Arrêter" if self.running else "Démarrer"
        self.btn_toggle.config(text=f"{action} ({key_name})")

    # --- Boucle de clic ---
    def toggle_clicking(self):
        if self.running:
            self.stop_clicking()
        else:
            self.start_clicking()

    def start_clicking(self):
        interval = self._get_interval_seconds()
        if interval < 0:
            return

        fixed_pos = None
        if self.pos_mode.get() == "fixed":
            try:
                fixed_pos = (int(self.x_var.get()), int(self.y_var.get()))
            except ValueError:
                messagebox.showerror(
                    "Erreur", "Les coordonnées X et Y doivent être des nombres entiers."
                )
                return

        self.running = True
        self.click_count = 0
        self.counter_label.config(text="Clics : 0")

        key_name = self._get_key_name(self.hotkey)
        self.status_label.config(text="● EN COURS", fg=self.green_color)
        self.btn_toggle.config(
            text=f"Arrêter ({key_name})", bg=self.red_color
        )

        button = self._get_mouse_button()
        clicks_per_action = 2 if self.click_type_var.get() == "Double" else 1

        thread = threading.Thread(
            target=self._click_loop,
            args=(interval, button, clicks_per_action, fixed_pos),
            daemon=True,
        )
        thread.start()

    def stop_clicking(self):
        self.running = False
        key_name = self._get_key_name(self.hotkey)
        self.status_label.config(text="● ARRÊTÉ", fg=self.red_color)
        self.btn_toggle.config(
            text=f"Démarrer ({key_name})", bg=self.green_color
        )

    def _click_loop(self, interval: float, button: Button, count: int, fixed_pos):
        while self.running:
            if fixed_pos is not None:
                self.mouse.position = fixed_pos
            self.mouse.click(button, count)

            self.click_count += 1
            if self.click_count % 5 == 0 or interval >= 0.05:
                self.root.after(
                    0,
                    lambda c=self.click_count: self.counter_label.config(
                        text=f"Clics : {c}"
                    ),
                )
            time.sleep(interval)

    def _on_close(self):
        self.running = False
        self.key_listener.stop()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = AutoClickerApp(root)
    root.mainloop()
