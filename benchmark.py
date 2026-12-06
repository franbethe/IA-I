"""Experimentos reproducibles para los dos problemas.

Uso:
    python benchmark.py

Guarda las figuras en figures/ e imprime las tablas de resultados.
"""
import contextlib
import io
import random
import statistics
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import cube_escape as ce
import matching as mt
from search import InstrumentedProblem

SEED = 2025


def experimento_laberinto(dim=(6, 6, 6), porc=0.25, max_visc=9, ensayos=30):
    metodos = [
        ("Anchura", 1, 0), ("Profundidad", 2, 0), ("Coste uniforme", 3, 0),
        ("Voraz (Manhattan)", 5, 2), ("A* (euclídea)", 6, 1), ("A* (Manhattan)", 6, 2),
    ]
    nodos = {m[0]: [] for m in metodos}
    coste = {m[0]: [] for m in metodos}
    tiempo = {m[0]: [] for m in metodos}
    for _ in range(ensayos):
        with contextlib.redirect_stdout(io.StringIO()):
            base = ce.CUBE_Escape(ce.Laberinto(dim), True, porc, max_visc)
        for nombre, opt, h in metodos:
            problema = InstrumentedProblem(base)
            t0 = time.perf_counter()
            sol = ce.resolver_laberinto(problema, opt, h)
            tiempo[nombre].append(time.perf_counter() - t0)
            nodos[nombre].append(problema.succs)
            coste[nombre].append(sol.path_cost)

    optimo = coste["Coste uniforme"]
    filas = []
    for nombre, *_ in metodos:
        exceso = statistics.mean(c / o for c, o in zip(coste[nombre], optimo)) - 1
        filas.append((nombre, statistics.mean(nodos[nombre]), statistics.mean(coste[nombre]),
                      100 * exceso, 1000 * statistics.mean(tiempo[nombre])))

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    nombres = [f[0] for f in filas]
    ax[0].bar(nombres, [f[1] for f in filas], color="#4C72B0")
    ax[0].set_title("Nodos expandidos (media)")
    ax[1].bar(nombres, [f[3] for f in filas], color="#DD8452")
    ax[1].set_title("Exceso de coste sobre el óptimo (%)")
    for a in ax:
        a.tick_params(axis="x", rotation=35)
        for lbl in a.get_xticklabels():
            lbl.set_ha("right")
        a.grid(axis="y", alpha=0.3)
    fig.suptitle(f"Laberinto {dim[0]}×{dim[1]}×{dim[2]}, {int(porc*100)} % de muros, {ensayos} instancias")
    fig.tight_layout()
    fig.savefig("figures/maze_benchmark.png", dpi=150)
    return filas


def experimento_emparejamiento(n_clientes=20, ensayos=30):
    hp = {
        "max_deam": 20, "t_ini": 1000, "enfriamiento": 0.95, "t_fin": 0.01,
        "tam_poblacion": 20, "n_iteraciones": 100, "plan": 1,
        "selPMPE": 1, "selRS": 1, "selAG": 1, "prob_mut": 0.1,
    }
    metodos = [
        ("Escalada", mt.PMPBasica),
        ("Escalada estocástica", mt.PMPEstocastica),
        ("Recocido simulado", mt.RecocidoSimulado),
        ("Algoritmo genético", mt.AlgoritmoGenetico),
    ]
    ratio = {m[0]: [] for m in metodos}
    tiempo = {m[0]: [] for m in metodos}
    for _ in range(ensayos):
        matriz = mt.generar_problema_aleatorio(n_clientes)
        exacta = mt.SolucionExacta(n_clientes, matriz, hp)
        optimo = exacta.value(exacta.resolver())
        for nombre, clase in metodos:
            problema = clase(n_clientes, matriz, hp)
            t0 = time.perf_counter()
            sol = problema.resolver()
            tiempo[nombre].append(time.perf_counter() - t0)
            ratio[nombre].append(100 * problema.value(sol) / optimo)

    filas = [(n, statistics.mean(ratio[n]), min(ratio[n]), 1000 * statistics.mean(tiempo[n]))
             for n, _ in metodos]

    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.boxplot([ratio[n] for n, _ in metodos], tick_labels=[n for n, _ in metodos])
    ax.set_ylabel("% del emparejamiento óptimo")
    ax.set_title(f"{n_clientes} personas, {ensayos} instancias aleatorias")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig("figures/matching_benchmark.png", dpi=150)
    return filas


if __name__ == "__main__":
    random.seed(SEED)
    np.random.seed(SEED)

    print("Laberinto 3D")
    print("| Método | Nodos expandidos | Coste medio | Exceso sobre el óptimo | Tiempo (ms) |")
    print("|---|---:|---:|---:|---:|")
    for n, nod, c, e, t in experimento_laberinto():
        print(f"| {n} | {nod:.0f} | {c:.1f} | {e:.1f} % | {t:.1f} |")

    print("\nEmparejamiento")
    print("| Método | Media (% del óptimo) | Peor caso | Tiempo (ms) |")
    print("|---|---:|---:|---:|")
    for n, m, peor, t in experimento_emparejamiento():
        print(f"| {n} | {m:.1f} % | {peor:.1f} % | {t:.0f} |")
