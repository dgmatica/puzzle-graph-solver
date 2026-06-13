from heapq import nlargest
from time import perf_counter


def solve_beam_search(graph, beam_width=4500, progress=True):
    start_time = perf_counter()
    beam = build_initial_states(graph)
    best_state = max(beam, key=state_rank)
    step = 0

    while beam:
        step += 1
        candidates = {}

        for state in beam:
            add_extensions(graph, state, candidates, "right")
            add_extensions(graph, state, candidates, "left")

        if not candidates:
            break

        candidate_values = list(candidates.values())
        beam = nlargest(beam_width, candidate_values, key=lambda state: state["score"])
        step_best = max(beam, key=state_rank)

        if state_rank(step_best) > state_rank(best_state):
            best_state = step_best

        if progress:
            print(
                f"Beam step {step}: beam size {len(beam)}, "
                f"candidates {len(candidate_values)}, "
                f"best fragments {best_state['used_count']}, "
                f"best length {best_state['digit_length']}"
            )

    if progress:
        print(
            f"Beam finished: best fragments {best_state['used_count']}, "
            f"best length {best_state['digit_length']}"
        )

    return {
        "algorithm_name": "Beam Search",
        "chain": reconstruct_chain(best_state),
        "elapsed_seconds": perf_counter() - start_time,
    }


def build_initial_states(graph):
    states = []
    codes = graph["codes"]
    left_vertices = graph["left_vertices"]
    right_vertices = graph["right_vertices"]

    for fragment_id, code in enumerate(codes):
        bit = 1 << fragment_id
        left = left_vertices[fragment_id]
        right = right_vertices[fragment_id]

        states.append({
            "left": left,
            "right": right,
            "used_mask": bit,
            "used_count": 1,
            "score": score_state(graph, left, right, bit, 1),
            "parent": None,
            "fragment_id": fragment_id,
            "side": "start",
            "digit_length": len(code),
        })

    return states


def add_extensions(graph, state, candidates, side):
    codes = graph["codes"]
    left_vertices = graph["left_vertices"]
    right_vertices = graph["right_vertices"]
    edges_by_left_mask = graph["edges_by_left_mask"]
    edges_by_right_mask = graph["edges_by_right_mask"]

    if side == "right":
        available_mask = edges_by_left_mask[state["right"]] & ~state["used_mask"]
    else:
        available_mask = edges_by_right_mask[state["left"]] & ~state["used_mask"]

    while available_mask:
        bit = available_mask & -available_mask
        fragment_id = bit.bit_length() - 1
        used_mask = state["used_mask"] | bit

        if side == "right":
            left = state["left"]
            right = right_vertices[fragment_id]
        else:
            left = left_vertices[fragment_id]
            right = state["right"]

        used_count = state["used_count"] + 1
        candidate = {
            "left": left,
            "right": right,
            "used_mask": used_mask,
            "used_count": used_count,
            "score": score_state(graph, left, right, used_mask, used_count),
            "parent": state,
            "fragment_id": fragment_id,
            "side": side,
            "digit_length": state["digit_length"] + len(codes[fragment_id]) - 2,
        }

        key = (candidate["left"], candidate["right"], candidate["used_mask"])
        old_candidate = candidates.get(key)

        if old_candidate is None or state_rank(candidate) > state_rank(old_candidate):
            candidates[key] = candidate

        available_mask ^= bit


def score_state(graph, left, right, used_mask, used_count):
    available_right_mask = graph["edges_by_left_mask"][right] & ~used_mask
    available_left_mask = graph["edges_by_right_mask"][left] & ~used_mask
    available_moves = available_right_mask.bit_count() + available_left_mask.bit_count()
    return used_count * 1000 + available_moves


def state_rank(state):
    return state["used_count"], state["digit_length"], state["score"]


def reconstruct_chain(state):
    additions = []
    current = state

    while current is not None:
        additions.append((current["side"], current["fragment_id"]))
        current = current["parent"]

    additions.reverse()
    chain = [additions[0][1]]

    for side, fragment_id in additions[1:]:
        if side == "right":
            chain.append(fragment_id)
        else:
            chain.insert(0, fragment_id)

    return chain
