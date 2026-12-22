# Olin Data Structures & Algorithms 2026

Coursework for [olindsa2026](https://olindsa2026.github.io). One repo for the
whole course; each assignment is its own folder.

Language: Python with type hints (`mypy --strict`).

| Folder | Assignment | Notes |
|---|---|---|
| [`assignment_01/`](assignment_01/) | Assignment 1: Hello World + Getting to Know You | Spot Micro servo-code port, meeting-conflict scheduler |
| [`assignment_02/`](assignment_02/) | Assignment 2: Linked Data Structures | Doubly linked list, Stack and Queue built on it, stack-reversal practice problem |
| [`assignment_03/`](assignment_03/) | Assignment 3: Graph Searching and Shortest Paths | Weighted digraph, min priority queue on a hand-written heap, Dijkstra, Euler 81/83 and maze solver |
| [`assignment_04/`](assignment_04/) | Assignment 4: Sorting Algorithms | Insertion/merge/quick/heap sort, real benchmark data + plot, AlphaDev writeup, master theorem worksheet |
| [`assignment_05/`](assignment_05/) | Assignment 5: Divide and Conquer and Dynamic Programming | Strassen's algorithm (with hybrid threshold analysis), Smith-Waterman sequence alignment on real genome data |
| [`assignment_06/`](assignment_06/) | Assignment 6: Deep Dive | Policy iteration vs. value iteration on a stochastic gridworld MDP, hand-verified correctness, real benchmark data, and a writeup connecting both back to PPO (used on the SpotMicro/G1 Isaac Lab projects) |
| [`assignment_07/`](assignment_07/) | Assignment 7: Associative Arrays and Applications | Hash table (separate chaining, division method, prime-sized rehashing) backing an LZ78 compressor (encoder + decoder, real variable-width bitstream), with real compression ratios across prose, repetitive text, and random data |
| [`assignment_08/`](assignment_08/) | Assignment 8: K-D Trees and Nearest Neighbor Search | K-D tree (quickselect median finding) vs. brute force, hand-verified and cross-checked for correctness, real benchmark data across dimension and training size, and a writeup on where the tree wins vs. where it doesn't |
| [`assignment_09/`](assignment_09/) | Assignment 9: Final Project | Hash function and bin-count comparison, extending Assignment 7's hash table. Three hash functions and two capacity strategies, benchmarked across three key types |

Each folder is self-contained: its own `pyproject.toml`, `Makefile`, and
`.venv`. From inside an assignment folder:

```bash
make venv    # one-time
make check   # pytest + mypy
```
