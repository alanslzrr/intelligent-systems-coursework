# Galicia Route Planner

A web application that finds the fastest railway route between two stations of Galicia and recalculates it when stations have delays. The network is stored as a graph in Neo4j, the routes are computed with Dijkstra's algorithm through NetworkX, and the interface is built with Streamlit and Pyvis. The project was developed for a Discrete Mathematics course and applies weighted directed graphs to a small transport network of 14 stations.

![Route from A Coruña to Vigo drawn on the station graph, with a 20-minute delay at Padrón set in the side panel](docs/images/route-graph.png)

*Route from A Coruña to Vigo with a simulated delay of 20 minutes at Padrón. Dark edges show the selected route, which avoids the delayed station.*

## Results

Results of the application with the data in `seed.cypher`, for the route from A Coruña to Vigo:

| Simulated delay | Route | Total time |
| --- | --- | ---: |
| None | A Coruña → Santiago → Padrón → Vila García de A. → Pontevedra → Vigo | 102 min |
| Padrón, 20 min | A Coruña → Santiago → A Estrada → Forcarei → Pontevedra → Vigo | 119 min |

Keeping the original route with the second delay would take 122 minutes. The application selects the alternative and informs the user that the route changed because of Padrón.

![Application page with the station selectors, the notice of the route change, and the total time of 119 minutes](docs/images/route-result.png)

*Notice, total time, and station list for the same query. The interface is in Spanish.*

## Method

```mermaid
flowchart LR
    user[User] --> app[app.py<br/>Streamlit]
    app --> journey[journey.py<br/>Neo4j driver]
    journey --> db[(Neo4j<br/>Station, CONNECTED_TO)]
    db --> journey
    journey --> original[Original graph<br/>NetworkX]
    journey --> adjusted[Adjusted graph<br/>travel time + delay]
    original --> compare[Dijkstra on both graphs<br/>and comparison]
    adjusted --> compare
    compare --> view[Route, notice,<br/>and Pyvis graph]
```

1. `Journey` reads the stations and the `CONNECTED_TO` relationships, each with a `time` property in minutes.
2. Two directed graphs are built. In the adjusted graph, the delay of a station is added to every connection that leaves it: `weight(u, v) = time(u, v) + delay(u)`.
3. Dijkstra's algorithm runs on both graphs. The result shown is the route on the adjusted graph.
4. If the original route passed through a delayed station that the new route avoids, the application displays a notice.
5. Pyvis draws the complete network with the selected route highlighted.

| Colour in the graph | Meaning |
| --- | --- |
| Dark teal node | Origin |
| Dark blue node | Destination |
| Light blue node | Intermediate station of the route |
| Medium blue node and edges | Station with a delay and its outgoing connections |
| Grey | Rest of the network |

## Data

`seed.cypher` creates 14 `Station` nodes and 15 two-way connections, stored as 30 directed relationships. The original database was not kept with the project; the data was recovered from [docs/sample-route.html](docs/sample-route.html), a graph exported by the application that contains every station and travel time.

## Repository structure

```text
galicia-route-planner/
├── app.py                 Streamlit interface, route calculation, and graph view
├── journey.py             Access to Neo4j
├── seed.cypher            Stations and connections
├── .env.example           Connection settings
├── requirements.txt       Pinned dependencies
└── docs/
    ├── images/            Screenshots
    ├── sample-route.html  Graph exported by the application, source of the seed data
    └── report.es.md       Original description of the project, in Spanish
```

## Getting started

Requirements: Python 3.12 and Docker. The browser needs internet access to load the graph library from its public CDN.

1. Install the dependencies and create the settings file:

   ```bash
   cd discrete-mathematics/galicia-route-planner
   python3 -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   cp .env.example .env
   ```

2. Start Neo4j. The password must match `NEO4J_PASSWORD` in `.env` and have at least eight characters:

   ```bash
   docker run -d --name galicia-neo4j -p 127.0.0.1:7687:7687 \
     -e NEO4J_AUTH=neo4j/change-this-password neo4j:5.26-community
   ```

3. When `docker logs galicia-neo4j` shows `Started.`, load the data:

   ```bash
   docker exec -i galicia-neo4j \
     cypher-shell -u neo4j -p change-this-password < seed.cypher
   ```

4. Start the application and open <http://localhost:8501>:

   ```bash
   streamlit run app.py
   ```

To remove the database: `docker rm -f -v galicia-neo4j`.

## Limitations

- The travel times are the values recovered from the exported graph. Their origin is not documented, and they do not represent real timetables.
- A delay is applied when leaving a station. It therefore counts at the origin but not at the destination, although the station list still shows it there.
- Transfers, waiting times, and departure times are not modelled.
- The delay panel has no authentication, and delays are kept only for the browser session.
- The project has no automated tests.

## Context and authorship

Coursework by Alan Salazar for the Discrete Mathematics course at UIE (A Coruña, Spain), December 2024. The [train route optimizer](../../data-structures/train-route-optimizer/) uses the same station network, with different travel times, in a C++ implementation of the algorithms.

## Licence

The code is distributed under the [MIT License](../../LICENSE) of the repository.
