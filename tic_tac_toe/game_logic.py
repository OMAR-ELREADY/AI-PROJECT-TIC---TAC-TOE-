"""
Core game logic for Tic-Tac-Toe including board management, win detection,
and AI algorithms (Minimax and Alpha-Beta Pruning).
"""

import time
from enum import Enum
from typing import Optional, List, Tuple
from dataclasses import dataclass
import copy


class Player(Enum):
    """Player symbols."""
    EMPTY = " "
    HUMAN = "X"
    AI = "O"


class GameState(Enum):
    """Current state of the game."""
    PLAYING = "playing"
    HUMAN_WIN = "human_win"
    AI_WIN = "ai_win"
    DRAW = "draw"


class Algorithm(Enum):
    """AI algorithm selection."""
    MINIMAX = "minimax"
    ALPHA_BETA = "alpha_beta"


@dataclass
class AIMoveInfo:
    """Information about AI's move decision."""
    position: int
    decision_time: float
    explored_states: int
    algorithm: Algorithm
    depth: int


WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # Rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # Columns
    (0, 4, 8), (2, 4, 6)              # Diagonals
]


class TicTacToeBoard:
    """Manages the Tic-Tac-Toe board state and game rules."""

    def __init__(self):
        self.board = [Player.EMPTY] * 9
        self.current_player = Player.HUMAN
        self.game_state = GameState.PLAYING
        self.move_history: List[Tuple[int, Player]] = []

    def reset(self):
        """Reset the board to initial state."""
        self.board = [Player.EMPTY] * 9
        self.current_player = Player.HUMAN
        self.game_state = GameState.PLAYING
        self.move_history.clear()

    def make_move(self, position: int, player: Player) -> bool:
        """Make a move at the given position if valid."""
        if not self.is_valid_move(position):
            return False

        self.board[position] = player
        self.move_history.append((position, player))
        self._check_game_state()
        return True

    def is_valid_move(self, position: int) -> bool:
        """Check if a move is valid."""
        return 0 <= position < 9 and self.board[position] == Player.EMPTY

    def get_valid_moves(self) -> List[int]:
        """Get all valid move positions."""
        return [i for i, cell in enumerate(self.board) if cell == Player.EMPTY]

    def _check_game_state(self):
        """Check for win, loss, or draw conditions."""
        # Check for winner
        for a, b, c in WIN_LINES:
            if (self.board[a] != Player.EMPTY and
                    self.board[a] == self.board[b] == self.board[c]):
                if self.board[a] == Player.HUMAN:
                    self.game_state = GameState.HUMAN_WIN
                else:
                    self.game_state = GameState.AI_WIN
                return

        # Check for draw
        if Player.EMPTY not in self.board:
            self.game_state = GameState.DRAW

    def is_game_over(self) -> bool:
        """Check if the game is over."""
        return self.game_state != GameState.PLAYING

    def get_winner(self) -> Optional[Player]:
        """Get the winner if game is over."""
        if self.game_state == GameState.HUMAN_WIN:
            return Player.HUMAN
        elif self.game_state == GameState.AI_WIN:
            return Player.AI
        return None

    def copy(self) -> 'TicTacToeBoard':
        """Create a deep copy of the board."""
        new_board = TicTacToeBoard()
        new_board.board = self.board.copy()
        new_board.current_player = self.current_player
        new_board.game_state = self.game_state
        new_board.move_history = self.move_history.copy()
        return new_board


class MinimaxAI:
    """AI player using Minimax algorithm with optional Alpha-Beta Pruning."""

    def __init__(self, algorithm: Algorithm = Algorithm.ALPHA_BETA, max_depth: int = 9):
        self.algorithm = algorithm
        self.max_depth = max_depth
        self.explored_states = 0

    def get_best_move(self, board: TicTacToeBoard) -> AIMoveInfo:
        """Get the best move for the AI player."""
        self.explored_states = 0
        start_time = time.perf_counter()

        valid_moves = board.get_valid_moves()
        if not valid_moves:
            return AIMoveInfo(-1, 0, 0, self.algorithm, 0)

        best_score = float('-inf')
        best_move = valid_moves[0]

        alpha = float('-inf')
        beta = float('inf')

        for move in valid_moves:
            new_board = board.copy()
            new_board.make_move(move, Player.AI)
            new_board.current_player = Player.HUMAN

            if self.algorithm == Algorithm.ALPHA_BETA:
                score = self._alpha_beta(new_board, 0, alpha, beta, False)
                alpha = max(alpha, score)
            else:
                score = self._minimax(new_board, 0, False)

            if score > best_score:
                best_score = score
                best_move = move

        decision_time = time.perf_counter() - start_time

        return AIMoveInfo(
            position=best_move,
            decision_time=decision_time,
            explored_states=self.explored_states,
            algorithm=self.algorithm,
            depth=self.max_depth
        )

    def _minimax(self, board: TicTacToeBoard, depth: int, is_maximizing: bool) -> int:
        """Standard Minimax algorithm."""
        self.explored_states += 1

        if board.is_game_over() or depth >= self.max_depth:
            return self._evaluate(board)

        if is_maximizing:
            best_score = float('-inf')
            for move in board.get_valid_moves():
                new_board = board.copy()
                new_board.make_move(move, Player.AI)
                new_board.current_player = Player.HUMAN
                score = self._minimax(new_board, depth + 1, False)
                best_score = max(best_score, score)
            return best_score
        else:
            best_score = float('inf')
            for move in board.get_valid_moves():
                new_board = board.copy()
                new_board.make_move(move, Player.HUMAN)
                new_board.current_player = Player.AI
                score = self._minimax(new_board, depth + 1, True)
                best_score = min(best_score, score)
            return best_score

    def _alpha_beta(self, board: TicTacToeBoard, depth: int,
                    alpha: float, beta: float, is_maximizing: bool) -> int:
        """Minimax with Alpha-Beta Pruning."""
        self.explored_states += 1

        if board.is_game_over() or depth >= self.max_depth:
            return self._evaluate(board)

        if is_maximizing:
            best_score = float('-inf')
            for move in board.get_valid_moves():
                new_board = board.copy()
                new_board.make_move(move, Player.AI)
                new_board.current_player = Player.HUMAN
                score = self._alpha_beta(new_board, depth + 1, alpha, beta, False)
                best_score = max(best_score, score)
                alpha = max(alpha, best_score)
                if beta <= alpha:
                    break  # Beta cut-off
            return best_score
        else:
            best_score = float('inf')
            for move in board.get_valid_moves():
                new_board = board.copy()
                new_board.make_move(move, Player.HUMAN)
                new_board.current_player = Player.AI
                score = self._alpha_beta(new_board, depth + 1, alpha, beta, True)
                best_score = min(best_score, score)
                beta = min(beta, best_score)
                if beta <= alpha:
                    break  # Alpha cut-off
            return best_score

    def _evaluate(self, board: TicTacToeBoard) -> int:
        """Evaluate board state from AI's perspective."""
        if board.game_state == GameState.AI_WIN:
            return 10
        elif board.game_state == GameState.HUMAN_WIN:
            return -10
        elif board.game_state == GameState.DRAW:
            return 0

        # Heuristic evaluation for non-terminal states (optional for Tic-Tac-Toe)
        # Count potential winning lines
        score = 0
        for a, b, c in WIN_LINES:
            line = [board.board[a], board.board[b], board.board[c]]
            ai_count = line.count(Player.AI)
            human_count = line.count(Player.HUMAN)
            empty_count = line.count(Player.EMPTY)

            if human_count == 0 and ai_count > 0:
                score += ai_count * 2
            elif ai_count == 0 and human_count > 0:
                score -= human_count * 2

        return score


def get_difficulty_depth(difficulty: str) -> int:
    """Map difficulty level to search depth."""
    depths = {
        "easy": 2,
        "medium": 5,
        "hard": 9
    }
    return depths.get(difficulty.lower(), 9)