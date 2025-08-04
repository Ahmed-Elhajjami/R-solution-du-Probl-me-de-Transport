import tkinter as tk
from tkinter import messagebox
import numpy as np

class TransportationProblem:
    def __init__(self, cost_matrix, supply, demand):
        self.cost_matrix = np.array(cost_matrix)
        self.supply = np.array(supply)
        self.demand = np.array(demand)
        self.northwest_allocation = np.zeros_like(self.cost_matrix, dtype=float)
        self.minimum_cost_allocation = np.zeros_like(self.cost_matrix, dtype=float)
        self.optimized_allocation = None

    def northwest_corner_method(self):
        supply = self.supply.copy()
        demand = self.demand.copy()
        n_rows, n_cols = self.cost_matrix.shape
        i, j = 0, 0

        while i < n_rows and j < n_cols:
            allocation_value = min(supply[i], demand[j])
            self.northwest_allocation[i, j] = allocation_value
            supply[i] -= allocation_value
            demand[j] -= allocation_value

            if supply[i] == 0:
                i += 1
            elif demand[j] == 0:
                j += 1

    def minimum_cost_method(self):
        supply = self.supply.copy()
        demand = self.demand.copy()
        n_rows, n_cols = self.cost_matrix.shape
        
        while np.sum(supply) > 0 and np.sum(demand) > 0:
            min_cost = np.inf
            min_i, min_j = -1, -1

            for i in range(n_rows):
                for j in range(n_cols):
                    if supply[i] > 0 and demand[j] > 0 and self.cost_matrix[i, j] < min_cost:
                        min_cost = self.cost_matrix[i, j]
                        min_i, min_j = i, j

            allocation_value = min(supply[min_i], demand[min_j])
            self.minimum_cost_allocation[min_i, min_j] = allocation_value
            supply[min_i] -= allocation_value
            demand[min_j] -= allocation_value

    def stepping_stone_method(self, allocation):
        n_rows, n_cols = allocation.shape
        u = [None] * n_rows
        v = [None] * n_cols
        u[0] = 0  # Fixer une valeur initiale

        # Résolution des valeurs de u et v
        for _ in range(n_rows + n_cols):
            for i in range(n_rows):
                for j in range(n_cols):
                    if allocation[i, j] > 0:
                        if u[i] is not None and v[j] is None:
                            v[j] = self.cost_matrix[i, j] - u[i]
                        elif v[j] is not None and u[i] is None:
                            u[i] = self.cost_matrix[i, j] - v[j]

        # Si certains potentiels ne sont toujours pas définis
        for i in range(n_rows):
            if u[i] is None:
                u[i] = 0  # Assigner une valeur par défaut pour éviter les None

        for j in range(n_cols):
            if v[j] is None:
                v[j] = 0  # Assigner une valeur par défaut pour éviter les None

        # Calcul des coûts d'opportunité
        opportunity_costs = np.full_like(self.cost_matrix, np.inf, dtype=float)
        for i in range(n_rows):
            for j in range(n_cols):
                if allocation[i, j] == 0:
                    opportunity_costs[i, j] = self.cost_matrix[i, j] - (u[i] + v[j])

        min_cost = np.min(opportunity_costs)
        if min_cost >= 0:
            self.optimized_allocation = allocation.copy()
            return False

        improving_cell = np.unravel_index(np.argmin(opportunity_costs), opportunity_costs.shape)
        self._adjust_allocation(allocation, improving_cell)
        return True

    def _adjust_allocation(self, allocation, start_cell):
        n_rows, n_cols = allocation.shape
        path = [start_cell]

        def find_next_cell(current_cell, direction):
            i, j = current_cell
            if direction == 'row':
                for col in range(n_cols):
                    if col != j and allocation[i, col] > 0:
                        return (i, col)
            elif direction == 'col':
                for row in range(n_rows):
                    if row != i and allocation[row, j] > 0:
                        return (row, j)
            return None

        current_cell = start_cell
        direction = 'col'
        while True:
            next_cell = find_next_cell(current_cell, direction)
            if next_cell is None:
                break
            path.append(next_cell)
            current_cell = next_cell
            direction = 'row' if direction == 'col' else 'col'

        adjustments = [allocation[cell] for cell in path[1::2]]
        min_adjustment = min(adjustments)
        for idx, cell in enumerate(path):
            if idx % 2 == 0:
                allocation[cell] += min_adjustment
            else:
                allocation[cell] -= min_adjustment

    def optimize(self):
        allocation = self.minimum_cost_allocation.copy()
        while self.stepping_stone_method(allocation):
            pass
        self.optimized_allocation = allocation
        return self.optimized_allocation

    def calculate_total_cost(self, allocation):
        return np.sum(allocation * self.cost_matrix)

    def get_results(self):
        northwest_cost = self.calculate_total_cost(self.northwest_allocation)
        minimum_cost = self.calculate_total_cost(self.minimum_cost_allocation)
        optimized_cost = self.calculate_total_cost(self.optimized_allocation)

        northwest_result = "\n--- Résultats de la méthode du coin nord-ouest ---\n"
        northwest_result += f"Tableau des allocations:\n{self.northwest_allocation}\n"
        northwest_result += f"Coût total: {northwest_cost:.2f} unités\n"

        minimum_result = "\n--- Résultats de la méthode du coût minimum ---\n"
        minimum_result += f"Tableau des allocations:\n{self.minimum_cost_allocation}\n"
        minimum_result += f"Coût total: {minimum_cost:.2f} unités\n"

        optimized_result = "\n--- Résultats après optimisation (Stepping Stone) ---\n"
        optimized_result += f"Tableau des allocations:\n{self.optimized_allocation}\n"
        optimized_result += f"Coût total optimisé: {optimized_cost:.2f} unités\n"

        return northwest_result + minimum_result + optimized_result

class TransportApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Résolveur de problème de transport")
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self.root, text="Matrice des coûts (par ligne, séparés par des espaces):").grid(row=0, column=0, columnspan=2)
        self.cost_matrix_entry = tk.Text(self.root, width=40, height=5)
        self.cost_matrix_entry.grid(row=1, column=0, columnspan=2, padx=10, pady=5)

        tk.Label(self.root, text="Offre (séparée par des espaces):").grid(row=2, column=0, sticky="w")
        self.supply_entry = tk.Entry(self.root, width=30)
        self.supply_entry.grid(row=2, column=1, pady=5)

        tk.Label(self.root, text="Demande (séparée par des espaces):").grid(row=3, column=0, sticky="w")
        self.demand_entry = tk.Entry(self.root, width=30)
        self.demand_entry.grid(row=3, column=1, pady=5)

        self.calculate_btn = tk.Button(self.root, text="Calculer", command=self.start_calculation)
        self.calculate_btn.grid(row=4, column=0, columnspan=2, pady=10)

        self.result_text = tk.Text(self.root, width=50, height=20, state='disabled')
        self.result_text.grid(row=5, column=0, columnspan=2, padx=10, pady=5)

    def start_calculation(self):
        try:
            cost_matrix = [list(map(int, row.split())) for row in self.cost_matrix_entry.get("1.0", "end").strip().split("\n")]
            supply = list(map(int, self.supply_entry.get().strip().split()))
            demand = list(map(int, self.demand_entry.get().strip().split()))

            tp = TransportationProblem(cost_matrix, supply, demand)
            tp.northwest_corner_method()
            tp.minimum_cost_method()
            tp.optimize()

            result = tp.get_results()
            self.update_results(result)
        except Exception as e:
            self.update_results(f"Erreur: {e}")

    def update_results(self, message):
        self.result_text.config(state='normal')
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", message)
        self.result_text.config(state='disabled')

if __name__ == "__main__":
    root = tk.Tk()
    app = TransportApp(root)
    root.mainloop()
