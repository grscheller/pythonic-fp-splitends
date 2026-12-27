# Copyright 2023-2024 Geoffrey R. Scheller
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

from pythonic_fp.splitends.splitend import SplitEnd as SE
from pythonic_fp.splitends.splitend import _SENode as SENode


def nodes_root_first[D](se: SE[D]) -> list[SENode[D]]:
    """The actual node objects making up a SplitEnd, root first."""
    nodes = [se._end]
    while nodes[-1]:
        nodes.append(nodes[-1].prev())
    return nodes[::-1]


class Test_Node:
    def test_bool(self) -> None:
        n1 = SENode(1)
        n2 = SENode(2, n1)

        assert not n1
        assert n2

    def test_linking(self) -> None:
        n1 = SENode(1)
        n2 = SENode(2, n1)
        n3 = SENode(3, n2)

        # originally done before there were methods
        assert n3._data == 3
        assert n3._prev._data == 2
        assert n2._prev is n1
        assert n1._prev is n1
        assert n2._data == n3._prev._data == 2
        assert n1._data == n2._prev._data == n3._prev._prev._data == 1
        assert n3._prev == n2
        assert n3._prev._prev is n1
        assert n3._prev._prev._prev is n1
        assert n3._prev._prev == n1
        assert n3._prev._prev._prev == n1

        assert n3.data() == 3
        assert n3.prev()._data == 2
        assert n2._prev is n1
        assert n1._prev is n1
        assert n2.data() == n3._prev.data() == 2
        assert n1.data() == n2.prev().data() == n3.prev().prev().data() == 1
        assert n3.prev() == n2
        assert n3.prev().prev() is n1
        assert n3.prev().prev().prev() is n1
        assert n3.prev().prev() == n1
        assert n3.prev().prev().prev() == n1

    def test_iter(self) -> None:
        n1 = SENode(1)
        n2 = SENode(2, n1)
        n3 = SENode(3, n2)
        n4 = SENode(4, n3)
        n5 = SENode(5, n4)

        value = 5
        for ii in n5:
            assert ii == value
            value -= 1

    def test_eq(self) -> None:
        a1 = SENode(1)
        a2 = SENode(2, a1)
        a3 = SENode(3, a2)
        a4 = SENode(4, a3)
        a5 = SENode(5, a4)

        b1 = SENode(1)
        b2 = SENode(2, b1)
        b3 = SENode(3, b2)
        b4 = SENode(4, b3)

        c2 = SENode(2, b1)
        c3 = SENode(3, b1)

        d2 = SENode(2, a1)
        d3 = SENode(3, d2)
        d4 = SENode(42, d3)
        d5 = SENode(5, d4)

        e5 = SENode(5, a4)
        e6 = SENode(6, e5)
        f5 = SENode(5, a4)
        f6 = SENode(6, f5)
        g5 = SENode(5, a4)
        g6 = SENode(6, g5)

        h6 = SENode(6, g5)
        h7 = SENode(7, g5)

        same = a1  # reflexivity, without tripping ruff PLR0124
        assert a1 == same
        assert a1 != a2
        assert a1 != b1
        assert a5 != b4
        assert a4 != b4
        assert b2 == c2
        assert b2 != c3
        assert d2 != b2
        assert d2 == a2
        assert d3 != a3
        assert d3 != b3
        assert d4 != b4
        assert d5 != a5
        assert e5 == f5 == g5
        assert e6 != f6
        assert e6 != g6
        assert f6 != g6
        assert g6 == h6
        assert g6 != h7
        assert h6 != h7
        assert d5.prev() == d4
        assert d4.prev() == d3
        assert d5.prev().prev() == d3
        assert a2.prev() == a1
        assert a1.prev() == a1
        assert a1.prev() is a1
        assert a1.prev() is a1
        assert b3.prev() != a2
        assert b3.prev() is not a2
        assert b3.prev() is b2

    def test_fold(self) -> None:
        a1 = SENode(1)
        a2 = SENode(2, a1)
        a3 = SENode(3, a2)
        a4 = SENode(4, a3)
        a5 = SENode(5, a4)

        assert a4.fold(lambda x, y: x + y) == 10
        assert a4.fold(lambda x, y: x + y, 32) == 42
        assert a5.fold(lambda x, y: x + y) == 15

        b1 = SENode(1)
        b2 = SENode(2, b1)
        b3 = SENode(5, b2)
        b4 = SENode(2, b3)

        assert b4.fold(lambda x, y: x * y) == 20
        assert b4.fold(lambda x, y: x * y, 2.1) == 42.0

    def test_eq_non_node(self) -> None:
        n = SENode(1)
        assert n != 1
        assert n != (1,)
        assert n is not None

    def test_push(self) -> None:
        n1 = SENode(1)
        n2 = n1.push(2)
        n3 = n2.push(3)
        n3_alt = n2.push(3)
        assert not n1
        assert n2 and n3
        assert n2.prev() is n1
        assert n3.prev() is n2
        assert tuple(n3) == (3, 2, 1)
        assert n3 == n3_alt  # same previous node, equal data
        assert n3 is not n3_alt
        assert n1.push(2) == n2
        assert SENode(1).push(2) != n2  # different previous nodes

    def test_fold_root_only(self) -> None:
        n = SENode(5)
        assert n.fold(lambda a, b: a + b) == 5
        assert n.fold(lambda a, b: a + b, 10) == 15


class Test_Node_Sharing:
    """SplitEnds share nodes, they do not copy them."""

    def test_split_shares_all_nodes(self) -> None:
        se1 = SE(1, 2, 3)
        se2 = se1.split()
        assert se1._end is se2._end
        assert se1._root is se2._root

    def test_branches_share_only_the_trunk(self) -> None:
        trunk = SE(0, 1, 2)
        left, right = trunk.split(3, 4), trunk.split(3, 4)
        assert left == right

        nodes = nodes_root_first(trunk)
        nodes_l, nodes_r = nodes_root_first(left), nodes_root_first(right)
        assert len(nodes) == 3
        assert len(nodes_l) == len(nodes_r) == 5
        for k in range(3):
            assert nodes_l[k] is nodes_r[k] is nodes[k]
        for k in range(3, 5):
            assert nodes_l[k] is not nodes_r[k]

    def test_mutating_does_not_disturb_shared_nodes(self) -> None:
        trunk = SE(0, 1, 2)
        branch = trunk.split(3)
        before = nodes_root_first(trunk)
        branch.cut()
        branch.extend(7, 8)
        after = nodes_root_first(trunk)
        assert len(before) == len(after)
        assert all(n1 is n2 for n1, n2 in zip(before, after, strict=True))
        assert branch._root is trunk._root

    def test_separately_built_share_nothing(self) -> None:
        se1, se2 = SE(1, 2, 3), SE(1, 2, 3)
        assert se1 == se2
        pairs = zip(nodes_root_first(se1), nodes_root_first(se2), strict=True)
        assert all(n1 is not n2 for n1, n2 in pairs)
