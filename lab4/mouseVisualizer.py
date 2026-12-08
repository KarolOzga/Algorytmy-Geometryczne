import json
from pathlib import Path

from ozga_4_kod import (
    generate_uniform_sections,
    find_intersections,
)

import matplotlib.pyplot as plt
from matplotlib.widgets import Button
from matplotlib.lines import Line2D
from PIL import Image


EPS = 1e-9
START, END, CROSS = 0, 1, 2     # typy zdarzeń
BOARD_X = (0, 100)
BOARD_Y = (0, 100)
BASE_DIR = Path(__file__).resolve().parent
JSON_DIR = BASE_DIR / "json"
IMG_DIR = BASE_DIR / "img"

TITLE = (
    "Klik - punkt (2 kliknięcia = odcinek) | Backspace - cofnij | "
    "R - losuj | G - GIF | P - PNG"
)


def artifact_path(filename, default_dir):
    path = Path(filename).expanduser()
    if path.is_absolute():
        return path
    if path.parent == Path("."):
        return default_dir / path
    return BASE_DIR / path


def normalize(section):
    """Lewy koniec (mniejsze x) zawsze pierwszy."""
    p, q = section
    return (p, q) if p[0] <= q[0] else (q, p)


class SegmentEditor:
    def __init__(self):
        self.sections = []          # lista ((x1, y1), (x2, y2))
        self.pending = None         # pierwszy kliknięty punkt nowego odcinka
        self.intersections = []     # wynik find_intersections

        self.fig, self.ax = plt.subplots(figsize=(10, 7))
        plt.subplots_adjust(left=0.06, right=0.74, bottom=0.2)

        self.fig.canvas.mpl_connect("button_press_event", self.on_click)
        self.fig.canvas.mpl_connect("key_press_event", self.on_key)

        buttons = [
            ("Zapisz", self.save_sections),
            ("Wczytaj", self.load_sections),
            ("Losuj", self.random_sections),
            ("Wyczyść", self.clear_sections),
            ("Stwórz GIF", self.create_sweep_gif),
            ("Zapisz PNG", self.save_png),
        ]
        width = 0.96 / len(buttons)
        self.buttons = []
        for k, (label, callback) in enumerate(buttons):
            ax = plt.axes([0.02 + k * width, 0.05, width - 0.01, 0.075])
            button = Button(ax, label)
            button.on_clicked(callback)
            self.buttons.append(button)   # referencja, żeby przyciski nie zniknęły

        self.redraw()

    # ---------- obsługa myszy i klawiatury ----------

    def x_is_used(self, x):
        """Czy jakiś istniejący koniec odcinka ma już (prawie) takie samo x."""
        for p, q in self.sections:
            if abs(p[0] - x) < EPS or abs(q[0] - x) < EPS:
                return True
        return False

    def on_click(self, event):
        if event.inaxes != self.ax or event.xdata is None or event.ydata is None:
            return

        point = (float(event.xdata), float(event.ydata))

        if self.x_is_used(point[0]):
            print("Odrzucono punkt: inny koniec odcinka ma już taką współrzędną x.")
            return

        if self.pending is None:
            self.pending = point
        else:
            if abs(self.pending[0] - point[0]) < EPS:
                print("Odrzucono punkt: odcinek byłby pionowy.")
                return
            self.sections.append(normalize((self.pending, point)))
            self.pending = None
            self.intersections = []

        self.redraw()

    def on_key(self, event):
        actions = {
            "backspace": self.undo,
            "escape": self.clear_sections,
            "r": self.random_sections,
            "g": self.create_sweep_gif,
            "s": self.save_sections,
            "l": self.load_sections,
            "p": self.save_png,
        }
        action = actions.get(event.key)
        if action:
            action(None)

    def undo(self, event):
        if self.pending is not None:
            self.pending = None
        elif self.sections:
            self.sections.pop()
        self.intersections = []
        self.redraw()

    # ---------- rysowanie ----------

    def configure_board(self, ax):
        ax.set_xlim(*BOARD_X)
        ax.set_ylim(*BOARD_Y)
        ax.set_aspect("equal", adjustable="box")
        ax.set_autoscale_on(False)
        ax.grid(True)

    def draw_scene(self, ax):
        self.configure_board(ax)

        for index, (p, q) in enumerate(self.sections):
            ax.plot([p[0], q[0]], [p[1], q[1]], "-o",
                    color="royalblue", linewidth=2, markersize=4)
            mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            # numeracja od 1
            ax.annotate(str(index + 1), mid, xytext=(4, 4),
                        textcoords="offset points", fontsize=8)

        if self.pending is not None:
            ax.plot(*self.pending, "o", color="orange", markersize=6)

        if self.intersections:
            xs = [point[0] for point, _, _ in self.intersections]
            ys = [point[1] for point, _, _ in self.intersections]
            ax.scatter(xs, ys, s=25, color="crimson",
                       edgecolor="black", zorder=3)

        ax.legend(
            handles=[
                Line2D([0], [0], color="royalblue", marker="o", label="Odcinek"),
                Line2D([0], [0], color="crimson", marker="o", linestyle="",
                       label="Punkt przecięcia"),
            ],
            loc="center left",
            bbox_to_anchor=(1.02, 0.5),
            borderaxespad=0,
            framealpha=1,
        )

    def redraw(self):
        self.ax.clear()
        self.ax.set_title(TITLE, fontsize=9)
        self.draw_scene(self.ax)
        self.fig.canvas.draw_idle()

    # ---------- dane: losowanie, zapis, odczyt ----------

    def clear_sections(self, event):
        self.sections = []
        self.pending = None
        self.intersections = []
        self.redraw()

    def random_sections(self, event):
        text = input("Ile odcinków wylosować? [20]: ").strip()
        try:
            n = int(text) if text else 20
        except ValueError:
            print("Niepoprawna liczba.")
            return

        sections = generate_uniform_sections(BOARD_X[1], BOARD_Y[1], n)
        self.sections = [normalize(s) for s in sections]
        self.pending = None
        self.intersections = []
        self.redraw()
        print(f"Wylosowano {n} odcinków.")

    def save_sections(self, event):
        if not self.sections:
            print("Brak odcinków do zapisania.")
            return

        filename = input("Podaj nazwę pliku do zapisu [json/sections.json]: ").strip()
        if not filename:
            filename = "sections.json"
        path = artifact_path(filename, JSON_DIR)

        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"sections": self.sections}, indent=4),
                        encoding="utf-8")
        print(f"Zapisano {len(self.sections)} odcinków do pliku: {path}")

    def load_sections(self, event):
        """
        Obsługiwane formaty:
        - .json: {"sections": [[[x1, y1], [x2, y2]], ...]} albo sama lista,
        - .in / .txt: w każdej linii "x1 y1 x2 y2" (jak pliki testowe).
        """
        filename = input("Podaj nazwę pliku do wczytania [json/sections.json]: ").strip()
        if not filename:
            filename = "sections.json"
        path = artifact_path(filename, JSON_DIR)

        if not path.exists():
            print(f"Plik nie istnieje: {path}")
            return

        try:
            if path.suffix.lower() == ".json":
                data = json.loads(path.read_text(encoding="utf-8"))
                raw = data["sections"] if isinstance(data, dict) else data
                sections = [((float(p[0]), float(p[1])), (float(q[0]), float(q[1])))
                            for p, q in raw]
            else:
                sections = []
                for line in path.read_text(encoding="utf-8").splitlines():
                    if not line.strip():
                        continue
                    x1, y1, x2, y2 = map(float, line.split())
                    sections.append(((x1, y1), (x2, y2)))
        except (ValueError, KeyError, TypeError) as exc:
            print(f"Nie udało się odczytać pliku: {exc}")
            return

        self.sections = [normalize(s) for s in sections]
        self.pending = None
        self.intersections = []
        self.fit_board()
        self.redraw()
        print(f"Wczytano {len(self.sections)} odcinków z pliku: {path}")

    def fit_board(self):
        """Dopasowuje planszę, gdy wczytane odcinki wychodzą poza 0..100."""
        global BOARD_X, BOARD_Y
        xs = [c[0] for s in self.sections for c in s]
        ys = [c[1] for s in self.sections for c in s]
        if not xs:
            return
        if min(xs) < BOARD_X[0] or max(xs) > BOARD_X[1] or \
           min(ys) < BOARD_Y[0] or max(ys) > BOARD_Y[1]:
            mx = (max(xs) - min(xs)) * 0.05 or 1
            my = (max(ys) - min(ys)) * 0.05 or 1
            BOARD_X = (min(xs) - mx, max(xs) + mx)
            BOARD_Y = (min(ys) - my, max(ys) + my)

    # ---------- algorytmy ----------

    def number_from_one(self, intersections):
        """
        Ujednolica numery odcinków z find_intersections do numeracji od 1.
        Wejście może liczyć od 0 albo od 1: wybieramy wariant, przy którym
        punkty przecięcia leżą na wskazanych odcinkach.
        """
        def error(base):
            total = 0.0
            for (x, y), i, j in intersections:
                for k in (i - base, j - base):
                    if not 0 <= k < len(self.sections):
                        return float("inf")
                    (x1, y1), (x2, y2) = self.sections[k]
                    total += abs(y1 + (y2 - y1) * (x - x1) / (x2 - x1) - y)
            return total

        shift = 1 - min((0, 1), key=error)
        return [(point, i + shift, j + shift) for point, i, j in intersections]

    def detection_steps(self, events):
        """
        Dla każdego przecięcia zwraca numer kroku, w którym wpada ono do Q,
        czyli w którym jego odcinki po raz pierwszy sąsiadują w T.
        Wynik: {frozenset({i, j}): krok}, numeracja odcinków od 1.
        """
        def y_at(i, x):
            (x1, y1), (x2, y2) = self.sections[i - 1]
            return y1 + (y2 - y1) * (x - x1) / (x2 - x1)

        crossing = {frozenset(ids) for _, kind, _, _, ids in events if kind == CROSS}
        steps = {}
        active = set()
        for step, (x, kind, _, _, ids) in enumerate(events, start=1):
            if kind == START:
                active.update(ids)
            elif kind == END:
                active.difference_update(ids)
            else:
                # zabezpieczenie (np. 3 odcinki w jednym punkcie):
                # najpóźniej w chwili obsługi samego przecięcia
                steps.setdefault(frozenset(ids), step)

            # Między zdarzeniami kolejność w T jest stała, więc liczymy ją
            # w połowie drogi do następnego zdarzenia.
            next_x = next((e[0] for e in events[step:] if e[0] > x + EPS), x)
            mid_x = (x + next_x) / 2
            order = sorted(active, key=lambda i: y_at(i, mid_x))
            for pair in map(frozenset, zip(order, order[1:])):
                if pair in crossing:
                    steps.setdefault(pair, step)
        return steps

    def create_sweep_gif(self, event):
        """
        Animacja zamiatania: jedna klatka na każde zdarzenie
        (początek odcinka, koniec odcinka, punkt przecięcia).
        Kolory odcinków odpowiadają podziałowi z wykładu:
        przetworzone / aktywne (w T) / oczekujące.
        """
        if len(self.sections) < 2:
            print("Potrzebne są co najmniej 2 odcinki.")
            return

        filename = input("Podaj nazwę pliku GIF [img/sweep.gif]: ").strip()
        if not filename:
            filename = "sweep.gif"
        if not filename.lower().endswith(".gif"):
            filename += ".gif"
        path = artifact_path(filename, IMG_DIR)

        intersections = self.number_from_one(find_intersections(self.sections))
        self.intersections = intersections
        self.redraw()

        events = []
        for index, (p, q) in enumerate(self.sections):
            i = index + 1
            events.append((p[0], START, f"początek odcinka {i}", p, (i,)))
            events.append((q[0], END, f"koniec odcinka {i}", q, (i,)))
        for (x, y), i, j in intersections:
            events.append((x, CROSS, f"przecięcie odcinków {i} i {j}", (x, y), (i, j)))
        events.sort(key=lambda e: (e[0], e[1]))
        detected_at = self.detection_steps(events)

        y_low, y_high = BOARD_Y
        gif_frames = []
        for step, (sweep_x, _, label, point, _) in enumerate(events, start=1):
            fig, ax = plt.subplots(figsize=(8, 6), dpi=120)
            fig.subplots_adjust(left=0.08, right=0.70, top=0.90, bottom=0.08)
            self.configure_board(ax)
            ax.set_title(f"Krok {step}/{len(events)}: {label}", fontsize=10)

            active = 0
            for index, (p, q) in enumerate(self.sections):
                if q[0] < sweep_x:
                    color, width = "darkgray", 1.5          # przetworzony
                elif p[0] <= sweep_x:
                    color, width = "limegreen", 2.5         # aktywny (w T)
                    active += 1
                else:
                    color, width = "lightsteelblue", 1.5    # oczekujący
                ax.plot([p[0], q[0]], [p[1], q[1]], "-o",
                        color=color, linewidth=width, markersize=3)
                mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                ax.annotate(str(index + 1), mid, xytext=(4, 4),
                            textcoords="offset points", fontsize=8)

            ax.plot([sweep_x, sweep_x], [y_low, y_high],
                    color="orange", linewidth=1.5, linestyle="--")

            # przecięcie rysujemy od momentu trafienia do Q, a nie dojścia miotły
            found = [pt for pt, i, j in intersections
                     if detected_at[frozenset((i, j))] <= step]
            if found:
                ax.scatter([pt[0] for pt in found], [pt[1] for pt in found],
                           s=25, color="crimson", edgecolor="black", zorder=3)

            ax.scatter([point[0]], [point[1]], s=40, color="gold",
                       edgecolor="black", zorder=4)

            ax.legend(
                handles=[
                    Line2D([0], [0], color="orange", linestyle="--", label="Miotła"),
                    Line2D([0], [0], color="gold", marker="o", linestyle="",
                           markeredgecolor="black", label="Bieżące zdarzenie"),
                    Line2D([0], [0], color="limegreen", linewidth=2.5,
                           label=f"Aktywne, w T ({active})"),
                    Line2D([0], [0], color="darkgray", label="Przetworzone"),
                    Line2D([0], [0], color="lightsteelblue", label="Oczekujące"),
                    Line2D([0], [0], color="crimson", marker="o", linestyle="",
                           markeredgecolor="black",
                           label=f"Wykryte przecięcia ({len(found)})"),
                ],
                loc="center left",
                bbox_to_anchor=(1.02, 0.5),
                borderaxespad=0,
                framealpha=1,
            )

            fig.canvas.draw()
            frame = Image.frombuffer(
                "RGBA", fig.canvas.get_width_height(),
                fig.canvas.buffer_rgba(), "raw", "RGBA", 0, 1,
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
            optimize=False,
        )
        print(f"Zapisano GIF ({len(gif_frames)} klatek) do pliku: {path}")

    def save_png(self, event):
        if not self.sections:
            print("Brak odcinków do zapisania.")
            return

        filename = input("Podaj nazwę pliku PNG [img/sections.png]: ").strip()
        if not filename:
            filename = "sections.png"
        if not filename.lower().endswith(".png"):
            filename += ".png"
        path = artifact_path(filename, IMG_DIR)

        if len(self.sections) >= 2:
            self.intersections = find_intersections(self.sections)
            self.redraw()

        fig, ax = plt.subplots(figsize=(8, 6), dpi=120)
        fig.subplots_adjust(left=0.08, right=0.72, top=0.90, bottom=0.08)
        if self.intersections:
            ax.set_title(f"Odcinki i punkty przecięć ({len(self.intersections)})")
        else:
            ax.set_title(f"Odcinki ({len(self.sections)})")
        self.draw_scene(ax)

        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, bbox_inches="tight")
        plt.close(fig)
        print(f"Zapisano obraz do pliku: {path}")


if __name__ == "__main__":
    editor = SegmentEditor()
    plt.show()



"""
cw3 sprawdza czy przypadkiem odcinki nie sa przechowywane tylko po wspolrzednych poczatku
"""