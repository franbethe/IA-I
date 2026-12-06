import random
import networkx as nx
import numpy as np
import matplotlib.pyplot as plt
from search import Problem
from utils import probability, argmax_random_tie

MAX_AFINIDAD = 100

PLANES_DE_ENFRIAMIENTO = {
        1: lambda T, a: T * a,           
        2: lambda T, a: T - a,           
        3: lambda T, a: T / (1 + a * T)
    }

class ProblemaAbstracto(Problem):
    def __init__(self, n, m, hiper_parametros):
        self.n = n
        self.inicial = self.solucion_inicial(n)
        self.matriz = m
        self.hp = hiper_parametros
        
    def solucion_inicial(self, n): 
        personas = list(range(n))
        random.shuffle(personas)
        emparejamiento = []
        for i in range(0, n, 2):
            pareja = (min(personas[i], personas[i+1]), max(personas[i], personas[i+1]))
            emparejamiento.append(pareja)
        return emparejamiento
    
    def actions(self, state):
        vecinos = []
        emparejamiento = list(state)
        for i in range(len(emparejamiento)):
            for j in range(i+1, len(emparejamiento)):
                vecino1, vecino2 = intercambiar_parejas(emparejamiento, i, j)
                vecinos.append(vecino1)
                vecinos.append(vecino2)
        return vecinos
    
    def resolver(self):
        raise NotImplementedError

    def value(self, state):
        return sum(self.matriz[i][j] + self.matriz[j][i] for i, j in state)

class PMPBasica(ProblemaAbstracto):
    def resolver(self): 
        return self.hill_climbing(0, self.hp["max_deam"])
    
    def hill_climbing(self, curr_deam, max_deam):
        current = self.inicial
        while curr_deam < max_deam:
            neighbors = self.actions(current)
            if not neighbors:
                break
            neighbor = argmax_random_tie(neighbors, key=lambda x: self.value(x))
            if self.value(neighbor) == self.value(current):
                curr_deam += 1
            else:
                if self.value(neighbor) < self.value(current):
                    break
                curr_deam = 0
            current = neighbor
        return current
    
class PMPEstocastica(ProblemaAbstracto):
    def resolver(self):
        actual = self.inicial
        while True:
            vecinos = self.actions(actual)
            mejores_vecinos = [(n, self.value(n)) for n in vecinos if self.value(n) > self.value(actual)]
            if not mejores_vecinos:
                return actual
            actual = seleccion(self.hp["selPMPE"], mejores_vecinos)
    
class RecocidoSimulado(ProblemaAbstracto):
    def resolver(self):
        fun = PLANES_DE_ENFRIAMIENTO.get(self.hp["plan"], PLANES_DE_ENFRIAMIENTO[1])
        return self.simulated_annealing(fun)

    def simulated_annealing(self, fun):
        actual = self.inicial
        T = self.hp["t_ini"]
        while T > self.hp["t_fin"]:
            vecinos = self.actions(actual)
            if not vecinos:
                return actual
            soluciones_vecinas = [(n, self.value(n)) for n in vecinos]
            siguiente = seleccion(self.hp["selRS"], soluciones_vecinas)
            delta_e = self.value(siguiente) - self.value(actual)
            if delta_e > 0 or probability(np.exp(delta_e / T)):
                actual = siguiente
            T = fun(T, self.hp["enfriamiento"])
        return actual

class AlgoritmoGenetico(ProblemaAbstracto):

    def resolver(self):
        ngen=self.hp["n_iteraciones"]
        pmut=self.hp["prob_mut"]
        population = [self.inicial]
        best = -1
        best_individual = None
        while len(population) < self.hp["tam_poblacion"]:
            individual = self.inicial
            for _ in range(random.randint(1, 5)):
                actions = self.actions(individual)
                if actions:
                    individual = random.choice(actions)
            population.append(individual)
            fitness = self.value(individual)
            if(fitness>best):
                best = fitness
                best_individual=individual
        return self.genetic_algorithm(population, self.value, best, best_individual, ngen=ngen, pmut=pmut)
    
    def genetic_algorithm(self, population, fitness_fn, best, best_individual, ngen=1000, pmut=0.1):
        for i in range(ngen):
            new_population = []
            for k in range(len(population)):
                pop = [(n, self.value(n)) for n in population]
                parent1 = seleccion(self.hp["selAG"], pop)
                parent2 = seleccion(self.hp["selAG"], pop)
                child = self.cruce2pt(parent1, parent2)
                child2 = self.mutate(child, pmut)
                new_population.append(child2)
                fitness = fitness_fn(child2)
                if(fitness > best):
                    best = fitness
                    best_individual=child2
            population = new_population
        return best_individual
    
    def cruce2pt(self, parent1, parent2):
        p1 = self.to_list(parent1)
        p2 = self.to_list(parent2) 
        n = len(p1)
        punto1 = random.randint(0, n-1)
        punto2 = random.randint(punto1, n-1)
        child = [None] * n
        child[punto1:punto2+1] =p1[punto1:punto2+1]
        current_pos = (punto2 + 1) % n
        for i in range(n):
            element = p2[(punto2 + 1 + i) % n]
            if element not in child:
                child[current_pos] = element
                current_pos = (current_pos + 1) % n
        return self.to_parejas(child)
    
    def mutate(self, child, pmut):
        if random.uniform(0, 1) >= pmut:
            return child
        mutated = child.copy()
        i, j = random.sample(range(len(mutated)), 2)
        mutated1, mutated2 = intercambiar_parejas(mutated, i, j)
        return mutated2
    
    def to_list(self, parejas):
        result = []
        for pair in parejas:
            result.extend(pair)
        return result
    
    def to_parejas(self, lista):
        parejas = []
        for i in range(0, len(lista), 2):
            pair = (min(lista[i], lista[i+1]), 
                    max(lista[i], lista[i+1]))
            parejas.append(pair)
        return parejas

class SolucionExacta(ProblemaAbstracto):
    def resolver(self):
        M = np.array(self.matriz)
        M = M + M.T
        G = nx.from_numpy_array(M)
        return list(nx.max_weight_matching(G))

def intercambiar_parejas(emparejamiento, idx1, idx2):
    vecino1 = emparejamiento.copy()
    a, b = vecino1[idx1]
    c, d = vecino1[idx2]
    nueva_pareja1 = (min(a, c), max(a, c))
    nueva_pareja2 = (min(b, d), max(b, d))
    vecino1[idx1] = tuple(nueva_pareja1)
    vecino1[idx2] = tuple(nueva_pareja2)
    vecino2 = emparejamiento.copy()
    nueva_pareja1 = (min(a, d), max(a, d))
    nueva_pareja2 = (min(b, c), max(b, c))
    vecino2[idx1] = tuple(nueva_pareja1)
    vecino2[idx2] = tuple(nueva_pareja2)
    return vecino1, vecino2

def seleccion(num, vecinos):
    match(num):
        case 1:
            return random.choices(vecinos, weights=[x / sum(c for _, c in vecinos) for _, x in vecinos])[0][0]
        case 2:
            return random.choice(vecinos)[0]

def generar_problema_aleatorio(clientes):
    mat = np.random.randint(0, MAX_AFINIDAD, size=(clientes, clientes))
    np.fill_diagonal(mat, 0)
    return mat

def solicitar_dato(mensaje, tipo=str, validacion=None, mensaje_error=None):
    while True:
        try:
            valor = input(mensaje)
            if tipo != str:
                valor = tipo(valor)
            
            if validacion and not validacion(valor):
                raise ValueError(mensaje_error)
            
            return valor
        except ValueError as e:
            print(f"Error: {e}\n")

def configurar_hiper_parametros(hp):
    n = 0
    while n != 5:
        print("\n"+"*"*25)
        print(" Configuración de hiper-parámetros: ")
        print(" 1. Pendiente más pronuciada básica")
        print(" 2. Pendiente más pronuciada estocástica")
        print(" 3. Recocido simulado")
        print(" 4. Algoritmos genéticos")
        print(" 5. Continuar con la comparación")
        n = solicitar_dato(
            "Presione la opción que desee configurar (1-5): ",
            int,
            lambda x: x in range (1,6),
            "La opción escogida debe ser un entero entre 1 y 5"
            )
        match n:
            case 1:
                hp["max_deam"] = solicitar_dato(
                    f"\nNúmero máximo de deambulaciones consecutivas permitidas (default = {hp["max_deam"]}): ",
                    int,
                    lambda x: x>0,
                    "Este valor debe ser positivo."
                    )
            case 2:
                hp["selPMPE"] = solicitar_dato(
                    "\nSeleccione la estrategia de selección para este método de búsqueda\n 1. En ruleta (default)\n 2. Uniforme\n",
                    int,
                    lambda x: 1<=x<=2,
                    "Opción no válida"
                )
            case 3:
                hp["plan"] = solicitar_dato(
                    "\nSeleccione el plan de enfriamiento:\n 1. Exponencial (default)\n 2. Lineal \n 3. Logarítmico\n",
                    int,
                    lambda x: 1<=x<=3,
                    "Opción no válida."
                )
                hp["t_ini"] = solicitar_dato(
                    f"Temperatura inicial (default = {hp["t_ini"]}): ",
                    float,
                    lambda x: x > 0,
                    "Esta constante debe ser un valor positivo."
                    )
                hp["enfriamiento"] = solicitar_dato(
                    f"Constante de enfriamiento exponencial del intervalo (0,1) (default= {hp["enfriamiento"]}): ",
                    float,
                    lambda x: 0 < x < 1,
                    "Esta constante debe ser un valor del intervalo (0,1)."
                    )
                hp["t_fin"] = solicitar_dato(
                    f"Temperatura final (default = {hp["t_fin"]}): ",
                    float,
                    lambda x: 0 < x <= hp["t_ini"],
                    "Esta constante debe ser un valor positivo y menor que la temperatura inicial."
                    )
                hp["selRS"] = solicitar_dato(
                    "\nSeleccione la estrategia de selección para este método de búsqueda\n 1. En ruleta (default)\n 2. Uniforme\n",
                    int,
                    lambda x: 1<=x<=2,
                    "Opción no válida"
                )
            case 4:
                hp["tam_poblacion"] = solicitar_dato(
                    f"Tamaño de la población (default = {hp["tam_poblacion"]}): ",
                    int,
                    lambda x: x > 0,
                    "Esta constante debe ser un valor positivo."
                    )
                hp["n_iteraciones"] = solicitar_dato(
                    f"Número de iteraciones a realizar (default = {hp["n_iteraciones"]}): ",
                    int,
                    lambda x: x > 0,
                    "Esta constante debe ser un valor positivo."
                    )
                hp["prob_mut"] = solicitar_dato(
                    f"Probabilidad de mutación (default= {hp["prob_mut"]}): ",
                    float,
                    lambda x: 0 <= x <= 1,
                    "Esta constante debe ser un valor del intervalo [0,1]."
                    )
                hp["selAG"] = solicitar_dato(
                    "\nSeleccione la estrategia de selección para este método de búsqueda\n 1. En ruleta (default)\n 2. Uniforme\n",
                    int,
                    lambda x: 1<=x<=2,
                    "Opción no válida"
                )
            case _:
                break
    return hp

def resolver_problema(problema):
    sol = problema.resolver()
    calidad = problema.value(sol)
    return sol, calidad

def mostrar_grafico(n, metodos, secuencias_acum):
    plt.figure(figsize=(12, 8))
    for metodo in metodos:
        plt.plot(range(0, n + 1), secuencias_acum[metodo], label=metodo, marker= '*', markersize=4, alpha=0.7)
    plt.xlabel('Iteraciones')
    plt.ylabel('Calidad Acumulada')
    plt.title('Secuencias de calidad acumuladas por cada método a lo largo de las iteraciones')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

def main():
    print("Bienvenido a Tortolitos, agencia de emparejamiento.\n")
    print("Primero, especifique la información sobre el problema a resolver.")
    metodos = ["Solución exacta", "Pendiente más pronunciada básica", "Pendiente más pronunciada estocástica", "Recocido simulado", "Algoritmos genéticos"]
    n_clientes = solicitar_dato(
        "Especifique el número de clientes: ",
        int,
        lambda x: (100 > x > 0 and x % 2 ==0),
        "Este valor deber ser un entero par y positivo, menor que 100 para generar un problema de tamaño razonable.\n"
    )
    n = solicitar_dato(
        "Introduzca el número de iteraciones a realizar: ",
        int,
        lambda x: (x > 0),
        "Este valor deber ser un entero positivo.\n"
    )
    hiper_parametros = {
        "max_deam": 20,
        "t_ini": 1000,
        "enfriamiento": 0.95,
        "t_fin": 0.01,
        "tam_poblacion": 20,
        "n_iteraciones": 100,
        "plan": 1,
        "selPMPE": 1,
        "selRS": 1,
        "selAG": 1,
        "prob_mut": 0.1
    }
    hiper_parametros = configurar_hiper_parametros(hiper_parametros)
    secuencias_acum = {
            "Solución exacta": [0 for _ in range (n+1)],
            "Pendiente más pronunciada básica": [0 for _ in range (n+1)],
            "Pendiente más pronunciada estocástica": [0 for _ in range (n+1)],
            "Recocido simulado": [0 for _ in range (n+1)],
            "Algoritmos genéticos": [0 for _ in range (n+1)]
        }
    for it in range(n):
        print(f"---------- Iteración: {it+1}/{n} ----------")
        matriz_afinidad = generar_problema_aleatorio(n_clientes)
        soluciones = {
            "Solución exacta": resolver_problema(SolucionExacta(n_clientes, matriz_afinidad, hiper_parametros)),
            "Pendiente más pronunciada básica": resolver_problema(PMPBasica(n_clientes, matriz_afinidad, hiper_parametros)),
            "Pendiente más pronunciada estocástica": resolver_problema(PMPEstocastica(n_clientes, matriz_afinidad, hiper_parametros)),
            "Recocido simulado": resolver_problema(RecocidoSimulado(n_clientes, matriz_afinidad, hiper_parametros)),
            "Algoritmos genéticos": resolver_problema(AlgoritmoGenetico(n_clientes, matriz_afinidad, hiper_parametros))
        }
        for metodo in metodos:
            sol, cal = soluciones[metodo]
            print(metodo + f": {sol}")
            print(f" -> Calidad: {cal}")
            secuencias_acum[metodo][it+1] = secuencias_acum[metodo][it] + cal
    mostrar_grafico(n, metodos, secuencias_acum)
        
if __name__ == "__main__":
    main()
