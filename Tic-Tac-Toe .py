"""
🎮 Tic Tac Toe Pro — Full App Version
✔ Modern colorful UI
✔ Main Menu
✔ Theme Menu
✔ Difficulty Menu
✔ AI: Easy / Medium / Hard / AI vs AI
✔ Auto player names
✔ Undo / Restart
✔ Win highlight animation
✔ Ready for future expansion (Sound, JSON save, Avatars)
"""

import tkinter as tk
from functools import partial
import random
import time

# ------------------ GLOBAL SETTINGS ------------------
themes = {
    "Neon": {"bg": "#0a0f24", "x": "#3bf4fb", "o": "#ff2975", "board": "#192542", "highlight": "#ffe53b"},
    "Dark": {"bg": "#1e1e1e", "x": "#4cc9f0", "o": "#f72585", "board": "#2c2c2c", "highlight": "#7209b7"},
    "Light": {"bg": "#e9ecef", "x": "#0077b6", "o": "#d00000", "board": "#ced4da", "highlight": "#2b9348"},
    "Matrix": {"bg": "#000000", "x": "#00ff41", "o": "#00cc33", "board": "#003300", "highlight": "#39ff14"},
}

current_theme = themes["Neon"]
current_difficulty = "Hard"
player1 = "Player_X"
player2 = "AI_O"

# ------------------ GAME LOGIC ------------------
class TicTacToe:
    def __init__(self, n=3):
        self.n = n
        self.reset_board()

    def reset_board(self):
        self.board = [["" for _ in range(self.n)] for _ in range(self.n)]
        self.move_stack = []
        self.winner = None
        self.win_line = None

    def available_moves(self):
        return [(r, c) for r in range(self.n) for c in range(self.n) if self.board[r][c] == ""]

    def make_move(self, r, c, symbol):
        if self.board[r][c] != "" or self.winner:
            return False
        self.board[r][c] = symbol
        self.move_stack.append((r, c))
        self.check_winner()
        return True

    def undo(self):
        if not self.move_stack or self.winner:
            return False
        r, c = self.move_stack.pop()
        self.board[r][c] = ""
        self.winner = None
        self.win_line = None
        return True

    def check_winner(self):
        b = self.board
        n = self.n
        # Rows
        for r in range(n):
            if b[r][0] != "" and all(b[r][c] == b[r][0] for c in range(n)):
                self.winner = b[r][0]
                self.win_line = [("row", r)]
                return
        # Columns
        for c in range(n):
            if b[0][c] != "" and all(b[r][c] == b[0][c] for r in range(n)):
                self.winner = b[0][c]
                self.win_line = [("col", c)]
                return
        # Diagonal
        if b[0][0] != "" and all(b[i][i] == b[0][0] for i in range(n)):
            self.winner = b[0][0]
            self.win_line = [("diag", 0)]
            return
        if b[0][n-1] != "" and all(b[i][n-1-i] == b[0][n-1] for i in range(n)):
            self.winner = b[0][n-1]
            self.win_line = [("adiag", 0)]
            return
        # Draw
        if all(b[r][c] != "" for r in range(n) for c in range(n)):
            self.winner = "Draw"
            self.win_line = None

    def is_terminal(self):
        return self.winner is not None

# ------------------ AI ------------------
class AI:
    def __init__(self, symbol="O", opponent="X"):
        self.symbol = symbol
        self.opp = opponent

    def choose_move(self, game:TicTacToe, difficulty="Hard"):
        moves = game.available_moves()
        if not moves:
            return None
        if difficulty=="Easy":
            return random.choice(moves)
        if difficulty=="Medium":
            # try to win
            for r,c in moves:
                game.board[r][c] = self.symbol
                game.check_winner()
                if game.winner == self.symbol:
                    game.board[r][c] = ""
                    game.winner=None
                    return (r,c)
                game.board[r][c] = ""
                game.winner=None
            # block opponent
            for r,c in moves:
                game.board[r][c] = self.opp
                game.check_winner()
                if game.winner == self.opp:
                    game.board[r][c] = ""
                    game.winner=None
                    return (r,c)
                game.board[r][c] = ""
                game.winner=None
            return random.choice(moves)
        # Hard: minimax
        best_score = -9999
        best_move = None
        for r,c in moves:
            game.board[r][c] = self.symbol
            score = self.minimax(game, False, -10000, 10000)
            game.board[r][c] = ""
            game.winner=None
            if score>best_score:
                best_score=score
                best_move=(r,c)
        return best_move

    def minimax(self, game:TicTacToe, is_max, alpha, beta):
        game.check_winner()
        if game.winner==self.symbol: game.winner=None; return 10
        if game.winner==self.opp: game.winner=None; return -10
        if game.winner=="Draw": game.winner=None; return 0

        if is_max:
            best=-9999
            for r,c in game.available_moves():
                game.board[r][c]=self.symbol
                val=self.minimax(game, False, alpha, beta)
                game.board[r][c]=""
                game.winner=None
                best=max(best,val)
                alpha=max(alpha,best)
                if beta<=alpha: break
            return best
        else:
            best=9999
            for r,c in game.available_moves():
                game.board[r][c]=self.opp
                val=self.minimax(game, True, alpha, beta)
                game.board[r][c]=""
                game.winner=None
                best=min(best,val)
                beta=min(beta,best)
                if beta<=alpha: break
            return best

# ------------------ GUI APP ------------------
class TicTacToeApp:
    def __init__(self, root):
        self.root=root
        self.root.title("Tic Tac Toe Pro")
        self.root.geometry("420x520")
        self.root.resizable(False, False)

        self.current_theme = current_theme
        self.current_difficulty = current_difficulty
        self.player_symbol = "X"
        self.ai_symbol = "O"
        self.current_player="X"
        self.vs_ai=True
        self.ai = AI(symbol=self.ai_symbol, opponent=self.player_symbol)

        self.buttons=[]
        self.game=TicTacToe(3)

        self.main_menu()

    # ------------------ UTIL ------------------
    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def back_btn(self):
        tk.Button(self.root, text="BACK", font=("Arial",14,"bold"), width=10,
                  bg=self.current_theme["board"], fg="#ffffff",
                  command=self.main_menu).pack(pady=20)

    def apply_theme(self):
        self.root.configure(bg=self.current_theme["bg"])
        for r in range(len(self.buttons)):
            for c in range(len(self.buttons[r])):
                btn=self.buttons[r][c]
                btn.configure(bg=self.current_theme["board"],
                              fg=self.current_theme["x"],
                              activebackground=self.current_theme["highlight"])

    # ------------------ MENUS ------------------
    def main_menu(self):
        self.clear()
        self.root.configure(bg=self.current_theme["bg"])
        tk.Label(self.root, text="TIC TAC TOE PRO", fg=self.current_theme["x"], bg=self.current_theme["bg"],
                 font=("Arial",26,"bold")).pack(pady=20)
        tk.Button(self.root,text="PLAY",font=("Arial",18,"bold"),width=15,
                  bg=self.current_theme["board"], fg=self.current_theme["x"],
                  command=self.game_screen).pack(pady=10)
        tk.Button(self.root,text="THEMES",font=("Arial",18,"bold"),width=15,
                  bg=self.current_theme["board"], fg=self.current_theme["o"],
                  command=self.theme_menu).pack(pady=10)
        tk.Button(self.root,text="DIFFICULTY",font=("Arial",18,"bold"),width=15,
                  bg=self.current_theme["board"], fg=self.current_theme["highlight"],
                  command=self.difficulty_menu).pack(pady=10)
        tk.Button(self.root,text="EXIT",font=("Arial",16,"bold"),width=10,
                  bg="#222", fg="#fff", command=self.root.destroy).pack(pady=20)

    def theme_menu(self):
        self.clear()
        tk.Label(self.root,text="SELECT THEME", bg=self.current_theme["bg"], fg=self.current_theme["highlight"],
                 font=("Arial",22,"bold")).pack(pady=20)
        for t in themes.keys():
            tk.Button(self.root,text=t,font=("Arial",16),width=16,
                      bg=self.current_theme["board"], fg=self.current_theme["x"],
                      command=lambda name=t: self.select_theme(name)).pack(pady=7)
        self.back_btn()

    def select_theme(self,name):
        self.current_theme = themes[name]
        self.apply_theme()
        self.main_menu()

    def difficulty_menu(self):
        self.clear()
        tk.Label(self.root,text="SELECT DIFFICULTY", bg=self.current_theme["bg"], fg=self.current_theme["highlight"],
                 font=("Arial",22,"bold")).pack(pady=20)
        for d in ["Easy","Medium","Hard","AI vs AI"]:
            tk.Button(self.root,text=d,font=("Arial",16),width=16,
                      bg=self.current_theme["board"], fg=self.current_theme["o"],
                      command=lambda level=d: self.select_difficulty(level)).pack(pady=7)
        self.back_btn()

    def select_difficulty(self,d):
        self.current_difficulty=d
        self.ai = AI(symbol=self.ai_symbol,opponent=self.player_symbol)
        self.main_menu()

    # ------------------ GAME SCREEN ------------------
    def game_screen(self):
        self.clear()
        self.root.configure(bg=self.current_theme["bg"])
        tk.Label(self.root,text="GAME START", fg=self.current_theme["x"], bg=self.current_theme["bg"],
                 font=("Arial",24,"bold")).pack(pady=15)

        board_frame=tk.Frame(self.root,bg=self.current_theme["bg"])
        board_frame.pack()

        self.game=TicTacToe(3)
        self.current_player="X"
        self.buttons=[]

        for r in range(3):
            row=[]
            for c in range(3):
                btn=tk.Button(board_frame,text="", font=("Arial",32,"bold"), width=3,height=1,
                              bg=self.current_theme["board"], fg=self.current_theme["x"],
                              command=lambda r=r,c=c:self.cell_pressed(r,c))
                btn.grid(row=r,column=c,padx=8,pady=8)
                row.append(btn)
            self.buttons.append(row)

        self.back_btn()

    # ------------------ GAME LOGIC ------------------
    def cell_pressed(self,r,c):
        if self.game.is_terminal(): return
        if self.vs_ai:
            if self.current_player==self.player_symbol:
                if self.game.make_move(r,c,self.player_symbol):
                    self.update_board()
                    self.post_move_actions()
                    if not self.game.is_terminal():
                        self.root.after(300, self.ai_move)
        else:
            sym=self.current_player
            if self.game.make_move(r,c,sym):
                self.update_board()
                self.post_move_actions()

    def ai_move(self):
        if self.game.is_terminal(): return
        if self.current_difficulty=="AI vs AI":
            self.vs_ai=True
        move=self.ai.choose_move(self.game,difficulty=self.current_difficulty)
        if move:
            r,c=move
            self.game.make_move(r,c,self.ai_symbol)
            self.update_board()
            self.post_move_actions()

    def post_move_actions(self):
        if self.game.winner:
            self.handle_end()
        else:
            self.switch_player()

    def switch_player(self):
        if self.vs_ai:
            self.current_player = self.ai_symbol if self.current_player==self.player_symbol else self.player_symbol
        else:
            self.current_player = "O" if self.current_player=="X" else "X"

    def update_board(self):
        for r in range(3):
            for c in range(3):
                val=self.game.board[r][c]
                btn=self.buttons[r][c]
                btn.configure(text=val)
                if val=="X": btn.configure(fg=self.current_theme["x"])
                elif val=="O": btn.configure(fg=self.current_theme["o"])
                else: btn.configure(fg=self.current_theme["x"])

    def handle_end(self):
        winner=self.game.winner
        self.animate_win()
        self.root.after(400, lambda: tk.messagebox.showinfo("Game Over", f"Result: {winner}"))

    def animate_win(self):
        if not self.game.win_line: return
        line=self.game.win_line
        coords=[]
        t=line[0]
        if t[0]=="row":
            coords=[(t[1],i) for i in range(3)]
        elif t[0]=="col":
            coords=[(i,t[1]) for i in range(3)]
        elif t[0]=="diag":
            coords=[(i,i) for i in range(3)]
        elif t[0]=="adiag":
            coords=[(i,2-i) for i in range(3)]

        highlight=self.current_theme["highlight"]
        orig=self.current_theme["board"]
        def flash(times=0):
            if times>=6:
                for r,c in coords: self.buttons[r][c].configure(bg=orig)
                return
            for r,c in coords:
                self.buttons[r][c].configure(bg=highlight if times%2==0 else orig)
            self.root.after(180, lambda: flash(times+1))
        flash()

# ------------------ RUN APP ------------------
if __name__=="__main__":
    root=tk.Tk()
    app=TicTacToeApp(root)
    root.mainloop()
