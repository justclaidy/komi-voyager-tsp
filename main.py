import tkinter as tk
from tkinter import ttk, messagebox
import random
import threading

# -------------------------------
# Configurări implicite (vor fi înlocuite)
# -------------------------------
POP_SIZE = 100
NUM_GENERATIONS = 300
MUTATION_RATE = 0.1
ELITE_SIZE = 20

# Variabile globale pentru parametrii TSP
NUM_CITIES = 10  # va fi setat de utilizator

def distance(city1, city2):
    return abs(city1 - city2)

def route_distance(route):
    total = 0
    n = len(route)
    for i in range(n):
        total += distance(route[i], route[(i + 1) % n])
    return total

def create_route():
    route = list(range(1, NUM_CITIES + 1))
    random.shuffle(route)
    return route

def initial_population():
    return [create_route() for _ in range(POP_SIZE)]

def fitness(route):
    return 1 / (1 + route_distance(route))

def selection(population, fitnesses):
    # Sortăm după fitness (fără numpy)
    indexed = [(i, fitnesses[i]) for i in range(len(fitnesses))]
    indexed.sort(key=lambda x: x[1], reverse=True)
    elite_indices = [i for i, _ in indexed[:ELITE_SIZE]]
    new_pop = [population[i] for i in elite_indices]

    total_fitness = sum(fitnesses)
    if total_fitness == 0:
        selected = random.choices(population, k=POP_SIZE - ELITE_SIZE)
    else:
        # Selecție ruletă manuală
        selected = []
        for _ in range(POP_SIZE - ELITE_SIZE):
            pick = random.uniform(0, total_fitness)
            current = 0
            for i, f in enumerate(fitnesses):
                current += f
                if current >= pick:
                    selected.append(population[i])
                    break
    new_pop.extend(selected)
    return new_pop

def crossover(parent1, parent2):
    size = len(parent1)
    start, end = sorted(random.sample(range(size), 2))
    child = [None] * size
    child[start:end] = parent1[start:end]
    pointer = 0
    for city in parent2:
        if city not in child:
            while child[pointer] is not None:
                pointer += 1
            child[pointer] = city
    return child

def mutate(route):
    if random.random() < MUTATION_RATE:
        i, j = random.sample(range(len(route)), 2)
        route[i], route[j] = route[j], route[i]
    return route

def genetic_algorithm(num_cities):
    global NUM_CITIES
    NUM_CITIES = num_cities
    population = initial_population()
    best_route = None
    best_distance = float('inf')

    for gen in range(NUM_GENERATIONS):
        fitnesses = [fitness(r) for r in population]
        # Găsim cel mai bun din generație
        current_best_idx = max(range(len(fitnesses)), key=lambda i: fitnesses[i])
        current_best = population[current_best_idx]
        current_dist = route_distance(current_best)
        if current_dist < best_distance:
            best_distance = current_dist
            best_route = current_best.copy()

        selected = selection(population, fitnesses)
        next_gen = selected[:ELITE_SIZE]
        for _ in range(POP_SIZE - ELITE_SIZE):
            p1, p2 = random.sample(selected, 2)
            child = crossover(p1, p2)
            child = mutate(child)
            next_gen.append(child)
        population = next_gen

    return best_route, best_distance

# -------------------------------
# Interfață GUI
# -------------------------------
class InputWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Komi-Voyager — Introducere")
        self.root.geometry("350x150")
        self.root.resizable(False, False)
        self.root.bind('<Return>', self.on_submit)  # Enter pentru confirmare

        tk.Label(root, text="Introdu numărul de orașe:", font=("Arial", 12)).pack(pady=10)
        self.entry = tk.Entry(root, font=("Arial", 12), justify="center")
        self.entry.pack(pady=5)
        self.entry.focus()

        self.btn = ttk.Button(root, text="Start", command=self.on_submit)
        self.btn.pack(pady=10)

    def on_submit(self, event=None):
        try:
            num = int(self.entry.get())
            if num < 3 or num > 20:
                messagebox.showwarning("Atenție", "Introdu un număr între 3 și 20.")
                return
            self.root.destroy()
            self.launch_main_app(num)
        except ValueError:
            messagebox.showerror("Eroare", "Te rog introdu un număr întreg valid.")

    def launch_main_app(self, num_cities):
        root2 = tk.Tk()
        app = TSPApp(root2, num_cities)
        root2.mainloop()

class TSPApp:
    def __init__(self, root, num_cities):
        self.root = root
        self.num_cities = num_cities
        self.root.title(f"Komi-Voyager — {num_cities} orașe")
        self.root.geometry("520x260")
        self.root.resizable(False, False)

        self.loading_label = tk.Label(
            root,
            text=f"🔍 Se caută traseul optim pentru {num_cities} orașe...\n(Poate dura 2-6 secunde)",
            font=("Arial", 12),
            fg="blue"
        )
        self.loading_label.pack(expand=True)

        self.thread = threading.Thread(target=self.run_genetic_algorithm, daemon=True)
        self.thread.start()

    def run_genetic_algorithm(self):
        try:
            best_route, best_dist = genetic_algorithm(self.num_cities)
            self.root.after(0, self.show_result, best_route, best_dist)
        except Exception as e:
            self.root.after(0, self.show_error, str(e))

    def show_result(self, route, distance_val):
        self.loading_label.pack_forget()

        title = tk.Label(self.root, text="✅ Rezultat găsit!", font=("Arial", 14, "bold"))
        title.pack(pady=10)

        route_str = " → ".join(map(str, route)) + " → " + str(route[0])
        route_label = tk.Label(self.root, text=f"Traseu:\n{route_str}", font=("Courier", 10))
        route_label.pack(pady=5)

        dist_label = tk.Label(
            self.root,
            text=f"Distanță totală: {distance_val}",
            font=("Arial", 12, "bold"),
            fg="green"
        )
        dist_label.pack(pady=10)

        btn = ttk.Button(self.root, text="OK", command=self.root.destroy)
        btn.pack(pady=10)

    def show_error(self, error_msg):
        self.loading_label.config(text="❌ Eroare la calcul!", fg="red")
        messagebox.showerror("Eroare", f"A apărut o eroare:\n{error_msg}")

# -------------------------------
# Lansare aplicație
# -------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    input_win = InputWindow(root)
    root.mainloop()