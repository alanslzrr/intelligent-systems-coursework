"""
The main objetive here is to implement a simple genetic algorithm to optimize the weights of a linear perceptron classifier. We will compare the performance of this GA-based perceptron against a standard perceptron trained with stochastic gradient descent. The evaluation will be done on the breast cancer wisconsin dataset, and we will report both accuracy and macro F1-score as metrics. Additionally, we will plot the convergence of the GA fitness over generations and compare it to the baseline F1-score of the vanilla perceptron.

Author: Alan Salazar

Asignature: Advanced Machine Learning

Date: 26 of march, 2026
"""
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import f1_score, accuracy_score
import time
import os

# we fix the seed so we can reproduce the same run
np.random.seed(42)

# here we keep the plot in the same folder as this script
script_dir = os.path.dirname(os.path.abspath(__file__))
plot_path = os.path.join(script_dir, "convergence_plot.png")

class Perceptron:
    """here we define a simple linear classifier"""

    def __init__(self, n_features, weights=None):
        if weights is not None:
            self.w = weights
        else:
            self.w = np.random.randn(n_features)

    def predict(self, X):
        """here the objective is to output only -1 or 1"""
        scores = np.dot(X, self.w)
        return np.where(scores >= 0, 1, -1)

def macro_f1_fitness(weights, X, y):
    """we evaluate one candidate using macro f1"""
    model = Perceptron(X.shape[1], weights=weights)
    y_pred = model.predict(X)
    return f1_score(y, y_pred, average='macro')

def init_population_gaussian(pop_size, n_features):
    """we create the initial population with gaussian values"""
    return [np.random.randn(n_features) for _ in range(pop_size)]

def select_by_tournament(population, fitnesses, k=3):
    """here we select parents using tournament selection"""
    selected = []
    for _ in range(len(population)):
        indices = np.random.choice(len(population), k)
        best_idx = indices[np.argmax([fitnesses[i] for i in indices])]
        selected.append(population[best_idx])
    return selected

def one_point_crossover(parent1, parent2):
    """here we create two children with one random cut"""
    point = np.random.randint(1, len(parent1))
    child1 = np.concatenate([parent1[:point], parent2[point:]])
    child2 = np.concatenate([parent2[:point], parent1[point:]])
    return child1, child2

def uniform_crossover(parent1, parent2):
    """here we mix genes one by one from both parents"""
    mask = np.random.rand(len(parent1)) < 0.5
    child1 = np.where(mask, parent1, parent2)
    child2 = np.where(mask, parent2, parent1)
    return child1, child2

def gaussian_noise_mutation(individual, mutation_rate=0.1, sigma=0.1):
    """here selected genes receive gaussian noise"""
    mutated = individual.copy()
    for i in range(len(mutated)):
        if np.random.rand() < mutation_rate:
            mutated[i] += np.random.randn() * sigma
    return mutated

def reset_value_mutation(individual, mutation_rate=0.1, low=-1.0, high=1.0):
    """here selected genes are replaced with new random values"""
    mutated = individual.copy()
    for i in range(len(mutated)):
        if np.random.rand() < mutation_rate:
            mutated[i] = np.random.uniform(low, high)
    return mutated

def run_genetic_search(X, y, n_features, pop_size=50, n_generations=100, mutation_rate=0.1):
    """here we search for good perceptron weights with a simple ga"""
    population = init_population_gaussian(pop_size, n_features)
    best_fitness_history = []
    
    best_weights = None
    best_fitness = -1

    for generation in range(n_generations):
        fitnesses = [macro_f1_fitness(individual, X, y) for individual in population]
        
        current_best_idx = np.argmax(fitnesses)
        elite = population[current_best_idx].copy()
        if fitnesses[current_best_idx] > best_fitness:
            best_fitness = fitnesses[current_best_idx]
            best_weights = elite.copy()
        
        best_fitness_history.append(best_fitness)

        parents = select_by_tournament(population, fitnesses)

        # here we keep the best individual unchanged
        new_population = [elite]
        for i in range(0, pop_size - 1, 2):
            p1, p2 = parents[i], parents[(i + 1) % pop_size]
            
            if np.random.rand() < 0.5:
                c1, c2 = one_point_crossover(p1, p2)
            else:
                c1, c2 = uniform_crossover(p1, p2)
            
            if np.random.rand() < 0.5:
                c1 = gaussian_noise_mutation(c1, mutation_rate)
                c2 = gaussian_noise_mutation(c2, mutation_rate)
            else:
                c1 = reset_value_mutation(c1, mutation_rate)
                c2 = reset_value_mutation(c2, mutation_rate)
                
            new_population.extend([c1, c2])
        
        population = new_population[:pop_size]
        
        if (generation + 1) % 10 == 0:
            print(f"Generation {generation + 1}: Best Fitness = {best_fitness:.4f}")

    return best_weights, best_fitness_history

def train_standard_perceptron(X, y, lr=0.01, epochs=100):
    """we train a classic perceptron as baseline"""
    _, n_features = X.shape
    weights = np.zeros(n_features)
    
    start_time = time.time()
    for _ in range(epochs):
        for idx, x_i in enumerate(X):
            linear_output = np.dot(x_i, weights)
            y_predicted = 1 if linear_output >= 0 else -1
            
            if y[idx] != y_predicted:
                weights += lr * (y[idx] - y_predicted) * x_i
    end_time = time.time()
    
    return weights, end_time - start_time

if __name__ == "__main__":
    # here we load the dataset and map labels to -1 and 1
    data = load_breast_cancer()
    X, y = data.data, data.target
    y = np.where(y == 0, -1, 1)
    
    # we create a bias column with ones
    X_bias = np.c_[np.ones((X.shape[0], 1)), X]
    
    X_train, X_test, y_train, y_test = train_test_split(
        X_bias, y, test_size=0.3, random_state=42, stratify=y
    )
    
    # here we scale only real features and keep bias as is
    scaler = StandardScaler()
    X_train[:, 1:] = scaler.fit_transform(X_train[:, 1:])
    X_test[:, 1:] = scaler.transform(X_test[:, 1:])

    print("Training GA-based perceptron")
    start_ga = time.time()
    best_w_ga, history_ga = run_genetic_search(
        X_train, y_train, X_train.shape[1], pop_size=50, n_generations=150
    )
    end_ga = time.time()
    time_ga = end_ga - start_ga

    print("\nTraining vanilla perceptron")
    best_w_vanilla, time_vanilla = train_standard_perceptron(X_train, y_train, epochs=150)

    # here the objective is to evaluate both models on test data
    model_ga = Perceptron(X_train.shape[1], weights=best_w_ga)
    model_vanilla = Perceptron(X_train.shape[1], weights=best_w_vanilla)
    
    y_pred_ga = model_ga.predict(X_test)
    y_pred_vanilla = model_vanilla.predict(X_test)
    
    acc_ga = accuracy_score(y_test, y_pred_ga)
    acc_vanilla = accuracy_score(y_test, y_pred_vanilla)
    
    f1_ga = f1_score(y_test, y_pred_ga, average='macro')
    f1_vanilla = f1_score(y_test, y_pred_vanilla, average='macro')

    print("RESULTS COMPArielON")
    print(f"{'Metric':<15} | {'GA Perceptron':<15} | {'Vanilla Perceptron':<15}")
    print(f"{'Accuracy':<15} | {acc_ga:<15.4f} | {acc_vanilla:<15.4f}")
    print(f"{'F1-Score':<15} | {f1_ga:<15.4f} | {f1_vanilla:<15.4f}")
    print(f"{'Time (s)':<15} | {time_ga:<15.4f} | {time_vanilla:<15.4f}")
    
    # here we compare ga convergence against baseline f1
    plt.figure(figsize=(10, 6))
    plt.plot(history_ga, label="GA Fitness (Best)")
    plt.axhline(y=f1_vanilla, color='r', linestyle='--', label="Vanilla Perceptron F1")
    plt.xlabel("Generation")
    plt.ylabel("F1-Score (Macro)")
    plt.title("GA Perceptron Convergence vs Vanilla Perceptron Baseline")
    plt.legend()
    plt.grid(True)
    plt.savefig(plot_path)
    print("\nConvergence plot saved")