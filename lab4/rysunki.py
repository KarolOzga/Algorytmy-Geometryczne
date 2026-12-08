"""Rysunki do sprawozdania (img/*.pdf) i animacje obu algorytmów (gif/*.gif)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from PIL import Image

from ozga_4_kod import find_intersections, find_point_of_intersection, y_at
from slad import jedno_przeciecie, wszystkie_przeciecia
from zbiory import wczytaj

BASE = Path(__file__).resolve().parent
IMG, GIF = BASE / "img", BASE / "gif"
NIEB, CZER, ZIEL, POM = "royalblue", "crimson", "#2a9d4a", "darkorange"
SZARY, BLADY = "#9a9a9a", "#a9bfe8"
plt.rcParams.update({"font.size": 8, "mathtext.fontset": "cm", "font.family": "DejaVu Sans"})


def plansza(ax, podzialka=True):
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_aspect("equal")
    ax.set_xticks(range(0, 101, 20))
    ax.set_yticks(range(0, 101, 20))
    ax.tick_params(labelsize=6.5, length=2, width=0.5, color="#888", labelcolor="#444")
    ax.grid(True, color="#e4e4e4", linewidth=0.5)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set(linewidth=0.5, color="#888")


def podpis(ax, odcinek, numer, fs, nazwa="", color="black", odl=5):
    """Nazwa odcinka na przedłużeniu jego lewego końca."""
    p, q = odcinek
    if nazwa == "wielokrotne" and numer > 2:          # krótkie odcinki: nazwa nad środkiem
        ax.text((p[0] + q[0]) / 2, p[1] + 4.5, f"$s_{{{numer}}}$", fontsize=fs,
                ha="center", va="center", color=color, zorder=6)
        return
    if nazwa == "kolejnosc" and numer == 3:
        ax.text(p[0], p[1] + 5, "$s_3$", fontsize=fs, ha="center", va="center",
                color=color, zorder=6)
        return
    if nazwa == "stycznosc" and numer == 2 or nazwa == "wachlarz" and p[0] >= 50 \
            or nazwa == "wachlarz" and abs(q[1] - 50) > abs(p[1] - 50):
        p, q = q, p
    dx, dy = p[0] - q[0], p[1] - q[1]
    d = (dx * dx + dy * dy) ** 0.5
    ax.text(p[0] + odl * dx / d, p[1] + odl * dy / d, f"$s_{{{numer}}}$",
            fontsize=fs, ha="center", va="center", color=color, zorder=6)


def rysuj_odcinek(ax, o, color, lw=1.4, ls="-", ms=2.6, z=2):
    (x1, y1), (x2, y2) = o
    ax.plot([x1, x2], [y1, y2], ls, color=color, linewidth=lw, zorder=z)
    ax.plot([x1, x2], [y1, y2], "o", color=color, markersize=ms, zorder=z)


def punkt(ax, p, color=CZER, s=15, **kw):
    ax.scatter([p[0]], [p[1]], s=s, color=color, edgecolor="black", linewidth=0.5,
               zorder=5, **kw)


def rysunek_zbioru(nazwa, licz=True):
    odcinki = wczytaj(nazwa)
    fig, ax = plt.subplots(figsize=(2.55, 2.55))
    plansza(ax)
    for i, o in enumerate(odcinki):
        rysuj_odcinek(ax, o, NIEB)
        podpis(ax, o, i + 1, 8.5, nazwa)
    if licz:
        for p, _, _ in find_intersections(odcinki):
            punkt(ax, p)
    fig.savefig(IMG / f"{nazwa}.pdf", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def stan(ax, odcinki, x, T, para=None, fs=8, lw=1.4, nazwa=""):
    """Plansza z miotłą w położeniu x: odcinki przetworzone, aktywne, oczekujące."""
    plansza(ax)
    for i, o in enumerate(odcinki):
        if i in T:
            kolor, ls = ZIEL, "-"
        elif o[0][0] > x:
            kolor, ls = BLADY, "--"
        else:
            kolor, ls = SZARY, "-"
        wyr = para is not None and i in para
        rysuj_odcinek(ax, o, kolor, lw=lw * (1.6 if wyr else 1), ls=ls, z=3 if wyr else 2)
        podpis(ax, o, i + 1, fs, nazwa, color="black" if i in T else "#777")
    ax.axvline(x, color=POM, linewidth=1.3, zorder=4)


def rysunek_krokow():
    """Trzy chwile, w których odcinki s1 i s2 zbioru wielokrotne stają się sąsiednie."""
    odcinki = wczytaj("wielokrotne")
    kroki = list(wszystkie_przeciecia(odcinki))
    wybrane = [k for k, kr in enumerate(kroki)
               if any(set(p[:2]) == {0, 1} for p in kr[4])]
    assert len(wybrane) == 3
    przec = find_point_of_intersection(odcinki[0], odcinki[1])
    fig, axs = plt.subplots(1, 3, figsize=(7.3, 2.65))
    for lit, ax, k in zip("abc", axs, wybrane):
        x, _, (i,), T, _ = kroki[k]
        stan(ax, odcinki, x, T, para=(0, 1), fs=8.5, nazwa="wielokrotne")
        for j in (0, 1):
            punkt(ax, (x, y_at(odcinki[j], x)), color="white", s=14)
        punkt(ax, przec)
        ax.set_title(f"({lit}) koniec odcinka $s_{{{i + 1}}}$,  $x={x:g}$", fontsize=8.5, pad=4)
    fig.tight_layout(w_pad=1.2)
    fig.savefig(IMG / "wielokrotne_kroki.pdf", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def rysunek_stanu_miotly():
    odcinki = [((4, 22), (16, 12)), ((10, 60), (44, 52)), ((14, 80), (84, 34)),
               ((18, 30), (88, 62)), ((30, 12), (76, 18)), ((66, 72), (97, 36)),
               ((62, 88), (93, 82))]
    x, T = 52, [4, 3, 2]
    fig, ax = plt.subplots(figsize=(7.2, 2.75))
    for i, o in enumerate(odcinki):
        kolor, ls = (ZIEL, "-") if i in T else (BLADY, "--") if o[0][0] > x else (SZARY, "-")
        rysuj_odcinek(ax, o, kolor, lw=1.8, ls=ls, ms=3.5)
        (x1, y1), (x2, y2) = o
        ax.text(x1 - 1.6, y1 + 1.5, f"$s_{i + 1}$", fontsize=10, ha="center", va="center")
    ax.axvline(x, color=POM, linewidth=1.8)
    ax.text(x, 101, "miotła", color="black", ha="center", va="bottom", fontsize=8.5)
    punkt(ax, find_point_of_intersection(odcinki[2], odcinki[3]), s=34)
    ax.scatter(*find_point_of_intersection(odcinki[3], odcinki[5]), s=34, color="white",
               edgecolor=CZER, linewidth=1.2, zorder=5)
    ax.text(102, 78, "Stan $T$ (od góry):\n$s_3,\\ s_4,\\ s_5$", fontsize=9, va="center")
    ax.legend(handles=[
        Line2D([0], [0], color=SZARY, lw=1.8, label="przetworzone"),
        Line2D([0], [0], color=ZIEL, lw=1.8, label="aktywne (w $T$)"),
        Line2D([0], [0], color=BLADY, lw=1.8, ls="--", label="oczekujące"),
        Line2D([0], [0], color=CZER, marker="o", ls="", mec="black", ms=5.5,
               label="przecięcie wykryte"),
        Line2D([0], [0], color="white", marker="o", ls="", mec=CZER, ms=5.5,
               label="przecięcie nieznane")],
        loc="upper left", bbox_to_anchor=(1.0, 0.68), frameon=False, fontsize=8)
    ax.set_xlim(0, 101)
    ax.set_ylim(4, 100)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set(linewidth=0.5, color="#888")
    fig.savefig(IMG / "stan_miotly.pdf", bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


# ---------- animacje ----------

def opis_zdarzenia(typ, ids):
    if typ == 2:
        return f"przecięcie odcinków $s_{{{ids[0] + 1}}}$ i $s_{{{ids[1] + 1}}}$"
    return f"{('początek', 'koniec')[typ]} odcinka $s_{{{ids[0] + 1}}}$"


OPIS_PARY = {"brak": "brak przecięcia", "nowe": "przecięcie wykryte",
             "powtorne": "już wykryte, pominięte", "minione": "na lewo od miotły, pominięte"}


def animacja(nazwa, algorytm, plik, czas):
    odcinki = wczytaj(nazwa)
    kroki = list(algorytm(odcinki))
    jedno = algorytm is jedno_przeciecie
    razem = 2 * len(odcinki) if jedno else len(kroki)
    wykryte, klatki = {}, []
    for nr, (x, typ, ids, T, pary) in enumerate(kroki, start=1):
        for i, j, s in pary:
            if s == "nowe":
                wykryte[(i, j)] = find_point_of_intersection(odcinki[i], odcinki[j])
        fig = plt.figure(figsize=(8.4, 5.6), dpi=100)
        ax = fig.add_axes((0.05, 0.07, 0.60, 0.83))
        para = next(((i, j) for i, j, s in pary if s == "nowe"), None)
        stan(ax, odcinki, x, T, para, fs=11, lw=1.8, nazwa=nazwa)
        ax.set_title(f"Zdarzenie {nr} z {razem}: {opis_zdarzenia(typ, ids)}", fontsize=11)
        for p in wykryte.values():
            punkt(ax, p, s=36)
        biez = (find_point_of_intersection(odcinki[ids[0]], odcinki[ids[1]]) if typ == 2
                else odcinki[ids[0]][typ])
        punkt(ax, biez, color="gold", s=50)

        tx = 0.69
        stan_t = ",  ".join(f"$s_{{{i + 1}}}$" for i in reversed(T)) or "pusty"
        fig.text(tx, 0.87, "Stan $T$ (od góry):", fontsize=10, weight="bold")
        czesci = stan_t.split(",  ")
        for w in range(0, len(czesci), 6):
            fig.text(tx, 0.825 - 0.04 * (w // 6), ",  ".join(czesci[w:w + 6]), fontsize=11)
        fig.text(tx, 0.70, "Zbadane pary:", fontsize=10, weight="bold")
        for w, (i, j, s) in enumerate(pary):
            fig.text(tx, 0.655 - 0.04 * w, f"$s_{{{i + 1}}}$, $s_{{{j + 1}}}$: {OPIS_PARY[s]}",
                     fontsize=9.5)
        if not pary:
            fig.text(tx, 0.655, "żadne", fontsize=9.5)
        if jedno:
            wynik = ("PRZECIĘCIE ISTNIEJE, koniec" if wykryte else
                     "BRAK PRZECIĘĆ" if nr == razem else "jeszcze nie znaleziono")
        else:
            wynik = f"wykryte przecięcia: {len(wykryte)}"
        fig.text(tx, 0.52, "Wynik:", fontsize=10, weight="bold")
        fig.text(tx, 0.475, wynik, fontsize=10)
        fig.legend(handles=[
            Line2D([0], [0], color=POM, label="miotła"),
            Line2D([0], [0], color=ZIEL, lw=2, label="aktywne (w $T$)"),
            Line2D([0], [0], color=SZARY, lw=2, label="przetworzone"),
            Line2D([0], [0], color=BLADY, lw=2, ls="--", label="oczekujące"),
            Line2D([0], [0], color="gold", marker="o", ls="", mec="black", label="bieżące zdarzenie"),
            Line2D([0], [0], color=CZER, marker="o", ls="", mec="black", label="wykryte przecięcie")],
            loc="lower left", bbox_to_anchor=(tx - 0.015, 0.05), frameon=False, fontsize=9.5)
        fig.canvas.draw()
        klatki.append(Image.fromarray(np.asarray(fig.canvas.buffer_rgba()))
                      .convert("RGB").quantize(256, dither=Image.Dither.NONE))
        plt.close(fig)
    klatki[0].save(GIF / plik, save_all=True, append_images=klatki[1:],
                   duration=[czas] * (len(klatki) - 1) + [3500], loop=0)
    print(f"{plik}: {len(klatki)} klatek")


if __name__ == "__main__":
    IMG.mkdir(exist_ok=True)
    GIF.mkdir(exist_ok=True)
    for z in ["wachlarz", "kolejnosc", "sieczna", "wielokrotne", "krata", "losowe"]:
        rysunek_zbioru(z)
    for z in ["stycznosc", "wspolny_punkt"]:
        rysunek_zbioru(z, licz=False)
    rysunek_krokow()
    rysunek_stanu_miotly()
    for z in ["wachlarz", "wielokrotne"]:
        animacja(z, jedno_przeciecie, f"jedno_{z}.gif", 1200)
    for z, czas in [("kolejnosc", 1500), ("sieczna", 1000), ("wielokrotne", 1500),
                    ("krata", 600), ("losowe", 800)]:
        animacja(z, wszystkie_przeciecia, f"wszystkie_{z}.gif", czas)
