"""
☕ Coffee Machine GUI
A polished tkinter re-imagining of the classic console coffee machine script.

Run with:  python coffee_machine_gui.py
(Requires only the standard library - tkinter ships with Python.)
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

# ----------------------------------------------------------------------------
# TODO 2 (kept from your original script): Recipes + machine resources
# ----------------------------------------------------------------------------
RECIPES = {
    "espresso":   {"price": 1.2, "water": 100, "milk": 50,  "coffee": 20},
    "latte":      {"price": 1.8, "water": 180, "milk": 120, "coffee": 50},
    "cappuccino": {"price": 2.4, "water": 240, "milk": 180, "coffee": 90},
}

resources = {
    "money": 0.0,
    "water": 300,
    "milk": 200,
    "coffee": 100,
}

COFFEE_EMOJI = {"espresso": "☕", "latte": "🥛", "cappuccino": "🍮"}

# ----------------------------------------------------------------------------
# Color palette - warm coffee-shop theme
# ----------------------------------------------------------------------------
BG_DARK = "#2b1d14"      # espresso brown (background)
BG_PANEL = "#3d2b1f"     # panel brown
CREAM = "#f5e6d3"        # cream text
ACCENT = "#c68b59"       # latte accent
ACCENT_LIGHT = "#e0b98d"
GOOD = "#7fb069"
BAD = "#d9534f"
GOLD = "#d4af37"


class CoffeeMachineApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("☕Umair's Coffee Maker ")
        self.geometry("880x640")
        self.configure(bg=BG_DARK)
        self.resizable(False, False)

        self._build_style()
        self._build_header()
        self._build_body()
        self._build_footer()

        self._log("Welcome! The machine is warmed up and ready. Pick a drink below.")

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(
            "Coffee.TButton",
            font=("Georgia", 14, "bold"),
            foreground=CREAM,
            background=ACCENT,
            borderwidth=0,
            padding=14,
        )
        style.map(
            "Coffee.TButton",
            background=[("active", ACCENT_LIGHT), ("pressed", GOLD)],
            foreground=[("active", BG_DARK)],
        )

        style.configure(
            "Ghost.TButton",
            font=("Georgia", 11, "bold"),
            foreground=CREAM,
            background=BG_PANEL,
            borderwidth=1,
            padding=10,
        )
        style.map("Ghost.TButton", background=[("active", "#5a4030")])

        style.configure(
            "Resource.Horizontal.TProgressbar",
            troughcolor=BG_DARK,
            background=ACCENT,
            bordercolor=BG_DARK,
            lightcolor=ACCENT,
            darkcolor=ACCENT,
        )

    def _build_header(self):
        header = tk.Frame(self, bg=BG_DARK)
        header.pack(fill="x", pady=(18, 6))

        tk.Label(
            header, text="☕Umair's Coffee Maker", font=("Georgia", 26, "bold"),
            fg=GOLD, bg=BG_DARK,
        ).pack()
        tk.Label(
            header, text="Fresh coffee, freshly coded", font=("Georgia", 11, "italic"),
            fg=ACCENT_LIGHT, bg=BG_DARK,
        ).pack()

    def _build_body(self):
        body = tk.Frame(self, bg=BG_DARK)
        body.pack(fill="both", expand=True, padx=24, pady=10)

        # ---- Left: machine graphic + resource bars ----
        left = tk.Frame(body, bg=BG_PANEL, bd=0)
        left.pack(side="left", fill="both", expand=True, padx=(0, 12), pady=4)

        self.canvas = tk.Canvas(left, width=320, height=260, bg=BG_PANEL, highlightthickness=0)
        self.canvas.pack(pady=(20, 10))
        self._draw_machine()

        res_frame = tk.Frame(left, bg=BG_PANEL)
        res_frame.pack(fill="x", padx=24, pady=(0, 20))

        tk.Label(
            res_frame, text="MACHINE RESOURCES", font=("Georgia", 12, "bold"),
            fg=GOLD, bg=BG_PANEL,
        ).pack(anchor="w", pady=(0, 8))

        self.bars = {}
        self.bar_labels = {}
        for key, maxval, icon in [
            ("water", 300, "💧 Water"),
            ("milk", 200, "🥛 Milk"),
            ("coffee", 100, "☕ Coffee grounds"),
        ]:
            row = tk.Frame(res_frame, bg=BG_PANEL)
            row.pack(fill="x", pady=6)
            lbl = tk.Label(row, text=icon, font=("Georgia", 10), fg=CREAM, bg=BG_PANEL, width=16, anchor="w")
            lbl.pack(side="left")
            bar = ttk.Progressbar(
                row, style="Resource.Horizontal.TProgressbar",
                maximum=maxval, length=140,
            )
            bar.pack(side="left", padx=6)
            val_lbl = tk.Label(row, text="", font=("Georgia", 10, "bold"), fg=ACCENT_LIGHT, bg=BG_PANEL, width=10)
            val_lbl.pack(side="left")
            self.bars[key] = bar
            self.bar_labels[key] = val_lbl

        money_row = tk.Frame(res_frame, bg=BG_PANEL)
        money_row.pack(fill="x", pady=(14, 0))
        tk.Label(money_row, text="💰 Till", font=("Georgia", 12, "bold"), fg=GOLD, bg=BG_PANEL).pack(side="left")
        self.money_label = tk.Label(money_row, text="$0.00", font=("Georgia", 14, "bold"), fg=GOLD, bg=BG_PANEL)
        self.money_label.pack(side="right")

        self._refresh_resources()

        # ---- Right: order buttons + log ----
        right = tk.Frame(body, bg=BG_DARK)
        right.pack(side="right", fill="both", expand=True, padx=(12, 0), pady=4)

        tk.Label(
            right, text="CHOOSE YOUR DRINK", font=("Georgia", 12, "bold"),
            fg=GOLD, bg=BG_DARK,
        ).pack(anchor="w", pady=(0, 8))

        btn_frame = tk.Frame(right, bg=BG_DARK)
        btn_frame.pack(fill="x")
        for coffee, info in RECIPES.items():
            text = f"{COFFEE_EMOJI[coffee]}  {coffee.capitalize()}   —   ${info['price']:.2f}"
            ttk.Button(
                btn_frame, text=text, style="Coffee.TButton",
                command=lambda c=coffee: self.order(c),
            ).pack(fill="x", pady=6)

        util_frame = tk.Frame(right, bg=BG_DARK)
        util_frame.pack(fill="x", pady=(14, 6))
        ttk.Button(util_frame, text="📋 Report", style="Ghost.TButton",
                   command=self.show_report).pack(side="left", expand=True, fill="x", padx=(0, 5))
        ttk.Button(util_frame, text="🔧 Refill Machine", style="Ghost.TButton",
                   command=self.refill).pack(side="left", expand=True, fill="x", padx=(5, 0))

        tk.Label(
            right, text="ACTIVITY LOG", font=("Georgia", 12, "bold"),
            fg=GOLD, bg=BG_DARK,
        ).pack(anchor="w", pady=(16, 6))

        log_frame = tk.Frame(right, bg=BG_PANEL)
        log_frame.pack(fill="both", expand=True)
        self.log_text = tk.Text(
            log_frame, bg=BG_PANEL, fg=CREAM, font=("Consolas", 10),
            wrap="word", bd=0, padx=10, pady=10, state="disabled", height=10,
        )
        self.log_text.pack(fill="both", expand=True)

    def _build_footer(self):
        footer = tk.Frame(self, bg=BG_DARK)
        footer.pack(fill="x", pady=(0, 14))
        ttk.Button(
            footer, text="⏻  Power Off", style="Ghost.TButton", command=self._power_off
        ).pack()

    def _draw_machine(self):
        c = self.canvas
        c.create_rectangle(80, 40, 240, 220, fill="#4a3626", outline=ACCENT, width=3)
        c.create_rectangle(95, 55, 225, 100, fill="#2b1d14", outline=ACCENT_LIGHT, width=2)
        c.create_text(160, 77, text="BREW BOT 3000", fill=GOLD, font=("Consolas", 9, "bold"))
        c.create_oval(140, 115, 180, 155, fill="#1a120b", outline=ACCENT_LIGHT, width=2)
        c.create_rectangle(150, 155, 170, 175, fill="#1a120b", outline=ACCENT_LIGHT)
        c.create_rectangle(120, 190, 200, 210, fill="#e8d5b5", outline="#8a5a35", width=2)
        c.create_text(160, 200, text="cup", fill="#5a3a1f", font=("Georgia", 8))
        c.create_oval(95, 45, 105, 55, fill=GOOD, outline="")
        c.create_oval(110, 45, 120, 55, fill=GOLD, outline="")

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _log(self, message, kind="info"):
        color = {"info": CREAM, "good": GOOD, "bad": BAD, "gold": GOLD}.get(kind, CREAM)
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message + "\n")
        start = self.log_text.index("end-2l")
        end = self.log_text.index("end-1l")
        tag = f"tag_{self.log_text.index('end')}"
        self.log_text.tag_add(tag, start, end)
        self.log_text.tag_config(tag, foreground=color)
        self.log_text.configure(state="disabled")
        self.log_text.see("end")

    def _refresh_resources(self):
        for key in ("water", "milk", "coffee"):
            self.bars[key]["value"] = resources[key]
            unit = "ml" if key != "coffee" else "g"
            self.bar_labels[key].config(text=f"{resources[key]} {unit}")
        self.money_label.config(text=f"${resources['money']:.2f}")

    # ------------------------------------------------------------------
    # TODO 1 (kept from your original script): ordering flow
    # ------------------------------------------------------------------
    def order(self, coffee):
        recipe = RECIPES[coffee]

        # Check resources BEFORE asking for money, so we don't take payment
        # for a drink the machine can't actually make.
        missing = []
        if recipe["water"] > resources["water"]:
            missing.append("water")
        if recipe["milk"] > resources["milk"]:
            missing.append("milk")
        if recipe["coffee"] > resources["coffee"]:
            missing.append("coffee")
        if missing:
            self._log(f"❌ Not enough {', '.join(missing)} to make {coffee}.", "bad")
            messagebox.showwarning("Out of stock", f"Sorry, the machine is low on: {', '.join(missing)}.")
            return

        paid = simpledialog.askfloat(
            "Insert money",
            f"{coffee.capitalize()} costs ${recipe['price']:.2f}\nHow much are you inserting?",
            minvalue=0.0,
            parent=self,
        )
        if paid is None:
            self._log("Order cancelled.", "info")
            return

        if paid < recipe["price"]:
            self._log(f"❌ Not enough money for {coffee}. Refunding ${paid:.2f}.", "bad")
            messagebox.showinfo("Insufficient funds", f"That's not enough for a {coffee}. Here's your ${paid:.2f} back.")
            return

        change = round(paid - recipe["price"], 2)

        # Deduct resources
        resources["water"] -= recipe["water"]
        resources["milk"] -= recipe["milk"]
        resources["coffee"] -= recipe["coffee"]
        resources["money"] += recipe["price"]

        self._refresh_resources()
        self._log(f"✅ Here's your {coffee} {COFFEE_EMOJI[coffee]} — enjoy!", "good")
        if change > 0:
            self._log(f"💵 Here's ${change:.2f} in change.", "gold")

    def show_report(self):
        lines = [
            f"💰 Money:  ${resources['money']:.2f}",
            f"💧 Water:  {resources['water']} ml",
            f"🥛 Milk:   {resources['milk']} ml",
            f"☕ Coffee: {resources['coffee']} g",
        ]
        self._log("── Machine Report ──", "gold")
        for line in lines:
            self._log(line, "info")
        messagebox.showinfo("Machine Report", "\n".join(lines))

    def refill(self):
        if not messagebox.askyesno("Refill", "Top up water, milk, and coffee to full? (Till is untouched.)"):
            return
        resources["water"] = 300
        resources["milk"] = 200
        resources["coffee"] = 100
        self._refresh_resources()
        self._log("🔧 Machine refilled: water, milk, and coffee are topped up.", "gold")

    def _power_off(self):
        if messagebox.askyesno("Power off", "Shut down the Brew Bot 3000?"):
            self.destroy()


if __name__ == "__main__":
    app = CoffeeMachineApp()
    app.mainloop()