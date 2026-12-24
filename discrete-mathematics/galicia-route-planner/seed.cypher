// Seed data for the Galicia route planner: 14 stations and 15 two-way
// connections, stored as 30 directed CONNECTED_TO relationships with the
// travel time in minutes. Recovered from docs/sample-route.html, a graph
// exported by the application. The statements can be run repeatedly.

CREATE CONSTRAINT station_name IF NOT EXISTS
FOR (s:Station) REQUIRE s.name IS UNIQUE;

UNWIND [
  "A Coruña",
  "A Estrada",
  "Carballiño",
  "Forcarei",
  "Lalín",
  "Noia",
  "Ourense",
  "Padrón",
  "Poio",
  "Pontevedra",
  "Santiago",
  "Sanxenxo",
  "Vigo",
  "Vila García de A."
] AS name
MERGE (:Station {name: name});

UNWIND [
  {a: "A Coruña", b: "Santiago", time: 30},
  {a: "A Estrada", b: "Forcarei", time: 12},
  {a: "A Estrada", b: "Santiago", time: 20},
  {a: "Carballiño", b: "Forcarei", time: 20},
  {a: "Carballiño", b: "Ourense", time: 15},
  {a: "Forcarei", b: "Pontevedra", time: 22},
  {a: "Lalín", b: "Ourense", time: 25},
  {a: "Lalín", b: "Santiago", time: 40},
  {a: "Noia", b: "Santiago", time: 25},
  {a: "Padrón", b: "Santiago", time: 12},
  {a: "Padrón", b: "Vila García de A.", time: 5},
  {a: "Poio", b: "Pontevedra", time: 10},
  {a: "Poio", b: "Sanxenxo", time: 18},
  {a: "Pontevedra", b: "Vigo", time: 35},
  {a: "Pontevedra", b: "Vila García de A.", time: 20}
] AS c
MATCH (a:Station {name: c.a})
MATCH (b:Station {name: c.b})
MERGE (a)-[ab:CONNECTED_TO]->(b) SET ab.time = c.time
MERGE (b)-[ba:CONNECTED_TO]->(a) SET ba.time = c.time;
