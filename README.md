# Minesweeper with AI (pygame)

A complete Minesweeper implementation using pygame plus a constraint-based AI solver with probabilistic fallback. The AI can autoplay or take single steps, and overlays show its confidence (green safe, red mine, yellow guess).

## Features
- Classic Minesweeper grid with flood-fill zero reveal, flags, win/loss detection.
- AI solver: deterministic constraints first, then probability-based guesses when stuck.
- Visual overlays that show AI certainty for safe/mine/guess cells.
- Controls: left click reveal, right click flag, `R` reset, `A` toggle autoplay, `Space` single AI move.

## Requirements
- Python 3.10+
- Dependencies: `pygame`, `numpy`
  - Install via `pip install -r requirements.txt`

## Run
```bash
python main.py
```

## Notes
- Adjust board size/mines/cell size by editing the defaults in `MinesweeperGame` inside `main.py`.
- On loss, mines are shown for clarity. AI uses only the visible board state exposed by `get_board_state()`.
