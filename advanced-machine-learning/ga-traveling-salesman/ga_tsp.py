import random
import math
import copy
import matplotlib.pyplot as plt

# --- Cities ---
CITIES = {
0:(60,200),1:(180,200),2:(80,180),3:(140,180),4:(20,160),
5:(100,160),6:(200,160),7:(140,140),8:(40,120),9:(100,120),
10:(180,100),11:(60,80),12:(120,80),13:(180,60),14:(20,40),
15:(100,40),16:(200,40),17:(20,20),18:(60,20),19:(160,20)
}

N_CITIES = len(CITIES)

# --------------------------------------------------
# TODO 1: Create a random valid route
# --------------------------------------------------

def random_route():
    """
    Create a random individual representing a TSP route.

    Requirements:
    - Must contain every city exactly once
    - No duplicates
    - Random order
    """

    route = list(CITIES.keys())
    random.shuffle(route)
    return route


# --------------------------------------------------

def euclidean(a,b):
    return math.hypot(a[0]-b[0], a[1]-b[1])


def route_length(route):
    total = 0
    for i in range(len(route)):
        a = CITIES[route[i]]
        b = CITIES[route[(i+1)%len(route)]]
        total += euclidean(a,b)
    return total


def initial_population(pop_size):
    return [random_route() for _ in range(pop_size)]


# --------------------------------------------------
# TODO 2: Implement crossover

# --------------------------------------------------

def crossover(parent1, parent2):
    """
    Combine two parent routes to produce a child route.

    Requirements:
    - Input: two valid routes
    - Output: one valid route
    - The child must remain a valid permutation of cities
    """

    a, b = sorted(random.sample(range(len(parent1)), 2))
    child = [None] * len(parent1)
    child[a:b] = parent1[a:b]
    remaining = [c for c in parent2 if c not in child]
    j = 0
    for i in range(len(child)):
        if child[i] is None:
            child[i] = remaining[j]
            j += 1
    return child


# --------------------------------------------------
# TODO 3: Implement mutation
# --------------------------------------------------

def mutate(route, mutation_rate=0.02):
    """
    Randomly modify a route.

    Requirements:
    - Apply mutation with probability mutation_rate
    - The route must remain a valid permutation
    """

    if random.random() < mutation_rate:
        i, j = random.sample(range(len(route)), 2)
        route[i], route[j] = route[j], route[i]


# --------------------------------------------------
# TODO 4: Implement tournament selection
# --------------------------------------------------

def tournament_selection(pop, fitnesses, k=3):
    """
    Select one individual using tournament selection.

    Steps:
    1. Randomly pick k individuals from the population
    2. Compare their fitness
    3. Return the best one
    """

    candidates = random.sample(range(len(pop)), k)
    best = min(candidates, key=lambda i: fitnesses[i])
    return pop[best]


# --------------------------------------------------

def genetic_algorithm(pop_size=100, generations=500, cx_rate=0.9, mut_rate=0.02, elite_size=1):

    pop = initial_population(pop_size)

    best_history = []
    avg_history = []

    for gen in range(generations):

        fitnesses = [route_length(ind) for ind in pop]

        best_idx = min(range(len(pop)), key=lambda i: fitnesses[i])

        best_history.append(fitnesses[best_idx])
        avg_history.append(sum(fitnesses)/len(fitnesses))

        new_pop = []

        # elitism
        elites = sorted(range(len(pop)), key=lambda i: fitnesses[i])[:elite_size]

        for i in elites:
            new_pop.append(copy.deepcopy(pop[i]))

        while len(new_pop) < pop_size:

            p1 = tournament_selection(pop, fitnesses)
            p2 = tournament_selection(pop, fitnesses)

            if random.random() < cx_rate:
                child = crossover(p1, p2)
            else:
                child = copy.deepcopy(p1)

            mutate(child, mut_rate)

            new_pop.append(child)

        pop = new_pop

    fitnesses = [route_length(ind) for ind in pop]

    best_idx = min(range(len(pop)), key=lambda i: fitnesses[i])

    return pop[best_idx], best_history, avg_history


# --------------------------------------------------

def plot_history(best_history, avg_history):

    plt.plot(best_history, label="best")
    plt.plot(avg_history, label="average")
    plt.xlabel("Generation")
    plt.ylabel("Tour length")
    plt.legend()
    plt.show()


# --------------------------------------------------

if __name__ == "__main__":

    best, best_hist, avg_hist = genetic_algorithm()

    print("Best route:", best)
    print("Best length:", route_length(best))

    plot_history(best_hist, avg_hist)