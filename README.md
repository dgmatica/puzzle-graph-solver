# Puzzle Solver Titanoboa

Small Python implementation with three search strategies.

Input is always read from `numbers.txt`. The terminal UI only asks which algorithm to run.

## Run

```bash
python3 main.py
```

Or build and run with Docker:

```bash
docker build -t puzzle-solver-titanoboa . && docker run --rm -it puzzle-solver-titanoboa
```

Docker Desktop / OrbStack should be running before this command.

For algorithms 2 and 3, the program also asks for a beam width.

Press Enter to use the default:

```text
Algorithm 2: 4500
Algorithm 3: 1700
```

Or enter another integer to override it.

## Files

```text
main.py              console entry point
number_generator.py  input loading and graph construction
simple_dfs.py        algorithm 1
beam_search.py       algorithm 2
sota_algorithm.py    algorithm 3
numbers.txt          default input
Dockerfile           minimal Docker runner
.dockerignore        keeps cache/git files out of the image
```

## Intro

This task is computationally hard -- there could be possible algebraic solution, with theoretical O(n) (or close, in other word -- fast) complexity, but I had no luck in finding or creating such formula.
And, as this is in many such computationally heavy problems -- question if there is any good solution at all is open.
So, this problem becomes quickly a problem of optimized algorithm, with certain solutions closely related to Brute-force -- try almost every path to find the best chain.
In this programm you'll have 3 Algorithms -- 1st is pretty straightforward , but slow; 2nd is heuristic but fast and 3rd is complex in code but fast and reliable
Why? The problem was, unexpectedly to me, interesting.
I spent a good amount of my free time in the great exploring journey:
from zero-dimensional or multi-dimensional approach, graph nodes coefficients, Eulerian path, etc.


## Algorithm 1: Simple DFS

This is the direct backtracking Brute-force solution.

It keeps the current chain, tries every valid next fragment, marks it as used, then backtracks when no more moves are possible.

The main advantage is clarity. The code follows the problem almost literally, so it is easy to come-up and understand.

The drawback is speed. It explores a very large search tree and does not discard many branches early. One could say, that there is something more "explod-ish" than exponential growth.

## Algorithm 2: Beam Search -- heuristic, "Good Enough" solution

This is a bounded heuristic search. Something like "radius of the best paths's".
This algorithm sorts nodes by most connections available for each, and prunes those do not fit in BEAD_WIDTH

Instead of keeping every possible partial chain, it keeps only the best `beam_width` states after each expansion step.

Each state is scored mostly by:

- how many fragments it already uses;
- how many possible continuations remain.

This makes it much faster than plain DFS because the number of active states is capped.

The tradeoff is that it is not guaranteed to find the optimal chain. A partial chain that looks weak early can be dropped, even if it would become strong later. However, with default beam width at 4500 this algorithm is very precise.

## Algorithm 3: Dual-Ended Beam Search with Bitmask and State preservation

This is evolution of BEAM search. Built iteratiely, with extensive experementing, LLMs, testing and pushing it's limits.

It differs from algorithm 1 in three important ways:

- it does not recursively explore the full tree;
- it stores used fragments as bits in one integer instead of a list/set-heavy structure;
- it keeps a controlled set of strong states instead of following every branch.

It differs from algorithm 2 in a few practical details:

- it grows chains from both ends, not only by appending to the right;
- states are stored as compact tuples instead of dictionaries;
- available moves are calculated with bit operations;
- candidate states are deduplicated by their open ends and used-fragment mask;
- scoring also considers the balance between possible left and right continuations.

There is also an Euler-trail fast path. If the input graph has the right degree/connectivity shape to use every fragment, the algorithm can build that full trail directly.

In normal cases, the algorithm behaves like a stronger and more optimized beam-style search. It is less straightforward than the first two approaches, but it is designed to give the best practical result quickly on larger inputs.
