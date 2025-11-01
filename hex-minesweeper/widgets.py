import tkinter as tk
from tkinter import messagebox


class CounterLabel(tk.Label):
    def __init__(self, parent, init_value=0, step=1, **kwargs):
        self._value = tk.IntVar()
        self._value.set(init_value)

        tk.Label.__init__(self, parent, textvariable=self._value, **kwargs)

        self._step = step

    def increase(self, step=None):
        step = step or self._step
        self._value.set(self._value.get() + step)

    def decrease(self, step=None):
        step = step or self._step
        self._value.set(self._value.get() - step)

    def set_counter_value(self, value=0):
        self._value.set(value)

    @property
    def count_value(self):
        return self._value.get()


class TimerLabel(CounterLabel):
    def __init__(self, parent, **kwargs):
        CounterLabel.__init__(self, parent, **kwargs)

        self._active = False
        self._timer_id = None

    def _tick(self):
        if self._active:
            self.increase()
            self._timer_id = self.after(1000, self._tick)

    def start_timer(self):
        if not self._active:
            self._active = True
            self._tick()

    def stop_timer(self):
        self._active = False
        if self._timer_id:
            self.after_cancel(self._timer_id)
            self._timer_id = None

    def reset(self):
        self.stop_timer()
        self.set_counter_value()

    @property
    def state(self):
        return self._active


class MapParamsInputDialog(tk.Toplevel):
    def __init__(self, parent, modal=True, callback=None, initial=None):
        tk.Toplevel.__init__(self, parent)

        initial = initial or {'radius': 5, 'bomb_count': 10}

        self.radius = tk.IntVar(value=initial['radius'])
        self.bomb_count = tk.IntVar(value=initial['bomb_count'])

        self.validate_msg = tk.StringVar()

        self.create_widgets()

        self.parent = parent
        self.title('Enter Hexagonal Map Parameters')

        self.bind('<Return>', self.bind_quit)
        self.bind('<Escape>', self.bind_quit)

        self.callback = callback

        if modal:
            self.geometry("=%dx%d+%d+%d" % (
                250, 150,
                parent.winfo_rootx() + 10,
                parent.winfo_rooty() + 10
            ))
            self.transient(parent)
            self.grab_set()
            self.wait_window()

    def create_widgets(self):
        frame = tk.Frame(self)
        frame.pack(side=tk.TOP, expand=tk.TRUE, fill=tk.BOTH)

        tk.Label(frame, text='Hex Radius').grid(column=0, row=0, sticky=tk.W)
        tk.Entry(frame, textvariable=self.radius).grid(column=1, row=0)

        self.size_hint = tk.Label(frame, text='', fg='#666666')
        self.size_hint.grid(column=0, row=1, columnspan=2)
        self.radius.trace('w', self._update_size_hint)
        self._update_size_hint()

        tk.Label(frame, text='Bombs').grid(column=0, row=2, sticky=tk.W)
        tk.Entry(frame, textvariable=self.bomb_count).grid(column=1, row=2)

        tk.Entry(
            frame,
            fg='#FF0000',
            textvariable=self.validate_msg,
            state=tk.DISABLED
        ).grid(column=0, row=3, columnspan=2)

        tk.Button(frame, text='OK', command=self.ok).grid(column=0, row=4, ipadx=10)
        tk.Button(frame, text='Cancel', command=self.quit).grid(column=1, row=4, ipadx=10)

    def _update_size_hint(self, *args):
        try:
            r = int(self.radius.get())
            size = 2 * r + 1
            cells = 3 * r * r + 3 * r + 1
            self.size_hint.config(text=f'Grid: {size}×{size}, Cells: {cells}')
        except:
            self.size_hint.config(text='')

    def quit(self):
        self.destroy()

    def bind_quit(self, event):
        self.quit()

    def ok(self):
        if self.callback:
            try:
                radius = int(self.radius.get())
                bomb_count = int(self.bomb_count.get())
            except ValueError:
                self.validate_msg.set('Please enter integers!')
                return

            if radius < 2:
                self.validate_msg.set('Radius must be >= 2!')
                return

            hex_cells = 3 * radius * radius + 3 * radius + 1

            if bomb_count < 0 or hex_cells <= bomb_count:
                self.validate_msg.set('Too many bombs!')
                return

            self.validate_msg.set('')

            params = {
                'radius': radius,
                'bomb_count': bomb_count
            }

            self.destroy()

            self.callback(self.parent, params)


class MessageLabel(tk.Label):
    def splash(self, text):
        self.config({'text': text})
        self.after(700, self._clear)

    def _clear(self):
        self.config({'text': ''})