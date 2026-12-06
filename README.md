# Search and Optimization

**English** · [Español](README.es.md)

Two classical AI problems solved and benchmarked in Python: shortest paths in a weighted 3D maze, and maximum-affinity pairing with local search metaheuristics. Each heuristic method is compared against an exact solution, so the results show how close it gets to the optimum and at what cost.

## 1. Shortest path in a 3D maze (`cube_escape.py`)

**Problem.** A maze is a 3D grid of cells. Some cells are walls; the rest have a *viscosity* between 1 and a maximum, which is the cost of entering them. The goal is the cheapest path from an entrance to an exit, both on the boundary, moving along the six axis directions.

**Approach.** The maze is modelled as a search problem: the state is a cell, the actions are the free neighbouring cells and the step cost is the viscosity of the destination. Random instances are generated with a target fraction of walls, and a path between entrance and exit is always guaranteed. The program compares uninformed search (BFS, DFS, uniform cost, iterative deepening) and informed search (greedy, A*, RBFS) with the Euclidean and Manhattan heuristics.

Since every move costs at least 1, the Manhattan distance never overestimates the remaining cost. A* with this heuristic is therefore optimal, and uniform-cost search is used as the reference.

**Results** (30 random 6×6×6 mazes, 25 % walls, viscosity 1–9):

| Method | Expanded nodes | Mean cost | Cost above optimum |
|---|---:|---:|---:|
| BFS | 63 | 31.1 | 22.6 % |
| DFS | 68 | 198.9 | 834.3 % |
| Uniform cost | 91 | 25.1 | 0.0 % |
| Greedy (Manhattan) | 7 | 32.6 | 27.9 % |
| A* (Euclidean) | 71 | 25.1 | 0.0 % |
| A* (Manhattan) | 63 | 25.1 | 0.0 % |

![Maze benchmark](figures/maze_benchmark.png)

A* with the Manhattan heuristic finds the optimal path while expanding about 30 % fewer nodes than uniform-cost search. The Euclidean distance is also admissible but less informed, so it expands more nodes. Greedy search is very fast but its paths cost about 28 % more than the optimum. DFS finds a path but ignores costs completely.

## 2. Maximum-affinity pairing (`matching.py`)

**Problem.** An even number $n$ of people must be split into pairs. The affinity of person $i$ towards person $j$ is $a_{ij}$, and the value of a pairing $M$ is

$$
f(M) = \sum_{\{i,j\} \in M} \left(a_{ij} + a_{ji}\right).
$$

This is a maximum-weight perfect matching on a complete graph. It can be solved exactly in polynomial time, which makes it a good testbed: the result of each heuristic can be compared with the true optimum.

**Approach.** A solution is a list of $n/2$ pairs. Two pairs $\{a,b\},\{c,d\}$ generate two neighbours, $\{a,c\},\{b,d\}$ and $\{a,d\},\{b,c\}$, so every solution has $n(n-2)/4$ neighbours. Four methods are implemented on top of this neighbourhood:

- **Hill climbing** (steepest ascent), with a limit on consecutive sideways moves.
- **Stochastic hill climbing**, which picks among the improving neighbours by roulette or uniform selection.
- **Simulated annealing**, with exponential $T_{k+1} = \alpha T_k$, linear $T_{k+1} = T_k - \alpha$ and logarithmic $T_{k+1} = T_k / (1 + \alpha T_k)$ cooling schedules.
- **Genetic algorithm**, with an order-preserving two-point crossover adapted to pairings, so that every child is a valid matching, and a mutation that recombines two random pairs.

The exact optimum is computed with the blossom algorithm (`networkx.max_weight_matching`).

**Results** (30 random instances, 20 people, affinities 0–99, default hyperparameters):

| Method | Mean (% of optimum) | Worst case | Time (ms) |
|---|---:|---:|---:|
| Hill climbing | 97.4 % | 92.9 % | 3 |
| Stochastic hill climbing | 96.7 % | 87.7 % | 10 |
| Simulated annealing | 95.3 % | 90.2 % | 135 |
| Genetic algorithm | 87.0 % | 81.8 % | 222 |

![Matching benchmark](figures/matching_benchmark.png)

For this problem the neighbourhood is very effective: simple hill climbing gets within about 3 % of the optimum in a few milliseconds. Simulated annealing explores more but, with the default schedule, does not compensate for its higher cost. The genetic algorithm is the weakest: the crossover is likely to break good pairs, and 100 generations with a population of 20 are not enough to recover them.

## Running

Requires Python 3.12 or later.

```bash
pip install -r requirements.txt
python benchmark.py        # reproduces the tables and figures above (fixed seed)
python cube_escape.py      # interactive: solve a maze or compare methods
python matching.py         # interactive: tune hyperparameters and compare methods
```

The interactive programs are in Spanish.

## Files

| File | Content |
|---|---|
| `cube_escape.py` | 3D maze model, random instance generator and comparison of search methods |
| `matching.py` | Pairing problem, local search methods and exact solution |
| `benchmark.py` | Non-interactive experiments that produce the results above |
| `search.py`, `utils.py` | Search framework from [aima-python](https://github.com/aimacode/aima-python) (MIT licence), used unchanged |

## Context

Developed with Miguel Prieto Martínez for the Artificial Intelligence I course of the Double Degree in Mathematics and Computer Science at Universidad Complutense de Madrid.
