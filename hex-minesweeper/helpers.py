import random
from collections import OrderedDict

from core import Map


class GameHelpers:
    @staticmethod
    def _is_in_hex_region(row, col, rows, cols, radius):
        if radius is None:
            return True

        center_row = rows // 2
        center_col = cols // 2

        q = col - (row - (row & 1)) // 2
        r = row

        center_q = center_col - (center_row - (center_row & 1)) // 2
        center_r = center_row

        dq = q - center_q
        dr = r - center_r
        ds = -dq - dr

        distance = (abs(dq) + abs(dr) + abs(ds)) // 2

        return distance <= radius

    @staticmethod
    def build_from_indices(rows, cols, bomb_indices):
        positions = [(idx // cols, idx % cols) for idx in bomb_indices]
        return Map(rows, cols, positions)

    @staticmethod
    def build_random(rows, cols, bomb_count, radius=None):
        total = rows * cols

        if radius is not None:
            available = []
            for i in range(total):
                row, col = i // cols, i % cols
                if GameHelpers._is_in_hex_region(row, col, rows, cols, radius):
                    available.append(i)
            actual_bombs = min(bomb_count, len(available))
            indices = random.sample(available, actual_bombs)
        else:
            indices = random.sample(range(total), bomb_count)

        return GameHelpers.build_from_indices(rows, cols, indices)

    @staticmethod
    def generate_safe_start(rows, cols, bomb_count, safe_pos, radius=None):
        total = rows * cols
        sr, sc = safe_pos

        protected = set()
        protected.add(sr * cols + sc)

        neighbors = Map.get_hex_neighbors(sr, sc)
        for dr, dc in neighbors:
            nr, nc = sr + dr, sc + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                protected.add(nr * cols + nc)

        if radius is not None:
            available = []
            for i in range(total):
                row, col = i // cols, i % cols
                if i not in protected and GameHelpers._is_in_hex_region(row, col, rows, cols, radius):
                    available.append(i)
        else:
            available = [i for i in range(total) if i not in protected]

        actual_bombs = min(bomb_count, len(available))

        indices = random.sample(available, actual_bombs)

        return GameHelpers.build_from_indices(rows, cols, indices)


class LevelMapMeta:
    def __init__(self, name, verbose, radius, bomb_count):
        self.name = name
        self.verbose = verbose
        self.radius = radius
        self.bomb_count = bomb_count

    @property
    def size(self):
        return 2 * self.radius + 1

    @property
    def rows(self):
        return self.size

    @property
    def cols(self):
        return self.size

    @property
    def hex_cell_count(self):
        r = self.radius
        return 3 * r * r + 3 * r + 1

    @property
    def description(self):
        return f'{self.verbose}(R{self.radius}-{self.hex_cell_count}cells-{self.bomb_count}bombs)'


class LevelConfig:
    def __init__(self):
        self.data = OrderedDict()

    def add_level_map(self, name, **kwargs):
        kwargs['name'] = name
        self.data[name] = LevelMapMeta(**kwargs)

    @property
    def choices(self):
        return [(level.name, level.description) for level in self.data.values()]

    def map(self, name):
        meta = self.data[name]
        return GameHelpers.build_random(meta.rows, meta.cols, meta.bomb_count, meta.radius)


level_config = LevelConfig()

level_config.add_level_map(
    name='primary',
    verbose='Beginner',
    radius=4,
    bomb_count=10
)

level_config.add_level_map(
    name='secondary',
    verbose='Intermediate',
    radius=7,
    bomb_count=30
)

level_config.add_level_map(
    name='tertiary',
    verbose='Advanced',
    radius=10,
    bomb_count=80
)