# TSP using Ant Colony Optimization

## What this is about

For this lab the goal was to solve the Traveling Salesman Problem using Ant Colony Optimization. The idea is to find the shortest route that visits every city exactly once and comes back to where you started. We tested the algorithm on two datasets, SP11 with 11 cities and SGB128 with 128 cities, both from [John Burkardt's distance matrix collection](https://people.sc.fsu.edu/~jburkardt/datasets/cities/cities.html).

## How ACO works

ACO is inspired by how real ants find food. When an ant walks from the nest to a food source it leaves pheromone on the path. Other ants are more likely to follow paths with more pheromone, so over time the colony naturally converges toward shorter routes.

In this implementation each ant starts at a random city and keeps choosing the next one based on two things: how much pheromone is on that edge and how close the city is. The closer a city is the more attractive it looks, and the more pheromone an edge has the more likely it is to be chosen. After all ants finish their tours the pheromone on every edge evaporates a little, and then each ant deposits pheromone on the edges it used. The amount it deposits depends on how short its tour was, so good tours get reinforced and bad ones fade out.

## Parameters

We used different settings for each dataset because the problems are very different in scale. For SP11 with only 11 cities the algorithm doesn't need much to converge, so 20 ants and 300 iterations is more than enough. For SGB128 with 128 cities the search space is much bigger so we increased it to 50 ants and 500 iterations. We also raised the heuristic weight from 2 to 3 for SGB128 so ants prefer nearby cities more aggressively from the start, which helps avoid wasting iterations on obviously bad paths. The evaporation rate was kept slower for SGB128 at 0.3 instead of 0.5 so the colony remembers good partial routes for longer.

## Results

### SP11

The algorithm found a tour with total distance 136 and it got there by iteration 95, meaning the remaining 205 iterations didn't improve anything. That makes sense for 11 cities since the search space is small enough that the colony locks onto a good solution pretty fast.

The best tour found was 8 → 1 → 5 → 11 → 9 → 2 → 10 → 3 → 6 → 4 → 7 → 8, and we verified every edge manually against the distance matrix to confirm the total is exactly 136.

### SGB128

For 128 cities the algorithm found a tour with total distance 21752 and converged at iteration 101 out of 500. The run took about 25 seconds. The full tour visits all 128 cities without repeating any, and we verified the distance by recalculating it directly from the matrix.

It is hard to say how close to optimal 21752 is since the exact optimum for 128 cities is not known. What we can say is that the algorithm stabilized quickly and running more iterations would likely not improve it much because pheromone trails already converged.

## What I noticed

The most interesting thing was how different the convergence behavior was between the two datasets. SP11 converged in less than a third of the budget while SGB128 also converged surprisingly early at iteration 101. After that point both runs basically flat-lined. Increasing beta to 3 for SGB128 made a real difference, running it with beta 2 consistently gave tours above 23000 so that parameter choice actually mattered.
