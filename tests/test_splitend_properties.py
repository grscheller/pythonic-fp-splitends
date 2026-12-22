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
Property based tests using Hypothesis.

A ``RuleBasedStateMachine`` builds a small bush of ``SplitEnds``
and applies random sequences of mutations to them. Each ``SplitEnd``
is paired with a plain Python list model, stored root first. After
every step all ``SplitEnds`` are checked against their models.

Since every ``SplitEnd`` is checked after every step, any mutation
of one ``SplitEnd`` that leaks into another one sharing its nodes
gets caught.

"""

from hypothesis import given, settings
from hypothesis import strategies as st
from hypothesis.stateful import (
    RuleBasedStateMachine,
    initialize,
    invariant,
    precondition,
    rule,
)

from pythonic_fp.splitends.splitend import SplitEnd as SE
from pythonic_fp.splitends.splitend import _SENode as SENode

data = st.integers(min_value=-5, max_value=5)
data_tuples = st.lists(data, max_size=5).map(tuple)


class SplitEndBush(RuleBasedStateMachine):
    """Mutate a bush of SplitEnds, check each against a list model."""

    def __init__(self) -> None:
        super().__init__()
        self.ses: list[SE[int]] = []
        self.models: list[list[int]] = []
        self.roots: list[SENode[int]] = []

    def _add(self, se: SE[int], model: list[int]) -> None:
        self.ses.append(se)
        self.models.append(model)
        if not any(se.root() is r for r in self.roots):
            self.roots.append(se.root())

    def _pick(self, idx: int) -> int:
        return idx % len(self.ses)

    @initialize(d0=data, ds=data_tuples)
    def start(self, d0: int, ds: tuple[int, ...]) -> None:
        self._add(SE(d0, *ds), [d0, *ds])

    @rule(d0=data, ds=data_tuples)
    def new_tree(self, d0: int, ds: tuple[int, ...]) -> None:
        self._add(SE(d0, *ds), [d0, *ds])

    @rule(idx=st.integers(min_value=0), ds=data_tuples)
    def on_existing_root(self, idx: int, ds: tuple[int, ...]) -> None:
        root = self.roots[idx % len(self.roots)]
        self._add(SE(*ds, root=root), [root.data(), *ds])

    @rule(idx=st.integers(min_value=0), ds=data_tuples)
    def split(self, idx: int, ds: tuple[int, ...]) -> None:
        i = self._pick(idx)
        self._add(self.ses[i].split(*ds), self.models[i] + list(ds))

    @rule(idx=st.integers(min_value=0), ds=data_tuples)
    def extend(self, idx: int, ds: tuple[int, ...]) -> None:
        i = self._pick(idx)
        assert self.ses[i].extend(*ds) is None  # type: ignore[func-returns-value]
        self.models[i].extend(ds)

    @rule(idx=st.integers(min_value=0))
    def snip(self, idx: int) -> None:
        i = self._pick(idx)
        model = self.models[i]
        expected = model.pop() if len(model) > 1 else model[0]
        assert self.ses[i].snip() == expected

    @rule(idx=st.integers(min_value=0), num=st.none() | st.integers(-3, 8))
    def cut(self, idx: int, num: int | None) -> None:
        i = self._pick(idx)
        model = self.models[i]
        if num is not None and num < 0:
            try:
                self.ses[i].cut(num)
            except ValueError:
                return
            assert False, 'cut with negative num should raise ValueError'
        n = len(model) if num is None else min(num, len(model))
        expected = tuple(reversed(model))[:n]
        assert self.ses[i].cut(num) == expected
        del model[max(1, len(model) - n) :]

    @rule(idx=st.integers(min_value=0), ridx=st.integers(min_value=0))
    def reroot(self, idx: int, ridx: int) -> None:
        i = self._pick(idx)
        root = self.roots[ridx % len(self.roots)]
        model = self.models[i]
        if root.data() == model[0]:
            self._add(self.ses[i].reroot(root), list(model))
        else:
            try:
                self.ses[i].reroot(root)
            except ValueError:
                pass
            else:
                assert False, 'incompatible root accepted by reroot'

    @invariant()
    def matches_models(self) -> None:
        for se, model in zip(self.ses, self.models, strict=True):
            assert len(se) == len(model)
            assert bool(se) == (len(model) > 1)
            assert list(se) == model[::-1]
            assert list(reversed(se)) == model
            assert se.peak() == model[-1]
            assert se.root().data() == model[0]
            assert not se.root()

    @invariant()
    def folds_agree(self) -> None:
        for se, model in zip(self.ses, self.models, strict=True):
            assert se.fold(lambda acc, d: acc + [d], list[int]()) == model[::-1]
            assert se.rev_fold(lambda acc, d: acc + [d], list[int]()) == model
            assert se.fold(lambda a, b: a + b) == sum(model)
            assert se.rev_fold(lambda a, b: a - b) == model[0] - sum(model[1:])

    @precondition(lambda self: len(self.ses) > 1)
    @invariant()
    def equality(self) -> None:
        for se1, m1 in zip(self.ses, self.models, strict=True):
            for se2, m2 in zip(self.ses, self.models, strict=True):
                expected = se1.root() is se2.root() and m1 == m2
                assert (se1 == se2) == expected


SplitEndBush.TestCase.settings = settings(max_examples=200, stateful_step_count=30)
TestSplitEndBush = SplitEndBush.TestCase


@given(d0=data, ds=data_tuples)
def test_split_does_not_disturb_original(d0: int, ds: tuple[int, ...]) -> None:
    se = SE(d0, *ds)
    before = tuple(se)
    se2 = se.split(*ds)
    se2.cut()
    se2.extend(*ds, *ds)
    assert tuple(se) == before
    assert len(se) == len(before)


@given(d0=data, ds=data_tuples)
def test_repr_round_trip(d0: int, ds: tuple[int, ...]) -> None:
    se = SE(d0, *ds)
    se_copy = eval(repr(se), {'SplitEnd': SE})
    assert tuple(se_copy) == tuple(se)
    assert se_copy.reroot(se.root()) == se
