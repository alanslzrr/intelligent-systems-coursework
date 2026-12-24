# Snake 3D: Vóxel Planetario

A three-dimensional version of Snake in which the snake moves over the six faces of a translucent 15 × 15 × 15 voxel cube. When the head crosses an edge, the cube turns 90° so that the active face is always in front of the player. The game was developed by a team of five for a Computer Graphics course, using Python, Pygame, and the fixed-function pipeline of OpenGL through PyOpenGL.

![Recording of phase 10: start menu, snake moving over the cube, rotation at the edges, and game-over screen](FasesCompletadas/Hasta_Fase10.gif)

*Recording of development phase 10. The delivered version uses a more transparent board and adds cameras 3 and 4, shown below.*

## Features

| Feature | Implementation |
| --- | --- |
| Continuous movement over six faces | When the head leaves the grid, the coordinates of the snake and the food are rotated 90° and the world rotation is interpolated for 0.4 s |
| Voxel board | Only the 1,178 surface cells of the 3,375-cell cube are drawn, compiled once into an OpenGL display list |
| Transparency | Opaque objects are drawn first; the board follows with alpha blending and depth writes disabled |
| Food | Random surface cell that is not occupied by the snake; each item adds one segment and 8 points |
| Collision | Contact between the head and the body ends the game |
| Cameras | Diagonal, front, follow, and first person |
| Visual feedback | Flash of 0.5 s after eating, combining brighter lights and a screen overlay |
| Interface | Menu, play, and game-over states with text drawn over the 3D scene |

![The same game position seen from the diagonal, front, follow, and first-person cameras](docs/images/camera-modes.png)

*The four camera modes of the delivered version, rendered from the same game position.*

## Controls

| Key | Action | Available |
| --- | --- | --- |
| `S` | Start the game | Menu |
| Arrow keys | Turn the snake up, down, left, or right on the front face | During play |
| `1` | Diagonal camera (default) | Menu and game over |
| `2` | Front camera | Menu and game over |
| `3` | Follow camera | Menu and game over |
| `4` | First-person camera | Menu and game over |
| `R` | Restart | Game over |
| `Esc` or closing the window | Quit | Always |

A direct 180° turn is ignored, as are the arrow keys while the cube is rotating. The snake moves one cell every 0.15 s.

## Architecture

```mermaid
flowchart LR
    main[main.py] --> game[game.py<br/>loop and states]
    game --> input[input_handler.py<br/>keyboard]
    game --> snake[snake.py<br/>movement and collision]
    game --> food[comida.py<br/>food]
    game --> board[tablero.py<br/>voxel board]
    game --> lights[luces.py<br/>lighting and flash]
    game --> text[text_renderer.py<br/>text overlay]
    snake --> segment[segmento.py<br/>cube segment]
    food --> segment
    segment --> transform[transformaciones.py<br/>matrix stack]
    board --> transform
```

The game logic always operates on the front face (`z = 14`). Crossing an edge rotates the discrete coordinates of every segment and of the food in the opposite direction to the visual rotation, so the logic never needs a separate case for each face. `configuracion.py` holds the constants for the grid, colours, timing, window, and cameras.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Menu
    Menu --> Playing: S
    Playing --> Rotating: edge crossed
    Rotating --> Playing: after 0.4 s
    Playing --> GameOver: self-collision
    GameOver --> Playing: R
```

## Development phases

| Phase | Content | Recording |
| --- | --- | --- |
| 1 | Window, axes, and reference grid | [PNG](<FasesCompletadas/Screenshot 2025-11-16 203258_Untill_Fase1.png>) |
| 2 | Flat board and orbital camera | [GIF](FasesCompletadas/Untill_Fase2.gif) |
| 3 | Snake on the flat board, then on the voxel cube | [GIF](FasesCompletadas/Untill_Fase3.gif), [GIF](FasesCompletadas/Hasta_Fase3.gif) |
| 4 | Discrete movement on the front face | [GIF](FasesCompletadas/Hasta_Fase4.gif) |
| 5 | Transitions between faces | [GIF](FasesCompletadas/Hasta_Fase5.gif) |
| 6–7 | Food, growth, and lighting | [GIF](FasesCompletadas/Hasta_Fase7.gif) |
| 8–9 | Self-collision, states, score, and flash | [GIF](FasesCompletadas/Hasta_Fase9.gif) |
| 10 | Camera selection | [GIF](FasesCompletadas/Hasta_Fase10.gif) |
| 11 | Cell spacing and hollow board | Delivered code |

The complete report of the team, in Spanish, is available in [docs/report.es.md](docs/report.es.md).

## Repository structure

```text
snake-3d/
├── main.py               Entry point
├── game.py               Main loop, states, cameras, and rendering order
├── input_handler.py      Keyboard events
├── snake.py              Movement, face transitions, growth, and self-collision
├── segmento.py           Cube used by the snake and the food
├── comida.py             Food placement and rotation
├── tablero.py            Voxel board and display list
├── luces.py              Lighting and flash effect
├── text_renderer.py      Text overlay with cache
├── transformaciones.py   Translation, rotation, and scale helper
├── configuracion.py      Game constants
├── camara.py, usuario.py, texturas.py, utilidades.py
│                         Support modules of the first phases, not used by the game
├── requirements.txt
├── FasesCompletadas/     Recordings of the development phases
└── docs/                 Report in Spanish and images
```

## Getting started

Requirements: Python 3.12 and a graphics driver that supports the OpenGL fixed-function pipeline (OpenGL 2.1 compatibility).

```bash
cd computer-graphics/snake-3d
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

The current code was run on macOS with Python 3.12, Pygame 2.6.1, and PyOpenGL 4.0.0. Simulated key events covered the start, face transitions, growth, camera selection, self-collision, restart, and exit.

## Limitations

- The loop is capped at 60 frames per second (`FPS = 60`); the repository contains no frame-rate measurements.
- Rendering depends on display lists and the fixed-function pipeline, which are deprecated in modern OpenGL. The project uses no shaders or vertex buffers.
- The score is not saved between games, and the speed is constant.
- `usuario.py` and `utilidades.py` import constants that are no longer defined in `configuracion.py`, so they cannot be imported in the delivered version.
- The project has no automated tests.

## Context and authorship

Final project of the Computer Graphics course at UIE (A Coruña, Spain), developed between November and December 2025 by Group 3, a team of five:

- Yago Ramos Sánchez
- Alan Ariel Salazar
- Mario Tuset Gende
- Miguel Ángel Lorenzo Fossati
- Yésica Ramírez Bernal

The support modules `camara.py`, `usuario.py`, `texturas.py`, and `utilidades.py` follow the course reference project `SHADER`, as stated in their headers.

## Licence

This project is the joint work of five authors. The [MIT License](../../LICENSE) of the repository does not cover it, and the repository includes no licence for its reuse.
