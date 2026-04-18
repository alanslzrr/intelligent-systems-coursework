# TSP solver using Ant Colony Optimization

import numpy as np
import time


def read_distance_matrix(filepath):
    # the files have comment lines starting with # at the top, so we skip those
    rows = []
    with open(filepath) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            rows.append(list(map(int, line.split())))
    return np.array(rows, dtype=float)


class ACO:
    #  system for the tsp — ants build tours, good ones get
    # reinforced with more pheromone, bad ones slowly fade out

    def __init__(self, dist, ants, iters, alpha, beta, rho, Q):
        self.dist  = dist
        self.n     = dist.shape[0]
        self.ants  = ants
        self.iters = iters
        self.alpha = alpha  # how much pheromone matters
        self.beta  = beta   # how much distance matters (1/dist)
        self.rho   = rho    # evaporation rate
        self.Q     = Q      # controls how much pheromone an ant deposits

        # start all edges with the same small pheromone value
        self.tau = np.ones((self.n, self.n)) * 0.1

        # eta[i][j] = 1/dist[i][j], shorter edges look more attractive
        with np.errstate(divide="ignore"):
            self.eta = np.where(dist > 0, 1.0 / dist, 0.0)

    def _next_city(self, current, visited):
        # probability of going to each city: pheromone^alpha * (1/dist)^beta
        attractiveness = (self.tau[current] ** self.alpha) * (self.eta[current] ** self.beta)
        attractiveness[visited] = 0.0  # can't revisit cities already in the tour

        total = attractiveness.sum()
        if total == 0.0:
            # this rarely happens but if all values collapse to zero just pick at random
            return int(np.random.choice(np.where(~visited)[0]))

        return int(np.random.choice(self.n, p=attractiveness / total))

    def _build_tour(self):
        # one ant walks through all cities starting from a random one
        start   = np.random.randint(self.n)
        tour    = [start]
        visited = np.zeros(self.n, dtype=bool)
        visited[start] = True

        for _ in range(self.n - 1):
            nxt = self._next_city(tour[-1], visited)
            tour.append(nxt)
            visited[nxt] = True

        return tour

    def _tour_length(self, tour):
        path = np.array(tour, dtype=int)
        return self.dist[path, np.roll(path, -1)].sum()  # roll wraps last city back to first

    def _update_pheromones(self, tours, lengths):
        # first everything evaporates a bit
        self.tau *= (1.0 - self.rho)

        # then each ant adds pheromone to the edges it used
        # shorter tour = more pheromone deposited (Q / length)
        for tour, length in zip(tours, lengths):
            deposit = self.Q / length
            for i in range(len(tour) - 1):
                a, b = tour[i], tour[i + 1]
                self.tau[a, b] += deposit
                self.tau[b, a] += deposit
            a, b = tour[-1], tour[0]
            self.tau[a, b] += deposit
            self.tau[b, a] += deposit

    def run(self):
        best_tour   = None
        best_length = float("inf")
        best_iter   = 0

        for it in range(1, self.iters + 1):
            tours   = [self._build_tour() for _ in range(self.ants)]
            lengths = [self._tour_length(t) for t in tours]

            idx = int(np.argmin(lengths))
            if lengths[idx] < best_length:
                best_length = lengths[idx]
                best_tour   = tours[idx][:]
                best_iter   = it

            self._update_pheromones(tours, lengths)

        return best_tour, best_length, best_iter


def solve(filepath, name, ants, iters, alpha, beta, rho, Q):
    dist = read_distance_matrix(filepath)
    n    = dist.shape[0]

    print(f"\n{'='*55}")
    print(f"  {name}  ({n} cities)")
    print(f"{'='*55}")
    print(f"  ants={ants}  iters={iters}  alpha={alpha}  beta={beta}  rho={rho}  Q={Q}")
    print()

    aco = ACO(dist, ants, iters, alpha, beta, rho, Q)
    t0  = time.time()
    tour, length, best_iter = aco.run()
    elapsed = time.time() - t0

    print(f"  Best distance  : {length:.2f}")
    print(f"  Best found at  : iteration {best_iter}")
    print(f"  Time           : {elapsed:.2f} s")

    if n <= 20:
        city_str = " -> ".join(str(c + 1) for c in tour) + f" -> {tour[0] + 1}"
        print(f"  Tour           : {city_str}")
    else:
        head = " -> ".join(str(c + 1) for c in tour[:8])
        tail = " -> ".join(str(c + 1) for c in tour[-3:])
        print(f"  Tour (partial) : {head} -> ... -> {tail} -> {tour[0] + 1}")
    print()

    return tour, length, best_iter


if __name__ == "__main__":
    np.random.seed(42)

    # sp11 is only 11 cities so we don't need much - converges fast
    solve("sp11_dist.txt", "SP11 (Spaeth)",
          ants=20, iters=300, alpha=1.0, beta=2.0, rho=0.5, Q=100)

    # sgb128 has 128 cities so we bump the ants and iterations, also
    # raising beta to 3 helps a lot here — ants stick to nearby cities more
    solve("sgb128_dist.txt", "SGB128 (Stanford GraphBase)",
          ants=50, iters=500, alpha=1.0, beta=3.0, rho=0.3, Q=100)
