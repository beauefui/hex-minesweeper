import tkinter as tk
from tkinter import messagebox
import math

from core import Game
from helpers import GameHelpers, level_config
import widgets
import static


class App(tk.Frame):
    def __init__(self):
        tk.Frame.__init__(self)

        self.master.title(static.APP_NAME)

        self.master.resizable(False, False)

        try:
            self.master.iconbitmap(static.images('mine.ico'))
        except:
            pass

        self.pack(expand=tk.NO, fill=tk.BOTH)

        self.game_view = None

        meta = level_config.data['primary']
        self._create_game_view(None, meta.rows, meta.cols, meta.bomb_count)

        self.create_top_menu()

    def create_top_menu(self):
        top = self.winfo_toplevel()

        menu_bar = tk.Menu(top)
        top['menu'] = menu_bar

        game_menu = tk.Menu(menu_bar)
        game_menu.add_command(label='Start', command=self.game_view.start)
        game_menu.add_command(label='Reset', command=self.game_view.reset)
        game_menu.add_separator()
        game_menu.add_command(label='Exit', command=self.exit_app)
        menu_bar.add_cascade(label='Game', menu=game_menu)

        map_menu = tk.Menu(menu_bar)

        self.level = tk.StringVar()
        self.level.set('primary')

        for level, label in level_config.choices:
            map_menu.add_radiobutton(
                label=label,
                variable=self.level,
                value=level,
                command=self.select_map_level
            )

        map_menu.add_separator()
        map_menu.add_command(label='Custom...', command=self.create_custom_map)
        menu_bar.add_cascade(label='Map', menu=map_menu)

    def select_map_level(self):
        level = self.level.get()
        meta = level_config.data[level]

        self._create_game_view(None, meta.rows, meta.cols, meta.bomb_count)

    def _create_game_view(self, game_map=None, rows=None, cols=None, bomb_count=None):
        if self.game_view:
            self.game_view.pack_forget()

        self.game_view = GameFrame(game_map, rows, cols, bomb_count)
        self.game_view.pack(side=tk.TOP)

    def create_custom_map(self):
        current_size = min(self.game_view.game.height, self.game_view.game.width)
        current_radius = current_size // 2

        params = {
            'radius': current_radius,
            'bomb_count': self.game_view.game.bomb_total
        }

        return widgets.MapParamsInputDialog(
            self,
            callback=App.get_map_params,
            initial=params
        )

    def get_map_params(self, params_dict):
        radius = params_dict['radius']
        size = 2 * radius + 1

        self._create_game_view(
            None,
            rows=size,
            cols=size,
            bomb_count=params_dict['bomb_count']
        )

    def exit_app(self):
        self.quit()


class GameFrame(tk.Frame):
    def __init__(self, game_map=None, rows=None, cols=None, bomb_count=None):
        tk.Frame.__init__(self)

        self._create_control_bar()

        self.hex_size = 20
        self.hex_width = self.hex_size * 2
        self.hex_height = math.sqrt(3) * self.hex_size

        self.hex_radius = min(rows, cols) // 2 if rows and cols else 0

        if game_map:
            self.game = Game(game_map, hex_radius=self.hex_radius)
            rows, cols = game_map.rows, game_map.cols
        else:
            self.game = Game(rows=rows, cols=cols, bombs=bomb_count, hex_radius=self.hex_radius)

        self.grid_container = tk.Frame(self, relief=tk.GROOVE, borderwidth=2)
        self.grid_container.pack(side=tk.TOP, expand=tk.YES, padx=10, pady=10)

        canvas_width = int(cols * 1.5 * self.hex_size + self.hex_size * 2)
        canvas_height = int(rows * self.hex_height + self.hex_height)

        self.canvas = tk.Canvas(
            self.grid_container,
            width=canvas_width,
            height=canvas_height,
            bg='#C0C0C0',
            highlightthickness=0
        )
        self.canvas.pack()

        self.hex_objects = [[None for _ in range(cols)] for _ in range(rows)]
        self.hex_texts = [[None for _ in range(cols)] for _ in range(rows)]

        self._marks = {}

        self._draw_hexagons()

        self.canvas.bind('<Button-1>', self._on_left_click)
        self.canvas.bind('<Button-3>', self._on_right_click)

        self._create_status_bar()

    def _create_control_bar(self):
        self.control_bar = tk.LabelFrame(self, text='Control', padx=5, pady=5)
        self.control_bar.pack(side=tk.TOP, fill=tk.X, expand=tk.YES, padx=10, pady=2)

        self.start_btn = tk.Button(
            self.control_bar,
            text='Start',
            relief=tk.GROOVE,
            command=self.start
        )
        self.start_btn.pack(side=tk.LEFT, expand=tk.NO, padx=4)

        self.reset_btn = tk.Button(
            self.control_bar,
            text='Reset',
            relief=tk.GROOVE,
            command=self.reset
        )
        self.reset_btn.pack(side=tk.LEFT, expand=tk.NO, padx=4)

        self.info_btn = tk.Button(
            self.control_bar,
            text='Info',
            relief=tk.GROOVE,
            command=self._show_info
        )
        self.info_btn.pack(side=tk.LEFT, expand=tk.NO, padx=4)

    def _show_info(self):
        info_text = f'Map size: {self.game.height} X {self.game.width}\nMines: {self.game.bomb_total}'
        messagebox.showinfo('Map Info', info_text, parent=self)

    def _is_in_hex_region(self, row, col):
        center_row = self.game.height // 2
        center_col = self.game.width // 2

        q = col - (row - (row & 1)) // 2
        r = row

        center_q = center_col - (center_row - (center_row & 1)) // 2
        center_r = center_row

        dq = q - center_q
        dr = r - center_r
        ds = -dq - dr

        distance = (abs(dq) + abs(dr) + abs(ds)) // 2

        return distance <= self.hex_radius

    def _hex_to_pixel(self, row, col):
        x = col * (1.5 * self.hex_size) + self.hex_size + 5
        y = row * self.hex_height + self.hex_size + 5

        if row % 2 == 1:
            x += 0.75 * self.hex_size

        return x, y

    def _hex_corners(self, cx, cy):
        corners = []
        for i in range(6):
            angle_deg = 30 + 60 * i
            angle_rad = math.radians(angle_deg)
            x = cx + self.hex_size * math.cos(angle_rad)
            y = cy + self.hex_size * math.sin(angle_rad)
            corners.append(x)
            corners.append(y)
        return corners

    def _pixel_to_hex(self, pixel_x, pixel_y):
        approx_row = round((pixel_y - self.hex_size - 5) / self.hex_height)
        approx_col = round((pixel_x - self.hex_size - 5) / (1.5 * self.hex_size))

        best_dist = float('inf')
        best_pos = None

        for dr in range(-1, 2):
            for dc in range(-1, 2):
                r = approx_row + dr
                c = approx_col + dc

                if 0 <= r < self.game.height and 0 <= c < self.game.width:
                    if not self._is_in_hex_region(r, c):
                        continue

                    cx, cy = self._hex_to_pixel(r, c)
                    dist = math.sqrt((pixel_x - cx)**2 + (pixel_y - cy)**2)

                    if dist < best_dist and dist <= self.hex_size:
                        best_dist = dist
                        best_pos = (r, c)

        return best_pos

    def _draw_hexagons(self):
        for row in range(self.game.height):
            for col in range(self.game.width):
                if not self._is_in_hex_region(row, col):
                    continue

                cx, cy = self._hex_to_pixel(row, col)
                corners = self._hex_corners(cx, cy)

                hex_id = self.canvas.create_polygon(
                    corners,
                    fill='#BBBBBB',
                    outline='#808080',
                    width=2
                )

                text_id = self.canvas.create_text(
                    cx, cy,
                    text='',
                    font=('Arial', 12, 'bold'),
                    fill='black'
                )

                self.hex_objects[row][col] = hex_id
                self.hex_texts[row][col] = text_id

    def _on_left_click(self, event):
        pos = self._pixel_to_hex(event.x, event.y)
        if pos:
            row, col = pos
            self.reveal_cell(row, col)

    def _on_right_click(self, event):
        pos = self._pixel_to_hex(event.x, event.y)
        if pos:
            row, col = pos
            self.toggle_mark_hex(row, col)

    def _create_status_bar(self):
        self.status_bar = tk.Frame(self, relief=tk.GROOVE, borderwidth=2)
        self.status_bar.pack(side=tk.TOP, fill=tk.X, expand=tk.YES, padx=10, pady=5)

        self.moves_label = tk.Label(self.status_bar, text='Steps')
        self.moves_label.pack(side=tk.LEFT, fill=tk.X, expand=tk.NO)

        self.moves_counter = widgets.CounterLabel(self.status_bar, init_value=0, step=1)
        self.moves_counter.pack(side=tk.LEFT, fill=tk.X, expand=tk.NO)

        self.timer_label = tk.Label(self.status_bar, text='Time')
        self.timer_label.pack(side=tk.LEFT, fill=tk.X, expand=tk.NO)

        self.timer = widgets.TimerLabel(self.status_bar)
        self.timer.pack(side=tk.LEFT, fill=tk.X, expand=tk.NO)

        self.flags_label = tk.Label(self.status_bar, text='Flags')
        self.flags_label.pack(side=tk.LEFT, fill=tk.X, expand=tk.NO)

        self.flags_counter = tk.Label(self.status_bar, text='0/0')
        self.flags_counter.pack(side=tk.LEFT, fill=tk.X, expand=tk.NO)

        self.message = widgets.MessageLabel(self.status_bar)
        self.message.pack(side=tk.RIGHT)

    def start(self):
        self.game = Game(
            rows=self.game.height,
            cols=self.game.width,
            bombs=self.game.bomb_total,
            hex_radius=self.hex_radius
        )

        self._marks = {}

        self._refresh_display()

        self.moves_counter.set_counter_value()
        self._update_flags_display()
        self.timer.reset()

        self.message.splash('New game ready')

    def reset(self):
        self.game.reset()

        self._marks = {}

        self._refresh_display()

        self.moves_counter.set_counter_value()
        self._update_flags_display()
        self.timer.reset()

        self.message.splash('Game reset')

    def _update_flags_display(self):
        flag_count = sum(1 for mark in self._marks.values() if mark == 'F')
        total_bombs = self.game.bomb_total
        self.flags_counter.config(text=f'{flag_count}/{total_bombs}')

    def reveal_cell(self, row, col):
        if self.game.cell_states[row, col]:
            return

        if not self.timer.state:
            self.timer.start_timer()

        state = self.game.play((row, col))

        self.moves_counter.set_counter_value(str(self.game.move_count))

        self._refresh_display()

        if state == Game.WON:
            self.timer.stop_timer()
            self.message.splash('Congratulations!')
            messagebox.showinfo('Success', 'You won!', parent=self)

        elif state == Game.LOST:
            self.timer.stop_timer()
            self.message.splash('Game over')
            messagebox.showerror('Failed', 'Game over!', parent=self)

    def toggle_mark_hex(self, row, col):
        if self.game.game_status == Game.PLAYING and not self.game.cell_states[row, col]:
            current_mark = self._marks.get((row, col), '')

            if current_mark == '':
                self._marks[(row, col)] = 'F'
            elif current_mark == 'F':
                self._marks[(row, col)] = '?'
            else:
                del self._marks[(row, col)]

            self._update_flags_display()
            self._refresh_display()

    def _refresh_display(self):
        for row in range(self.game.height):
            for col in range(self.game.width):
                if not self._is_in_hex_region(row, col):
                    continue

                hex_id = self.hex_objects[row][col]
                text_id = self.hex_texts[row][col]

                if self.game.cell_states[row, col]:
                    if self.game.game_map and self.game.game_map.is_bomb((row, col)):
                        self.canvas.itemconfig(hex_id, fill='#D71A23')
                        self.canvas.itemconfig(text_id, text='X', fill='#FFFFFF')
                    elif self.game.game_map:
                        value = self.game.game_map.grid[row, col]
                        self.canvas.itemconfig(hex_id, fill='#EEEEEE')

                        if value > 0:
                            colors = ['', '#000000', '#0602E7', '#F52703',
                                     '#6F3F17', '#FFFE07', '#FF12FF']
                            color = colors[value] if value < len(colors) else '#000000'
                            self.canvas.itemconfig(text_id, text=str(value), fill=color)
                        else:
                            self.canvas.itemconfig(text_id, text='')
                else:
                    mark = self._marks.get((row, col), '')

                    if mark == 'F':
                        self.canvas.itemconfig(hex_id, fill='#FFA500')
                        self.canvas.itemconfig(text_id, text='F', fill='#FF0000')
                    elif mark == '?':
                        self.canvas.itemconfig(hex_id, fill='#FFFF99')
                        self.canvas.itemconfig(text_id, text='?', fill='#0000FF')
                    else:
                        self.canvas.itemconfig(hex_id, fill='#BBBBBB')
                        self.canvas.itemconfig(text_id, text='')


def main():
    app = App()
    app.mainloop()


if __name__ == '__main__':
    main()