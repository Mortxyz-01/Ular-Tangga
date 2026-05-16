import tkinter as tk
import random

# =============================================================================
#  KONFIGURASI BOARD
# =============================================================================
BOARDS = {
    "Classic": {
        "snakes":  {16: 6, 47: 26, 49: 11, 56: 53, 62: 19, 87: 24, 93: 73, 99: 78},
        "ladders": {4: 14, 9: 31, 20: 38, 28: 84, 40: 59, 51: 67, 63: 81, 71: 91},
        "cell_a": "#F0D9B5", "cell_b": "#B58863",
        "snake_col": "#CC2200", "ladder_col": "#226600",
        "bg": "#8B6914", "text": "#111111",
    },
    "Cartoon": {
        "snakes":  {18: 6, 35: 20, 42: 7, 54: 32, 68: 45, 73: 14, 85: 55, 94: 70},
        "ladders": {3: 22, 8: 30, 32: 48, 44: 66, 52: 74, 65: 89},
        "cell_a": "#FFE4F0", "cell_b": "#FF99CC",
        "snake_col": "#AA0055", "ladder_col": "#FF6600",
        "bg": "#FF66AA", "text": "#330022",
    },
    "Neon": {
        "snakes":  {13: 2, 45: 23, 58: 38, 67: 47, 76: 55, 88: 64, 97: 60},
        "ladders": {5: 25, 16: 48, 21: 43, 34: 68, 41: 79, 53: 83, 61: 97},
        "cell_a": "#0A0A2A", "cell_b": "#1A1A4A",
        "snake_col": "#00FF44", "ladder_col": "#FF00FF",
        "bg": "#050518", "text": "#00FFFF",
    },
}

PION_COLORS = ["#FF3333", "#3399FF", "#33CC55"]
CELL        = 52
PAD         = 6
RADIUS      = 11
OFFSETS     = [(0, 0), (-8, -8), (8, -8)]

BOT_DELAY   = 1000   # ms bot "berpikir" sebelum roll

# Mode game
MODE_PVP    = "pvp"
MODE_PVB    = "pvb"   # player vs bot


class SnakeLadderGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Ular Tangga")
        self.root.resizable(False, False)

        self.num_players  = tk.IntVar(value=2)
        self.board_choice = tk.StringVar(value="Classic")
        self.game_mode    = tk.StringVar(value=MODE_PVP)

        self.players      = []
        self.bot_indices  = set()   # index pemain yang merupakan bot
        self.current_idx  = 0
        self.pions        = []
        self.n            = 0
        self.canvas       = None
        self.labels       = []      # nama label tiap pemain ["Player 1", "BOT", ...]

        self.show_menu()

    # =========================================================================
    #  MENU
    # =========================================================================
    def show_menu(self):
        for w in self.root.winfo_children():
            w.destroy()
        self.root.geometry("440x560")
        self.root.configure(bg="#1A1A2E")

        f = tk.Frame(self.root, bg="#1A1A2E", padx=30, pady=20)
        f.pack(expand=True)

        tk.Label(f, text="Ular Tangga", font=("Helvetica", 26, "bold"),
                 fg="#E0E0FF", bg="#1A1A2E").pack(pady=(0, 16))

        # --- Mode game ---
        c_mode = tk.Frame(f, bg="#2A2A4E", padx=12, pady=10)
        c_mode.pack(fill=tk.X, pady=5)
        tk.Label(c_mode, text="Mode Permainan", font=("Helvetica", 12, "bold"),
                 fg="#CCCCFF", bg="#2A2A4E").pack(anchor="w")
        mf = tk.Frame(c_mode, bg="#2A2A4E")
        mf.pack(anchor="w")
        tk.Radiobutton(mf, text="Player vs Player", variable=self.game_mode,
                       value=MODE_PVP, font=("Helvetica", 11),
                       fg="#FFFFFF", bg="#2A2A4E", selectcolor="#444488",
                       activebackground="#2A2A4E",
                       command=self._on_mode_change).pack(side=tk.LEFT, padx=8)
        tk.Radiobutton(mf, text="Player vs Bot", variable=self.game_mode,
                       value=MODE_PVB, font=("Helvetica", 11),
                       fg="#FFD700", bg="#2A2A4E", selectcolor="#444488",
                       activebackground="#2A2A4E",
                       command=self._on_mode_change).pack(side=tk.LEFT, padx=8)

        # --- Jumlah pemain (hanya tampil di PvP) ---
        self.card_players = tk.Frame(f, bg="#2A2A4E", padx=12, pady=10)
        self.card_players.pack(fill=tk.X, pady=5)
        tk.Label(self.card_players, text="Jumlah Pemain",
                 font=("Helvetica", 12, "bold"),
                 fg="#CCCCFF", bg="#2A2A4E").pack(anchor="w")
        rf = tk.Frame(self.card_players, bg="#2A2A4E")
        rf.pack(anchor="w")
        for v in [2, 3]:
            tk.Radiobutton(rf, text=f"{v} Pemain", variable=self.num_players, value=v,
                           font=("Helvetica", 11), fg="#FFFFFF", bg="#2A2A4E",
                           selectcolor="#444488", activebackground="#2A2A4E").pack(side=tk.LEFT, padx=8)

        # --- Pilih board ---
        c_board = tk.Frame(f, bg="#2A2A4E", padx=12, pady=10)
        c_board.pack(fill=tk.X, pady=5)
        tk.Label(c_board, text="Pilih Papan", font=("Helvetica", 12, "bold"),
                 fg="#CCCCFF", bg="#2A2A4E").pack(anchor="w")
        bf = tk.Frame(c_board, bg="#2A2A4E")
        bf.pack(anchor="w")
        for name in BOARDS:
            tk.Radiobutton(bf, text=name, variable=self.board_choice, value=name,
                           font=("Helvetica", 11), fg="#FFFFFF", bg="#2A2A4E",
                           selectcolor="#444488", activebackground="#2A2A4E").pack(side=tk.LEFT, padx=8)

        tk.Button(f, text="Mulai Game", font=("Helvetica", 14, "bold"),
                  bg="#5555FF", fg="white", relief=tk.FLAT,
                  padx=16, pady=8, cursor="hand2",
                  command=self.start_game).pack(pady=22)

        self._on_mode_change()

    def _on_mode_change(self):
        """Sembunyikan pilihan jumlah pemain saat mode PvB (selalu 1 player + 1 bot)."""
        mode = self.game_mode.get()
        if mode == MODE_PVB:
            self.card_players.pack_forget()
            self.num_players.set(2)  # 2 total: 1 player + 1 bot
        else:
            self.card_players.pack(fill=tk.X, pady=5, after=self.card_players.master.winfo_children()[1])

    # =========================================================================
    #  START GAME
    # =========================================================================
    def start_game(self):
        mode  = self.game_mode.get()
        board = self.board_choice.get()

        if mode == MODE_PVB:
            self.n           = 2
            self.bot_indices = {1}          # indeks 1 = bot
            self.labels      = ["Player", "BOT"]
        else:
            self.n           = self.num_players.get()
            self.bot_indices = set()
            self.labels      = [f"Player {i+1}" for i in range(self.n)]

        self.players     = [1] * self.n
        self.current_idx = 0
        self.pions       = []

        cfg = BOARDS[board]

        for w in self.root.winfo_children():
            w.destroy()

        W = CELL * 10 + PAD * 2
        self.root.geometry(f"{W + 4}x{W + 115}")
        self.root.configure(bg=cfg["bg"])

        # Info bar
        bar = tk.Frame(self.root, bg=cfg["bg"], pady=6)
        bar.pack(fill=tk.X)

        self.turn_lbl = tk.Label(bar, text="",
                                 font=("Helvetica", 11, "bold"),
                                 fg=PION_COLORS[0], bg=cfg["bg"])
        self.turn_lbl.pack(side=tk.LEFT, padx=10)

        self.dice_lbl = tk.Label(bar, text="Dadu: -",
                                 font=("Helvetica", 11, "bold"),
                                 fg=cfg["text"], bg=cfg["bg"])
        self.dice_lbl.pack(side=tk.LEFT, padx=10)

        tk.Button(bar, text="Menu", font=("Helvetica", 9),
                  bg="#444", fg="white", relief=tk.FLAT,
                  cursor="hand2", command=self.show_menu).pack(side=tk.RIGHT, padx=6)

        self.roll_btn = tk.Button(bar, text="Roll Dice",
                                  font=("Helvetica", 11, "bold"),
                                  bg="#5555FF", fg="white", relief=tk.FLAT,
                                  padx=8, pady=3, cursor="hand2",
                                  command=self.roll_dice)
        self.roll_btn.pack(side=tk.RIGHT, padx=6)

        # Canvas
        self.canvas = tk.Canvas(self.root, width=W, height=W,
                                highlightthickness=0, bg=cfg["bg"])
        self.canvas.pack()

        # Status bar
        self.status_var = tk.StringVar(value="Siap bermain!")
        tk.Label(self.root, textvariable=self.status_var,
                 font=("Helvetica", 9, "italic"),
                 fg=cfg["text"], bg=cfg["bg"]).pack(pady=2)

        self._draw_board(cfg)
        self._draw_connections(cfg)
        self._init_pions()
        self._update_turn_ui()

    # =========================================================================
    #  KOORDINAT
    # =========================================================================
    def _cell_rect(self, pos):
        row = (pos - 1) // 10
        col = (pos - 1) % 10
        if row % 2 == 1:
            col = 9 - col
        cr = 9 - row
        x1 = PAD + col * CELL
        y1 = PAD + cr  * CELL
        return x1, y1, x1 + CELL, y1 + CELL

    def _cell_center(self, pos, pidx=0):
        x1, y1, x2, y2 = self._cell_rect(pos)
        return (x1+x2)/2 + OFFSETS[pidx][0], (y1+y2)/2 + OFFSETS[pidx][1]

    # =========================================================================
    #  GAMBAR PAPAN
    # =========================================================================
    def _draw_board(self, cfg):
        snakes  = cfg["snakes"]
        ladders = cfg["ladders"]
        for pos in range(1, 101):
            x1, y1, x2, y2 = self._cell_rect(pos)
            row = (pos - 1) // 10

            if pos in snakes:
                fill = "#FF9999"
            elif pos in ladders:
                fill = "#99FF99"
            elif row % 2 == 0:
                fill = cfg["cell_a"]
            else:
                fill = cfg["cell_b"]

            self.canvas.create_rectangle(x1, y1, x2, y2,
                                         fill=fill, outline="#555555", width=1)

            cx, cy = (x1+x2)/2, (y1+y2)/2
            self.canvas.create_text(cx, cy - 8, text=str(pos),
                                    font=("Helvetica", 7, "bold"), fill=cfg["text"])

            if pos in snakes:
                self.canvas.create_text(cx, cy + 6, text="U",
                                        font=("Helvetica", 8, "bold"), fill="#CC0000")
            elif pos in ladders:
                self.canvas.create_text(cx, cy + 6, text="T",
                                        font=("Helvetica", 8, "bold"), fill="#006600")

    def _draw_connections(self, cfg):
        snakes  = cfg["snakes"]
        ladders = cfg["ladders"]

        for start, end in ladders.items():
            sx, sy = self._cell_center(start)
            ex, ey = self._cell_center(end)
            self.canvas.create_line(sx, sy, ex, ey,
                                    fill=cfg["ladder_col"], width=3,
                                    arrow=tk.LAST, arrowshape=(10, 12, 4),
                                    dash=(6, 2))

        for start, end in snakes.items():
            sx, sy = self._cell_center(start)
            ex, ey = self._cell_center(end)
            mx = (sx + ex) / 2 + 18
            my = (sy + ey) / 2
            self.canvas.create_line(sx, sy, mx, my, ex, ey,
                                    fill=cfg["snake_col"], width=3,
                                    smooth=True, arrow=tk.LAST,
                                    arrowshape=(10, 12, 4))

    # =========================================================================
    #  PION
    # =========================================================================
    def _init_pions(self):
        self.pions = []
        for i in range(self.n):
            cx, cy = self._cell_center(1, i)
            label  = "B" if i in self.bot_indices else f"P{i+1}"
            color  = "#FF8800" if i in self.bot_indices else PION_COLORS[i]
            oid = self.canvas.create_oval(
                cx - RADIUS, cy - RADIUS, cx + RADIUS, cy + RADIUS,
                fill=color, outline="white", width=2)
            lid = self.canvas.create_text(cx, cy, text=label,
                                          font=("Helvetica", 7, "bold"), fill="white")
            self.pions.append((oid, lid))

    def _move_pion(self, pidx):
        if pidx >= len(self.pions):
            return
        pos = self.players[pidx]
        cx, cy = self._cell_center(pos, pidx)
        oid, lid = self.pions[pidx]
        self.canvas.coords(oid, cx-RADIUS, cy-RADIUS, cx+RADIUS, cy+RADIUS)
        self.canvas.coords(lid, cx, cy)
        self.canvas.lift(oid)
        self.canvas.lift(lid)

    # =========================================================================
    #  LOGIKA GAME
    # =========================================================================
    def _is_bot_turn(self):
        return self.current_idx in self.bot_indices

    def roll_dice(self):
        """Dipanggil oleh tombol (player) atau otomatis (bot)."""
        self.roll_btn.config(state=tk.DISABLED)
        dice = random.randint(1, 6)
        self.dice_lbl.config(text=f"Dadu: {dice}")

        cur = self.players[self.current_idx]
        nxt = cur + dice

        name = self.labels[self.current_idx]

        if nxt > 100:
            self.status_var.set(f"{name}: butuh pas {100 - cur}. Dilewati!")
            self.root.after(700, self._next_turn)
            return

        self.players[self.current_idx] = nxt
        self._move_pion(self.current_idx)
        self.status_var.set(f"{name} maju ke kotak {nxt}.")
        self.root.after(600, self._check_snake_ladder, nxt)

    def _check_snake_ladder(self, landed):
        board   = self.board_choice.get()
        snakes  = BOARDS[board]["snakes"]
        ladders = BOARDS[board]["ladders"]
        name    = self.labels[self.current_idx]

        if landed in snakes:
            dest = snakes[landed]
            self.players[self.current_idx] = dest
            self._move_pion(self.current_idx)
            self._show_banner(f"Kena Ular! {landed} -> {dest}", "#CC0000")
            self.root.after(1500, self._check_win)

        elif landed in ladders:
            dest = ladders[landed]
            self.players[self.current_idx] = dest
            self._move_pion(self.current_idx)
            self._show_banner(f"Naik Tangga! {landed} -> {dest}", "#006600")
            self.root.after(1500, self._check_win)

        else:
            self._check_win()

    def _check_win(self):
        name = self.labels[self.current_idx]
        if self.players[self.current_idx] >= 100:
            self._show_banner(f"{name} MENANG!", "#5555FF")
            self.roll_btn.config(state=tk.DISABLED)
            self.root.after(2500, self.show_menu)
        else:
            self._next_turn()

    def _next_turn(self):
        self.current_idx = (self.current_idx + 1) % self.n
        self._update_turn_ui()

        if self._is_bot_turn():
            # Bot otomatis roll setelah delay
            self.roll_btn.config(state=tk.DISABLED)
            self.root.after(BOT_DELAY, self.roll_dice)
        else:
            self.roll_btn.config(state=tk.NORMAL)

    def _update_turn_ui(self):
        idx   = self.current_idx
        name  = self.labels[idx]
        color = "#FF8800" if idx in self.bot_indices else PION_COLORS[idx]

        self.turn_lbl.config(
            text=f"Giliran: {name}",
            fg=color)

        if self._is_bot_turn():
            self.status_var.set(f"BOT sedang berpikir...")

    def _show_banner(self, text, color):
        """Tampilkan teks besar di tengah canvas, hilang otomatis."""
        W = self.canvas.winfo_width()
        H = self.canvas.winfo_height()
        rect = self.canvas.create_rectangle(
            W*0.08, H*0.42, W*0.92, H*0.58,
            fill=color, outline="white", width=3)
        txt = self.canvas.create_text(
            W/2, H/2, text=text,
            font=("Helvetica", 14, "bold"), fill="white",
            width=W*0.8)
        self.status_var.set(text)
        self.root.after(1400, lambda: self.canvas.delete(rect))
        self.root.after(1400, lambda: self.canvas.delete(txt))


# =============================================================================
if __name__ == "__main__":
    root = tk.Tk()
    SnakeLadderGame(root)
    root.mainloop()
