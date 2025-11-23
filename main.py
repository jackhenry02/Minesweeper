import math
import random
from dataclasses import dataclass, field
from typing import List, Optional, Set, Tuple

import numpy as np
import pygame


# Simple container for colors to avoid magic tuples
@dataclass(frozen=True)
class Colors:
    BG = (30, 30, 30)
    GRID = (200, 200, 200)
    HIDDEN = (140, 140, 140)
    REVEALED = (230, 230, 230)
    FLAG = (200, 50, 50)
    TEXT = (20, 20, 20)
    MINE = (220, 30, 30)
    SAFE_OVERLAY = (60, 180, 90, 120)  # RGBA with alpha
    MINE_OVERLAY = (220, 60, 60, 120)
    GUESS_OVERLAY = (240, 200, 60, 120)


class MinesweeperGame:
    """
    Handles board creation, pygame rendering, input, and exposes a masked board for the AI.
    Grid values: -1 = mine, 0-8 = number of adjacent mines.
    """

    def __init__(self, rows: int = 16, cols: int = 24, mines: int = 80, cell_size: int = 32) -> None:
        pygame.init()
        self.rows = rows
        self.cols = cols
        self.mines = mines
        self.cell_size = cell_size
        self.font = pygame.font.SysFont("arial", 20)
        self.screen = pygame.display.set_mode((self.cols * cell_size, self.rows * cell_size))
        pygame.display.set_caption("Minesweeper with AI")
        self.reset()

    def reset(self) -> None:
        self.board = np.zeros((self.rows, self.cols), dtype=int)
        self.revealed: Set[Tuple[int, int]] = set()
        self.flags: Set[Tuple[int, int]] = set()
        self.game_over = False
        self.win = False
        self._place_mines()
        self._compute_numbers()

    def _place_mines(self) -> None:
        positions = [(r, c) for r in range(self.rows) for c in range(self.cols)]
        random.shuffle(positions)
        for r, c in positions[: self.mines]:
            self.board[r, c] = -1

    def _compute_numbers(self) -> None:
        for r in range(self.rows):
            for c in range(self.cols):
                if self.board[r, c] == -1:
                    continue
                count = 0
                for nr, nc in self._neighbors(r, c):
                    if self.board[nr, nc] == -1:
                        count += 1
                self.board[r, c] = count

    def _neighbors(self, r: int, c: int) -> List[Tuple[int, int]]:
        neigh = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    neigh.append((nr, nc))
        return neigh

    def reveal(self, r: int, c: int) -> None:
        if (r, c) in self.revealed or (r, c) in self.flags or self.game_over:
            return
        self.revealed.add((r, c))
        if self.board[r, c] == -1:
            self.game_over = True
            self.win = False
            return
        if self.board[r, c] == 0:
            # Flood fill reveal of zeros
            for nr, nc in self._neighbors(r, c):
                if (nr, nc) not in self.revealed and (nr, nc) not in self.flags:
                    self.reveal(nr, nc)
        self._check_win()

    def toggle_flag(self, r: int, c: int) -> None:
        if (r, c) in self.revealed or self.game_over:
            return
        if (r, c) in self.flags:
            self.flags.remove((r, c))
        else:
            self.flags.add((r, c))
        self._check_win()

    def _check_win(self) -> None:
        if self.game_over:
            return
        if len(self.revealed) == self.rows * self.cols - self.mines:
            self.game_over = True
            self.win = True

    def get_board_state(self) -> np.ndarray:
        """
        Returns the visible board:
        - Hidden cells: -2
        - Flagged cells: -3
        - Revealed numbers: 0-8 or -1 if a mine was revealed after losing.
        """
        visible = np.full((self.rows, self.cols), -2, dtype=int)
        for r, c in self.flags:
            visible[r, c] = -3
        for r, c in self.revealed:
            visible[r, c] = self.board[r, c]
        if self.game_over and not self.win:
            # Expose mines when lost for clarity
            for r in range(self.rows):
                for c in range(self.cols):
                    if self.board[r, c] == -1:
                        visible[r, c] = -1
        return visible

    def draw(self, overlays: Optional[dict] = None) -> None:
        self.screen.fill(Colors.BG)
        for r in range(self.rows):
            for c in range(self.cols):
                x, y = c * self.cell_size, r * self.cell_size
                rect = pygame.Rect(x, y, self.cell_size, self.cell_size)
                if (r, c) in self.revealed:
                    pygame.draw.rect(self.screen, Colors.REVEALED, rect)
                    val = self.board[r, c]
                    if val == -1:
                        pygame.draw.circle(self.screen, Colors.MINE, rect.center, self.cell_size // 3)
                    elif val > 0:
                        text = self.font.render(str(val), True, Colors.TEXT)
                        self.screen.blit(text, text.get_rect(center=rect.center))
                else:
                    pygame.draw.rect(self.screen, Colors.HIDDEN, rect)
                    if (r, c) in self.flags:
                        pygame.draw.polygon(
                            self.screen,
                            Colors.FLAG,
                            [
                                (x + self.cell_size * 0.25, y + self.cell_size * 0.75),
                                (x + self.cell_size * 0.25, y + self.cell_size * 0.25),
                                (x + self.cell_size * 0.75, y + self.cell_size * 0.5),
                            ],
                        )
                pygame.draw.rect(self.screen, Colors.GRID, rect, 1)

        # Draw AI overlays to communicate confidence
        if overlays:
            surface = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
            for (r, c), category in overlays.items():
                x, y = c * self.cell_size, r * self.cell_size
                rect = pygame.Rect(x, y, self.cell_size, self.cell_size)
                if category == "safe":
                    color = Colors.SAFE_OVERLAY
                elif category == "mine":
                    color = Colors.MINE_OVERLAY
                else:
                    color = Colors.GUESS_OVERLAY
                pygame.draw.rect(surface, color, rect)
            self.screen.blit(surface, (0, 0))

        if self.game_over:
            msg = "You Win!" if self.win else "Game Over"
            text = self.font.render(msg, True, Colors.TEXT)
            self.screen.blit(text, text.get_rect(center=(self.screen.get_width() // 2, 20)))

        pygame.display.flip()

    def run(self) -> None:
        ai = MinesweeperAI()
        clock = pygame.time.Clock()
        autoplay = False
        overlays = {}
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.reset()
                        overlays = {}
                        ai.reset()
                    if event.key == pygame.K_a:
                        autoplay = not autoplay
                    if event.key == pygame.K_SPACE:
                        move, overlays = ai.next_move(self.get_board_state())
                        if move:
                            self._apply_ai_move(move)
                if event.type == pygame.MOUSEBUTTONDOWN and not self.game_over:
                    r, c = event.pos[1] // self.cell_size, event.pos[0] // self.cell_size
                    if event.button == 1:
                        self.reveal(r, c)
                    elif event.button == 3:
                        self.toggle_flag(r, c)

            if autoplay and not self.game_over:
                move, overlays = ai.next_move(self.get_board_state())
                if move:
                    self._apply_ai_move(move)

            self.draw(overlays)
            clock.tick(30)

    def _apply_ai_move(self, move: Optional[Tuple[int, int, str]]) -> None:
        if not move:
            return
        r, c, action = move
        if action == "click":
            self.reveal(r, c)
        elif action == "flag":
            self.toggle_flag(r, c)


class MinesweeperAI:
    """
    Constraint-based solver with probabilistic fallback.
    Uses local constraints to deduce definite mines or safe cells.
    When stuck, assigns probabilities to frontier cells and picks the lowest.
    """

    def __init__(self) -> None:
        self.known_mines: Set[Tuple[int, int]] = set()
        self.known_safe: Set[Tuple[int, int]] = set()

    def reset(self) -> None:
        self.known_mines.clear()
        self.known_safe.clear()

    def next_move(self, visible: np.ndarray) -> Tuple[Optional[Tuple[int, int, str]], dict]:
        overlays = {}
        self._update_knowledge(visible)

        if self.known_safe:
            r, c = self.known_safe.pop()
            overlays[(r, c)] = "safe"
            return (r, c, "click"), overlays
        if self.known_mines:
            r, c = self.known_mines.pop()
            overlays[(r, c)] = "mine"
            return (r, c, "flag"), overlays

        # No certain moves: compute probabilities for frontier hidden cells
        frontier = self._hidden_frontier(visible)
        if not frontier:
            return None, overlays

        probabilities = self._estimate_probabilities(frontier, visible)
        # Pick cell with the lowest estimated probability of mine
        best_cell, prob = min(probabilities.items(), key=lambda x: x[1])
        category = "guess"
        if math.isclose(prob, 0.0):
            category = "safe"
        elif math.isclose(prob, 1.0):
            category = "mine"
        overlays[best_cell] = category
        action = "click" if prob < 0.5 else "flag"
        return (best_cell[0], best_cell[1], action), overlays

    def _update_knowledge(self, visible: np.ndarray) -> None:
        rows, cols = visible.shape
        for r in range(rows):
            for c in range(cols):
                val = visible[r, c]
                if val <= 0:
                    continue
                hidden = []
                flagged = 0
                for nr, nc in self._neighbors(r, c, rows, cols):
                    if visible[nr, nc] == -2:
                        hidden.append((nr, nc))
                    if visible[nr, nc] == -3:
                        flagged += 1
                if val == flagged + len(hidden) and hidden:
                    # All hidden neighbors must be mines
                    self.known_mines.update(hidden)
                if val == flagged and hidden:
                    # Remaining hidden neighbors are safe
                    self.known_safe.update(hidden)

    def _hidden_frontier(self, visible: np.ndarray) -> Set[Tuple[int, int]]:
        rows, cols = visible.shape
        frontier: Set[Tuple[int, int]] = set()
        for r in range(rows):
            for c in range(cols):
                if visible[r, c] == -2:
                    # Consider hidden cells adjacent to any clue
                    for nr, nc in self._neighbors(r, c, rows, cols):
                        if visible[nr, nc] > 0:
                            frontier.add((r, c))
                            break
        return frontier

    def _estimate_probabilities(self, frontier: Set[Tuple[int, int]], visible: np.ndarray) -> dict:
        rows, cols = visible.shape
        probabilities = {cell: 0.5 for cell in frontier}

        # Heuristic: for each clue, distribute remaining mines over its hidden neighbors
        contributions = {cell: [] for cell in frontier}
        for r in range(rows):
            for c in range(cols):
                val = visible[r, c]
                if val <= 0:
                    continue
                neighbors = self._neighbors(r, c, rows, cols)
                hidden = [n for n in neighbors if visible[n[0], n[1]] == -2]
                flagged = sum(1 for n in neighbors if visible[n[0], n[1]] == -3)
                remaining = max(val - flagged, 0)
                if not hidden:
                    continue
                # Share remaining mine probability across hidden neighbors
                prob_each = remaining / len(hidden)
                for cell in hidden:
                    if cell in frontier:
                        contributions[cell].append(prob_each)

        for cell, contribs in contributions.items():
            if contribs:
                # Combine probabilities; capped between 0 and 1
                avg = sum(contribs) / len(contribs)
                probabilities[cell] = min(1.0, max(0.0, avg))

        return probabilities

    @staticmethod
    def _neighbors(r: int, c: int, rows: int, cols: int) -> List[Tuple[int, int]]:
        neigh = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    neigh.append((nr, nc))
        return neigh


if __name__ == "__main__":
    game = MinesweeperGame()
    game.run()
