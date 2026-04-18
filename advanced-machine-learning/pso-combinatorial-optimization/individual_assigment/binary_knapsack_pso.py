import numpy as np
import random


# 1. generate the set of items
# each item has a weight (kg) and a value. We generate them randomly with a fixed seed
# so results are reproducible every time we run the code
def generate_items(n_items, seed=42):
    random.seed(seed)
    items = []
    for i in range(n_items):
        weight = random.randint(1, 15)
        value = random.randint(5, 50)
        items.append((weight, value))
    return items


# 2. Define the Objective Function
def objective_function(position, items, capacity):
    """
    The objective function for the binary knapsack problem.
    Position is a numpy array of 0s and 1s: [1, 0, 1, 1, 0, ...]
    Each element represents whether we pick that item (1) or not (0).
    """
    total_weight = sum(position[i] * items[i][0] for i in range(len(items)))
    total_value = sum(position[i] * items[i][1] for i in range(len(items)))

    # if the total weight exceeds capacity we apply a strong penalty
    # this discourages the algorithm from picking solutions that are too heavy
    if total_weight > capacity:
        penalty = 1000 * (total_weight - capacity)
        return -total_value + penalty
    else:
        # return negative value because PSO minimizes by default
        # but we want to maximize total value, so minimizing -value = maximizing value
        return -total_value


# 3. sigmoid function
# in standard PSO, velocity is added directly to position (continuous movement)
# but in the knapsack problem positions are binary (0 or 1), so we cannot just add velocity.
# instead we use sigmoid to convert the real-valued velocity into a probability between 0 and 1,
# then use that probability to decide if each bit becomes 1 or 0
def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -500, 500)))


# 4. Design the Particle Class
class Particle:
    def __init__(self, n_items):
        """
        Initialize a particle with random binary position and real-valued velocity.
        Unlike the original continuous PSO where position is [x, y], here position
        is a binary vector of length n_items (e.g., [1, 0, 1, 1, 0]).
        """
        # position: binary vector, each element is 0 or 1 (pick item or not)
        self.position = np.array([random.randint(0, 1) for _ in range(n_items)], dtype=float)

        # initialize velocity randomly (usually bounded or near 0 at the start)
        self.velocity = np.array([random.uniform(-2, 2) for _ in range(n_items)])

        # personal best tracking
        self.pbest_position = self.position.copy()
        self.pbest_value = float('inf')

    def evaluate(self, objective_func, items, capacity):
        """
        Evaluate the particle's current position and update personal best.
        """
        fitness = objective_func(self.position, items, capacity)

        # check if current fitness is better (lower) than pbest_value,
        # if so update pbest
        if fitness < self.pbest_value:
            self.pbest_value = fitness
            self.pbest_position = self.position.copy()

        return fitness


# 5. Design the Main PSO Algorithm Class
class PSO:
    def __init__(self, items, capacity, num_particles=30, max_iterations=100,
                 w=0.7, c1=1.5, c2=1.5):
        self.items = items
        self.capacity = capacity
        self.n_items = len(items)
        self.num_particles = num_particles
        self.max_iterations = max_iterations

        # hyperparameters
        self.w = w      # inertia weight, controls how much previous velocity matters
        self.c1 = c1    # cognitive coeff -> attraction toward personal best
        self.c2 = c2    # social coeff -> attraction toward global best

        # init swarm
        self.swarm = [Particle(self.n_items) for _ in range(num_particles)]

        # global best tracking
        self.gbest_position = np.zeros(self.n_items)
        self.gbest_value = float('inf')

        # store history of each iteration so we can analyze exploration vs exploitation later
        self.history = []

    def optimize(self):
        """
        Run the PSO loop.
        """
        for i in range(self.max_iterations):
            # step A: evaluate fitness for all particles and update global best
            for particle in self.swarm:
                fitness = particle.evaluate(objective_function, self.items, self.capacity)

                # update gbest if the particle did better
                if fitness < self.gbest_value:
                    self.gbest_value = fitness
                    self.gbest_position = particle.position.copy()

            # measure diversity: avg std across all particle positions
            # high diversity = particles spread out (exploration)
            # low diversity = particles close together (exploitation)
            positions = np.array([p.position for p in self.swarm])
            diversity = np.mean(np.std(positions, axis=0))
            self.history.append({
                'iteration': i,
                'gbest_value': -self.gbest_value,  # store as positive (real value)
                'diversity': diversity
            })

            # step B: update velocity and position for all particles
            for particle in self.swarm:
                # random coefficients r1 and r2 in [0, 1)
                # arrays of random numbers (one per item) work better than a single scalar
                r1 = np.random.random(self.n_items)
                r2 = np.random.random(self.n_items)

                # new velocity -> V = w*V + c1*r1*(pbest - X) + c2*r2*(gbest - X)
                particle.velocity = (
                    self.w * particle.velocity
                    + self.c1 * r1 * (particle.pbest_position - particle.position)
                    + self.c2 * r2 * (self.gbest_position - particle.position)
                )

                # update particle position.
                # in continuous PSO we would just do X = X + V,
                # but positions here are binary so we pass velocity through sigmoid
                # and flip each bit randomly based on that probability
                prob = sigmoid(particle.velocity)
                particle.position = np.array(
                    [1.0 if random.random() < p else 0.0 for p in prob]
                )

            # print progress every 10 iterations
            if i % 10 == 0:
                weight = sum(self.gbest_position[j] * self.items[j][0] for j in range(self.n_items))
                print(f"Iteration {i}, Best Value: {-self.gbest_value}, Weight: {weight}/{self.capacity}, Diversity: {round(diversity, 3)}")

        return self.gbest_position, -self.gbest_value

    def report(self):
        """
        Report on exploration vs exploitation behavior.
        Exploration: the algorithm tries many different combinations (high diversity).
        Exploitation: the algorithm focuses on improving the best solutions found (low diversity).
        We measure this by tracking how the diversity of particle positions changes over time.
        """
        print("\nREPORT: Exploration vs Exploitation")

        early = self.history[:10]
        late = self.history[-10:]

        avg_div_early = np.mean([h['diversity'] for h in early])
        avg_div_late = np.mean([h['diversity'] for h in late])

        print(f"Average diversity (first 10 iterations): {round(avg_div_early, 4)}")
        print(f"Average diversity (last 10 iterations): {round(avg_div_late, 4)}")
        print(f"Diversity reduction: {round((1 - avg_div_late / avg_div_early) * 100, 1)}%")

        # high diversity at the start = exploration (testing many combinations)
        # lower diversity at the end = exploitation (converging to best solutions)
        # the inertia weight w controls this balance:
        # higher w -> more exploration, lower w -> more exploitation

        print(f"\nBest value at iteration 0: {self.history[0]['gbest_value']}")
        print(f"Best value at final iteration: {self.history[-1]['gbest_value']}")

        print("\nSelected items:")
        total_w, total_v = 0, 0
        for j in range(self.n_items):
            if self.gbest_position[j] == 1:
                w, v = self.items[j]
                total_w += w
                total_v += v
                print(f"  Item {j}: weight={w} kg, value={v}")
        print(f"Total: weight={total_w}/{self.capacity} kg, value={total_v}")


# 6. execution code
if __name__ == "__main__":
    # generate 15 items with random weights and values
    items = generate_items(n_items=15)
    # knapsack capacity (max weight allowed)
    capacity = 30

    print("Available items:")
    for i, (w, v) in enumerate(items):
        print(f"  {i}: weight={w} kg, value={v}")
    print(f"Knapsack capacity: {capacity} kg")
    print()

    # init the PSO algorithm
    pso = PSO(
        items=items,
        capacity=capacity,
        num_particles=30,
        max_iterations=100,
        w=0.7,
        c1=1.5,
        c2=1.5
    )

    print("Starting PSO Optimization...")
    best_pos, best_val = pso.optimize()

    pso.report()