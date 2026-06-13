from time import perf_counter

from beam_search import solve_beam_search
from number_generator import build_graph, load_default_fragments
from simple_dfs import solve_simple_dfs
from sota_algorithm import solve_sota_algorithm


DEFAULT_BEAM_WIDTH = 4500
DEFAULT_DUAL_ENDED_BEAM_WIDTH = 1700


def main():
    print("Reading numbers from numbers.txt...")
    codes = load_default_fragments()
    graph = build_graph(codes)

    print(f"Loaded {len(codes)} fragments.")
    print()
    print("Choose algorithm:")
    print("1. Simple DFS - direct brute-force backtracking, slow but certain")
    print("2. Beam Search - heuristic, fast, good enough with a large beam")
    print("3. Dual-Ended Beam Search - progressive two-sided bitmask search, practically reliable")

    choice = ask_algorithm_choice()

    if choice == "2":
        beam_width = ask_beam_width(DEFAULT_BEAM_WIDTH)
    elif choice == "3":
        beam_width = ask_beam_width(DEFAULT_DUAL_ENDED_BEAM_WIDTH)
    else:
        beam_width = DEFAULT_BEAM_WIDTH

    start_time = perf_counter()

    if choice == "1":
        result = solve_simple_dfs(graph)
    elif choice == "2":
        result = solve_beam_search(graph, beam_width=beam_width)
    else:
        result = solve_sota_algorithm(graph, beam_width=beam_width)

    elapsed_seconds = perf_counter() - start_time
    chain = result["chain"]
    result_string = build_result_string(codes, chain)

    print()
    print("Result")
    print(f"Used fragments: {len(chain)}")
    print(f"Result length: {len(result_string)}")
    print(f"Elapsed seconds: {elapsed_seconds:.6f}")
    print(f"Result string: {result_string}")


def ask_algorithm_choice():
    while True:
        choice = input("Algorithm: ").strip()

        if choice in {"1", "2", "3"}:
            return choice

        print("Please enter 1, 2, or 3.")


def ask_beam_width(default_value):
    value = input(f"Beam width [{default_value}]: ").strip()

    if not value:
        return default_value

    return int(value)


def build_result_string(codes, chain):
    if not chain:
        return ""

    result = codes[chain[0]]

    for fragment_id in chain[1:]:
        result += codes[fragment_id][2:]

    return result


if __name__ == "__main__":
    main()
