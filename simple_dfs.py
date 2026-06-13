import sys
from time import perf_counter


def solve_simple_dfs(graph, progress=True):
    start_time = perf_counter()
    codes = graph["codes"]
    fragment_count = len(codes)
    sys.setrecursionlimit(max(sys.getrecursionlimit(), fragment_count + 100))

    adjacency = build_fragment_adjacency(graph)
    best_path = []
    path = []
    visited = [False] * fragment_count
    visited_states = 0

    if progress:
        print("Simple DFS / brute-force backtracking. Slow, but easy to follow.")

    def dfs(fragment_id):
        nonlocal best_path
        nonlocal visited_states

        visited_states += 1

        if len(path) > len(best_path):
            best_path = path.copy()

        for next_id in adjacency[fragment_id]:
            if visited[next_id]:
                continue

            visited[next_id] = True
            path.append(next_id)
            dfs(next_id)
            path.pop()
            visited[next_id] = False

    for start_id in range(fragment_count):
        if progress:
            elapsed = perf_counter() - start_time
            print(
                f"DFS start {start_id + 1}/{fragment_count}, "
                f"visited states {visited_states}, "
                f"best fragments {len(best_path)}, "
                f"elapsed {elapsed:.2f}s"
            )

        visited[start_id] = True
        path.append(start_id)
        dfs(start_id)
        path.pop()
        visited[start_id] = False

    return {
        "algorithm_name": "Simple DFS / Backtracking",
        "chain": best_path,
        "elapsed_seconds": perf_counter() - start_time,
    }


def build_fragment_adjacency(graph):
    codes = graph["codes"]
    adjacency = []

    for fragment_id, code in enumerate(codes):
        next_fragments = []
        right_part = code[-2:]

        for next_id, next_code in enumerate(codes):
            if fragment_id != next_id and right_part == next_code[:2]:
                next_fragments.append(next_id)

        adjacency.append(next_fragments)

    return adjacency
