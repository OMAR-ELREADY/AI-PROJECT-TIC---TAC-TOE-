"""
Tkinter GUI for the AI Tic-Tac-Toe game.
Provides interactive 3x3 board, algorithm/difficulty selection,
score tracking, and AI move information display.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Callable
import threading

from .game_logic import (
    TicTacToeBoard, Player, GameState, Algorithm,
    MinimaxAI, AIMoveInfo, get_difficulty_depth
)


class TicTacToeGUI:
    """Main GUI application for Tic-Tac-Toe."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("AI Tic-Tac-Toe")
        self.root.resizable(False, False)

        # Game state
        self.board = TicTacToeBoard()
        self.ai: Optional[MinimaxAI] = None
        self.human_score = 0
        self.ai_score = 0
        self.draws = 0
        self.game_count = 0

        # Settings
        self.current_algorithm = Algorithm.ALPHA_BETA
        self.current_difficulty = "hard"
        self.human_first = True
        self.ai_thinking = False

        # UI Elements
        self.buttons: list[tk.Button] = []
        self.status_label: Optional[tk.Label] = None
        self.ai_info_label: Optional[tk.Label] = None
        self.score_labels: dict = {}
        self.algorithm_var: Optional[tk.StringVar] = None
        self.difficulty_var: Optional[tk.StringVar] = None

        self._setup_ui()
        self._new_game()

    def _setup_ui(self):
        """Set up the main UI layout."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Title
        title_label = ttk.Label(main_frame, text="AI Tic-Tac-Toe",
                                font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))

        # Game board frame
        board_frame = ttk.LabelFrame(main_frame, text="Game Board", padding="10")
        board_frame.grid(row=1, column=0, columnspan=3, padx=5, pady=5)

        # Create 3x3 grid of buttons
        for i in range(9):
            row, col = divmod(i, 3)
            btn = tk.Button(
                board_frame,
                text=" ",
                font=("Arial", 24, "bold"),
                width=4,
                height=2,
                command=lambda idx=i: self._on_cell_click(idx),
                bg="#f0f0f0",
                activebackground="#e0e0e0"
            )
            btn.grid(row=row, column=col, padx=2, pady=2)
            self.buttons.append(btn)

        # Control panel frame
        control_frame = ttk.LabelFrame(main_frame, text="Settings", padding="10")
        control_frame.grid(row=2, column=0, columnspan=3, padx=5, pady=10, sticky=(tk.W, tk.E))

        # Algorithm selection
        ttk.Label(control_frame, text="AI Algorithm:").grid(row=0, column=0, padx=5, sticky=tk.W)
        self.algorithm_var = tk.StringVar(value="Alpha-Beta Pruning")
        algorithm_combo = ttk.Combobox(
            control_frame,
            textvariable=self.algorithm_var,
            values=["Minimax", "Alpha-Beta Pruning"],
            state="readonly",
            width=18
        )
        algorithm_combo.grid(row=0, column=1, padx=5)
        algorithm_combo.bind("<<ComboboxSelected>>", self._on_algorithm_change)

        # Difficulty selection
        ttk.Label(control_frame, text="Difficulty:").grid(row=0, column=2, padx=5, sticky=tk.W)
        self.difficulty_var = tk.StringVar(value="Hard")
        difficulty_combo = ttk.Combobox(
            control_frame,
            textvariable=self.difficulty_var,
            values=["Easy", "Medium", "Hard"],
            state="readonly",
            width=10
        )
        difficulty_combo.grid(row=0, column=3, padx=5)
        difficulty_combo.bind("<<ComboboxSelected>>", self._on_difficulty_change)

        # First player selection
        self.first_player_var = tk.StringVar(value="Human (X)")
        first_player_combo = ttk.Combobox(
            control_frame,
            textvariable=self.first_player_var,
            values=["Human (X)", "AI (O)"],
            state="readonly",
            width=12
        )
        first_player_combo.grid(row=0, column=4, padx=5)
        first_player_combo.bind("<<ComboboxSelected>>", self._on_first_player_change)
        ttk.Label(control_frame, text="First Player:").grid(row=0, column=5, padx=5, sticky=tk.W)

        # Buttons frame
        button_frame = ttk.Frame(control_frame)
        button_frame.grid(row=1, column=0, columnspan=6, pady=10)

        ttk.Button(button_frame, text="New Game", command=self._new_game).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="Restart Match", command=self._restart_match).grid(row=0, column=1, padx=5)

        # Score board frame
        score_frame = ttk.LabelFrame(main_frame, text="Score Board", padding="10")
        score_frame.grid(row=3, column=0, columnspan=3, padx=5, pady=5, sticky=(tk.W, tk.E))

        self.score_labels["human"] = ttk.Label(score_frame, text="Human (X): 0", font=("Arial", 10, "bold"))
        self.score_labels["human"].grid(row=0, column=0, padx=15)

        self.score_labels["ai"] = ttk.Label(score_frame, text="AI (O): 0", font=("Arial", 10, "bold"))
        self.score_labels["ai"].grid(row=0, column=1, padx=15)

        self.score_labels["draws"] = ttk.Label(score_frame, text="Draws: 0", font=("Arial", 10, "bold"))
        self.score_labels["draws"].grid(row=0, column=2, padx=15)

        self.score_labels["games"] = ttk.Label(score_frame, text="Games Played: 0", font=("Arial", 10))
        self.score_labels["games"].grid(row=0, column=3, padx=15)

        # Status frame
        status_frame = ttk.LabelFrame(main_frame, text="Game Status", padding="10")
        status_frame.grid(row=4, column=0, columnspan=3, padx=5, pady=5, sticky=(tk.W, tk.E))

        self.status_label = ttk.Label(status_frame, text="Your turn (X)", font=("Arial", 11))
        self.status_label.grid(row=0, column=0, sticky=tk.W)

        # AI info frame
        ai_info_frame = ttk.LabelFrame(main_frame, text="AI Move Info", padding="10")
        ai_info_frame.grid(row=5, column=0, columnspan=3, padx=5, pady=5, sticky=(tk.W, tk.E))

        self.ai_info_label = ttk.Label(
            ai_info_frame,
            text="Algorithm: Alpha-Beta Pruning | Difficulty: Hard\nLast move: - | Time: - | States explored: -",
            font=("Courier", 9),
            justify=tk.LEFT
        )
        self.ai_info_label.grid(row=0, column=0, sticky=tk.W)

        # Initialize AI
        self._update_ai()

    def _on_algorithm_change(self, event=None):
        """Handle algorithm selection change."""
        algo_name = self.algorithm_var.get()
        self.current_algorithm = Algorithm.ALPHA_BETA if "Alpha" in algo_name else Algorithm.MINIMAX
        self._update_ai()
        self._update_ai_info()

    def _on_difficulty_change(self, event=None):
        """Handle difficulty selection change."""
        self.current_difficulty = self.difficulty_var.get().lower()
        self._update_ai()

    def _on_first_player_change(self, event=None):
        """Handle first player selection change."""
        self.human_first = "Human" in self.first_player_var.get()
        self._new_game()

    def _update_ai(self):
        """Update AI with current settings."""
        depth = get_difficulty_depth(self.current_difficulty)
        self.ai = MinimaxAI(algorithm=self.current_algorithm, max_depth=depth)

    def _new_game(self):
        """Start a new game."""
        self.board.reset()
        self._update_board_display()
        self._update_status("Your turn (X)" if self.human_first else "AI thinking...")

        if not self.human_first:
            self.root.after(100, self._make_ai_move)

    def _restart_match(self):
        """Restart the entire match (reset scores)."""
        if messagebox.askyesno("Restart Match", "Reset all scores and start a new match?"):
            self.human_score = 0
            self.ai_score = 0
            self.draws = 0
            self.game_count = 0
            self._update_score_display()
            self._new_game()

    def _on_cell_click(self, position: int):
        """Handle human player's move."""
        if self.ai_thinking or self.board.is_game_over():
            return

        if not self.board.is_valid_move(position):
            return

        # Human move
        self.board.make_move(position, Player.HUMAN)
        self._update_board_display()

        if self.board.is_game_over():
            self._handle_game_over()
            return

        # Switch to AI turn
        self.board.current_player = Player.AI
        self._update_status("AI thinking...")
        self.root.after(50, self._make_ai_move)

    def _make_ai_move(self):
        """Make AI move in a separate thread to keep UI responsive."""
        if self.ai_thinking or self.board.is_game_over():
            return

        self.ai_thinking = True
        self._update_status("AI thinking...")

        # Run AI in background thread
        thread = threading.Thread(target=self._compute_ai_move)
        thread.daemon = True
        thread.start()

    def _compute_ai_move(self):
        """Compute AI move (runs in background thread)."""
        if not self.ai:
            return

        move_info = self.ai.get_best_move(self.board)

        # Schedule UI update on main thread
        self.root.after(0, lambda: self._apply_ai_move(move_info))

    def _apply_ai_move(self, move_info: AIMoveInfo):
        """Apply AI move to board and update UI."""
        self.ai_thinking = False

        if move_info.position >= 0:
            self.board.make_move(move_info.position, Player.AI)
            self._update_board_display()
            self._update_ai_info(move_info)

        if self.board.is_game_over():
            self._handle_game_over()
        else:
            self.board.current_player = Player.HUMAN
            self._update_status("Your turn (X)")

    def _handle_game_over(self):
        """Handle game over state."""
        self.game_count += 1

        if self.board.game_state == GameState.HUMAN_WIN:
            self.human_score += 1
            self._update_status("You win! 🎉")
        elif self.board.game_state == GameState.AI_WIN:
            self.ai_score += 1
            self._update_status("AI wins! 🤖")
        else:
            self.draws += 1
            self._update_status("It's a draw! 🤝")

        self._update_score_display()
        self._update_board_display()

        # Ask for new game
        self.root.after(1500, self._ask_new_game)

    def _ask_new_game(self):
        """Ask player if they want to play again."""
        if messagebox.askyesno("Game Over", "Play another game?"):
            self._new_game()
        else:
            self._update_status("Game ended. Click 'New Game' to play again.")

    def _update_board_display(self):
        """Update the visual board from game state."""
        for i, btn in enumerate(self.buttons):
            cell = self.board.board[i]
            if cell == Player.HUMAN:
                btn.config(text="X", fg="#2196F3", state=tk.DISABLED)
            elif cell == Player.AI:
                btn.config(text="O", fg="#F44336", state=tk.DISABLED)
            else:
                btn.config(text=" ", fg="black", state=tk.NORMAL if not self.board.is_game_over() and not self.ai_thinking else tk.DISABLED)

    def _update_status(self, message: str):
        """Update status label."""
        if self.status_label:
            self.status_label.config(text=message)

    def _update_score_display(self):
        """Update score labels."""
        self.score_labels["human"].config(text=f"Human (X): {self.human_score}")
        self.score_labels["ai"].config(text=f"AI (O): {self.ai_score}")
        self.score_labels["draws"].config(text=f"Draws: {self.draws}")
        self.score_labels["games"].config(text=f"Games Played: {self.game_count}")

    def _update_ai_info(self, move_info: Optional[AIMoveInfo] = None):
        """Update AI information display."""
        if not self.ai_info_label:
            return

        algo_name = "Minimax" if self.current_algorithm == Algorithm.MINIMAX else "Alpha-Beta Pruning"
        diff_name = self.current_difficulty.capitalize()

        if move_info:
            info_text = (
                f"Algorithm: {algo_name} | Difficulty: {diff_name}\n"
                f"Last move: Position {move_info.position} | "
                f"Time: {move_info.decision_time*1000:.2f} ms | "
                f"States explored: {move_info.explored_states}"
            )
        else:
            info_text = (
                f"Algorithm: {algo_name} | Difficulty: {diff_name}\n"
                f"Last move: - | Time: - | States explored: -"
            )

        self.ai_info_label.config(text=info_text)


def main():
    """Main entry point for the application."""
    root = tk.Tk()
    app = TicTacToeGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()