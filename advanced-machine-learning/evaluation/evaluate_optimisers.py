"""Seeded evaluation of the optimisation practices against exact or classical baselines.

The coursework scripts are imported unchanged. For each one, this script fixes the random
seeds, repeats the search and compares it with a reference solution:

- tsp-ant-colony: Held-Karp optimum (SP11); nearest neighbour and 2-opt (SGB128)
- ga-traveling-salesman: Held-Karp optimum (20 cities)
- particle-swarm-optimization: known global minimum of both benchmark functions
- pso-combinatorial-optimization: dynamic-programming optimum of the knapsack instance
- hill-climbing: perfect separation of the training data by the perceptron

Outputs: results.json and the figures in figures/. Run time is about four minutes on one core.
Pass one or more of the names above to evaluate only those practices:
    python evaluate_optimisers.py ga-traveling-salesman
"""

import contextlib
import importlib.util
import io
import json
import random
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FIGURES = HERE / "figures"

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
plt.rcParams.update({
    "figure.dpi": 100, "savefig.dpi": 160, "font.size": 10.5,
    "axes.edgecolor": "#bdbdbd", "axes.labelcolor": MUTED, "axes.titlecolor": INK,
    "axes.titlesize": 11.5, "axes.titlelocation": "left", "axes.titlepad": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
})


def load(relative_path):
    path = ROOT / relative_path
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def seed_all(seed):
    random.seed(seed)
    np.random.seed(seed)


def summary(values):
    values = np.asarray(values, dtype=float)
    return {"runs": len(values), "mean": round(float(values.mean()), 4),
            "std": round(float(values.std()), 4), "best": round(float(values.min()), 4),
            "worst": round(float(values.max()), 4)}


# --- reference solvers -------------------------------------------------------------------

def tour_length(dist, tour):
    tour = np.asarray(tour)
    return float(dist[tour, np.roll(tour, -1)].sum())


def held_karp(dist):
    """Exact length and tour of the travelling salesman problem, O(2^n n^2)."""
    m = len(dist) - 1  # the last city is the fixed start
    inner, home = dist[:m, :m], dist[m, :m]
    cost = np.full((1 << m, m), np.inf)
    cost[1 << np.arange(m), np.arange(m)] = home
    bits = 1 << np.arange(m)
    for mask in range(1, 1 << m):
        members = np.flatnonzero(mask & bits)
        if len(members) > 1:
            previous = cost[mask ^ bits[members]] + inner[:, members].T
            cost[mask, members] = previous.min(axis=1)
    mask = (1 << m) - 1
    last = int(np.argmin(cost[mask] + home))
    length = float(cost[mask, last] + home[last])
    tour = [m, last]
    while mask ^ (1 << last):
        mask ^= 1 << last
        last = int(np.argmin(cost[mask] + inner[:, last]))
        tour.append(last)
    return length, tour


def nearest_neighbour(dist, start):
    free = np.ones(len(dist), dtype=bool)
    tour, free[start] = [start], False
    while free.any():
        tour.append(int(np.argmin(np.where(free, dist[tour[-1]], np.inf))))
        free[tour[-1]] = False
    return tour


def two_opt(dist, tour):
    """Applies the best improving 2-opt move until none is left (symmetric distances)."""
    tour = np.asarray(tour)
    while True:
        succ = np.roll(tour, -1)
        edge = dist[tour, succ]
        change = np.triu(dist[np.ix_(tour, tour)] + dist[np.ix_(succ, succ)]
                         - edge[:, None] - edge[None, :], 1)
        i, j = np.unravel_index(np.argmin(change), change.shape)
        if change[i, j] >= -1e-9:
            return tour
        tour[i + 1:j + 1] = tour[i + 1:j + 1][::-1].copy()


# --- practices ---------------------------------------------------------------------------

def run_colony(aco_module, dist, parameters):
    """Same loop as ACO.run, keeping the best length after every iteration."""
    colony = aco_module.ACO(dist, **parameters)
    best, history = float("inf"), []
    for _ in range(colony.iters):
        tours = [colony._build_tour() for _ in range(colony.ants)]
        lengths = [colony._tour_length(t) for t in tours]
        best = min(best, float(min(lengths)))
        history.append(best)
        colony._update_pheromones(tours, lengths)
    return history


def evaluate_ant_colony(extra_seeds=range(5)):
    aco = load("tsp-ant-colony/aco_tsp.py")
    sp11 = aco.read_distance_matrix(ROOT / "tsp-ant-colony/sp11_dist.txt")
    sgb128 = aco.read_distance_matrix(ROOT / "tsp-ant-colony/sgb128_dist.txt")
    assert np.array_equal(sp11, sp11.T) and np.array_equal(sgb128, sgb128.T)
    small = dict(ants=20, iters=300, alpha=1.0, beta=2.0, rho=0.5, Q=100)
    large = dict(ants=50, iters=500, alpha=1.0, beta=3.0, rho=0.3, Q=100)

    seed_all(42)  # both instances share one random stream, as in aco_tsp.py
    sp11_history = run_colony(aco, sp11, small)
    sgb_history = run_colony(aco, sgb128, large)

    sp11_runs = []
    for seed in range(20):
        seed_all(seed)
        sp11_runs.append(run_colony(aco, sp11, small)[-1])
    sgb_runs = []
    for seed in extra_seeds:
        seed_all(seed)
        sgb_runs.append(run_colony(aco, sgb128, large)[-1])

    optimum, _ = held_karp(sp11)
    starts = [nearest_neighbour(sgb128, s) for s in range(len(sgb128))]
    greedy = min(tour_length(sgb128, t) for t in starts)
    local = min(tour_length(sgb128, two_opt(sgb128, t)) for t in starts)

    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    ax.plot(range(1, len(sgb_history) + 1), sgb_history, color=BLUE, lw=2)
    ax.set(xlabel="Iteration", ylabel="Tour length", xlim=(0, 505),
           title="SGB128: best tour of the ant colony compared with classical heuristics")
    for value, colour, offset, label in (
            (greedy, ORANGE, 5, "Nearest neighbour, best of 128 starts"),
            (local, AQUA, -15, "Nearest neighbour + 2-opt, best of 128 starts")):
        ax.axhline(value, color=colour, lw=2, ls="--")
        ax.annotate(f"{label}: {value:,.0f}", (500, value), (0, offset), ha="right",
                    textcoords="offset points")
    ax.annotate(f"Ant colony (seed 42): {sgb_history[-1]:,.0f}", (500, sgb_history[-1]),
                (0, 5), ha="right", textcoords="offset points")
    ax.set_ylim(min(local, sgb_history[-1]) - 1500, max(sgb_history[0], greedy) + 700)
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.grid(axis="y", color=GRID, lw=0.8)
    fig.tight_layout()
    fig.savefig(FIGURES / "aco_sgb128_convergence.png")

    return {
        "sp11": {"aco_seed_42": sp11_history[-1],
                 "aco_seed_42_iteration": sp11_history.index(sp11_history[-1]) + 1,
                 "aco_seeds_0_to_19": summary(sp11_runs),
                 "runs_at_optimum": int(np.sum(np.isclose(sp11_runs, optimum))),
                 "held_karp_optimum": optimum},
        "sgb128": {"aco_seed_42": sgb_history[-1],
                   "aco_seed_42_iteration": sgb_history.index(sgb_history[-1]) + 1,
                   "aco_seeds_0_to_4": summary(sgb_runs),
                   "nearest_neighbour_best_of_128": greedy,
                   "nearest_neighbour_2opt_best_of_128": local},
    }


def evaluate_genetic_tsp(runs=30):
    ga = load("ga-traveling-salesman/ga_tsp.py")
    points = np.array([ga.CITIES[i] for i in range(ga.N_CITIES)], dtype=float)
    dist = np.linalg.norm(points[:, None] - points[None], axis=2)
    optimum, optimal_tour = held_karp(dist)
    tours = []
    for seed in range(runs):
        seed_all(seed)
        tours.append(ga.genetic_algorithm()[0])
    lengths = [ga.route_length(t) for t in tours]
    median_run = int(np.argsort(lengths)[len(lengths) // 2])

    fig, axes = plt.subplots(1, 2, figsize=(8.6, 4.3), sharex=True, sharey=True)
    for ax, tour, colour, title in (
            (axes[0], tours[median_run], BLUE,
             f"Genetic algorithm, median run: {lengths[median_run]:.1f}"),
            (axes[1], optimal_tour, ORANGE, f"Exact optimum (Held-Karp): {optimum:.1f}")):
        closed = points[list(tour) + [tour[0]]]
        ax.plot(closed[:, 0], closed[:, 1], color=colour, lw=2, zorder=1)
        ax.scatter(points[:, 0], points[:, 1], s=46, color=INK, edgecolor="white", lw=1.5, zorder=2)
        ax.set_title(title)
        ax.set_aspect("equal")
        ax.set_xticks([0, 100, 200])
        ax.set_yticks([0, 100, 200])
    fig.tight_layout()
    fig.savefig(FIGURES / "ga_tsp_tours.png")
    return {"ga_seeds": summary(lengths), "held_karp_optimum": round(optimum, 4),
            "runs_at_optimum": int(np.sum(np.isclose(lengths, optimum))),
            "mean_gap_percent": round((np.mean(lengths) / optimum - 1) * 100, 2)}


def evaluate_topologies(runs=200, tolerance=1e-6):
    pso = load("particle-swarm-optimization/pso_comparison.py")
    functions = (("Rastrigin", pso.rastrigin, [(-5.12, 5.12)] * 2),
                 ("Rosenbrock", pso.rosenbrock, [(-5, 10)] * 2))
    topologies = (("Global best", pso.PSO_GBest, BLUE), ("Von Neumann", pso.PSO_VonNeumann, ORANGE),
                  ("Dynamic ring", pso.PSO_Dynamic, AQUA))
    results = {}
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.1), sharey=True)
    for ax, (name, function, bounds) in zip(axes, functions):
        for label, swarm, colour in topologies:
            seed_all(42)
            finals, curves = [], []
            for _ in range(runs):
                values = []

                def recorded(position):
                    values.append(function(position))
                    return values[-1]

                finals.append(swarm(recorded, bounds, num_particles=30, max_iter=200).optimize()[1])
                curves.append(np.minimum.accumulate(np.reshape(values, (200, -1)).min(axis=1)))
            results.setdefault(name, {})[label] = {
                **summary(finals), "runs_at_minimum": int(np.sum(np.array(finals) < tolerance))}
            ax.plot(np.arange(1, 201), np.maximum(np.median(curves, axis=0), 1e-16),
                    color=colour, lw=2, label=label)
        ax.set_yscale("log")
        ax.set(title=name, xlabel="Iteration")
        ax.grid(axis="y", color=GRID, lw=0.8)
    axes[0].set_ylabel(f"Best value found (median of {runs} runs)")
    axes[1].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIGURES / "pso_topologies.png")
    return results


def evaluate_knapsack(runs=100):
    knapsack = load("pso-combinatorial-optimization/individual_assignment/binary_knapsack_pso.py")
    capacity = 30
    items = knapsack.generate_items(n_items=15)
    best_value = [0] * (capacity + 1)
    for weight, value in items:
        for c in range(capacity, weight - 1, -1):
            best_value[c] = max(best_value[c], best_value[c - weight] + value)
    finals, curves = [], []
    for seed in range(runs):
        seed_all(seed)
        swarm = knapsack.PSO(items, capacity, num_particles=30, max_iterations=100)
        with contextlib.redirect_stdout(io.StringIO()):
            finals.append(swarm.optimize()[1])
        curves.append([h["gbest_value"] for h in swarm.history])

    low, middle, high = np.percentile(curves, [10, 50, 90], axis=0)
    steps = np.arange(1, 101)
    fig, ax = plt.subplots(figsize=(8.2, 4.0))
    ax.fill_between(steps, np.maximum(low, 0), high, color=BLUE, alpha=0.18, lw=0)
    ax.plot(steps, middle, color=BLUE, lw=2)
    ax.axhline(best_value[-1], color=ORANGE, lw=2, ls="--")
    ax.annotate(f"Exact optimum (dynamic programming): {best_value[-1]}", (100, best_value[-1]),
                (0, 6), ha="right", textcoords="offset points")
    ax.annotate(f"Swarm: median and 10th-90th percentile of {runs} runs", (100, middle[-1]),
                (0, -46), ha="right", textcoords="offset points")
    ax.set(xlabel="Iteration", ylabel="Value of the best feasible selection", xlim=(0, 101),
           title="Binary PSO on the 15-item knapsack instance")
    ax.set_ylim(top=best_value[-1] * 1.08)
    ax.grid(axis="y", color=GRID, lw=0.8)
    fig.tight_layout()
    fig.savefig(FIGURES / "knapsack_convergence.png")
    values = summary(finals)
    values["best"], values["worst"] = values["worst"], values["best"]  # maximisation
    return {"pso_seeds": values, "dynamic_programming_optimum": best_value[-1],
            "runs_at_optimum": int(np.sum(np.array(finals) == best_value[-1]))}


def evaluate_hill_climbing(runs=100, iterations=300, neighbourhood=20):
    module = load("optimization-rl-sequences/hill_climbing.py")
    X, y = module.get_data()
    searches = {
        "Hill climbing": (module.hill_climbing, 1, BLUE),
        "Steepest ascent": (
            lambda model, X, y: module.steepest_ascent(model, X, y, iterations, neighbourhood),
            neighbourhood, ORANGE),
    }
    results = {}
    fig, ax = plt.subplots(figsize=(8.2, 4.0))
    for label, (search, cost, colour) in searches.items():
        curves = []
        for seed in range(runs):
            seed_all(seed)
            model = module.Perceptron(X.shape[1])
            initial = module.score_function(y, model.predict(X))
            curves.append([initial] + search(model, X, y))
        curves = np.array(curves)
        solved = curves[:, -1] == 1.0
        first = np.argmax(curves == 1.0, axis=1)[solved]
        results[label] = {
            "runs": runs, "mean_initial_score": round(float(curves[:, 0].mean()), 4),
            "mean_final_score": round(float(curves[:, -1].mean()), 4),
            "runs_with_perfect_score": int(solved.sum()),
            "median_iterations_to_perfect_score": float(np.median(first)),
            "median_neighbours_to_perfect_score": float(np.median(first) * cost)}
        ax.plot(np.arange(curves.shape[1]) * cost, np.median(curves, axis=0),
                color=colour, lw=2, label=label)
    ax.set(xlabel="Neighbours evaluated", ylabel="Balanced accuracy (training data)", xlim=(0, 300),
           title=f"Perceptron weight search: median of {runs} random initialisations")
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(FIGURES / "hill_climbing.png")
    return results


PRACTICES = {
    "tsp-ant-colony": evaluate_ant_colony,
    "ga-traveling-salesman": evaluate_genetic_tsp,
    "particle-swarm-optimization": evaluate_topologies,
    "pso-combinatorial-optimization": evaluate_knapsack,
    "hill-climbing": evaluate_hill_climbing,
}

if __name__ == "__main__":
    names = sys.argv[1:] or list(PRACTICES)
    unknown = set(names) - set(PRACTICES)
    if unknown:
        sys.exit(f"Unknown practice: {', '.join(sorted(unknown))}. Options: {', '.join(PRACTICES)}")
    FIGURES.mkdir(exist_ok=True)
    output = HERE / "results.json"
    results = json.loads(output.read_text()) if output.exists() else {}
    for name in names:
        results[name] = PRACTICES[name]()
        print(name, json.dumps(results[name], indent=2))
    output.write_text(json.dumps(results, indent=2) + "\n")
