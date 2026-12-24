# Train Route Optimizer

A C++11 console program that models a simplified railway network of Galicia as a weighted, undirected graph and answers two questions for any pair of stations: which routes exist, and which one is the fastest. A depth-first search lists every simple path, and Dijkstra's algorithm and a queue-based search compute the minimum travel time. The graph and the algorithms are implemented with the C++ standard library only. The project is an academic exercise in data structures.

![Map of the network with 14 stations, three lines, and the travel time in minutes on each connection](images/RED-Trains.jpg)

*Network used by the program: 14 stations, 15 two-way connections, and travel times in minutes. The numbers in brackets are the vertex indices; Noia is vertex 10.*

## Results

The following results come from running the program in this folder.

| Origin | Destination | Simple paths | Fastest route | Minutes |
| --- | --- | ---: | --- | ---: |
| A Coruña (0) | Forcarei (8) | 3 | 0 → 1 → 9 → 8 | 45 |
| A Coruña (0) | Vigo (5) | 3 | 0 → 1 → 2 → 3 → 4 → 5 | 80 |
| Sanxenxo (6) | Orense (12) | 4 | 6 → 7 → 4 → 8 → 11 → 12 | 65 |

Output for the first query:

```text
--- PATHS BETWEEN VERTICES [0, 8]
Paths from 0 to 8:
0 -> 1 -> 2 -> 3 -> 4 -> 8	Cost: 72
0 -> 1 -> 9 -> 8	Cost: 45
0 -> 1 -> 13 -> 12 -> 11 -> 8	Cost: 97

--- MINIMUM PATH BETWEEN VERTICES [0, 8] - DIJKSTRA
Shortest path using Dijkstra: 0 -> 1 -> 9 -> 8
Cost: 45

--- MINIMUM PATH BETWEEN VERTICES [0, 8] - MODIFIED BFS
Shortest path using modified BFS: 0 -> 1 -> 9 -> 8
Cost: 45
```

## Method

The `GrafoDP` class stores the network as an adjacency list, `vector<vector<Edge>>`, where each `Edge` holds a destination vertex and a weight. Every connection is inserted in both directions.

| Method | Algorithm | Purpose | Time complexity |
| --- | --- | --- | --- |
| `Caminos` | Recursive depth-first search with backtracking | List all simple paths and their cost | Exponential in the worst case |
| `Camino_Minimo_Dijkstra` | Dijkstra with a binary heap (`priority_queue`) | Minimum-cost path | O((V + E) log V) |
| `Camino_Minimo_BFS` | FIFO queue that inserts a vertex again when its distance improves | Minimum-cost path, for comparison | O(V · E) in the worst case |

The third method is labelled "modified BFS" in the program. A plain breadth-first search minimises the number of edges, not the cost; the re-insertion makes it a queue-based variant of the Bellman–Ford algorithm.

## Repository structure

```text
train-route-optimizer/
├── graph_program.cpp     Graph class, algorithms, network data, and console interface
└── images/
    └── RED-Trains.jpg    Map of the network and source of the travel times
```

## Getting started

Requirement: a compiler with C++11 support.

```bash
cd data-structures/train-route-optimizer
clang++ -std=c++11 -Wall -Wextra -o route_optimizer graph_program.cpp    # or g++
./route_optimizer
```

The program prints the graph and asks for the source and destination vertices, each an integer between 0 and 13. Invalid entries are rejected and requested again. The input can also be piped:

```bash
printf '0\n8\n' | ./route_optimizer
```

## Limitations

- The network is defined in the source code; stations and connections cannot be loaded from a file.
- The travel times are the values of the exercise map and do not represent real timetables.
- Transfers between lines and waiting times are not modelled.
- Stations are selected by index, not by name.

## Context and authorship

Academic exercise by Alan Salazar on graphs and shortest-path algorithms, published in August 2024.

## Licence

The code is distributed under the [MIT License](../../LICENSE) of the repository.
