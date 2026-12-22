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

from pythonic_fp.iterables.merging import concat

from pythonic_fp.splitends.splitend import SplitEnd as SE
from pythonic_fp.splitends.splitend import _SENode as SENode


class Test_SplitEnds:
    def test_mutate_returns_none(self) -> None:
        ps = SE(41)
        assert ps.extend(1, 2, 3) is None  # type: ignore[func-returns-value]

    def test_wxtend_then_snip(self) -> None:
        s1 = SE(42)
        pushed = 21
        s1.extend(pushed)
        popped = s1.snip()
        assert pushed == popped == 21

    def test_pop_from_one_element_splitend(self) -> None:
        s1 = SE[int](42)
        try:
            assert s1.snip() == 42
            assert s1.snip() == 42
        except ValueError:
            assert False
        else:
            assert len(s1) == 1

    def test_splitend_extend_snip(self) -> None:
        s1 = SE(101)
        s2 = SE(*range(2000))

        assert len(s1) == 1
        assert len(s2) == 2000
        s1.extend(42)
        assert s2.snip() == 1999
        assert s2.snip() == 1998
        assert len(s1) == 2
        assert len(s2) == 1998
        assert s1.snip() == 42
        assert s1.snip() == 101  # re-rooted
        s1.extend(12, 13, 14)
        assert len(s1) == 4
        assert s1.snip() == 14
        assert s1.snip() == 13
        assert len(s1) == 2
        assert s1.snip() == 12
        assert len(s1) == 1
        assert s1.snip() == 101
        assert len(s1) == 1
        assert s1.snip() == 101
        assert len(s1) == 1
        assert s2.cut(3) == (1997, 1996, 1995)
        assert s2.cut(1) == (1994,)
        assert s2.cut(0) == ()
        assert s2.cut() == tuple(range(1993, -1, -1))
        assert len(s2) == 1
        assert s2.cut(5) == (0,)
        s2.extend(1, 2, 3, 4, 5)
        assert s2.cut() == (5, 4, 3, 2, 1, 0)

    def test_SplitEnd_len(self) -> None:
        s1: SE[int | None] = SE(None)
        s2: SE[int | None] = SE(None, 42)

        assert len(s1) == 1
        assert len(s2) == 2
        assert not s1  # s1 is just a root
        assert s2  # s2 contains additional data besides the root

        assert s1.snip() is None
        assert len(s1) == 1
        assert s1.snip() is None
        assert len(s1) == 1
        assert len(s2) == 2
        assert s2.snip() == 42
        assert not s2  # down to just the root
        assert len(s2) == 1
        assert s2.snip() is None
        assert len(s2) == 1
        assert s2.snip() is None
        assert len(s2) == 1

        s2001: SE[int] = SE(*range(1, 2001))
        if s2001:
            assert len(s2001) == 2000
        else:
            assert False

        s3 = s2001.split()
        assert len(s3) == 2000
        assert s3 == s2001
        assert s3.snip() == 2000
        assert s3.snip() == 1999
        assert s3 != s2001
        assert s2001.snip() == 2000
        assert s2001.snip() == 1999
        assert s2001.snip() == 1998
        assert s3 != s2001
        assert s3.snip() == 1998
        assert s3 == s2001
        assert s2001.peak() == 1997
        assert len(s3) == 1997
        assert len(s2001) == 1997

    def test_iteration(self) -> None:
        giantSplitEnd: SE[str] = SE(' Fum', ' Fo', ' Fi', 'Fe')
        giantTalk = giantSplitEnd.snip()
        assert giantTalk == 'Fe'
        for giantWord in giantSplitEnd:
            giantTalk += giantWord
        assert len(giantSplitEnd) == 3
        assert giantTalk == 'Fe Fi Fo Fum'

        gSE = giantSplitEnd.split()
        for ff in gSE:
            assert ff[0] in {' ', 'F'}

    def test_equality(self) -> None:
        s1 = SE(*range(3))
        s2 = s1.split()
        s2.extend(42)
        assert s1 is not s2
        assert s1 != s2
        assert s2.snip() == 42
        assert s1 == s2
        assert s2 is not s1
        assert s2.peak() == 2

        s3 = SE(*range(1, 10001))
        s4 = s3.split()
        assert s3 is not s4
        assert s3 == s4

        s3.extend(s4.snip())
        assert s3.snip() == 10000
        assert s3.snip() == 10000
        assert s3 == s4
        assert s3 is not s4

        s5 = SE(1, 2, 3, 4)
        s6 = SE(1, 2, 3, 42)
        assert s5 != s6
        for ii in range(10):
            s5.extend(ii)
            s6.extend(ii)
        assert s5 != s6

        ducks: tuple[str, ...] = ('Huey', 'Dewey')
        s7 = SE((), ducks)
        s8 = SE((), ducks)
        s9 = s7.split()
        s9.extend(('Huey', 'Dewey', 'Louie'))
        assert s7 != s8  # even with the singleton ()
        assert SE(()) is not SE(())  # same root values, different root nodes
        assert s7 != s9
        assert s7.peak() == s8.peak()
        assert s7.peak() != s9.peak()
        ducks = ducks + ('Louie',)
        s7.extend(ducks)
        assert s7 != s8
        assert s7 == s9
        stouges = ('Moe', 'Larry', 'Curlie')
        s7.extend(stouges)
        assert s7 != s9
        s9.extend(('Moe', 'Larry', 'Curlie'))
        assert s7 == s9
        assert s7 is not s9
        assert s7.peak() == s9.peak()

    def test_storing_Nones(self) -> None:
        s0: SE[int | None] = SE(100)
        s0.extend(None)
        s0.extend(42)
        s0.extend(None)
        s0.extend(42)
        s0.extend(None)
        assert len(s0) == 6
        while s0:
            assert s0
            s0.snip()
        assert not s0

        s1: SE[int | None] = SE(None)
        s1.extend(24)
        s2 = s1.split()
        s2.extend(42)
        s1.extend(42)
        assert s1 == s2
        assert len(s1) == len(s2) == 3
        s3 = s2.split()
        s3.extend(None)
        assert s3.peak() is None
        assert s3
        assert len(s3) == 4
        assert s3.snip() is None
        assert s3.snip() == 42
        assert s3.snip() == 24
        assert s3.snip() is None
        assert len(s3) == 1
        s3.extend(42)
        s4 = SE(None, 42)
        assert s3 != s4
        assert s3.peak() == s4.peak()

    def test_reversing(self) -> None:
        t1 = ('a', 'b', 'c', 'd')
        t2 = ('d', 'c', 'b', 'a')
        s1 = SE(*t1)
        s2 = SE(*t2)
        assert t2 == tuple(s1)
        assert t1 == tuple(s2)
        s3 = SE(*concat(iter(range(1, 100)), iter(range(98, 0, -1))))
        s4 = SE(*s3)
        assert tuple(s3) == tuple(s4)
        s3 = SE(*concat(iter(range(1, 100))))
        s4 = SE(*s3)
        assert tuple(s3) != tuple(s4)

    def test_reversed(self) -> None:
        lf = [1.0, 2.0, 3.0, 4.0]
        lr = [4.0, 3.0, 2.0, 1.0]
        s1: SE[float] = SE(*lr)
        l_s1 = list(s1)
        l_r_s1 = list(reversed(s1))
        assert lf == l_s1
        assert lr == l_r_s1
        s2 = SE(*lf)
        for x in s2:
            assert x == lf.pop()
        assert len(lf) == 0  # test iteration gets all values
        assert len(s2) == 4  # s2 not consumed

    def test_fold(self) -> None:
        def cat_str(s1: str, s2: str) -> str:
            return s1 + s2

        def cat_ord(s1: str, s2: int) -> str:
            return s1 + chr(s2)

        se_str = SE('b', 'c', 'd', 'e')
        se_ord = SE(98, 99, 100, 101)

        assert se_str.fold(cat_str) == 'edcb'
        assert se_str.rev_fold(cat_str) == 'bcde'
        assert se_str.fold(cat_str, 'f') == 'fedcb'
        assert se_str.rev_fold(cat_str, 'a') == 'abcde'

        assert se_ord.fold(cat_ord, 'f') == 'fedcb'
        assert se_ord.rev_fold(cat_ord, 'a') == 'abcde'

    def test_identity(self) -> None:
        def push_se[S](se: SE[S], d: S) -> SE[S]:
            se.extend(d)
            return se

        def add2(x: int, y: int) -> int:
            return x + y

        def mult2[S](x: int, y: int) -> int:
            return x * y

        se5 = SE(1, 2, 3, 4, 5)

        assert se5.peak() == 5
        assert se5.root().data() == 1

        assert se5.fold(add2) == 15
        assert se5.fold(add2, 10) == 25
        assert se5.fold(mult2) == 120
        assert se5.fold(mult2, 10) == 1200
        se_temp = se5.split()
        se_temp.snip()
        se5_rev = se_temp.fold(push_se, SE(se5.peak()))
        assert tuple(se5_rev) == tuple(SE(5, 4, 3, 2, 1))  # new root
        assert se5.fold(add2) == 15
        assert se5.fold(add2, 10) == 25

    def test_just_root(self) -> None:
        se = SE('zero', 'one', 'two')
        assert se
        assert se.snip() == 'two'
        assert se
        assert se.snip() == 'one'
        assert not se
        assert se.snip() == 'zero'
        assert not se
        assert se.snip() == 'zero'

    def test_shared_root(self) -> None:
        root = SENode(0)
        se1 = SE(1, 2, root=root)
        se2 = SE(7, root=root)
        assert se1.root() is se2.root() is root
        assert tuple(se1) == (2, 1, 0)
        assert tuple(se2) == (7, 0)
        se3 = SE(0, 1, 2)
        assert se3 != se1  # equal data, different root nodes
        assert se3.reroot(root) == se1

    def test_non_root_rejected(self) -> None:
        se = SE(0, 1, 2)
        try:
            SE(3, root=se._end)
        except ValueError:
            pass
        else:
            assert False, 'non-root node accepted as root'
        try:
            se.reroot(se._end)
        except ValueError:
            pass
        else:
            assert False, 'non-root node accepted by reroot'
        try:
            se.reroot(SENode(42))
        except ValueError:
            pass
        else:
            assert False, 'incompatible root accepted by reroot'

    def test_no_data(self) -> None:
        try:
            SE()
        except ValueError:
            pass
        else:
            assert False, 'SplitEnd with no data should raise ValueError'

    def test_eq_edge_cases(self) -> None:
        root = SENode(0)
        se1 = SE(1, 2, root=root)
        se2 = SE(1, 3, root=root)  # same root and length, different data
        se3 = SE(1, 2, root=root)  # same root and data, no shared nodes
        assert se1 != se2
        assert se1 == se3
        assert se1 != (0, 1, 2)
        assert se1 != [2, 1, 0]
        assert se1 != 'SplitEnd(0, 1, 2)'

    def test_repr_str(self) -> None:
        se = SE(1, 2, 3)
        assert repr(se) == 'SplitEnd(1, 2, 3)'
        assert str(se) == '>< 3 -> 2 -> 1 ||'
        assert repr(SE('a')) == "SplitEnd('a')"
        assert str(SE('a')) == '>< a ||'
        se_copy = eval(repr(se), {'SplitEnd': SE})
        assert tuple(se_copy) == tuple(se)
        assert se_copy != se  # new root node created
        assert se_copy.reroot(se.root()) == se

    def test_cut_negative(self) -> None:
        se = SE(1, 2, 3)
        try:
            se.cut(-1)
        except ValueError:
            pass
        else:
            assert False, 'cut with negative num should raise ValueError'
        assert len(se) == 3
        assert tuple(se) == (3, 2, 1)
        assert se.cut(0) == ()
        assert len(se) == 3

    def test_fold_with_none_init(self) -> None:
        se = SE(1, 2, 3)

        def collect(acc: list[int] | None, d: int) -> list[int]:
            return [d] if acc is None else acc + [d]

        assert se.fold(collect, None) == [3, 2, 1]
        assert se.rev_fold(collect, None) == [1, 2, 3]
        assert SE(7).fold(collect, None) == [7]
        assert SE(7).rev_fold(collect, None) == [7]
