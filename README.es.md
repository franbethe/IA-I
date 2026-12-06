# Búsqueda y optimización

[English](README.md) · **Español**

Dos problemas clásicos de inteligencia artificial resueltos y comparados en Python: caminos mínimos en un laberinto 3D con costes, y emparejamiento de máxima afinidad mediante metaheurísticas de búsqueda local. Cada método heurístico se compara con una solución exacta, así que los resultados muestran cuánto se acerca al óptimo y a qué coste.

## 1. Camino mínimo en un laberinto 3D (`cube_escape.py`)

**Problema.** El laberinto es una rejilla 3D de celdas. Algunas son muros; el resto tienen una *viscosidad* entre 1 y un máximo, que es el coste de entrar en ellas. El objetivo es encontrar el camino más barato entre una entrada y una salida, ambas en el borde, moviéndose en las seis direcciones de los ejes.

**Enfoque.** El laberinto se modela como un problema de búsqueda: el estado es una celda, las acciones son las celdas vecinas libres y el coste de cada paso es la viscosidad de la celda de destino. Las instancias aleatorias se generan con una proporción objetivo de muros y garantizando siempre un camino entre la entrada y la salida. El programa compara búsqueda no informada (anchura, profundidad, coste uniforme, profundización iterativa) e informada (voraz, A*, RBFS) con las heurísticas euclídea y Manhattan.

Como cada movimiento cuesta al menos 1, la distancia Manhattan nunca sobreestima el coste restante. Por tanto, A* con esta heurística es óptimo, y la búsqueda de coste uniforme se usa como referencia.

**Resultados** (30 laberintos aleatorios de 6×6×6, 25 % de muros, viscosidad 1–9):

| Método | Nodos expandidos | Coste medio | Exceso sobre el óptimo |
|---|---:|---:|---:|
| Anchura | 63 | 31.1 | 22.6 % |
| Profundidad | 68 | 198.9 | 834.3 % |
| Coste uniforme | 91 | 25.1 | 0.0 % |
| Voraz (Manhattan) | 7 | 32.6 | 27.9 % |
| A* (euclídea) | 71 | 25.1 | 0.0 % |
| A* (Manhattan) | 63 | 25.1 | 0.0 % |

![Comparación en el laberinto](figures/maze_benchmark.png)

A* con la heurística Manhattan encuentra el camino óptimo expandiendo un 30 % menos de nodos que la búsqueda de coste uniforme. La distancia euclídea también es admisible, pero da menos información y expande más nodos. La búsqueda voraz es muy rápida, pero sus caminos cuestan un 28 % más que el óptimo. La búsqueda en profundidad encuentra un camino, pero ignora por completo los costes.

## 2. Emparejamiento de máxima afinidad (`matching.py`)

**Problema.** Un número par $n$ de personas debe repartirse en parejas. La afinidad de la persona $i$ hacia la persona $j$ es $a_{ij}$, y el valor de un emparejamiento $M$ es

$$
f(M) = \sum_{\{i,j\} \in M} \left(a_{ij} + a_{ji}\right).
$$

Es un problema de emparejamiento perfecto de peso máximo en un grafo completo. Se puede resolver de forma exacta en tiempo polinómico, lo que lo convierte en un buen banco de pruebas: el resultado de cada heurística se puede comparar con el óptimo real.

**Enfoque.** Una solución es una lista de $n/2$ parejas. Dos parejas $\{a,b\},\{c,d\}$ generan dos vecinos, $\{a,c\},\{b,d\}$ y $\{a,d\},\{b,c\}$, así que cada solución tiene $n(n-2)/4$ vecinos. Sobre este vecindario se implementan cuatro métodos:

- **Escalada por máxima pendiente**, con un límite de movimientos laterales consecutivos.
- **Escalada estocástica**, que elige entre los vecinos que mejoran por ruleta o de forma uniforme.
- **Recocido simulado**, con planes de enfriamiento exponencial $T_{k+1} = \alpha T_k$, lineal $T_{k+1} = T_k - \alpha$ y logarítmico $T_{k+1} = T_k / (1 + \alpha T_k)$.
- **Algoritmo genético**, con un cruce de dos puntos que conserva el orden, adaptado a emparejamientos para que todos los hijos sean válidos, y una mutación que recombina dos parejas al azar.

El óptimo exacto se calcula con el algoritmo de Edmonds (`networkx.max_weight_matching`).

**Resultados** (30 instancias aleatorias, 20 personas, afinidades 0–99, hiperparámetros por defecto):

| Método | Media (% del óptimo) | Peor caso | Tiempo (ms) |
|---|---:|---:|---:|
| Escalada | 97.4 % | 92.9 % | 3 |
| Escalada estocástica | 96.7 % | 87.7 % | 10 |
| Recocido simulado | 95.3 % | 90.2 % | 135 |
| Algoritmo genético | 87.0 % | 81.8 % | 222 |

![Comparación en el emparejamiento](figures/matching_benchmark.png)

En este problema el vecindario es muy eficaz: la escalada simple se queda a un 3 % del óptimo en unos pocos milisegundos. El recocido simulado explora más, pero con el plan de enfriamiento por defecto no compensa su mayor coste. El algoritmo genético es el más débil: es probable que el cruce rompa parejas buenas, y 100 generaciones con una población de 20 no bastan para recuperarlas.

## Ejecución

Requiere Python 3.12 o superior.

```bash
pip install -r requirements.txt
python benchmark.py        # reproduce las tablas y figuras anteriores (semilla fija)
python cube_escape.py      # interactivo: resolver un laberinto o comparar métodos
python matching.py         # interactivo: ajustar hiperparámetros y comparar métodos
```

## Archivos

| Archivo | Contenido |
|---|---|
| `cube_escape.py` | Modelo del laberinto 3D, generador de instancias aleatorias y comparación de métodos de búsqueda |
| `matching.py` | Problema de emparejamiento, métodos de búsqueda local y solución exacta |
| `benchmark.py` | Experimentos no interactivos que generan los resultados anteriores |
| `search.py`, `utils.py` | Framework de búsqueda de [aima-python](https://github.com/aimacode/aima-python) (licencia MIT), sin modificar |

## Contexto

Desarrollado junto a Miguel Prieto Martínez para la asignatura de Inteligencia Artificial I del Doble Grado en Matemáticas e Ingeniería Informática de la Universidad Complutense de Madrid.
