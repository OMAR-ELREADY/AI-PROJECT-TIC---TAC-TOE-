# AI Tic-Tac-Toe Game

An intelligent Tic-Tac-Toe game where a human player competes against an AI opponent using adversarial search algorithms (Minimax and Alpha-Beta Pruning).

## Features

- **Interactive 3×3 Game Board** - Built with Tkinter GUI
- **Two AI Algorithms**:
  - Minimax
  - Alpha-Beta Pruning (more efficient)
- **Three Difficulty Levels**:
  - Easy (depth 2)
  - Medium (depth 5)
  - Hard (depth 9 - perfect play)
- **Real-time AI Statistics**:
  - Decision time (milliseconds)
  - Number of states explored
  - Algorithm used
- **Score Tracking**:
  - Human wins
  - AI wins
  - Draws
  - Total games played
- **Game Controls**:
  - New Game
  - Restart Match (reset scores)
  - Select who plays first
- **Win/Draw Detection** - Automatic detection of all win conditions

## Requirements

- Python 3.7+
- Tkinter (included in standard Python distribution)

No external packages required!

## Installation

```bash
# Clone or navigate to the project directory
cd tic_tac_toe

# Run the game
python -m tic_tac_toe
```

Or run directly:
```bash
python tic_tac_toe/gui.py
```

## Project Structure

```
tic_tac_toe/
├── __init__.py       # Package initialization
├── __main__.py       # Entry point (python -m tic_tac_toe)
├── game_logic.py     # Core game logic & AI algorithms
└── gui.py            # Tkinter GUI application
```

## How to Play

1. **Launch the game** - Run `python -m tic_tac_toe`
2. **Choose settings**:
   - **Algorithm**: Minimax or Alpha-Beta Pruning
   - **Difficulty**: Easy / Medium / Hard
   - **First Player**: Human (X) or AI (O)
3. **Click any empty cell** to make your move (X)
4. **Watch AI respond** - The AI will calculate and make its move (O)
5. **Game ends** when someone wins or it's a draw
6. **Play again** or restart the match

## AI Algorithms

### Minimax
Classic adversarial search algorithm that explores all possible game states to find the optimal move. Guarantees perfect play but explores more states.

### Alpha-Beta Pruning
Optimized version of Minimax that prunes branches that cannot affect the final decision. Significantly reduces states explored while maintaining optimal play.

## Difficulty Levels

| Difficulty | Search Depth | Description |
|------------|--------------|-------------|
| Easy       | 2            | Only looks 2 moves ahead |
| Medium     | 5            | Balanced challenge |
| Hard       | 9            | Perfect play (solves entire game tree) |

## Screenshots

The GUI includes:
- 3×3 interactive game board with large, clear buttons
- Settings panel with algorithm/difficulty/first-player dropdowns
- Score board tracking wins, losses, and draws
- Status bar showing whose turn it is
- AI info panel showing last move details

## Educational Value

This project demonstrates:
- **Adversarial Search** - Minimax and Alpha-Beta Pruning
- **Game Theory** - Zero-sum games, optimal strategies
- **GUI Programming** - Tkinter event-driven programming
- **Threading** - Background AI computation to keep UI responsive
- **State Management** - Game state tracking and validation

## License

Educational project for AI course.