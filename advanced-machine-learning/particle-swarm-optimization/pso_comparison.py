import numpy as np
import random
import math

# TEST FUNCTIONS
# We pick Rastrigin and Rosenbrock from Wikipedia

def rastrigin(position):
    # Rastrigin has tons of local minima (the cosine creates "bumps")
    # Global minimum is at (0, 0) = 0
    A = 10
    n = len(position)
    result = A * n
    for x in position:
        result += x**2 - A * np.cos(2 * np.pi * x)
    return result

def rosenbrock(position):
    # rosenbrock has one long curved valley
    # global minimum is at (1, 1) = 0
    total = 0
    for i in range(len(position) - 1):
        total += 100 * (position[i+1] - position[i]**2)**2 + (1 - position[i])**2 # rosenbrock function
    return total


# PARTICLE CLASS (same for all three versions)

class Particle:
    def __init__(self, bounds):
        # random starting position inside the bounds
        self.position = np.array([random.uniform(b[0], b[1]) for b in bounds])
        # random starting velocity
        self.velocity = np.array([random.uniform(-1, 1) for _ in bounds])
        # personal best
        self.pbest_position = self.position.copy()
        self.pbest_value = float('inf')

    def evaluate(self, func):
        fitness = func(self.position)
        # if this is better than my personal record, update it
        if fitness < self.pbest_value:
            self.pbest_value = fitness
            self.pbest_position = self.position.copy()
        return fitness


# VERSION 1: STANDARD PSO (Global Best)
# Every particle sees the best of the entire swarm

class PSO_GBest:
    def __init__(self, func, bounds, num_particles=30, max_iter=200,
                 w=0.7, c1=1.5, c2=1.5):
        self.func = func
        self.bounds = bounds
        self.max_iter = max_iter
        self.w = w
        self.c1 = c1
        self.c2 = c2

        # create the swarm
        self.swarm = [Particle(bounds) for _ in range(num_particles)]
        self.gbest_position = np.zeros(len(bounds))
        self.gbest_value = float('inf')

    def optimize(self):
        for iteration in range(self.max_iter):

            # evaluate every particle and track the global best
            for p in self.swarm:
                fitness = p.evaluate(self.func)
                if fitness < self.gbest_value:
                    self.gbest_value = fitness
                    self.gbest_position = p.position.copy()

            # update velocities and positions
            for p in self.swarm:
                r1 = random.random()
                r2 = random.random()

                # standard formula with GLOBAL best
                p.velocity = (self.w * p.velocity
                              + self.c1 * r1 * (p.pbest_position - p.position)
                              + self.c2 * r2 * (self.gbest_position - p.position))
                p.position = p.position + p.velocity

                # keep particles inside the search area
                for d in range(len(self.bounds)):
                    p.position[d] = np.clip(p.position[d],
                                            self.bounds[d][0], self.bounds[d][1])

        return self.gbest_position, self.gbest_value


# VERSION 2: VON NEUMANN PSO
# Particles sit on a 2D grid, each one only sees
# its 4 direct neighbors (up, down, left, right)

class PSO_VonNeumann:
    def __init__(self, func, bounds, num_particles=30, max_iter=200,
                 w=0.7, c1=1.5, c2=1.5):
        self.func = func
        self.bounds = bounds
        self.max_iter = max_iter
        self.w = w
        self.c1 = c1
        self.c2 = c2

        # build a grid as close to a square as we can
        self.cols = int(math.ceil(math.sqrt(num_particles)))
        self.rows = int(math.ceil(num_particles / self.cols))
        actual = self.rows * self.cols  # might be slightly more than num_particles

        self.swarm = [Particle(bounds) for _ in range(actual)]
        self.gbest_position = np.zeros(len(bounds))
        self.gbest_value = float('inf')

    def get_neighbors(self, idx):
        # find the 4 neighbors on the grid (wraps around like a torus)
        r = idx // self.cols
        c = idx % self.cols
        up    = ((r - 1) % self.rows) * self.cols + c 
        down  = ((r + 1) % self.rows) * self.cols + c
        left  = r * self.cols + (c - 1) % self.cols
        right = r * self.cols + (c + 1) % self.cols
        return [idx, up, down, left, right]

    def neighborhood_best(self, idx):
        # among my neighbors, who has the best personal best?
        neighbors = self.get_neighbors(idx)
        best = min(neighbors, key=lambda i: self.swarm[i].pbest_value)
        return self.swarm[best].pbest_position.copy()

    def optimize(self):
        for iteration in range(self.max_iter):

            for p in self.swarm:
                fitness = p.evaluate(self.func)
                if fitness < self.gbest_value:
                    self.gbest_value = fitness
                    self.gbest_position = p.position.copy()

            for idx, p in enumerate(self.swarm):
                r1 = random.random()
                r2 = random.random()

                # instead of global best, we use the NEIGHBORHOOD best
                nbest = self.neighborhood_best(idx)

                p.velocity = (self.w * p.velocity
                              + self.c1 * r1 * (p.pbest_position - p.position)
                              + self.c2 * r2 * (nbest - p.position))
                p.position = p.position + p.velocity

                for d in range(len(self.bounds)):
                    p.position[d] = np.clip(p.position[d],
                                            self.bounds[d][0], self.bounds[d][1])

        return self.gbest_position, self.gbest_value


# VERSION 3: DYNAMIC NEIGHBORHOOD PSO he neighborhood starts small (only 2 neighbors) and grows linearly until it covers the full swarm.
# Early iterations = more exploration
# Late iterations  = more exploitation

class PSO_Dynamic:
    def __init__(self, func, bounds, num_particles=30, max_iter=200,
                 w=0.7, c1=1.5, c2=1.5): # w is the inertia weight, c1 is the cognitive coefficient, c2 is the social coefficient
        self.func = func
        self.bounds = bounds
        self.num_particles = num_particles
        self.max_iter = max_iter
        self.w = w
        self.c1 = c1
        self.c2 = c2

        self.swarm = [Particle(bounds) for _ in range(num_particles)] # here we create the swarm
        self.gbest_position = np.zeros(len(bounds)) # and there is the global best position
        self.gbest_value = float('inf')

    def get_dynamic_neighbors(self, idx, iteration):
        # how many neighbors? starts at 2 and grows to the full swarm
        # we use a linear formula: k = 2 + (n-2) * (iteration / max_iter)
        n = self.num_particles
        k = int(2 + (n - 2) * (iteration / self.max_iter))
        k = min(k, n)  # safety cap

        # neighbors are the k closest particles by index (ring topology)
        # we pick k/2 to the left and k/2 to the right, wrapping around
        neighbors = []
        half = k // 2
        for offset in range(-half, half + 1):
            neighbor_idx = (idx + offset) % n
            neighbors.append(neighbor_idx)

        return neighbors

    def dynamic_neighborhood_best(self, idx, iteration):
        neighbors = self.get_dynamic_neighbors(idx, iteration)
        best = min(neighbors, key=lambda i: self.swarm[i].pbest_value)
        return self.swarm[best].pbest_position.copy()

    def optimize(self):
        for iteration in range(self.max_iter):

            for p in self.swarm:
                fitness = p.evaluate(self.func)
                if fitness < self.gbest_value:
                    self.gbest_value = fitness
                    self.gbest_position = p.position.copy()

            for idx, p in enumerate(self.swarm):
                r1 = random.random()
                r2 = random.random()

                # the neighborhood grows as iterations go on
                nbest = self.dynamic_neighborhood_best(idx, iteration)

                p.velocity = (self.w * p.velocity
                              + self.c1 * r1 * (p.pbest_position - p.position)
                              + self.c2 * r2 * (nbest - p.position))
                p.position = p.position + p.velocity

                for d in range(len(self.bounds)):
                    p.position[d] = np.clip(p.position[d],
                                            self.bounds[d][0], self.bounds[d][1])

        return self.gbest_position, self.gbest_value


# RUN THE COMPARISON

if __name__ == "__main__":

    RUNS = 20  # we repeat each test 20 times for reliable stats

    tests = [
        ("Rastrigin",  rastrigin,  [(-5.12, 5.12), (-5.12, 5.12)]),
        ("Rosenbrock", rosenbrock, [(-5, 10), (-5, 10)]),]

    versions = [
        ("GBest         ", PSO_GBest),
        ("Von Neumann   ", PSO_VonNeumann),
        ("Dynamic       ", PSO_Dynamic),]

    
    print("  PSO COMPARISON GBest vs Von Neumann vs Dynamic Neighborhood")
    print("  30 particles, 200 iterations, 20 runs each")
    

    for func_name, func, bounds in tests:
        print(f"\n  Function: {func_name}")
        print(f"  {'Topology':<18}{'Mean':>12}{'Std':>12}{'Best':>12}{'Worst':>12}")
        print("  " + "-" * 66)

        for label, PSOClass in versions:
            results = []
            for _ in range(RUNS):
                pso = PSOClass(func, bounds, num_particles=30, max_iter=200)
                _, val = pso.optimize()
                results.append(val)

            arr = np.array(results)
            print(f"  {label}"
                  f"{arr.mean():>12.6f}"
                  f"{arr.std():>12.6f}"
                  f"{arr.min():>12.6f}"
                  f"{arr.max():>12.6f}")
    print("\n" + "=" * 70)