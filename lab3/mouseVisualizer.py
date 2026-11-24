import json
from pathlib import Path
from is_y_monotonic import is_y_monotonic
from color_vertex import color_vertex
from triangulation import triangulation_with_steps

import matplotlib.pyplot as plt
from matplotlib.widgets import Button
from matplotlib.patches import Patch
from PIL import Image


EPS = 1e-9
BOARD_X = (0, 100)
BOARD_Y = (0, 100)
BASE_DIR = Path(__file__).resolve().parent
JSON_DIR = BASE_DIR / "json"
IMG_DIR = BASE_DIR / "img"


def artifact_path(filename, default_dir):
    path = Path(filename).expanduser()
    if path.is_absolute():
        return path
    if path.parent == Path("."):
        return default_dir / path
    return BASE_DIR / path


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

        save_ax = plt.axes([0.02, 0.05, 0.15, 0.075])
        load_ax = plt.axes([0.18, 0.05, 0.15, 0.075])
        clear_ax = plt.axes([0.34, 0.05, 0.15, 0.075])
        check_ax = plt.axes([0.50, 0.05, 0.15, 0.075])
        gif_ax = plt.axes([0.66, 0.05, 0.15, 0.075])
        png_ax = plt.axes([0.82, 0.05, 0.16, 0.075])

        self.save_button = Button(save_ax, "Zapisz")
        self.load_button = Button(load_ax, "Wczytaj")
        self.clear_button = Button(clear_ax, "Wyczyść")
        self.check_button = Button(check_ax, "Sprawdź")
        self.gif_button = Button(gif_ax, "Stwórz GIF")
        self.png_button = Button(png_ax, "Zapisz PNG")

        self.save_button.on_clicked(self.save_polygon)
        self.load_button.on_clicked(self.load_polygon)
        self.clear_button.on_clicked(self.clear_polygon)
        self.check_button.on_clicked(self.check_polygon)
        self.gif_button.on_clicked(self.create_triangulation_gif)
        self.png_button.on_clicked(self.save_triangulation_png)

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

        elif event.key == "g":
            self.create_triangulation_gif(None)

        elif event.key == "p":
            self.save_triangulation_png(None)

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
                markersize=4
            )

            for index, (x, y) in enumerate(self.vertices):
                self.ax.annotate(
                    str(index),
                    (x, y),
                    xytext=(5, 5),
                    textcoords="offset points",
                    fontsize=8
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
            "Podaj nazwę pliku do zapisu [json/polygon.json]: "
        ).strip()

        if not filename:
            filename = "polygon.json"
        path = artifact_path(filename, JSON_DIR)

        data = {
            "vertices": self.vertices,
            "closed": self.closed
        }

        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(data, indent=4),
            encoding="utf-8"
        )

        print(f"Zapisano wielokąt do pliku: {path}")

    def load_polygon(self, event):
        filename = input(
            "Podaj nazwę pliku do wczytania [json/polygon.json]: "
        ).strip()

        if not filename:
            filename = "polygon.json"

        path = artifact_path(filename, JSON_DIR)

        if not path.exists():
            print(f"Plik nie istnieje: {path}")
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
        print(f"Wczytano wielokąt z pliku: {path}")

    def create_triangulation_gif(self, event):
        if not self.closed:
            print("Najpierw zamknij wielokąt klawiszem Enter.")
            return

        if len(self.vertices) < 3:
            print("Wielokąt musi mieć co najmniej 3 wierzchołki.")
            return

        is_monotonic = is_y_monotonic(self.vertices, EPS)
        if not is_monotonic:
            print("Uwaga: wielokąt nie jest y-monotoniczny; wynik może być błędny.")

        filename = input(
            "Podaj nazwę pliku GIF [img/triangulation.gif]: "
        ).strip()
        if not filename:
            filename = "triangulation.gif"
        if not filename.lower().endswith(".gif"):
            filename += ".gif"
        path = artifact_path(filename, IMG_DIR)

        try:
            _, steps = triangulation_with_steps(
                self.vertices,
                allow_non_monotone=True
            )
        except ValueError as exc:
            print(str(exc))
            return

        title = (
            "Triangulacja wielokąta y-monotonicznego"
            if is_monotonic
            else "Próba triangulacji wielokąta niemonotonicznego (wynik może być błędny)"
        )

        gif_frames = []
        for step in steps:
            fig, ax = plt.subplots(figsize=(8, 6), dpi=120)
            fig.subplots_adjust(left=0.08, right=0.72, top=0.90, bottom=0.08)
            ax.set_xlim(*BOARD_X)
            ax.set_ylim(*BOARD_Y)
            ax.set_aspect("equal", adjustable="box")
            ax.grid(True)
            ax.set_title(title)

            points = list(self.vertices) + [self.vertices[0]]
            ax.plot(
                [point[0] for point in points],
                [point[1] for point in points],
                color="royalblue",
                linewidth=2
            )

            for i, j in step["diagonals"]:
                ax.plot(
                    [self.vertices[i][0], self.vertices[j][0]],
                    [self.vertices[i][1], self.vertices[j][1]],
                    color="crimson",
                    linewidth=1.5
                )

            for index, (x, y) in enumerate(self.vertices):
                if index == step["current"]:
                    color = "gold"
                elif index in step.get("stack", set()):
                    color = "dodgerblue"
                elif index in step["processed"]:
                    color = "limegreen"
                else:
                    color = "lightgray"

                ax.scatter(
                    [x],
                    [y],
                    s=40,
                    color=color,
                    edgecolor="black",
                    linewidth=1,
                    zorder=3
                )
                ax.annotate(
                    str(index),
                    (x, y),
                    xytext=(5, 5),
                    textcoords="offset points",
                    fontsize=8
                )

            ax.legend(
                handles=[
                    Patch(facecolor="gold", edgecolor="black", label="Aktualnie rozważany"),
                    Patch(facecolor="dodgerblue", edgecolor="black", label="Aktualnie na stosie"),
                    Patch(facecolor="limegreen", edgecolor="black", label="Już rozważony"),
                    Patch(facecolor="lightgray", edgecolor="black", label="Jeszcze nie rozważany"),
                ],
                loc="center left",
                bbox_to_anchor=(1.02, 0.5),
                borderaxespad=0,
                framealpha=1
            )

            fig.canvas.draw()
            rgba = fig.canvas.buffer_rgba()
            frame = Image.frombuffer(
                "RGBA",
                fig.canvas.get_width_height(),
                rgba,
                "raw",
                "RGBA",
                0,
                1
            ).convert("RGB")
            gif_frames.append(frame.copy())
            plt.close(fig)

        path.parent.mkdir(parents=True, exist_ok=True)
        gif_frames[0].save(
            path,
            save_all=True,
            append_images=gif_frames[1:] + [gif_frames[-1]] * 3,
            duration=700,
            loop=0,
            optimize=False
        )
        print(f"Zapisano GIF triangulacji do pliku: {path}")

    def save_triangulation_png(self, event):
        if not self.closed:
            print("Najpierw zamknij wielokąt klawiszem Enter.")
            return

        if len(self.vertices) < 3:
            print("Wielokąt musi mieć co najmniej 3 wierzchołki.")
            return

        is_monotonic = is_y_monotonic(self.vertices, EPS)
        if not is_monotonic:
            print("Uwaga: wielokąt nie jest y-monotoniczny; wynik może być błędny.")

        filename = input(
            "Podaj nazwę pliku PNG [img/triangulation.png]: "
        ).strip()
        if not filename:
            filename = "triangulation.png"
        if not filename.lower().endswith(".png"):
            filename += ".png"
        path = artifact_path(filename, IMG_DIR)

        try:
            diagonals, _ = triangulation_with_steps(
                self.vertices,
                allow_non_monotone=True
            )
        except ValueError as exc:
            print(str(exc))
            return

        title = (
            "Triangulacja wielokąta y-monotonicznego"
            if is_monotonic
            else "Próba triangulacji wielokąta niemonotonicznego (wynik może być błędny)"
        )

        vertex_types = color_vertex(self.vertices)
        vertex_colors = {
            0: "green",
            1: "red",
            2: "blue",
            3: "cyan",
            4: "#845018",
        }

        fig, ax = plt.subplots(figsize=(8, 6), dpi=120)
        fig.subplots_adjust(left=0.08, right=0.72, top=0.90, bottom=0.08)
        ax.set_xlim(*BOARD_X)
        ax.set_ylim(*BOARD_Y)
        ax.set_aspect("equal", adjustable="box")
        ax.grid(True)
        ax.set_title(title)

        points = list(self.vertices) + [self.vertices[0]]
        ax.plot(
            [point[0] for point in points],
            [point[1] for point in points],
            color="royalblue",
            linewidth=2
        )

        for i, j in diagonals:
            ax.plot(
                [self.vertices[i][0], self.vertices[j][0]],
                [self.vertices[i][1], self.vertices[j][1]],
                color="crimson",
                linewidth=1.5
            )

        ax.scatter(
            [x for x, y in self.vertices],
            [y for x, y in self.vertices],
            s=40,
            color=[vertex_colors[vertex_type] for vertex_type in vertex_types],
            edgecolor="black",
            linewidth=1,
            zorder=3
        )

        ax.legend(
            handles=[
                Patch(facecolor="green", edgecolor="black", label="Początkowy"),
                Patch(facecolor="red", edgecolor="black", label="Końcowy"),
                Patch(facecolor="blue", edgecolor="black", label="Łączący"),
                Patch(facecolor="cyan", edgecolor="black", label="Dzielący"),
                Patch(facecolor="#845018", edgecolor="black", label="Regularny"),
            ],
            loc="center left",
            bbox_to_anchor=(1.02, 0.5),
            borderaxespad=0,
            framealpha=1
        )

        for index, (x, y) in enumerate(self.vertices):
            ax.annotate(
                str(index),
                (x, y),
                xytext=(5, 5),
                textcoords="offset points",
                fontsize=8
            )

        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, bbox_inches="tight")
        plt.close(fig)
        print(f"Zapisano triangulację do pliku PNG: {path}")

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


#trojkaty maja byc zapisane w formacie trójek!!!! - zapisyanie struktury trójek (trójki CCW)
#obieg CCW - istotne na 3d (np jak swiatlo pada na powierzchnie trojkata)
# w zaleznosci od jakosci opisu i doboru danych testowych zalezy ocena
# do animacji dodac informacje o tym ktore wierzcholki sa aktualnie na stosie!
#ma byc kolorowanie wierzchokow w zaleznosci od jego rodzaju


#lab 7 sprawdzic dla duzych siatek!!