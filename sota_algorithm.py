from heapq import nlargest
from time import perf_counter


POWER_BEAM_WIDTH = 1500


def solve_sota_algorithm(graph, beam_width=POWER_BEAM_WIDTH, progress=True):
    start_time = perf_counter()

    full_trail = try_build_full_eulerian_trail(graph)

    if full_trail is not None:
        if progress:
            print("Euler fast path: all fragments can be used.")

        return {
            "algorithm_name": "Dual-Ended Beam Search with Bitmask and State preservation",
            "chain": full_trail,
            "elapsed_seconds": perf_counter() - start_time,
        }

    if progress:
        print("Running deterministic power beam search.")
        print("Beam width:", beam_width)

    chain = run_power_beam(graph, beam_width, progress)

    return {
        "algorithm_name": "Dual-Ended Beam Search with Bitmask and State preservation",
        "chain": chain,
        "elapsed_seconds": perf_counter() - start_time,
    }


def run_power_beam(graph, beam_width, progress):
    codes = graph["codes"]
    left_vertices = graph["left_vertices"]
    right_vertices = graph["right_vertices"]
    edges_by_left_mask = graph["edges_by_left_mask"]
    edges_by_right_mask = graph["edges_by_right_mask"]

    parent_nodes = []
    beam = []

    for fragment_id, code in enumerate(codes):
        used_mask = 1 << fragment_id
        left = left_vertices[fragment_id]
        right = right_vertices[fragment_id]
        score = score_state(edges_by_left_mask, edges_by_right_mask, left, right, used_mask, 1)

        parent_nodes.append((-1, fragment_id, "start"))
        beam.append((score, 1, len(code), left, right, used_mask, len(parent_nodes) - 1))

    best_state = max(beam, key=rank_state)
    step = 0

    while beam:
        step += 1
        candidates = {}

        for state in beam:
            score, used_count, digit_length, left, right, used_mask, parent_node = state

            available_right = edges_by_left_mask[right] & ~used_mask
            while available_right:
                bit = available_right & -available_right
                fragment_id = bit.bit_length() - 1
                new_mask = used_mask | bit
                add_candidate(
                    edges_by_left_mask,
                    edges_by_right_mask,
                    candidates,
                    parent_nodes,
                    parent_node,
                    fragment_id,
                    "right",
                    used_count + 1,
                    digit_length + len(codes[fragment_id]) - 2,
                    left,
                    right_vertices[fragment_id],
                    new_mask,
                )
                available_right ^= bit

            available_left = edges_by_right_mask[left] & ~used_mask
            while available_left:
                bit = available_left & -available_left
                fragment_id = bit.bit_length() - 1
                new_mask = used_mask | bit
                add_candidate(
                    edges_by_left_mask,
                    edges_by_right_mask,
                    candidates,
                    parent_nodes,
                    parent_node,
                    fragment_id,
                    "left",
                    used_count + 1,
                    digit_length + len(codes[fragment_id]) - 2,
                    left_vertices[fragment_id],
                    right,
                    new_mask,
                )
                available_left ^= bit

        if not candidates:
            break

        candidate_values = list(candidates.values())
        beam = nlargest(beam_width, candidate_values, key=lambda state: state[0])
        step_best = max(beam, key=rank_state)

        if rank_state(step_best) > rank_state(best_state):
            best_state = step_best

        if progress:
            print(
                f"DEBS step {step}: beam size {len(beam)}, "
                f"candidates {len(candidate_values)}, "
                f"best fragments {best_state[1]}, "
                f"best length {best_state[2]}"
            )

    if progress:
        print(f"DEBS finished: best fragments {best_state[1]}, best length {best_state[2]}")

    return rebuild_chain(parent_nodes, best_state)


def add_candidate(
    edges_by_left_mask,
    edges_by_right_mask,
    candidates,
    parent_nodes,
    parent_node,
    fragment_id,
    side,
    used_count,
    digit_length,
    left,
    right,
    used_mask,
):
    score = score_state(edges_by_left_mask, edges_by_right_mask, left, right, used_mask, used_count)
    key = (left, right, used_mask)
    old_state = candidates.get(key)

    if old_state is None or (used_count, digit_length, score) > rank_state(old_state):
        parent_nodes.append((parent_node, fragment_id, side))
        state = (score, used_count, digit_length, left, right, used_mask, len(parent_nodes) - 1)
        candidates[key] = state


def score_state(edges_by_left_mask, edges_by_right_mask, left, right, used_mask, used_count):
    available_right = (edges_by_left_mask[right] & ~used_mask).bit_count()
    available_left = (edges_by_right_mask[left] & ~used_mask).bit_count()
    balance_penalty = abs(available_right - available_left)

    return used_count * 100000 + (available_right + available_left) * 100 - balance_penalty


def rank_state(state):
    return state[1], state[2], state[0]


def rebuild_chain(parent_nodes, state):
    additions = []
    node = state[6]

    while node != -1:
        parent_node, fragment_id, side = parent_nodes[node]
        additions.append((side, fragment_id))
        node = parent_node

    additions.reverse()
    chain = [additions[0][1]]

    for side, fragment_id in additions[1:]:
        if side == "right":
            chain.append(fragment_id)
        else:
            chain.insert(0, fragment_id)

    return chain


def try_build_full_eulerian_trail(graph):
    left_vertices = graph["left_vertices"]
    right_vertices = graph["right_vertices"]
    edge_count = len(graph["codes"])
    in_degree = [0] * 100
    out_degree = [0] * 100
    active_vertices = set()

    for fragment_id in range(edge_count):
        left = left_vertices[fragment_id]
        right = right_vertices[fragment_id]
        out_degree[left] += 1
        in_degree[right] += 1
        active_vertices.add(left)
        active_vertices.add(right)

    start_candidates = []
    end_candidates = []

    for vertex in active_vertices:
        difference = out_degree[vertex] - in_degree[vertex]

        if difference == 1:
            start_candidates.append(vertex)
        elif difference == -1:
            end_candidates.append(vertex)
        elif difference != 0:
            return None

    has_cycle_shape = len(start_candidates) == 0 and len(end_candidates) == 0
    has_path_shape = len(start_candidates) == 1 and len(end_candidates) == 1

    if not has_cycle_shape and not has_path_shape:
        return None
    if not active_vertices:
        return []
    if not is_weakly_connected(graph, active_vertices):
        return None

    if has_path_shape:
        start_vertex = start_candidates[0]
    else:
        start_vertex = left_vertices[0]

    trail = build_euler_trail_from_vertex(graph, start_vertex)

    if len(trail) != edge_count:
        return None

    return trail


def is_weakly_connected(graph, active_vertices):
    neighbors = []

    for _ in range(100):
        neighbors.append([])

    for fragment_id in range(len(graph["codes"])):
        left = graph["left_vertices"][fragment_id]
        right = graph["right_vertices"][fragment_id]
        neighbors[left].append(right)
        neighbors[right].append(left)

    start_vertex = next(iter(active_vertices))
    seen = {start_vertex}
    stack = [start_vertex]

    while stack:
        vertex = stack.pop()

        for next_vertex in neighbors[vertex]:
            if next_vertex in seen:
                continue

            seen.add(next_vertex)
            stack.append(next_vertex)

    return active_vertices <= seen


def build_euler_trail_from_vertex(graph, start_vertex):
    edges_by_left = []

    for _ in range(100):
        edges_by_left.append([])

    for fragment_id, left in enumerate(graph["left_vertices"]):
        edges_by_left[left].append(fragment_id)

    stack = [(start_vertex, None)]
    reversed_trail = []

    while stack:
        current_vertex, incoming_fragment_id = stack[-1]

        if edges_by_left[current_vertex]:
            fragment_id = edges_by_left[current_vertex].pop()
            next_vertex = graph["right_vertices"][fragment_id]
            stack.append((next_vertex, fragment_id))
            continue

        stack.pop()

        if incoming_fragment_id is not None:
            reversed_trail.append(incoming_fragment_id)

    reversed_trail.reverse()
    return reversed_trail
