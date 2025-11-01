import queue
import numpy as np


class Map:
    BOMB = -1

    def __init__(self, rows, cols, bomb_positions):
        self.rows = rows
        self.cols = cols
        self.bombs = list(set(bomb_positions))
        self.grid = None
        self._build_grid()

    @staticmethod
    def get_hex_neighbors(row, col):
        if row % 2 == 0:
            return [
                (-1, -1), (-1, 0),
                (0, -1), (0, 1),
                (1, -1), (1, 0)
            ]
        else:
            return [
                (-1, 0), (-1, 1),
                (0, -1), (0, 1),
                (1, 0), (1, 1)
            ]

    @property
    def total_cells(self):
        return self.rows * self.cols

    @staticmethod
    def hex_region_cell_count(radius):
        return 3 * radius * radius + 3 * radius + 1

    @property
    def bomb_count(self):
        return len(self.bombs)

    def _build_grid(self):
        self.grid = np.zeros((self.rows, self.cols), dtype=np.int8)

        for bx, by in self.bombs:
            self.grid[bx, by] = Map.BOMB

            neighbors = Map.get_hex_neighbors(bx, by)

            for dx, dy in neighbors:
                nx, ny = bx + dx, by + dy
                if self.in_bounds((nx, ny)) and self.grid[nx, ny] != Map.BOMB:
                    self.grid[nx, ny] += 1

    def in_bounds(self, pos, delta=None):
        if delta:
            x, y = pos[0] + delta[0], pos[1] + delta[1]
        else:
            x, y = pos
        return 0 <= x < self.rows and 0 <= y < self.cols

    def is_bomb(self, pos):
        return pos in self.bombs

    def get_value(self, pos):
        x, y = pos
        return self.grid[x, y]


class Game:
    PLAYING = 1
    WON = 2
    LOST = 3

    def __init__(self, game_map=None, rows=None, cols=None, bombs=None, hex_radius=None):
        self.map = game_map
        self.rows = rows
        self.cols = cols
        self.bombs = bombs
        self.hex_radius = hex_radius
        self.is_first_click = True
        self._setup()

    def _is_in_hex_region(self, row, col):
        if self.hex_radius is None:
            return True

        center_row = self.height // 2
        center_col = self.width // 2

        q = col - (row - (row & 1)) // 2
        r = row

        center_q = center_col - (center_row - (center_row & 1)) // 2
        center_r = center_row

        dq = q - center_q
        dr = r - center_r
        ds = -dq - dr

        distance = (abs(dq) + abs(dr) + abs(ds)) // 2

        return distance <= self.hex_radius

    def _setup(self):
        if self.map:
            grid_rows = self.map.rows
            grid_cols = self.map.cols
        else:
            grid_rows = self.rows
            grid_cols = self.cols

        self.revealed = np.zeros((grid_rows, grid_cols), dtype=bool)

        if self.hex_radius is not None:
            self.cells_left = Map.hex_region_cell_count(self.hex_radius)
        elif self.map:
            self.cells_left = self.map.total_cells
        else:
            self.cells_left = grid_rows * grid_cols

        self.moves = 0
        self.history = []
        self.status = Game.PLAYING
        self.is_first_click = True

    def reset(self):
        self._setup()

    @property
    def move_count(self):
        return self.moves

    @property
    def move_history(self):
        return self.history

    @property
    def game_status(self):
        return self.status

    @property
    def unrevealed_count(self):
        return self.cells_left

    @property
    def cell_states(self):
        return self.revealed

    @property
    def height(self):
        return self.map.rows if self.map else self.rows

    @property
    def width(self):
        return self.map.cols if self.map else self.cols

    @property
    def bomb_total(self):
        return self.map.bomb_count if self.map else self.bombs

    @property
    def game_map(self):
        return self.map

    def _reveal_cell(self, pos):
        if self.status in (Game.WON, Game.LOST):
            return self.status

        self.moves += 1
        self.history.append(pos)

        row, col = pos

        if self.revealed[row, col]:
            self.status = Game.PLAYING
            return self.status

        cell_val = self.map.get_value(pos)

        if cell_val == Map.BOMB:
            self.cells_left -= 1
            self.revealed[row, col] = True
            return Game.LOST

        elif cell_val > 0:
            self.cells_left -= 1
            self.revealed[row, col] = True

            if self.cells_left == self.map.bomb_count:
                self.status = Game.WON
            else:
                self.status = Game.PLAYING
            return self.status

        else:
            assert cell_val == 0

            q = queue.Queue()
            q.put(pos)

            self.cells_left -= 1
            self.revealed[row, col] = True

            while not q.empty():
                cr, cc = q.get()

                directions = Map.get_hex_neighbors(cr, cc)

                for dr, dc in directions:
                    nr, nc = cr + dr, cc + dc

                    if self.map.in_bounds((nr, nc)) and not self.revealed[nr, nc] and self._is_in_hex_region(nr, nc):
                        neighbor_val = self.map.get_value((nr, nc))

                        if neighbor_val == Map.BOMB:
                            pass

                        elif neighbor_val == 0:
                            q.put((nr, nc))
                            self.revealed[nr, nc] = True
                            self.cells_left -= 1

                        else:
                            self.revealed[nr, nc] = True
                            self.cells_left -= 1

            assert self.cells_left >= self.map.bomb_count
            if self.cells_left == self.map.bomb_count:
                self.status = Game.WON
            else:
                self.status = Game.PLAYING

            return self.status

    def play(self, pos):
        if self.is_first_click and not self.map:
            from helpers import GameHelpers
            self.map = GameHelpers.generate_safe_start(
                self.rows, self.cols, self.bombs, pos, self.hex_radius
            )
            self.is_first_click = False

        state = self._reveal_cell(pos)

        if state in (Game.WON, Game.LOST):
            self._reveal_all()

        return state

    def _reveal_all(self):
        self.revealed.fill(True)
        self.cells_left = self.game_map.total_cells - self.game_map.bomb_count