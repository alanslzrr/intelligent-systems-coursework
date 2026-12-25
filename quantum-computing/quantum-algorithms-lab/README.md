# Quantum Algorithms Lab

Quantum computing is usually explained with circuits that are taken on trust. This project comes from the need to check them: every algorithm, noise model and protocol is executed and compared with the formula that predicts its result, or with its noiseless version when there is no formula, so the advantage of a quantum method, and its limits, can be measured instead of assumed.

It covers three algorithms (Deutsch–Jozsa, Grover and the period finding of Shor), three noise models, programs with classical control such as teleportation, and a key exchange with ML-KEM-768, the standard designed to resist the attack that Shor makes possible.

![Grover follows the predicted rotation and loses the solution if it iterates too much; the phase estimation of Shor has its peaks at the multiples of one over the period, for 15 and for 21](figures/algorithms.png)

## Results

| Experiment | Measured | Reference |
| --- | --- | --- |
| Deutsch–Jozsa, 6 functions of 3 bits | Constant or balanced in 1 query, always right | A classical method needs up to 5 |
| Grover, one solution in 8 items | 94.5 % after 2 iterations, 33.0 % after 3 | sin²((2k + 1)θ), equal to six decimals |
| Grover, three solutions in 8 items | 84.4 % after 1 iteration, 2.3 % after 2 | Same formula |
| Shor, N = 15 with a = 7 | Period 4, factors 3 and 5, 12 qubits | 75 % of the readings are useful |
| Shor, N = 21 with a = 2 | Period 6, factors 3 and 7, 15 qubits | 82 % of the readings are useful |
| Teleportation of a qubit | 0 errors in 10,000 runs | 0 |
| Fair coin from a qubit with 20 % of ones | 50.0 % of ones, 3.17 rounds | 50 %, 3.125 rounds |
| Quantum roulette, bet on red | 49.0 % of wins; 0 % with a cheating croupier | 48.6 % |

The noise experiments run on the Quantum Virtual Machine of Rigetti with 10,000 shots per point:

![Amplitude damping and depolarising noise on top of their theoretical curves, and the readings of a Bell pair with and without decoherence](figures/noise.png)

Without noise, the two qubits of a Bell pair always agree. With the default decoherence model of pyQuil, about 10 % of the readings disagree.

### Key exchange under attack

Alice and Bob agree on a key with ML-KEM-768 and protect the message with AES-256-GCM. An attacker in the middle changes one bit:

| Bit changed in | Size | Outcome |
| --- | ---: | --- |
| Nothing | | Bob reads the message |
| Public key | 1,184 bytes | Rejected |
| Capsule with the secret | 1,088 bytes | Rejected: ML-KEM returns a different secret, without an error |
| Encrypted message | 51 bytes | Rejected by the authentication tag |

A complete migration of a bank to this kind of cryptography is in [quantum-safe-crypto-banking](https://github.com/alanslzrr/quantum-safe-crypto-banking).

## Method

- **Deutsch–Jozsa.** The oracle is built from the truth table of the function. The probability of reading all zeros is 1 if the function is constant and 0 if it is balanced.
- **Grover.** Each iteration rotates the state by the same angle. The recommended number, `π/4 · √(N/M)`, is where the rotation is closest to the solution.
- **Shor.** Phase estimation over the multiplication by `a` modulo `N`, written as a permutation. Continued fractions turn each reading into a candidate period, which is verified before looking for the factors.
- **Noise.** Kraus operators on the identity gate for damping and depolarising, and decoherence on the native gates of the processor for the Bell pair.
- **Classical control.** Teleportation corrects the last qubit with `if_then`. The coin is a Von Neumann extractor that repeats with `while_do` until two readings differ.
- **Roulette.** Six qubits in superposition draw a number and the values above 36 are discarded. The croupier who cheats reads one bet and flips the fewest qubits that make it lose.

## Repository structure

```text
quantum-algorithms-lab/
├── lab/
│   ├── algorithms.py      Deutsch–Jozsa, Grover and Shor, in PennyLane
│   ├── noise.py           Noise models, in pyQuil
│   ├── control_flow.py    Teleportation and fair coin, in pyQuil
│   ├── roulette.py        Fair and rigged roulette
│   └── key_exchange.py    ML-KEM-768 with an attacker
├── run.py                 Runs everything and draws the figures
├── tests/                 58 tests
├── results/summary.json   Every measurement
├── docker-compose.yml     Quantum Virtual Machine
└── requirements.txt       Pinned dependencies
```

## Getting started

Requirements: Python 3.12, and Docker for the virtual machine.

```bash
cd quantum-computing/quantum-algorithms-lab
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
docker compose up -d
python run.py
python -m pytest
```

Without Docker, `python run.py --no-qvm` runs the algorithms, the roulette and the key exchange, and the tests of the virtual machine are skipped.

## Limitations

- Everything is simulated. A classical computer can only do it for a few qubits, which is precisely why the numbers are small: 15 and 21 are factored to show the mechanism, not a practical attack.
- The multiplication of Shor is a matrix built by a classical program. A real quantum computer needs it broken down into gates.
- ML-KEM does not say who sent the public key. A real protocol signs it to stop an attacker from replacing it with a valid key of their own.
- kyber-py is a teaching implementation and is not protected against timing attacks.

## Context and authorship

Academic project by Alan Salazar, autumn 2026.

## Licence

The code is distributed under the [MIT License](../../LICENSE) of the repository.
