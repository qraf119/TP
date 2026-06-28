import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class DataDrawApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Инструмент рисования на данных")
        self.root.geometry("1000x700")

        self.df = None

        self.x_col = tk.StringVar()
        self.y_col = tk.StringVar()

        self.drawing_mode = False
        self.color_options = {
            "Красный": "red",
            "Синий": "blue",
            "Зелёный": "green",
            "Чёрный": "black",
            "Фиолетовый": "purple"
        }
        self.brush_color = tk.StringVar(value="Красный")
        self.brush_size = tk.IntVar(value=3)

        self.lines = []          
        self.current_line = []   

        self.figure = None
        self.ax = None
        self.canvas = None

        self._build_ui()

    def _build_ui(self):
        top = tk.Frame(self.root)
        top.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)

        tk.Button(top, text="Загрузить CSV", command=self.load_csv).pack(side=tk.LEFT, padx=5)

        tk.Label(top, text="X").pack(side=tk.LEFT)
        self.x_menu = ttk.Combobox(top, textvariable=self.x_col, state="readonly")
        self.x_menu.pack(side=tk.LEFT, padx=5)

        tk.Label(top, text="Y").pack(side=tk.LEFT)
        self.y_menu = ttk.Combobox(top, textvariable=self.y_col, state="readonly")
        self.y_menu.pack(side=tk.LEFT, padx=5)

        tk.Button(top, text="Построить", command=self.plot).pack(side=tk.LEFT, padx=5)

        tk.Button(top, text="Включить/выключить рисование", command=self.toggle_draw).pack(side=tk.LEFT, padx=10)

        tk.Label(top, text="Цвет").pack(side=tk.LEFT)
        ttk.Combobox(
            top,
            textvariable=self.brush_color,
            values=list(self.color_options.keys()),
            state="readonly",
            width=10
        ).pack(side=tk.LEFT)

        tk.Label(top, text="Размер").pack(side=tk.LEFT)
        tk.Scale(top, from_=1, to=10, orient=tk.HORIZONTAL,
                 variable=self.brush_size, length=100).pack(side=tk.LEFT)

        tk.Button(top, text="Сохранить PNG", command=self.save).pack(side=tk.LEFT, padx=10)
        tk.Button(top, text="Очистить рисунок", command=self.clear_draw).pack(side=tk.LEFT)

        self.plot_frame = tk.Frame(self.root)
        self.plot_frame.pack(fill=tk.BOTH, expand=True)

        
        self.root.bind("<Control-z>", self.undo)

    def load_csv(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV файлы", "*.csv")])
        if not file_path:
            return

        try:
            self.df = pd.read_csv(file_path)

            numeric = self.df.select_dtypes(include="number").columns.tolist()

            if len(numeric) < 2:
                messagebox.showerror("Ошибка", "Нужно как минимум 2 числовых столбца")
                return

            self.x_menu["values"] = numeric
            self.y_menu["values"] = numeric

            self.x_col.set(numeric[0])
            self.y_col.set(numeric[1])

            messagebox.showinfo("Готово", "CSV успешно загружен")

        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def plot(self):
        if self.df is None:
            messagebox.showwarning("Внимание", "Сначала загрузите CSV")
            return

        x = self.x_col.get()
        y = self.y_col.get()

        if x == "" or y == "":
            messagebox.showwarning("Внимание", "Выберите оси X и Y")
            return

        self.clear_plot()

        self.figure = plt.Figure(figsize=(7, 5))
        self.ax = self.figure.add_subplot(111)

        self.ax.scatter(self.df[x], self.df[y], alpha=0.6, c="blue", edgecolors="black")

        self.ax.set_title(f"{y} от {x}")
        self.ax.set_xlabel(x)
        self.ax.set_ylabel(y)
        self.ax.grid(True)

        self.canvas = FigureCanvasTkAgg(self.figure, self.plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # mouse events for drawing
        self._enable_drawing_events()

    def toggle_draw(self):
        self.drawing_mode = not self.drawing_mode

        if self.drawing_mode:
            messagebox.showinfo("Режим рисования", "Рисование ВКЛЮЧЕНО (удерживайте кнопку мыши)")
        else:
            messagebox.showinfo("Режим рисования", "Рисование ВЫКЛЮЧЕНО")

    def _enable_drawing_events(self):
        if self.canvas is None:
            return

        widget = self.canvas.get_tk_widget()

        widget.bind("<Button-1>", self._start_line)
        widget.bind("<B1-Motion>", self._draw)
        widget.bind("<ButtonRelease-1>", self._end_line)

    def _start_line(self, event):
        if not self.drawing_mode:
            return

        self.current_line = []

    def _draw(self, event):
        if not self.drawing_mode or self.ax is None:
            return

        widget = self.canvas.get_tk_widget()
        x, y = event.x, event.y
        height = widget.winfo_height()
        display_y = height - y

        inv = self.ax.transData.inverted()
        data_x, data_y = inv.transform((x, display_y))

        self.current_line.append((data_x, data_y))

        if len(self.current_line) > 1:
            xs, ys = zip(*self.current_line[-2:])

            line, = self.ax.plot(
                xs,
                ys,
                color=self.color_options.get(self.brush_color.get(), "red"),
                linewidth=self.brush_size.get()
            )

            self.lines.append(line)
            self.canvas.draw()

    def _end_line(self, event):
        if self.current_line:
            self.current_line = []

    def undo(self, event=None):
        if self.lines:
            line = self.lines.pop()
            line.remove()
            self.canvas.draw()

    def clear_draw(self):
        for line in self.lines:
            line.remove()

        self.lines.clear()

        if self.canvas:
            self.canvas.draw()

    def save(self):
        if self.figure is None:
            messagebox.showwarning("Внимание", "Нечего сохранять")
            return

        file_path = filedialog.asksaveasfilename(defaultextension=".png")

        if file_path:
            self.figure.savefig(file_path, dpi=300)
            messagebox.showinfo("Готово", "Изображение успешно сохранено")

    def clear_plot(self):
        if self.canvas:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None

        if self.figure:
            plt.close(self.figure)

        self.figure = None
        self.ax = None
        self.lines.clear()


if __name__ == "__main__":
    root = tk.Tk()
    app = DataDrawApp(root)
    root.mainloop()