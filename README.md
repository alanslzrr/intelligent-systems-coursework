# Intelligent Systems Engineering Coursework

**Seven projects that take a problem to a working and measured solution.**

This repository comes from the need to show in one place how the subjects of a degree in intelligent systems are applied in practice. Its main value is that each project can be examined from start to finish: the problem, the method, the code and a result that is compared with a reference whenever one exists.

The projects were completed by Alan Salazar between August 2024 and May 2026 in the degree in Intelligent Systems Engineering at Universidad Intercontinental de la Empresa (UIE), A Coruña, Spain. The repository contains seven projects on natural language and speech processing, advanced machine learning, customer analytics, computer graphics, graph algorithms and containerisation. They are written in Python and C++ with PyTorch, scikit-learn, Keras, Hugging Face Transformers, OpenGL, Neo4j and Docker, among other tools. Results come from executed scripts and notebooks and are given with a baseline or an exact solution when one exists. Two of the seven projects were developed by teams.

## Overview

| Project | Subject | Technologies | Main result |
| --- | --- | --- | --- |
| [Natural Language and Speech Processing](natural-language-processing/) | Speech and Language Processing | PyTorch, Transformers, spaCy, FAISS, Ollama, Whisper | LSTM sentiment classifier: validation accuracy 0.735 and macro F1 0.615; majority class: 0.656 and 0.264 |
| [Advanced Machine Learning](advanced-machine-learning/) | Advanced Machine Learning | PyTorch, ONNX, NumPy, scikit-learn, Keras, Gymnasium | Fashion-MNIST network: test accuracy 0.9255; chance: 0.10 |
| [Retail Customer Analytics](machine-learning/retail-customer-analytics/) (team of four) | Machine Learning | pandas, scikit-learn, HDBSCAN | Campaign response: test ROC-AUC 0.953 and average precision 0.606; baselines: 0.500 and 0.091 |
| [Snake 3D: Vóxel Planetario](computer-graphics/snake-3d/) (team of five) | Computer Graphics | Pygame, PyOpenGL | Playable game on the six faces of a 15 × 15 × 15 voxel cube, with four cameras |
| [Galicia Route Planner](discrete-mathematics/galicia-route-planner/) | Discrete Mathematics | Neo4j, NetworkX, Streamlit, Pyvis | Web application that recalculates the fastest route when stations have delays |
| [Train Route Optimizer](data-structures/train-route-optimizer/) | Data Structures | C++11, standard library | All simple routes and the fastest one between any two of 14 stations |
| [Dockerised Online Store](devops/docker-online-store/) | DevOps | Python standard library, Docker | Container that runs as a non-root user; orders are validated before the stock changes |

**Contents:** [Projects](#projects) · [Repository structure](#repository-structure) · [Getting started](#getting-started) · [Limitations](#limitations) · [Authorship](#authorship) · [Licence](#licence) · [Related projects](#related-projects)

## Projects

### 1. Natural Language and Speech Processing

Sixteen notebooks in eight labs, from string handling to language models and speech translation. The main experiment assigns financial tweets to three classes (Bearish, Bullish and Neutral) with an LSTM classifier written in PyTorch and trained on 9,543 tweets.

<p align="center">
  <img src="natural-language-processing/rnn-lstm/figures/lstm-validation-results.png" width="760" alt="Confusion matrix and F1 score per class of the LSTM sentiment classifier on 2,388 validation tweets: 0.409 for Bearish, 0.570 for Bullish and 0.867 for Neutral">
</p>
<p align="center"><em>LSTM sentiment classifier on the 2,388 validation tweets. The two minority classes, Bearish and Bullish, have the lowest F1 scores.</em></p>

| Lab | Problem | Method and frameworks | Result |
| --- | --- | --- | --- |
| [Foundations](natural-language-processing/foundations/) | Text and table handling in Python | String algorithms, dictionaries, file processing; pandas | 60 of 80 proposed exercises solved |
| [Tokenization](natural-language-processing/tokenization/) | Division of text into sentences, words and subwords | Regular expressions, spaCy, byte-pair encoding written in Python | On a text of 3 sentences, the regular expression finds 2 and spaCy finds 3 |
| [Language models](natural-language-processing/language-models/) | Probability of word sequences | Bigram model with add-one smoothing; Python standard library | Perplexity 4.69 on one sentence; uniform model: 9 |
| [Text classification](natural-language-processing/text-classification/) | Classification of short texts and an integrated text pipeline | TF-IDF, Naive Bayes, logistic regression; scikit-learn, NLTK | 1 of 2 test sentences correct for both classifiers, equal to a constant prediction |
| [Embeddings](natural-language-processing/embeddings/) | Dense word representations | GloVe analogies, Word2Vec, skip-gram; Gensim, PyTorch | *king - man + woman* returns *queen*; *paris - france + spain* does not return *madrid* |
| [RNN and LSTM](natural-language-processing/rnn-lstm/) | Sentiment of financial tweets | Embedding layer and LSTM; PyTorch | Validation accuracy 0.7353 and macro F1 0.6152; majority class: 0.6558 and 0.2640 |
| [LLMs and RAG](natural-language-processing/llms-and-rag/) | Use of local language models and answers based on retrieved text | TF-IDF retrieval, BERT, FAISS; Ollama, LM Studio, Transformers | Relevant passage in the top 2 for 8 of 8 answerable questions; 12 of 12 sentences classified correctly |
| [Speech](natural-language-processing/speech/) | Recognition, synthesis and English-to-Spanish translation of speech | Whisper, MarianMT, VITS, Tacotron 2; Coqui TTS, gTTS | Chain from English audio to 45.4 s of Spanish speech; translation quality not measured |

Full description: [natural-language-processing](natural-language-processing/).

### 2. Advanced Machine Learning

Eleven practices on supervised classification, metaheuristic optimisation, reinforcement learning and recurrent networks. The metaheuristics are written in Python and NumPy without optimisation libraries. A separate [evaluation script](advanced-machine-learning/evaluation/) repeats five of the optimisation practices with fixed random seeds and compares them with exact or classical solutions.

<p align="center">
  <img src="advanced-machine-learning/evaluation/figures/aco_sgb128_convergence.png" width="720" alt="Line chart of the best SGB128 tour found by the ant colony, which reaches 21,752 at iteration 101, below nearest neighbour at 24,993 and above nearest neighbour with 2-opt at 21,111">
</p>
<p align="center"><em>Ant colony optimisation on a travelling salesman instance of 128 cities, compared with two classical heuristics.</em></p>

| Practice | Problem | Method and frameworks | Result | Baseline or optimum |
| --- | --- | --- | --- | --- |
| [Fashion-MNIST CNN](advanced-machine-learning/cnn-fashion-mnist/) | Classification of 10 garment classes | Convolutional network exported to ONNX; PyTorch, ONNX Runtime | Test accuracy 0.9255 | 0.10, chance |
| [Classical classification](advanced-machine-learning/classical-classification/) | Iris and WDBC datasets | Six model families; scikit-learn | SVM: test macro F1 0.967 on Iris; test accuracy 0.982 and F1 0.976 on WDBC | Majority class: accuracy 0.333 and 0.632 |
| [Genetic perceptron](advanced-machine-learning/evolutionary-algorithms-ppo/) | Weights of a linear classifier on WDBC | Genetic algorithm; NumPy | Test accuracy 0.965 | 0.977, perceptron learning rule |
| [PPO on CartPole](advanced-machine-learning/evolutionary-algorithms-ppo/ppo-cartpole/) | Balance of a pole on a cart | PPO implementation of Stable-Baselines3 | Mean training return 500 | 500, maximum |
| [Ant colony](advanced-machine-learning/tsp-ant-colony/) | Travelling salesman, 11 and 128 cities | Ant colony optimisation; NumPy | Tours of 136 and 21,752 | 133, exact optimum; 21,111, nearest neighbour with 2-opt |
| [Genetic algorithm](advanced-machine-learning/ga-traveling-salesman/) | Travelling salesman, 20 cities | Permutation encoding and order crossover; Python | Mean tour of 950.2 in 30 runs | 871.1, exact optimum |
| [Particle swarm topologies](advanced-machine-learning/particle-swarm-optimization/) | Minimum of the Rastrigin and Rosenbrock functions | Three neighbourhood topologies; NumPy | Von Neumann grid reaches the Rastrigin minimum in 193 of 200 runs | 145 of 200, global-best swarm |
| [Binary particle swarm](advanced-machine-learning/pso-combinatorial-optimization/) | Knapsack of 15 items | Particle swarm with a sigmoid transfer function; NumPy | Optimum in 95 of 100 runs | 278, exact optimum |
| [Local search](advanced-machine-learning/optimization-rl-sequences/) (team of two) | Weights of a perceptron on synthetic data | Hill climbing and steepest ascent; NumPy, scikit-learn | Perfect training score in 69 and 55 of 100 runs | Not applicable |
| [Reinforcement learning](advanced-machine-learning/optimization-rl-sequences/reinforcement-learning/) | FrozenLake, Taxi and Breakout | Q-learning and DQN, adapted from published course material; Gymnasium, Keras | Mean return 1.00 on FrozenLake and about 7.5 on Taxi; DQN limited to ten episodes, without a performance result | 1.00, maximum on FrozenLake |
| [Sequence modelling](advanced-machine-learning/optimization-rl-sequences/sequence-modeling/) | Next-word generation | SimpleRNN, LSTM and GRU; Keras, TensorFlow | Qualitative comparison on eight sentences | Not applicable |

Full description: [advanced-machine-learning](advanced-machine-learning/).

### 3. Retail Customer Analytics

<p align="center">
  <img src="machine-learning/retail-customer-analytics/images/modelos_distribucion_variables_claves_por_cluster.png" width="720" alt="Six box plots comparing the two K-Means clusters: cluster 0 has higher income, spending and number of purchases, while age and recency overlap">
</p>
<p align="center"><em>Age, income, total spending, recency, purchases and web visits in the two customer segments. Labels are in Spanish.</em></p>

- **Problem:** predict which customers of a supermarket chain respond to a marketing campaign, divide the customers into segments and estimate their total spending, from 1,989 records.
- **Method:** preprocessing in scikit-learn pipelines fitted on the 1,508 customers enrolled before 2014, and evaluation on the 474 enrolled in 2014. A weighted logistic regression predicts the response, gradient boosting estimates the spending, and K-Means on principal components forms the segments, compared with DBSCAN and HDBSCAN.
- **Technologies:** Python, pandas, scikit-learn, HDBSCAN, Yellowbrick, SciPy, Matplotlib, Seaborn and Jupyter.
- **Result:** the classifier selects 14.8% of the test customers and finds 81% of the responses (ROC-AUC 0.953, average precision 0.606 against 0.091 for the base rate). Its accuracy, 0.909, equals that of the majority class. The spending model reaches a test R² of 0.893 and a mean absolute error of 95.41, against 517.13 for the training mean and 456.55 for the training median. The two segments overlap (silhouette 0.263).

Full description: [machine-learning/retail-customer-analytics](machine-learning/retail-customer-analytics/). Developed by a team of four students.

### 4. Snake 3D: Vóxel Planetario

<p align="center">
  <img src="computer-graphics/snake-3d/docs/images/camera-modes.png" width="680" alt="The same game position seen from the diagonal, front, follow and first-person cameras, with a green snake and a red food cube on a translucent voxel cube">
</p>
<p align="center"><em>The same game position in the four camera modes. A <a href="computer-graphics/snake-3d/FasesCompletadas/Hasta_Fase10.gif">recording of the game</a> (12.8 MB) is also available.</em></p>

- **Problem:** extend the game of Snake to three dimensions, so that the snake moves over the six faces of a voxel cube and the active face always remains in front of the player.
- **Method:** the game logic operates on the front face only. When the head crosses an edge, the coordinates of the snake and the food are rotated 90° and the cube turns with an interpolated animation. The board is compiled into an OpenGL display list and drawn with alpha blending after the opaque objects.
- **Technologies:** Python, Pygame and PyOpenGL, with the fixed-function pipeline of OpenGL.
- **Result:** a playable game with a menu, score, growth, self-collision, visual feedback and four camera modes.

Full description: [computer-graphics/snake-3d](computer-graphics/snake-3d/). Developed by a team of five students.

### 5. Galicia Route Planner

<p align="center">
  <img src="discrete-mathematics/galicia-route-planner/docs/images/route-graph.png" width="720" alt="Streamlit application with the station graph: the route from A Coruña to Vigo goes through A Estrada and Forcarei because Padrón has a delay of 20 minutes">
</p>
<p align="center"><em>Route from A Coruña to Vigo with a simulated delay of 20 minutes at Padrón. The interface is in Spanish.</em></p>

- **Problem:** find the fastest railway route between two stations and update it when some stations have delays.
- **Method:** a network of 14 stations and 15 two-way connections is stored as a graph in Neo4j. Dijkstra's algorithm, from NetworkX, runs on the original graph and on a copy in which the delays are added to the travel times; the application then compares both routes.
- **Technologies:** Python, Streamlit, Neo4j, NetworkX and Pyvis.
- **Result:** the fastest route from A Coruña to Vigo takes 102 minutes. With a delay of 20 minutes at Padrón, the application proposes an alternative of 119 minutes that avoids that station; the original route would take 122.

Full description: [discrete-mathematics/galicia-route-planner](discrete-mathematics/galicia-route-planner/).

### 6. Train Route Optimizer

<p align="center">
  <img src="data-structures/train-route-optimizer/images/RED-Trains.jpg" width="640" alt="Map of a railway network with 14 stations of Galicia, three lines and the travel time in minutes on each connection">
</p>
<p align="center"><em>Railway network used by the program. Travel times are in minutes and belong to the exercise, not to real timetables.</em></p>

- **Problem:** list every route between two stations of a simplified railway network and determine the fastest one.
- **Method:** a weighted undirected graph stored as an adjacency list. A depth-first search with backtracking lists all simple paths, and Dijkstra's algorithm and a queue-based variant of Bellman-Ford compute the minimum travel time.
- **Technologies:** C++11 and its standard library.
- **Result:** both minimum-path methods return the same route. From A Coruña to Vigo the program lists three routes, of 80, 87 and 139 minutes, and selects the first.

Full description: [data-structures/train-route-optimizer](data-structures/train-route-optimizer/). The Galicia Route Planner uses the same stations with different travel times.

### 7. Dockerised Online Store

```mermaid
flowchart LR
    subgraph image["Docker image: python:3.12-slim, user appuser"]
        direction LR
        main["main.py<br/>simulation"] --> service["TiendaService<br/>users, inventory, orders"]
        service --> check{"Order valid?"}
        check -->|yes| accepted["Order recorded,<br/>stock updated"]
        check -->|no| rejected["Order rejected,<br/>stock unchanged"]
    end
```

- **Problem:** package a small object-oriented application as a container image that does not run as root.
- **Method:** a domain model of users, products and orders with a service layer. An order is rejected if a product does not exist, a quantity is not positive or the stock is insufficient, and the stock changes only after all lines have been validated. The image installs the dependencies before copying the code and runs with a dedicated user.
- **Technologies:** Python standard library and Docker.
- **Result:** the container registers the users, processes three orders with totals of 1,039.97, 1,278.95 and 1,109.88, and prints the updated stock and the order history.

Full description: [devops/docker-online-store](devops/docker-online-store/).

## Repository structure

Projects are grouped by subject. Each one is independent and has its own README, dependencies and instructions. The history of the original repositories is preserved.

```text
intelligent-systems-coursework/
├── natural-language-processing/      Eight labs, one folder per lab
├── advanced-machine-learning/        One folder per practice, and evaluation/
├── machine-learning/
│   └── retail-customer-analytics/    Notebooks, scripts and report
├── computer-graphics/
│   └── snake-3d/                     Game and report
├── discrete-mathematics/
│   └── galicia-route-planner/        Web application and graph data
├── data-structures/
│   └── train-route-optimizer/        C++ program
├── devops/
│   └── docker-online-store/          Python application and Dockerfile
└── LICENSE
```

The READMEs are in English. Some notebooks, interfaces and code comments are in Spanish, as are the project reports in the `docs/` folders (`report.es.md`), with later corrections noted in each file.

## Getting started

```bash
git clone https://github.com/alanslzrr/intelligent-systems-coursework.git
cd intelligent-systems-coursework
```

There is no common environment. The dependencies differ and in some cases are incompatible, so each project must be installed in its own virtual environment. The following commands run from the folder of the project after the installation described in its README.

| Project | Requirements | Command |
| --- | --- | --- |
| [Natural Language and Speech Processing](natural-language-processing/README.md#getting-started) | Python 3.12; Ollama and FFmpeg for the last two labs | `jupyter notebook` |
| [Advanced Machine Learning](advanced-machine-learning/README.md#getting-started) | Python 3.12 | `python evaluation/evaluate_optimisers.py` |
| [Retail Customer Analytics](machine-learning/retail-customer-analytics/README.md#getting-started) | Python 3.12 | `jupyter notebook proyecto_00_eda.ipynb` |
| [Snake 3D](computer-graphics/snake-3d/README.md#getting-started) | Python 3.12, OpenGL 2.1 compatibility | `python main.py` |
| [Galicia Route Planner](discrete-mathematics/galicia-route-planner/README.md#getting-started) | Python 3.12, Docker for Neo4j | `streamlit run app.py` |
| [Train Route Optimizer](data-structures/train-route-optimizer/README.md#getting-started) | C++11 compiler | `./route_optimizer` |
| [Dockerised Online Store](devops/docker-online-store/README.md#getting-started) | Docker, or Python 3.12 | `docker run --rm docker-online-store` |

The online store has no external dependencies and can be run directly from the root of the repository:

```bash
python3 devops/docker-online-store/Tienda_Online/main.py
```

## Limitations

- The projects are academic exercises. Several labs use toy corpora or small synthetic data, and their results verify the implementations without estimating general performance.
- The LSTM classifier has a validation split but no separate test split.
- Some notebooks depend on local model servers, external services or files that are not distributed. The README of each project states which ones.
- The railway travel times do not represent real timetables, and the store data and several text corpora are fictitious.

## Authorship

The projects are the work of Alan Salazar (Alan Ariel Salazar in the reports), except for the following team projects:

| Work | Team size | Credits |
| --- | ---: | --- |
| [Snake 3D: Vóxel Planetario](computer-graphics/snake-3d/README.md#context-and-authorship) | 5 | Names in the README of the project |
| [Retail Customer Analytics](machine-learning/retail-customer-analytics/README.md#context-and-authorship) | 4 | Alan Ariel Salazar and three other students |
| [`hill_climbing.py`](advanced-machine-learning/optimization-rl-sequences/hill_climbing.py), local search practice | 2 | Alan Salazar and Yago Ramos Sánchez |

Exercise statements and some code templates were supplied by the courses. The reinforcement learning practice adapts Unit 2 of the [Hugging Face Deep Reinforcement Learning Course](https://github.com/huggingface/deep-rl-class) and the Keras example [Deep Q-Learning for Atari Breakout](https://keras.io/examples/rl/deep_q_network_breakout/), and the PPO practice uses [Stable-Baselines3](https://github.com/DLR-RM/stable-baselines3). Datasets, pre-trained models and other sources are credited in the README of each project.

## Licence

The [MIT License](LICENSE) applies only to the code written by Alan Salazar as sole author. It does not cover:

- the team projects listed above, whose reuse requires the agreement of all their authors;
- datasets, book texts, audio, transcripts and pre-trained models;
- course statements, templates and assignment briefs;
- third-party notebooks and the material adapted from them, which keep their own licences.

## Related projects

Larger projects are kept in separate repositories, where their authorship and results are described.

| Repository | Description |
| --- | --- |
| [llm-inference-twin](https://github.com/alanslzrr/llm-inference-twin) | Digital twin of a local language model inference service that predicts its response time under two engine configurations |
| [digital-twin-conversational-mobility](https://github.com/alanslzrr/digital-twin-conversational-mobility) | Conversational assistant for mobility in Madrid, with official operator data and OpenTripPlanner routes |
| [hsl-digital-twin](https://github.com/alanslzrr/hsl-digital-twin) | Digital twin of Helsinki tram line 4, with live tracking, fleet simulation and arrival-time prediction |
| [quantum-safe-crypto-banking](https://github.com/alanslzrr/quantum-safe-crypto-banking) | Staged migration of a reference bank, based on Apache Fineract, to post-quantum cryptography |
| [financial-intelligence-lab](https://github.com/alanslzrr/financial-intelligence-lab) | Combination of sentiment and prediction signals with portfolio optimisation, in notebooks and a FastAPI application |
| [finqa-rag-chatbot](https://github.com/alanslzrr/finqa-rag-chatbot) | Question answering over annual report pages with hybrid retrieval and a local language model |
| [niryo-poker-vision](https://github.com/alanslzrr/niryo-poker-vision) | Classification and sorting of poker dice with computer vision and a Niryo Ned2 robot arm |
| [create3-potential-field-navigation](https://github.com/alanslzrr/create3-potential-field-navigation) | Indoor navigation of an iRobot Create 3 with potential fields, topological planning and voice control |
