import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class DataVisualizer:

    def __init__(self, root):
        self.root = root
        self.root.title("Визуализатор данных")
        self.root.geometry("950x650")
        self.root.protocol("WM_DELETE_WINDOW", self.exit_program)

        self.df = None

        self.color_options = {
            "Синий": "blue",
            "Красный": "red",
            "Зелёный": "green",
            "Оранжевый": "orange",
            "Фиолетовый": "purple",
            "Серый": "gray"
        }
        self.column = tk.StringVar()
        self.color_map = tk.StringVar(value="Синий")
        self.chart_type = tk.StringVar(value="Гистограмма")

        self.chart_types = [
            "Гистограмма",
            "Столбчатая диаграмма",
            "Круговая диаграмма",
            "Прямоугольный график"
        ]

        self.figure = None
        self.canvas = None

        self._build_ui()

    def _build_ui(self):
        top = tk.Frame(self.root)
        top.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)

        tk.Button(top, text="Загрузить CSV", command=self.load_csv).pack(side=tk.LEFT, padx=5)

        tk.Label(top, text="Столбец:").pack(side=tk.LEFT)

        self.col_menu = ttk.Combobox(top, textvariable=self.column, state="readonly")
        self.col_menu.pack(side=tk.LEFT, padx=5)

        tk.Label(top, text="Цвет:").pack(side=tk.LEFT)
        self.color_menu = ttk.Combobox(
            top,
            textvariable=self.color_map,
            state="readonly",
            values=list(self.color_options.keys())
        )
        self.color_menu.pack(side=tk.LEFT, padx=5)

        tk.Label(top, text="Тип диаграммы:").pack(side=tk.LEFT, padx=(10, 0))

        self.type_menu = ttk.Combobox(
            top,
            textvariable=self.chart_type,
            state="readonly",
            values=self.chart_types,
            width=15
        )
        self.type_menu.pack(side=tk.LEFT, padx=5)

        tk.Button(
            top,
            text="Построить",
            command=self.visualize,
            width=12
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            top,
            text="Сохранить",
            command=self.save_plot,
            width=12
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            top,
            text="Очистить",
            command=self.clear,
            width=12
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            top,
            text="Выход",
            command=self.exit_program,
            width=12
        ).pack(side=tk.LEFT, padx=5)

        self.plot_frame = tk.Frame(self.root)
        self.plot_frame.pack(fill=tk.BOTH, expand=True)

    def load_csv(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV файлы", "*.csv")])

        if not file_path:
            return

        try:
            self.df = pd.read_csv(file_path)

            if self.df.empty:
                messagebox.showerror("Ошибка", "Набор данных пуст")
                return

            cols = self.df.columns.tolist()
            self.col_menu["values"] = cols
            self.column.set(cols[0])

            messagebox.showinfo("Готово", "Данные загружены")

        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def visualize(self):
        if self.df is None:
            messagebox.showwarning(
                "Внимание",
                "Сначала загрузите CSV."
            )
            return

        column = self.column.get()

        if not column:
            messagebox.showwarning(
                "Внимание",
                "Выберите столбец."
            )
            return

        chart = self.chart_type.get()
        color = self.color_options[self.color_map.get()]

        self.clear()

        self.figure = plt.Figure(figsize=(7, 5))
        ax = self.figure.add_subplot(111)

        series = self.df[column]

        try:

            # -------------------------------------------------
            # HISTOGRAM
            # -------------------------------------------------

            if chart == "Гистограмма":

                if not pd.api.types.is_numeric_dtype(series):
                    messagebox.showerror(
                        "Ошибка",
                        "Гистограмма строится только для числовых данных."
                    )
                    return

                ax.hist(
                    series.dropna(),
                    bins=20,
                    color=color,
                    edgecolor="black"
                )

                ax.set_title(f"Гистограмма: {column}")
                ax.set_xlabel(column)
                ax.set_ylabel("Частота")

            # -------------------------------------------------
            # BAR CHART
            # -------------------------------------------------

            elif chart == "Столбчатая диаграмма":

                counts = series.value_counts().head(10)

                ax.bar(
                    counts.index.astype(str),
                    counts.values,
                    color=color,
                    edgecolor="black"
                )

                ax.set_title(f"Столбчатая диаграмма: {column}")
                ax.set_xlabel(column)
                ax.set_ylabel("Количество")

                plt.setp(
                    ax.get_xticklabels(),
                    rotation=45,
                    ha="right"
                )

            # -------------------------------------------------
            # PIE CHART
            # -------------------------------------------------

            elif chart == "Круговая диаграмма":

                counts = series.value_counts().head(10)

                ax.pie(
                    counts.values,
                    labels=counts.index.astype(str),
                    autopct="%1.1f%%",
                    startangle=90
                )

                ax.set_title(f"Круговая диаграмма: {column}")

            # -------------------------------------------------
            # BOX PLOT
            # -------------------------------------------------

            elif chart == "Прямоугольный график":

                if not pd.api.types.is_numeric_dtype(series):
                    messagebox.showerror(
                        "Ошибка",
                        "Box Plot строится только для числовых данных."
                    )
                    return

                ax.boxplot(
                    series.dropna(),
                    patch_artist=True
                )

                if ax.artists:
                    ax.artists[0].set_facecolor(color)

                ax.set_title(f"Box Plot: {column}")
                ax.set_ylabel(column)

            ax.grid(True, alpha=0.3)

            self.canvas = FigureCanvasTkAgg(
                self.figure,
                self.plot_frame
            )

            self.canvas.draw()

            self.canvas.get_tk_widget().pack(
                fill=tk.BOTH,
                expand=True
            )

        except Exception as e:
            messagebox.showerror(
                "Ошибка",
                str(e)
            )

    def clear(self):
        if self.canvas:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None

        if self.figure:
            plt.close(self.figure)
            self.figure = None

    def save_plot(self):
        if self.figure is None:
            messagebox.showwarning(
                "Внимание",
                "Сначала постройте график."
            )
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png")]
        )

        if filename:
            self.figure.savefig(filename, dpi=300)
            messagebox.showinfo(
                "Готово",
                "График успешно сохранён."
            )


    def exit_program(self):
        self.clear()
        self.root.quit()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = DataVisualizer(root)
    root.mainloop()