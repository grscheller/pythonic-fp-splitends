# Copyright 2026 Geoffrey R. Scheller
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
Maze solving with SplitEnds.

A use case test showing ``SplitEnds`` sharing data. The maze is searched
depth first with backtracking. Each candidate path is a ``SplitEnd`` of
grid cells rooted at the start cell. At a junction the current path is
``split`` once for each untried direction. Every new path shares all the
nodes of the path leading up to the junction, so a split costs O(1) no
matter how long the shared path is. A dead end is abandoned simply by
dropping its ``SplitEnd``.

Random mazes are made with the randomized depth first search, also known
as the "recursive backtracker", algorithm. Such "perfect" mazes have
exactly one path between any two cells, which a breadth first search
independently confirms.

This test case written by Claude AI.

"""

import random
from collections import deque
from collections.abc import Iterator
from itertools import pairwise

from hypothesis import given, settings
from hypothesis import strategies as st

from pythonic_fp.splitends.splitend import SplitEnd as SE
from pythonic_fp.splitends.splitend import _SENode as SENode

type Data = tuple[int, int]


class Maze:
    """
    Grid maze parsed from text.

    - ``#`` is a wall
    - ``.`` is an open cell
    - ``S`` is the start cell
    - ``E`` is the exit cell

    """

    def __init__(self, text: str) -> None:
        rows = [line.strip() for line in text.strip().splitlines()]
        self.open: set[Data] = set()
        for r, row in enumerate(rows):
            for c, ch in enumerate(row):
                if ch == '#':
                    continue
                self.open.add((r, c))
                if ch == 'S':
                    self.start = (r, c)
                elif ch == 'E':
                    self.exit = (r, c)

    def neighbors(self, cell: Data) -> Iterator[Data]:
        r, c = cell
        for nxt in (r - 1, c), (r, c + 1), (r + 1, c), (r, c - 1):
            if nxt in self.open:
                yield nxt


def solve(maze: Maze) -> SE[Data] | None:
    """
    Depth first search for a path from start to exit.

    :returns: Path as a ``SplitEnd`` rooted at the start cell,
              tip at the exit cell, or ``None`` if no path exists.

    """
    stack: list[SE[Data]] = [SE(maze.start)]
    visited = {maze.start}
    while stack:
        path = stack.pop()
        here = path.peak()
        if here == maze.exit:
            return path
        for nxt in maze.neighbors(here):
            if nxt not in visited:
                visited.add(nxt)
                stack.append(path.split(nxt))
    return None


def all_paths(maze: Maze) -> list[SE[Data]]:
    """
    Enumerate every simple path from start to exit.

    No global visited set, a cell is only excluded if
    it is already on the path being extended.

    """
    found: list[SE[Data]] = []
    stack: list[SE[Data]] = [SE(maze.start)]
    while stack:
        path = stack.pop()
        here = path.peak()
        if here == maze.exit:
            found.append(path)
            continue
        on_path = set(path)
        for nxt in maze.neighbors(here):
            if nxt not in on_path:
                stack.append(path.split(nxt))
    return found


def bfs_path(maze: Maze) -> list[Data] | None:
    """Independent shortest path oracle, does not use SplitEnds."""
    came_from: dict[Data, Data | None] = {maze.start: None}
    todo = deque([maze.start])
    while todo:
        here = todo.popleft()
        if here == maze.exit:
            path: list[Data] = []
            cell: Data | None = here
            while cell is not None:
                path.append(cell)
                cell = came_from[cell]
            return path[::-1]
        for nxt in maze.neighbors(here):
            if nxt not in came_from:
                came_from[nxt] = here
                todo.append(nxt)
    return None


def assert_valid_path(maze: Maze, path: SE[Data]) -> None:
    cells = list(reversed(path))  # start to exit
    assert cells[0] == maze.start
    assert cells[-1] == maze.exit
    assert path.root().data() == maze.start
    assert len(set(cells)) == len(cells) == len(path)
    for a, b in pairwise(cells):
        assert b in maze.open
        assert abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1


def nodes_root_first(path: SE[Data]) -> list[SENode[Data]]:
    """The actual node objects making up a path, root first."""
    nodes = [path._end]
    while nodes[-1]:
        nodes.append(nodes[-1].prev())
    return nodes[::-1]


def make_maze(seed: int, height: int, width: int) -> str:
    """Perfect maze from randomized depth first search (recursive backtracker)."""
    rng = random.Random(seed)
    rows, cols = 2 * height + 1, 2 * width + 1
    grid = [['#'] * cols for _ in range(rows)]
    grid[1][1] = '.'
    stack = [(0, 0)]
    seen = {(0, 0)}
    while stack:
        r, c = stack[-1]
        options = [
            (r + dr, c + dc)
            for dr, dc in ((-1, 0), (0, 1), (1, 0), (0, -1))
            if 0 <= r + dr < height
            and 0 <= c + dc < width
            and (r + dr, c + dc) not in seen
        ]
        if not options:
            stack.pop()
            continue
        nr, nc = rng.choice(options)
        grid[r + nr + 1][c + nc + 1] = '.'  # knock out the wall between
        grid[2 * nr + 1][2 * nc + 1] = '.'
        seen.add((nr, nc))
        stack.append((nr, nc))
    grid[1][1] = 'S'
    grid[rows - 2][cols - 2] = 'E'
    return '\n'.join(''.join(row) for row in grid)


ONE_WAY = """
    #########
    #S..#...#
    ###.#.#.#
    #...#.#.#
    #.###.#.#
    #.....#E#
    #########
"""
ONE_WAY_ROUTE = [
    (1, 1), (1, 2), (1, 3), (2, 3), (3, 3), (3, 2), (3, 1), (4, 1),
    (5, 1), (5, 2), (5, 3), (5, 4), (5, 5), (4, 5), (3, 5), (2, 5),
    (1, 5), (1, 6), (1, 7), (2, 7), (3, 7), (4, 7), (5, 7),
]  # fmt: skip

TWO_WAYS = """
    #######
    ###S###
    ###.###
    #.....#
    #.###.#
    #.....#
    ###.###
    ###E###
    #######
"""

BLOCKED = """
    #######
    #S..#E#
    #######
"""


class Test_Maze:
    def test_one_way_maze(self) -> None:
        maze = Maze(ONE_WAY)
        path = solve(maze)
        assert path is not None
        assert_valid_path(maze, path)
        assert list(reversed(path)) == ONE_WAY_ROUTE
        assert bfs_path(maze) == ONE_WAY_ROUTE

    def test_blocked_maze(self) -> None:
        maze = Maze(BLOCKED)
        assert solve(maze) is None
        assert all_paths(maze) == []
        assert bfs_path(maze) is None

    def test_start_is_exit(self) -> None:
        maze = Maze('###\n#S#\n###')
        maze.exit = maze.start
        path = solve(maze)
        assert path is not None
        assert not path  # just the root
        assert list(path) == [maze.start]

    def test_all_paths_share_their_prefix(self) -> None:
        maze = Maze(TWO_WAYS)
        paths = all_paths(maze)
        assert len(paths) == 2
        for path in paths:
            assert_valid_path(maze, path)
        p1, p2 = paths
        assert len(p1) == len(p2) == 11
        assert p1 != p2

        # The corridor from the start to the junction at (3, 3) was
        # walked once, both paths share those very same node objects.
        # After the junction the two branches have their own nodes.
        nodes1, nodes2 = nodes_root_first(p1), nodes_root_first(p2)
        assert [n.data() for n in nodes1[:3]] == [(1, 3), (2, 3), (3, 3)]
        for k in range(3):
            assert nodes1[k] is nodes2[k]
        for k in range(3, 11):
            assert nodes1[k] is not nodes2[k]
        assert nodes1[-1].data() == nodes2[-1].data() == maze.exit

    def test_split_shares_nodes(self) -> None:
        """At a junction the branches share the trunk's nodes, not copies."""
        trunk = SE((0, 0), (0, 1), (0, 2))
        left = trunk.split((1, 2))
        right = trunk.split((0, 3))
        assert left._end.prev() is trunk._end
        assert right._end.prev() is trunk._end
        assert left.root() is right.root() is trunk.root()

        # abandoning one branch, or backtracking it, leaves the others alone
        left.cut()
        assert list(trunk) == [(0, 2), (0, 1), (0, 0)]
        assert list(right) == [(0, 3), (0, 2), (0, 1), (0, 0)]


@settings(max_examples=50, deadline=None)
@given(
    seed=st.integers(min_value=0, max_value=2**32 - 1),
    height=st.integers(min_value=1, max_value=12),
    width=st.integers(min_value=2, max_value=12),  # 1x1 would put E on S
)
def test_random_perfect_mazes(seed: int, height: int, width: int) -> None:
    maze = Maze(make_maze(seed, height, width))
    path = solve(maze)
    assert path is not None
    assert_valid_path(maze, path)

    # a perfect maze has exactly one route, the shortest one
    assert list(reversed(path)) == bfs_path(maze)
    if height * width <= 30:
        routes = all_paths(maze)
        assert len(routes) == 1
        assert list(routes[0]) == list(path)
