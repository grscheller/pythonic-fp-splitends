# Copyright 2026-2027 Geoffrey R. Scheller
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
Tower of Hanoi with SplitEnds rooted in a Scalp.

A use case test using only the public API. A position is a tuple giving
the peg each disk is on, smallest disk first. Disks on the same peg can
only be stacked one way, so every such tuple is a legal position and N
disks have 3**N of them.

The game is solved backwards. Each finished position is a root in a
``Scalp``. A breadth first search grows ``SplitEnds`` out from the roots
until every position is at the tip of exactly one of them. Every move can
be undone by another move, so iterating over a ``SplitEnd``, from its tip
to its root, gives the shortest solution starting from that position.
Except at the roots, each solution is just one position added to another.

A game being played is also a ``SplitEnd``, one rooted at the starting
position. Moves ``extend`` it, taking back a move will ``snip`` it, and
"what if" lines of play are ``split`` from it.

Solutions are checked against the classic recursive algorithm, and against
a formula for the least number of moves. Neither uses ``SplitEnds``.

This test case written by Claude AI.

"""

from collections import deque
from collections.abc import Iterable, Iterator
from itertools import pairwise, product

from hypothesis import given
from hypothesis import strategies as st

from pythonic_fp.splitends.scalp import Scalp
from pythonic_fp.splitends.splitend import SplitEnd as SE

type Position = tuple[int, ...]

PEGS = 0, 1, 2


def tower(disks: int, peg: int) -> Position:
    """Position with all the disks on one peg."""
    return (peg,) * disks


def moves(position: Position) -> Iterator[Position]:
    """
    All positions one legal move away.

    A disk can move only if there are no smaller disks on either
    the peg it is leaving or the peg it is going to.

    """
    for disk, here in enumerate(position):
        smaller = position[:disk]
        if here in smaller:
            continue
        for peg in PEGS:
            if peg != here and peg not in smaller:
                yield smaller + (peg,) + position[disk + 1 :]


def solve(scalp: Scalp[Position]) -> dict[Position, SE[Position]]:
    """
    Solve the game for every position.

    :param scalp: Rooted with the positions which finish the game.
    :returns: For each position, a ``SplitEnd`` with that position at its
              tip and the nearest finished position at its root.

    """
    solutions = {goal: scalp(goal) for goal in scalp.roots()}
    frontier = deque(solutions.values())
    while frontier:
        solution = frontier.popleft()
        for position in moves(solution.peak()):
            if position not in solutions:
                solutions[position] = solution.split(position)
                frontier.append(solutions[position])
    return solutions


def classic(disks: int, src: int, dst: int) -> list[Position]:
    """Classic recursive solution, does not use SplitEnds."""
    if disks == 0:
        return [()]
    spare = 3 - src - dst
    before = [pos + (src,) for pos in classic(disks - 1, src, spare)]
    after = [pos + (dst,) for pos in classic(disks - 1, spare, dst)]
    return before + after


def least_moves(position: Position, peg: int) -> int:
    """
    Least number of moves to get all disks onto a peg.

    Working from the largest disk down. If a disk is not where it needs to
    be, all smaller disks must first go to the third peg. After the disk
    is moved, it takes 2**disk - 1 moves to bring them back on top of it.

    """
    count = 0
    for disk in reversed(range(len(position))):
        if position[disk] != peg:
            count += 2**disk
            peg = 3 - peg - position[disk]
    return count


def assert_legal(positions: Iterable[Position]) -> None:
    """Check each move against the rules, does not use moves()."""
    for a, b in pairwise(positions):
        moved = [disk for disk in range(len(a)) if a[disk] != b[disk]]
        assert len(moved) == 1
        disk = moved[0]
        assert a[disk] not in a[:disk]  # was on top of its old peg
        assert b[disk] not in b[:disk]  # is on top of its new peg


positions = st.lists(st.sampled_from(PEGS), min_size=1, max_size=5).map(tuple)


class Test_Hanoi:
    def test_moves(self) -> None:
        assert set(moves((0, 0, 0))) == {(1, 0, 0), (2, 0, 0)}
        assert set(moves((1, 0, 0))) == {(0, 0, 0), (2, 0, 0), (1, 2, 0)}

    def test_every_position_has_one_solution(self) -> None:
        for disks in range(1, 7):
            goal = tower(disks, 2)
            solutions = solve(Scalp(goal))
            assert set(solutions) == set(product(PEGS, repeat=disks))
            for position, solution in solutions.items():
                assert solution.peak() == position
                assert solution.root() == goal

    def test_classic_game(self) -> None:
        for disks in range(1, 9):
            solution = solve(Scalp(tower(disks, 2)))[tower(disks, 0)]
            assert len(solution) - 1 == 2**disks - 1
            assert list(solution) == classic(disks, 0, 2)

    def test_play_a_game(self) -> None:
        solutions = solve(Scalp(tower(3, 2)))
        game = SE(tower(3, 0))

        # a poor first move, take it back
        game.extend((1, 0, 0))
        assert len(solutions[game.peak()]) - 1 == 7  # no closer
        assert game.snip() == (1, 0, 0)
        assert not game  # back to the start

        # look ahead at both possible first moves, pick the better one
        futures = [game.split(position) for position in moves(game.peak())]
        best = min(futures, key=lambda se: len(solutions[se.peak()]))
        assert best.peak() == (2, 0, 0)
        assert not game  # just looking did not change the game
        game.extend(best.peak())

        # let the solver finish it
        _, *rest = solutions[game.peak()]
        game.extend(*rest)
        assert game.root() == (0, 0, 0)
        assert game.peak() == (2, 2, 2)
        assert list(reversed(game)) == classic(3, 0, 2)
        assert list(best) == [(2, 0, 0), (0, 0, 0)]


@given(position=positions, peg=st.sampled_from(PEGS))
def test_solution_is_shortest(position: Position, peg: int) -> None:
    solution = solve(Scalp(tower(len(position), peg)))[position]
    assert_legal(solution)
    assert len(solution) - 1 == least_moves(position, peg)


@given(position=positions)
def test_finish_on_nearest_peg(position: Position) -> None:
    """With a root for each peg, solutions go to the nearest one."""
    goals = {tower(len(position), peg) for peg in PEGS}
    scalp = Scalp(*goals)
    solution = solve(scalp)[position]
    assert_legal(solution)
    assert solution.root() in goals
    assert len(solution) - 1 == min(least_moves(position, peg) for peg in PEGS)

    # solving did not change the roots
    assert scalp.roots() == goals
    assert all(len(scalp(goal)) == 1 for goal in goals)


@given(start=positions, choices=st.lists(st.integers(0, 2), max_size=20))
def test_finish_a_random_game(start: Position, choices: list[int]) -> None:
    """Wander around at random, then follow the solution home."""
    game = SE(start)
    for choice in choices:
        options = list(moves(game.peak()))
        game.extend(options[choice % len(options)])
    history = list(reversed(game))
    assert len(history) == len(choices) + 1

    goal = tower(len(start), 2)
    _, *rest = solve(Scalp(goal))[game.peak()]
    finished = game.split(*rest)
    assert_legal(reversed(finished))
    assert finished.root() == start
    assert finished.peak() == goal
    assert list(reversed(finished))[: len(history)] == history
    assert list(reversed(game)) == history
