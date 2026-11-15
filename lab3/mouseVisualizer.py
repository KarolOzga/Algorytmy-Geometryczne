import json
from pathlib import Path
from is_y_monotonic import is_y_monotonic

import matplotlib.pyplot as plt
from matplotlib.widgets import Button


EPS = 1e-9
BOARD_X = (0, 100)
BOARD_Y = (0, 100)


class PolygonEditor:
    def __init__(self):
        self.vertices = []
        self.closed = False

        self.fig, self.ax = plt.subplots()
        plt.subplots_adjust(bottom=0.2)

        self.ax.set_title(
            "Klikaj wierzchołki | Enter - zamknij | "
            "Backspace - usuń | C - sprawdź"
        )
        self.ax.set_xlim(*BOARD_X)
        self.ax.set_ylim(*BOARD_Y)
        self.ax.set_aspect("equal", adjustable="box")
        self.ax.set_autoscale_on(False)
        self.ax.grid(True)

        self.fig.canvas.mpl_connect(
            "button_press_event",
            self.on_click
        )
        self.fig.canvas.mpl_connect(
            "key_press_event",
            self.on_key
        )

        save_ax = plt.axes([0.10, 0.05, 0.15, 0.075])
        load_ax = plt.axes([0.30, 0.05, 0.15, 0.075])
        clear_ax = plt.axes([0.50, 0.05, 0.15, 0.075])
        check_ax = plt.axes([0.70, 0.05, 0.20, 0.075])

        self.save_button = Button(save_ax, "Zapisz")
        self.load_button = Button(load_ax, "Wczytaj")
        self.clear_button = Button(clear_ax, "Wyczy\ść")
        self.check_button = Button(check_ax, "Sprawdź")

        self.save_button.on_clicked(self.save_polygon)
        self.load_button.on_clicked(self.load_polygon)
        self.clear_button.on_clicked(self.clear_polygon)
        self.check_button.on_clicked(self.check_polygon)

        self.redraw()

    def on_click(self, event):
        if event.inaxes != self.ax:
            return

        if event.xdata is None or event.ydata is None:
            return

        if not self.closed:
            self.vertices.append(
                (float(event.xdata), float(event.ydata))
            )
            self.redraw()

    def on_key(self, event):
        if event.key in ("enter", "return"):
            if len(self.vertices) >= 3:
                self.closed = True
                self.redraw()

        elif event.key == "backspace":
            if not self.closed and self.vertices:
                self.vertices.pop()
                self.redraw()

        elif event.key == "escape":
            self.clear_polygon(None)

        elif event.key == "c":
            self.check_polygon(None)

        elif event.key == "s":
            self.save_polygon(None)

        elif event.key == "l":
            self.load_polygon(None)

    def configure_board(self):
        self.ax.set_xlim(*BOARD_X)
        self.ax.set_ylim(*BOARD_Y)
        self.ax.set_aspect("equal", adjustable="box")
        self.ax.set_autoscale_on(False)
        self.ax.grid(True)

    def redraw(self):
        self.ax.clear()
        self.configure_board()

        self.ax.set_title(
            "Klikaj wierzchołki | Enter - zamknij | "
            "Backspace - usuń | C - sprawdź"
        )

        if self.vertices:
            points = list(self.vertices)

            if self.closed:
                points.append(self.vertices[0])

            xs = [x for x, y in points]
            ys = [y for x, y in points]

            self.ax.plot(
                xs,
                ys,
                "-o",
                color="royalblue",
                linewidth=2,
                markersize=6
            )

            for index, (x, y) in enumerate(self.vertices):
                self.ax.annotate(
                    str(index),
                    (x, y),
                    xytext=(5, 5),
                    textcoords="offset points"
                )

        self.fig.canvas.draw_idle()

    def clear_polygon(self, event):
        self.vertices = []
        self.closed = False
        self.redraw()

    def save_polygon(self, event):
        if len(self.vertices) < 3:
            print("Nie można zapisać wielokąta z mniej niż 3 wierzchołkami.")
            return

        filename = input(
            "Podaj nazwę pliku do zapisu [polygon.json]: "
        ).strip()

        if not filename:
            filename = "polygon.json"

        data = {
            "vertices": self.vertices,
            "closed": self.closed
        }

        Path(filename).write_text(
            json.dumps(data, indent=4),
            encoding="utf-8"
        )

        print(f"Zapisano wielokąt do pliku: {filename}")

    def load_polygon(self, event):
        filename = input(
            "Podaj nazwę pliku do wczytania [polygon.json]: "
        ).strip()

        if not filename:
            filename = "polygon.json"

        path = Path(filename)

        if not path.exists():
            print(f"Plik nie istnieje: {filename}")
            return

        data = json.loads(
            path.read_text(encoding="utf-8")
        )

        self.vertices = [
            (float(x), float(y))
            for x, y in data["vertices"]
        ]

        self.closed = bool(
            data.get("closed", len(self.vertices) >= 3)
        )

        self.redraw()
        print(f"Wczytano wielokąt z pliku: {filename}")

    def check_polygon(self, event):
        if not self.closed:
            print("Najpierw zamknij wielokąt klawiszem Enter.")
            return

        result = is_y_monotonic(self.vertices, EPS)

        if result:
            print("Wielokąt jest y-monotoniczny.")
            self.ax.set_title("Wielokąt jest Y-MONOTONICZNY")
        else:
            print("Wielokąt nie jest y-monotoniczny.")
            self.ax.set_title("Wielokąt NIE jest Y-MONOTONICZNY")

        self.fig.canvas.draw_idle()


if __name__ == "__main__":
    editor = PolygonEditor()
    plt.show()