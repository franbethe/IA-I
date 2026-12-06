"""Reproducible experiments for both problems.

Usage:
    python benchmark.py

Saves the figures to figures/ and prints the result tables.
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
        ("BFS", 1, 0), ("DFS", 2, 0), ("Uniform cost", 3, 0),
        ("Greedy (Manhattan)", 5, 2), ("A* (Euclidean)", 6, 1), ("A* (Manhattan)", 6, 2),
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

    optimo = coste["Uniform cost"]
    filas = []
    for nombre, *_ in metodos:
        exceso = statistics.mean(c / o for c, o in zip(coste[nombre], optimo)) - 1
        filas.append((nombre, statistics.mean(nodos[nombre]), statistics.mean(coste[nombre]),
                      100 * exceso, 1000 * statistics.mean(tiempo[nombre])))

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    nombres = [f[0] for f in filas]
    ax[0].bar(nombres, [f[1] for f in filas], color="#4C72B0")
    ax[0].set_title("Expanded nodes (mean)")
    ax[1].bar(nombres, [f[3] for f in filas], color="#DD8452")
    ax[1].set_title("Cost above optimum (%)")
    for a in ax:
        a.tick_params(axis="x", rotation=35)
        for lbl in a.get_xticklabels():
            lbl.set_ha("right")
        a.grid(axis="y", alpha=0.3)
    fig.suptitle(f"{dim[0]}×{dim[1]}×{dim[2]} maze, {int(porc*100)} % walls, {ensayos} instances")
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
        ("Hill climbing", mt.PMPBasica),
        ("Stochastic hill climbing", mt.PMPEstocastica),
        ("Simulated annealing", mt.RecocidoSimulado),
        ("Genetic algorithm", mt.AlgoritmoGenetico),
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
    ax.set_ylabel("% of optimal matching")
    ax.set_title(f"{n_clientes} people, {ensayos} random instances")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig("figures/matching_benchmark.png", dpi=150)
    return filas


if __name__ == "__main__":
    random.seed(SEED)
    np.random.seed(SEED)

    print("3D maze")
    print("| Method | Expanded nodes | Mean cost | Cost above optimum | Time (ms) |")
    print("|---|---:|---:|---:|---:|")
    for n, nod, c, e, t in experimento_laberinto():
        print(f"| {n} | {nod:.0f} | {c:.1f} | {e:.1f} % | {t:.1f} |")

    print("\nMatching")
    print("| Method | Mean (% of optimum) | Worst case | Time (ms) |")
    print("|---|---:|---:|---:|")
    for n, m, peor, t in experimento_emparejamiento():
        print(f"| {n} | {m:.1f} % | {peor:.1f} % | {t:.0f} |")
