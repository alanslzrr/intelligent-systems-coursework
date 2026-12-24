# Dockerised Online Store

A command-line simulation of an online store, written in Python with an object-oriented domain model and packaged as a Docker image that runs with a non-root user. The program registers users, creates an inventory, places three orders with stock control, and prints the order history of each customer. It uses only the Python standard library. The project is a DevOps exercise focused on containerising a small application.

```mermaid
sequenceDiagram
    actor Customer as Customer (Cliente)
    participant Service as TiendaService
    participant Product as Producto
    participant Order as Pedido
    Customer->>Service: realizar_pedido(usuario_id, items)
    Service->>Service: Check that the user is a customer
    Service->>Service: Check quantities and group them by product
    loop Each product
        Service->>Product: hay_stock(total quantity)
        Product-->>Service: True or False
    end
    alt Any check fails
        Service-->>Customer: None, stock unchanged
    else All checks pass
        Service->>Product: actualizar_stock(-quantity)
        Service->>Order: Create order
        Service-->>Customer: Order
    end
```

*Order flow. Stock changes only after every line of the order has been validated.*

## Results

Orders placed by `main.py`, as printed by the container:

| Order | Customer | Products | Total |
| --- | --- | --- | ---: |
| 1 | Ana | 1 laptop, 2 T-shirts | 1,039.97 |
| 2 | Bruno | 2 smartphones, 1 jacket | 1,278.95 |
| 3 | Carla | 1 laptop, 1 pair of headphones, 1 T-shirt | 1,109.88 |

Extract of the output; identifiers and dates change in each run:

```text
Resumen pedido 1:
Pedido(id=e05f07f9c8954e83ba6c666672d00f79, fecha=2026-12-24T18:40:16, cliente=Ana, total=1039.97)
Stock actualizado tras pedido 1:
ProductoElectronico(id=bfe287baec2844be807d9bbb1b38d516, nombre=Portátil, precio=999.99, stock=9, garantia_meses=24)
ProductoRopa(id=ae20baed8c8248d38262c3e3a6186d58, nombre=Camiseta, precio=19.99, stock=48, talla=M, color=Azul)
```

## Design

```mermaid
classDiagram
    class Usuario {
        +str id
        +str nombre
        +str email
        +is_admin() bool
    }
    class Cliente {
        +str direccion_postal
    }
    class Administrador {
        +is_admin() bool
    }
    class Producto {
        +str id
        +str nombre
        +float precio
        +int stock
        +hay_stock(cantidad) bool
        +actualizar_stock(cambio) None
    }
    class ProductoElectronico {
        +int meses_garantia
    }
    class ProductoRopa {
        +str talla
        +str color
    }
    class Pedido {
        +str id
        +datetime fecha
        +Cliente cliente
        +list items
        +total() float
    }
    class TiendaService {
        +registrar_usuario() Usuario
        +anadir_producto(producto) None
        +eliminar_producto(producto_id) bool
        +listar_productos() list
        +realizar_pedido(usuario_id, items) Pedido
        +listar_pedidos_por_usuario(usuario_id) list
    }
    Usuario <|-- Cliente
    Usuario <|-- Administrador
    Producto <|-- ProductoElectronico
    Producto <|-- ProductoRopa
    Pedido "0..*" --> "1" Cliente
    Pedido "0..*" o-- "1..*" Producto
    TiendaService "1" o-- "0..*" Usuario
    TiendaService "1" o-- "0..*" Producto
    TiendaService "1" o-- "0..*" Pedido
```

`realizar_pedido` returns `None` and leaves the stock unchanged when:

- the user does not exist or is not a customer;
- the order is empty or contains a zero or negative quantity;
- a product does not exist;
- the total quantity requested of a product, including repeated lines, is greater than its stock.

The image is defined in the `Dockerfile`:

| Decision | Purpose |
| --- | --- |
| `python:3.12-slim` base image | Smaller image than the full Python variant |
| `requirements.txt` copied and installed before the source code | The dependency layer is reused when only the code changes |
| `appuser` account with UID 10001 | The application does not run as root |
| `.dockerignore` | Version control data, caches, local settings, and documentation stay out of the build context |

The original design document, with use-case, sequence, class, and activity diagrams in PlantUML, is available in Spanish in [docs/report.es.md](docs/report.es.md).

## Repository structure

```text
docker-online-store/
├── Dockerfile
├── .dockerignore
├── requirements.txt            Empty: the application has no external dependencies
├── Tienda_Online/
│   ├── main.py                 Simulation script
│   ├── models/                 Usuario, Producto, and Pedido classes
│   └── Services/
│       └── Tienda_service.py   Users, inventory, and orders
└── docs/
    └── report.es.md            Design diagrams, in Spanish
```

## Getting started

With Docker:

```bash
cd devops/docker-online-store
docker build -t docker-online-store .
docker run --rm docker-online-store
```

To confirm that the container does not run as root:

```bash
docker run --rm docker-online-store id
# uid=10001(appuser) gid=10001(appuser) groups=10001(appuser)
```

Without Docker, with Python 3.12:

```bash
python3 Tienda_Online/main.py
```

## Limitations

- Data is kept in memory and is lost when the program ends.
- The program runs a fixed simulation; it does not read commands or arguments.
- The service does not check the role of the user when products are added or removed.
- Prices use floating-point numbers, which are not suitable for real accounting.
- The project has no automated tests.

## Context and authorship

DevOps coursework by Alan Salazar, developed in October and November 2025. The Dockerfile identifies it as practice 2.2.

## Licence

The code is distributed under the [MIT License](../../LICENSE) of the repository.
