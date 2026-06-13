from pathlib import Path


NUMBERS_FILE = Path(__file__).with_name("numbers.txt")
VERTEX_COUNT = 100


def load_default_fragments():
    text = NUMBERS_FILE.read_text(encoding="utf-8")
    fragments = text.split()

    if not fragments:
        raise ValueError("numbers.txt is empty")

    for fragment in fragments:
        if not fragment.isdigit() or len(fragment) != 6:
            raise ValueError("numbers.txt must contain only 6-digit numbers")

    return fragments


def build_graph(codes):
    left_vertices = []
    right_vertices = []
    edges_by_left_mask = [0] * VERTEX_COUNT
    edges_by_right_mask = [0] * VERTEX_COUNT

    for index, code in enumerate(codes):
        left = int(code[:2])
        right = int(code[-2:])
        bit = 1 << index

        left_vertices.append(left)
        right_vertices.append(right)
        edges_by_left_mask[left] |= bit
        edges_by_right_mask[right] |= bit

    return {
        "codes": codes,
        "left_vertices": left_vertices,
        "right_vertices": right_vertices,
        "edges_by_left_mask": edges_by_left_mask,
        "edges_by_right_mask": edges_by_right_mask,
        "all_mask": (1 << len(codes)) - 1,
    }
