
import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
from tkinter import messagebox

import datetime

import pandas as pd

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class ScatterApp:

    def __init__(self):

        self.root = tk.Tk()

        self.root.title("Точечная визуализация данных")

        self.root.geometry("1200x720")

        self.root.minsize(1000, 650)

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.on_close
        )

        self.df = None

        self.figure = None

        self.ax = None

        self.canvas = None

        self.x_column = tk.StringVar()

        self.y_column = tk.StringVar()

        self.load_dataset()

        self.create_widgets()

        self.create_plot()

        self.update_plot()


    def load_dataset(self):

        try:

            self.df = pd.read_csv("dataset.csv")

        except FileNotFoundError:

            messagebox.showerror(
                "Ошибка",
                "Файл dataset.csv не найден."
            )

            self.root.destroy()

        except Exception as error:

            messagebox.showerror(
                "Ошибка",
                str(error)
            )

            self.root.destroy()


    def create_widgets(self):

        self.left_frame = tk.Frame(
            self.root,
            width=260,
            padx=10,
            pady=10
        )

        self.left_frame.pack(
            side=tk.LEFT,
            fill=tk.Y
        )

        self.right_frame = tk.Frame(
            self.root
        )

        self.right_frame.pack(
            side=tk.RIGHT,
            fill=tk.BOTH,
            expand=True
        )

        title = tk.Label(
            self.left_frame,
            text="Параметры построения",
            font=("Arial", 12, "bold")
        )

        title.pack(
            pady=(0, 15)
        )


        tk.Label(
            self.left_frame,
            text="Признак по оси X:"
        ).pack(anchor="w")

        self.combo_x = ttk.Combobox(
            self.left_frame,
            state="readonly",
            textvariable=self.x_column,
            width=28
        )

        self.combo_x["values"] = list(self.df.columns)

        self.combo_x.current(0)

        self.combo_x.pack(
            pady=(5, 15)
        )


        tk.Label(
            self.left_frame,
            text="Признак по оси Y:"
        ).pack(anchor="w")

        self.combo_y = ttk.Combobox(
            self.left_frame,
            state="readonly",
            textvariable=self.y_column,
            width=28
        )

        self.combo_y["values"] = list(self.df.columns)

        if len(self.df.columns) > 1:
            self.combo_y.current(1)
        else:
            self.combo_y.current(0)

        self.combo_y.pack(
            pady=(5, 20)
        )


        self.build_button = tk.Button(
            self.left_frame,
            text="Построить график",
            width=25,
            command=self.update_plot
        )

        self.build_button.pack(
            pady=5
        )

        self.save_button = tk.Button(
            self.left_frame,
            text="Сохранить график",
            width=25,
            command=self.save_plot
        )

        self.save_button.pack(
            pady=5
        )

        self.close_button = tk.Button(
            self.left_frame,
            text="Закрыть",
            width=25,
            command=self.on_close
        )

        self.close_button.pack(
            side=tk.BOTTOM,
            pady=15
        )


    def create_plot(self):

        self.figure = Figure(
            figsize=(8, 6),
            dpi=100
        )

        self.ax = self.figure.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(
            self.figure,
            master=self.right_frame
        )

        self.canvas.get_tk_widget().pack(
            fill=tk.BOTH,
            expand=True
        )

    def update_plot(self):

        self.ax.clear()

        x = self.x_column.get()
        y = self.y_column.get()

        if x == "" or y == "":
            return

        if not pd.api.types.is_numeric_dtype(self.df[x]):
            messagebox.showwarning(
                "Ошибка",
                f"Столбец '{x}' не является числовым."
            )
            return

        if not pd.api.types.is_numeric_dtype(self.df[y]):
            messagebox.showwarning(
                "Ошибка",
                f"Столбец '{y}' не является числовым."
            )
            return

        self.ax.scatter(
            self.df[x],
            self.df[y],
            marker="v",
            color="royalblue",
            edgecolors="black",
            s=60
        )

        self.ax.set_title(
            f"{y} от {x}",
            fontsize=14
        )

        self.ax.set_xlabel(x)

        self.ax.set_ylabel(y)

        self.ax.grid(True)

        self.figure.tight_layout()

        self.canvas.draw()


    def save_plot(self):

        filename = filedialog.asksaveasfilename(

            title="Сохранить график",

            defaultextension=".png",

            filetypes=[
                ("PNG", "*.png"),
                ("Все файлы", "*.*")
            ],

            initialfile=datetime.datetime.now().strftime(
                "scatter_%Y%m%d_%H%M%S.png"
            )
        )

        if filename == "":
            return

        try:

            self.figure.savefig(
                filename,
                dpi=300,
                bbox_inches="tight"
            )

            messagebox.showinfo(
                "Готово",
                "График успешно сохранен."
            )

        except Exception as error:

            messagebox.showerror(
                "Ошибка",
                str(error)
            )


    def on_close(self):

        self.root.quit()

        self.root.destroy()


    def run(self):

        self.root.mainloop()



def main():

    app = ScatterApp()

    app.run()


if __name__ == "__main__":
    main()