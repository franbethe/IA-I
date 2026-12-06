import random
from utils import manhattan_distance, euclidean_distance
from search import InstrumentedProblem, Problem, depth_first_graph_search, breadth_first_graph_search, uniform_cost_search, iterative_deepening_search, astar_search, greedy_best_first_graph_search, recursive_best_first_search
import matplotlib.pyplot as plt
import numpy as np

class Laberinto:
    def __init__(self, dim):
        self.p, self.a, self.l = dim
        self.casillas = [[[None for _ in range(self.p)] for _ in range(self.a)] for _ in range(self.l)]
        
    def introducir_laberinto(self):
        print(f"Reglas para crear el laberinto de dimensiones {self.l} x {self.a} x {self.p}:")
        print(f"   - Se introducirán las {self.p} capas del laberinto de una en una.")
        print(f"   - En cada capa, se introducirán {self.l} las filas que completan el largo de una en una.")
        print(f"   - En cada una de las  filas, se introducirá la viscosidad de las {self.a} casillas.")
        print( "   - Si la casilla no es un muro, se introducirá el entero positivo correspondiente a su viscosidad.")
        print( "   - De lo contrario, se considerará que dicha casilla conforma un muro.")
        for z in range(self.p):
            print(f"\n-> Capa: {z + 1}/{self.p}")
            for y in range(self.a):
                print(f"\n  -> Fila: {y + 1}/{self.a}")
                for x in range(self.l):
                    valor = input(f"        ->Celda ({x}, {y}, {z}): ")
                    if not es_positivo(valor):
                        self.casillas[x][y][z] = "X"
                    else:                      
                        self.casillas[x][y][z] = int(valor)
        valida = False
        while not valida:
            try:
                e = input("\n-> Introducir casilla de entrada (EJEMPLO: 0 0 2): ").split()
                if self.es_casilla_y_frontera(e):
                    self.initial = (int(e[0]), int(e[1]), int(e[2]))
                    valida = True
            except ValueError as e:
                print(f"ERROR: {e}")
        valida = False
        while not valida:
            try:
                s = input("\n-> Introducir casilla de salida (EJEMPLO: 1 0 1): ").split()
                if self.es_casilla_y_frontera(s):
                    self.goal = (int(s[0]), int(s[1]), int(s[2]))
                    valida = True
            except ValueError as e:
                print(f"ERROR: {e}")
        
    def generar_laberinto(self, porc, maxVisc):
        #Generamos el laberinto: casillas
        min = -int(maxVisc * ((1/(1-porc))-1)) + 1
        for z in range(self.p):
            for y in range(self.a):
                for x in range(self.l):
                    viscosidad = random.randint(min, maxVisc)
                    if(viscosidad <= 0):
                        self.casillas[x][y][z] = "X"
                    else:
                        self.casillas[x][y][z] = viscosidad

    def es_casilla_y_frontera(self, casilla):
        if len(casilla) != 3:
            raise ValueError("Debes introducir exactamente tres argumentos enteros separados por espacios.")
        if not casilla[0].isdigit() or not casilla[1].isdigit() or not casilla[2].isdigit():
            raise ValueError("Los argumentos deben ser números.")
        if not self.esta_dentro(casilla):
            raise ValueError("La casilla seleccionada no corresponde a ninguna del laberinto.")
        if self.casillas[int(casilla[0])][int(casilla[1])][int(casilla[2])] == "X":
            raise ValueError("La entrada y la salida no pueden ser muros.")
        if not self.es_frontera(int(casilla[0]), int(casilla[1]), int(casilla[2])):
            raise ValueError("La entrada y la salida deben estar en la frontera del laberinto.")
        return True
    
    def esta_dentro(self, casilla):
         return int(casilla[0]) in range(0,self.l) and int(casilla[1]) in range(0,self.a) and int(casilla[2]) in range(0,self.p)
     
    def es_frontera(self, x, y, z):
        return (x*y*z == 0 or x == self.l-1 or y == self.a-1 or z == self.p -1)
    
    def sumar(self, c1, c2):
        return (c1[0] + c2[0], c1[1] + c2[1], c1[2] + c2[2])
    
class CUBE_Escape(Problem):
    def __init__(self, laberinto, random, porc = 0, maxVisc = 0):
        super().__init__(None)
        self.porc = porc
        self.maxVisc = maxVisc
        self.laberinto = laberinto
        if random:
            self.generar_problema()
        else:
            laberinto.introducir_laberinto()
            self.mostrar()
        
    def heuristica_e(self, node):
        return euclidean_distance(node.state, self.goal)
    
    def heuristica_m(self, node):
        return manhattan_distance(node.state, self.goal)
        
    def generar_problema(self):
        self.laberinto.generar_laberinto(self.porc, self.maxVisc)
        x,y,z = random.randint(0, self.laberinto.l-1), random.randint(0, self.laberinto.a-1), random.randint(0,self.laberinto.p-1)
        frontera = random.randint(1, 6)
        match(frontera):
            case 1:
                x = 0
            case 2:
                y = 0
            case 3:
                z = 0
            case 4:
                x = self.laberinto.l - 1
            case 5:
                y = self.laberinto.a - 1
            case 6:
                z = self.laberinto.p - 1
        self.laberinto.casillas[x][y][z] = 0
        self.initial = (x,y,z)
        self.laberinto.casillas[x][y][z] = random.randint(1, self.maxVisc)
        x,y,z = random.randint(0, self.laberinto.l-1), random.randint(0, self.laberinto.a-1), random.randint(0,self.laberinto.p-1)
        frontera = random.randint(1, 6)
        match(frontera):
            case 1:
                x = 0
            case 2:
                y = 0
            case 3:
                z = 0
            case 4:
                x = self.laberinto.l - 1
            case 5:
                y = self.laberinto.a - 1
            case 6:
                z = self.laberinto.p - 1
        self.laberinto.casillas[x][y][z] = 0
        self.goal = (x,y,z)
        self.laberinto.casillas[x][y][z] = random.randint(1, self.maxVisc)

        #Aseguramos la existencia de un camino entre la entrada y la salida
        dx = self.goal[0] - self.initial[0]
        if dx!=0:
            dx = dx/abs(dx)
        dy = self.goal[1] - self.initial[1]
        if dy!=0:
            dy = dy/abs(dy)
        dz = self.goal[2] - self.initial[2]
        if dz!=0:
            dz = dz/abs(dz)
        actual = (self.initial[0], self.initial[1], self.initial[2])
        while actual != self.goal:
            if actual[0] != self.goal[0]:
                actual = (int(actual[0]+dx), actual[1], actual[2])
            elif actual[1] != self.goal[1]:
                actual = (actual[0], int(actual[1]+dy), actual[2])
            elif actual[2] != self.goal[2]:
                actual = (actual[0], actual[1], int(actual[2]+dz))
            self.laberinto.casillas[actual[0]][actual[1]][actual[2]] = random.randint(1, self.maxVisc)   
        self.mostrar()     
            
    def actions(self, state):
        dir = [ ( 0, 0, 1 ), ( 0, 0, -1 ), (0,1,0), (0,-1,0), (1,0,0), (-1,0,0)] #6 posibles direcciones en las que moverse (diagonal no es valido)
        res = set()
        for d in dir:
            if self.laberinto.esta_dentro(self.laberinto.sumar(state, d)):
                x, y, z = self.laberinto.sumar(state, d)
                if self.laberinto.casillas[x][y][z] != "X":
                    res.add(d)
        return res
    
    def result(self, state, action):
        return self.laberinto.sumar(state, action)
    
    def goal_test(self, state):
        return state == self.goal
    
    def path_cost(self, c, state1, action, state2):
        return c + int(self.laberinto.casillas[state2[0]][state2[1]][state2[2]])
        
    def value(self, state):
        return self.laberinto.casillas[state[0]][state[1]][state[2]]
    
    def mostrar(self):
        print("LABERINTO:")
        for z in range(self.laberinto.p):
            print(f"\n-> Capa: {z + 1}/{self.laberinto.p}")
            for y in range(self.laberinto.a):
                for x in range(self.laberinto.l):
                    c = (x,y,z)
                    if (c == self.initial):
                        print("E   ", end='')
                    elif (c == self.goal):
                        print("S   ", end='')
                    else:
                        print(f"{self.laberinto.casillas[x][y][z]}   ", end='')
                print()  
            print()

def es_positivo(n):
     try:
        n = int(n)
        return n > 0
     except:
        return False

def seleccionar_heuristica():
    print("Selecciona una de las siguientes heurísticas:\n",
          "1. Distancia euclídea\n",
          "2. Distancia Manhattan")
    h = 0
    end = False
    while not end:
        try:
            h = int(input("\nSelecciona una opción (1-2): "))
            if h != 1 and h != 2:
                raise ValueError("Opción no válida")
            else:
                end = True
        except ValueError as e:
            print(f"ERROR: {e}")
    return h

def name_metodos(n):
    match n:
        case 1: 
            return "Búsqueda en anchura"
        case 2: 
            return "Búsqueda en profundidad"
        case 3: 
            return "Búsqueda de coste uniforme"
        case 4: 
            return "Búsqueda por profundidad iterativa"
        case 5: 
            return "Búsqueda codiciosa"
        case 6: 
            return "A*"
        case 7: 
            return "RBFS"

def print_metodos():
    print("\nMétodos de búsqueda para resolver el laberinto:\n",
          "1. Búsqueda en anchura\n",
          "2. Búsqueda en profundidad\n",
          "3. Búsqueda de coste uniforme\n",
          "4. Búsqueda por profundización iterativa\n",
          "5. Búsqueda codiciosa\n",
          "6. A*\n",
          "7. RBFS")
    
def resolver_laberinto(problema, opt, h):
    match(opt):
        case 1:
            return breadth_first_graph_search(problema)
        case 2:
            return depth_first_graph_search(problema)
        case 3:
            return uniform_cost_search(problema)
        case 4:
            return iterative_deepening_search(problema)
        case 5:
            if h == 1: return greedy_best_first_graph_search(problema, problema.heuristica_e)
            else: return greedy_best_first_graph_search(problema, problema.heuristica_m)
        case 6:
            if h == 1: return astar_search(problema, problema.heuristica_e)
            else: return astar_search(problema, problema.heuristica_m)
        case 7:
            if h == 1: return recursive_best_first_search(problema, problema.heuristica_e)
            else: return recursive_best_first_search(problema, problema.heuristica_m)
      
def dim_laberinto():
    valida = False
    while not valida:
        try:
            print("\nIntroduce las dimensiones del laberinto: ")
            dim = int(input("Profundidad: ")), int(input("Ancho: ")), int(input("Largo: "))
            if dim[0] <= 0 or dim[1]<=0 or dim[2]<=0:
                raise ValueError("Las dimensiones deben ser enteros positivos.")
            valida = True
        except ValueError as e:
            print(f"ERROR: {e}")
    return dim
       
def params_random():
    valida = False
    while not valida:
        try:
            porc = float(input("\nIntroduce el porcentaje de celdas intransitables (%): "))
            if porc >= 0 and porc < 100:
                valida = True
                porc = float(porc/100)
            elif porc == 100:
                raise ValueError("Debemos garantizar la existencia de un camino entre la entrada y la salida.")
            else:
                raise ValueError("El porcentaje debe estar entre 0 y 100.")
        except ValueError as e:
            print(f"ERROR: {e}")
    valida = False
    while not valida:
        try:
            maxVisc = int(input("\nIntroduce el máximo de viscosidad: "))
            if maxVisc > 0:
                valida = True
            else:
                raise ValueError("La viscosidad máxima debe ser un entero positivo.")
        except ValueError as e:
            print(f"ERROR: {e}")
    return porc, maxVisc
      
def resolver_problema():
    print("\nSeleccione el problema a resolver:")
    print("1. Resolver un problema dado por el usuario.") 
    print("2. Generar un problema aleatoriamente y resolverlo.")
    opt = 0
    while(opt != 1 and opt!=2):
        try:
            opt = int(input("\nSelecciona una opción (1-2): "))
            if opt == 1:
                random = False
            elif opt == 2:
                random = True
            else:
                raise ValueError("\nOpción no válida. Por favor selecciona 1 o 2.")
        except ValueError as e:
            print(f"ERROR: {e}")   
    dim = dim_laberinto()
    porc = 0
    maxVisc = 0
    if random:
        porc, maxVisc = params_random()
    problema = InstrumentedProblem(CUBE_Escape(Laberinto(dim), random, porc, maxVisc))
    valida = False
    h = 0
    while not valida:
        try:
            print_metodos()
            opt = int(input("\nSelecciona una opción (1-7): "))
            if 1 <= opt <= 7:
                valida = True
            else: 
                raise ValueError("\nOpción no válida")
            if 5 <= opt <= 7:
                h = seleccionar_heuristica()
        except ValueError as e:
            print(f"ERROR: {e}")

    sol = resolver_laberinto(problema, opt, h)
    if not sol:
        print("El laberinto no tiene solución.")
    else:
        print("Solución:")
        for node in sol.path():
            print(node.state)
        print("Número de nodos expandidos:", problema.succs)
        print("Coste de la solución: ", sol.path_cost)
    input("\nPresione cualquier tecla para regresar al menú principal")
        
def comparar():
    dim = dim_laberinto()
    porc, maxVisc = params_random()
    valido = False
    while not valido:
        try:
            n = int(input("Introduce el número de ensayos a realizar: "))
            if n <= 0:
                raise ValueError("El número de ensayos a realizar debe ser positivo.")
            valido = True
        except ValueError as e:
                print(f"ERROR: {e}")
    valido = False
    while not valido:
        try:
            b = int(input("Introduce el número de métodos de busqueda que se van a utilizar (1 - 7): "))
            if b not in range(1, 8):
                raise ValueError("El número de métodos de busqueda que se van a utilizar debe estar comprendido entre 1 y 7.")
            valido = True
        except ValueError as e:
                print(f"ERROR: {e}")  
    metodos = []
    h = 0
    print_metodos()
    for i in range(b):  
        m = int(input("Introduzca un método: "))
        if 5 <= m <= 7:
            h = seleccionar_heuristica()
        metodos.append((m, h))
    
    expandidos = [[] for _ in range(b)]
    costes = [[] for _ in range(b)]
    for i in range(n):
        base = CUBE_Escape(Laberinto(dim), True, porc, maxVisc)
        for k, (opt, h) in enumerate(metodos):
            problema = InstrumentedProblem(base)
            sol = resolver_laberinto(problema, opt, h)
            expandidos[k].append(problema.succs)
            costes[k].append(sol.path_cost)
    
    (figura, graficos) = plt.subplots(1,2, figsize=(10,10))
    titulos =["Número de nodos expandidos", "Costes"]
    markers = ['s','o','v','^','*','+','p','h','d','x']
    linestyles = ['-', '--', '-.', ':','-', '--', '-.', ':', '-', '--']
    colors = ['blue', 'red', 'green', 'orange', 'purple', 'brown', 'pink', 'gray', 'olive', 'cyan']
    graficos = graficos.ravel()
    for j, k in enumerate(expandidos):
        graficos[0].plot(range(1, n + 1),
                        np.cumsum(k) ,
                        linestyle=linestyles[j % len(linestyles)],
                        marker=markers[j % len(markers)],
                        color=colors[j % len(colors)], 
                        label = name_metodos(metodos[j][0]))
    graficos[0].set_title("Nº de nodos expandidos")
    graficos[0].set_xlabel("Ensayos")
    graficos[0].set_ylabel("Secuencia acumulada de nodos expandidos")
    graficos[0].legend()
    for j, k in enumerate(costes):
        graficos[1].plot(range(1, n + 1), 
                         np.cumsum(k),linestyle=linestyles[j % len(linestyles)],
                        marker=markers[j % len(markers)],
                        color=colors[j % len(colors)], 
                        label = name_metodos(metodos[j][0]))
    graficos[1].set_title("Costes")
    graficos[1].set_xlabel("Ensayos")
    graficos[1].set_ylabel("Secuencia acumulada de costes")
    graficos[1].legend()
    plt.suptitle("Métricas")
    plt.tight_layout()
    plt.show()      

def mostrar_menu():
    print("\nOPCIONES:")
    print("1. Resolver un problema CUBE Escape")
    print("2. Medir el comportamiento de distintos métodos de búsqueda en la resolución de problemas CUBE Escape ") 
    print("3. Terminar la ejecución (esta función abandona el programa). ")
    return input("\nSelecciona una opción (1-3): ")

def main():
    print("Bienvenido al sistema de resolución de problemas CUBE Escape")
    end = False
    while not end:
        opcion = mostrar_menu()
        if opcion == "1":
            resolver_problema()
        elif opcion == "2":
            comparar()
        elif opcion == "3":
            print("\n¡Gracias por usar el sistema CUBE Escape! ¡Hasta pronto!")
            end = True
        else:
            print("\nOpción no válida. Por favor selecciona 1, 2 o 3.")
              
if __name__ == "__main__":
    main()
