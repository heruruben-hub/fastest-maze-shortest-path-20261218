"""Shortest path through grid mazes, fastest-first.

Reads the single input file in the input directory (MAKEFUN_INPUT_DIR or
/input), which holds one or more mazes separated by a blank line, and writes
one answer per maze to the matching file in the output directory
(MAKEFUN_OUTPUT_DIR or /output): the number of 4-directional moves on a
shortest S-to-E path, or -1 when E is unreachable.

Method: bidirectional breadth-first search, one whole level at a time,
always expanding the smaller frontier.  Each maze is copied into a flat
list of byte values padded with a one-cell wall border, so neighbour
offsets are just +-1 and +-width with no bounds checks and no wrap-around.
(A list indexes a little faster than a bytearray here; the padding and
in-place marks matter more.)  Visited
cells are marked in place (1 for the S side, 2 for the E side); open
cells keep their '.' byte and walls '#'.  When an expansion steps onto a
cell the other side has marked, that cell must sit in the other side's
current frontier (an already-expanded cell would have all its open
neighbours marked by its own side), so the answer is the sum of the two
frontier depths plus the connecting step.
"""

import os


def solve(block):
    """Answer for one maze given as bytes of LF-joined rows."""
    lines = block.split(b"\n")
    if not lines[-1]:
        lines.pop()
    cols = len(lines[0])
    rows = len(lines)
    width = cols + 2
    grid = [35] * (width * (rows + 2))  # 35 is '#'
    offset = width + 1
    for line in lines:
        grid[offset:offset + cols] = line
        offset += width

    stride = cols + 1  # row length in block, newline included
    at = block.find(83)  # 'S'
    start = (at // stride + 1) * width + at % stride + 1
    at = block.find(69)  # 'E'
    goal = (at // stride + 1) * width + at % stride + 1

    grid[start] = 1
    grid[goal] = 2
    front_a = [start]
    front_b = [goal]
    depth_a = 0
    depth_b = 0
    mark_a = 1
    mark_b = 2
    w = width

    while front_a and front_b:
        if len(front_a) > len(front_b):
            front_a, front_b = front_b, front_a
            depth_a, depth_b = depth_b, depth_a
            mark_a, mark_b = mark_b, mark_a
        nxt = []
        append = nxt.append
        g = grid
        mine = mark_a
        other = mark_b
        for pos in front_a:
            nb = pos - 1
            cell = g[nb]
            if cell == 46:  # '.'
                g[nb] = mine
                append(nb)
            elif cell == other:
                return depth_a + depth_b + 1
            nb = pos + 1
            cell = g[nb]
            if cell == 46:
                g[nb] = mine
                append(nb)
            elif cell == other:
                return depth_a + depth_b + 1
            nb = pos - w
            cell = g[nb]
            if cell == 46:
                g[nb] = mine
                append(nb)
            elif cell == other:
                return depth_a + depth_b + 1
            nb = pos + w
            cell = g[nb]
            if cell == 46:
                g[nb] = mine
                append(nb)
            elif cell == other:
                return depth_a + depth_b + 1
        front_a = nxt
        depth_a += 1
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = [str(solve(block)) for block in data.split(b"\n\n")]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
