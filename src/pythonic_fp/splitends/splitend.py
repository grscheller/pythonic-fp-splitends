# Copyright 2023-2026 Geoffrey R. Scheller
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
Module splitend
---------------

.. admonition:: Module for LIFO stacks safely sharing immutable data.

    - Each ``SplitEnd`` is a very simple stateful (mutable) LIFO stack.
    - Data is stored in inaccessible nodes which can be either
      "extended" to or "snipped" off the "end".
    - The "root node" of a ``SplitEnd`` can be embedded in a ``scalp``.

      - Node data is immutable.
      - The root node cannot be snipped off the ``SplitEnd``.

    - different mutable split ends can safely share the same "tail"
    - each ``SplitEnd`` sees itself as a singularly linked list
    - bush-like datastructures can be formed using multiple ``SplitEnds``
    - in a boolean context

      - falsy just a "root"
      - truthy otherwise

"""

from collections.abc import Callable, Hashable, Iterator
from typing import Final, Self, cast, overload

from pythonic_fp.gadgets.sentinels.flavored import Sentinel
from pythonic_fp.iterables.folding import fold_left, reduce_left

__all__ = ['SplitEnd']

type _SecretType = tuple[str, str, str]
_secret_value: Final[_SecretType] = 'split', 'end', '_private'
type _Sentinel = Sentinel[_SecretType]
_sentinel: Final[_Sentinel] = Sentinel(_secret_value)


class _SENode[D: Hashable]:
    """
    .. admonition:: _SENode

        Data node used to store immutable hashable data that can be
        shared between multiple mutable SplitEnd data structures.

        - designed so multiple splitends can safely share the same data
        - nodes always contain data
        - data nodes ``_SENode[D]`` make up end-to-root singularly linked lists

          - two nodes compare as equal if

            - both their previous Nodes are the same
            - their data compare as equal
        - more than one node can point to the same proceeding node

          - used to make inwardly directed bush-like graphs
          - the graphs have each a single root node

            - root nodes mark the bottom of splitend stacks
            - a root node is a node whose previous node is itself




        - forming bush like graphs

    """

    __slots__ = '_data', '_prev'

    def __init__(self, data: D, prev: Self | _Sentinel = _sentinel) -> None:
        """
        .. admonition:: init

            :param data: Nodes always contain data of type ``D``.
            :param prev: Link to previous node, points to ``self``
                         if a root node.

        """
        self._data = data
        if prev is not _sentinel:
            self._prev = cast(Self, prev)
        else:
            self._prev = self

    def __bool__(self) -> bool:
        """
        .. admonition:: bool

            :returns: ``True`` only if ``SENode`` is not a root node.

        """
        return self._prev is not self

    def __iter__(self) -> Iterator[D]:
        """
        .. admonition:: iter

            :yields: Node date until and including root node.

        """
        node = self
        while node:
            yield node._data
            node = node._prev
        yield node._data

    def __eq__(self, other: object) -> bool:
        """
        .. admonition:: equality comparison

            Two ``SENodes`` nodes are equal if their previous nodes
            are the same object and their data compare as equal.

            :param other:
            :returns: ``True`` if ``other`` is a SplitEnd which compares
                      as equal to ``self`` as described above.

            .. note::

                Will be useful when consolidating SplitEnds.

        """
        if not isinstance(other, type(self)):
            return False

        if self._prev is not other._prev:
            return False
        return self._data == other._data

    def data(self) -> D:
        """
        .. admonition:: peak at data in SENode

            :returns: The data stored in the ``SENode``.

        """
        return self._data

    def prev(self) -> _SENode[D]:
        """
        .. admonition:: peak at previous node

            :returns: The previous node stored in the ``SENode``.

        """
        return self._prev

    def both(self) -> tuple[D, _SENode[D]]:
        """
        .. admonition:: both data and previous node

            Peak at data and previous node,
            if a root then data and ``self``.

            :returns: Tuple of type ``tuple[D, SENode[D]]``

        """
        return self._data, self._prev

    def push(self, data: D) -> Self:
        """
        .. admonition:: push date to create  new ``SENode[D]``

            :param data: Data for new node to contain.
            :returns: New ``SENode`` whose previous node is
                      the current node.

        """
        return cast(Self, _SENode(data, self))

    @overload
    def fold(self, f: Callable[[D, D], D]) -> D: ...
    @overload
    def fold[T](self, f: Callable[[T, D], T], init: T) -> T: ...

    def fold[T](self, f: Callable[[T, D], T], init: T | _Sentinel = _sentinel) -> T:
        """
        .. admonition:: fold

            Fold data across linked nodes with a function.

            :param f: Folding function, first argument
                    is for accumulated value.`
            :param init: Optional initial starting value for the fold.
            :returns: Reduced value folded from end to root
                    in natural LIFO order.

        """
        if init is not _sentinel:
            acc = cast(T, init)
            node = self
        else:
            acc = cast(T, self._data)  # in this case T = D
            if not self:
                return acc  # root node, nothing left to fold
            node = self._prev

        while node:
            acc = f(acc, node._data)
            node = node._prev
        acc = f(acc, node._data)
        return acc


class SplitEnd[D: Hashable]:
    """
    Class SplitEnds
    ---------------

    .. admonition:: LIFO stacks safely sharing immutable data.

        Each ``SplitEnd`` is a very simple stateful (mutable) LIFO
        stack. Different mutable split ends can safely share the
        same "tail". Each ``SplitEnd`` sees itself as a singularly
        linked list. Bush-like datastructures can be formed using
        multiple ``SplitEnds``.

        - Data can be either "extended" to or "snipped" off the
          "end" ("tip" or "top") of the ``SplitEnd``.
        - A SplitEnd LIFO stack ends in root data, the root data
          cannot be "snipped off".
        - A SplitEnd root consists of just the root data.
        - in a boolean context a SplitEnd is

          - Falsy if just consisting of root data.
          - Truthy otherwise.

    """

    __slots__ = '_count', '_end', '_root'

    def __init__(self, *ds: D, root_data: D | _Sentinel = _sentinel) -> None:
        """
        .. admonition:: init

            :param ds: The data to be pushed onto splitend stack.
            :param root: Optional root node to start the SplitEnd stack.

        .. warning::

            API change planned. Will take a node value for a root node.

        """
        if root_data is _sentinel:
            if ds:
                root_node: _SENode[D] = _SENode(ds[0])
                ds = ds[1:]
            else:
                msg = 'SplitEnd: No data provided for root node'
                raise ValueError(msg)
        else:
            root_node = _SENode(cast(D, root_data))

        end, count = root_node, 1
        for d in ds:
            node = _SENode(d, end)
            end, count = node, count + 1

        self._end, self._root, self._count = end, root_node, count

    def __iter__(self) -> Iterator[D]:
        """
        .. admonition:: iter

            Iterate from end to root.

            :yields: data from end to root

        """
        return iter(self._end)

    def __reversed__(self) -> Iterator[D]:
        """
        .. admonition:: reverse iter

            Iterate from root to end.

            :yields: data from root to end

        """
        return reversed(list(self))

    def __bool__(self) -> bool:
        """
        .. admonition:: bool

            :returns: ``True`` if ``SplitEnd`` is not just its root node.

        """
        return bool(self._end)

    def __len__(self) -> int:
        """
        .. admonition:: len

            :returns: The number of nodes on the ``Splitend``.

            .. note::

            The len method is O(1).

        """
        return self._count

    def __eq__(self, other: object, /) -> bool:
        """
        .. admonition:: equality comparison

            Efficiently compare two ``SplitEnds``.

            :returns: ``True`` only if ``other`` is also a ``Splitend``
                      whose corresponding data to ``self`` compares
                      as equal, otherwise ``False``.

        """
        if not isinstance(other, type(self)):
            return False

        if self._count != other._count:
            return False

        left = self._end
        right = other._end
        for _ in range(self._count):
            if left is right:
                return True
            if left.data() != right.data():
                return False
            left, right = left.prev(), right.prev()
        return True

    def __repr__(self) -> str:
        """
        .. admonition:: repr string

            Construct string to reproduce the ``SplitEnd``.
            TODO: Fix, does not include root node.

            :returns: String to reproduce the ``SplitEnd``.

        """
        return 'SplitEnd(' + ', '.join(map(repr, reversed(self))) + ')'

    def __str__(self) -> str:
        """
        .. admonition:: user string

            Construct string meaningful to an end user.
            Does not give root node info.

            :returns: String to reproduce the ``SplitEnd``.

        """
        return '>< ' + ' -> '.join(map(str, self)) + ' ||'

    def snip(self) -> D:
        """
        .. admonition:: cut just tip

            :returns: Data from snipped tip,
                    just return root data if at root.

        """
        if self._count > 1:
            data, self._end, self._count = self._end.both() + (self._count - 1,)
        else:
            data = self._end.data()

        return data

    def cut(self, num: int | None = None) -> tuple[D, ...]:
        """
        .. admonition:: Cut data off end of SplitEnd

            Pop "cut" data off Split, just copy root data.

            :param num: Optional number of nodes to cut,
                        default is entire stack.
            :returns: Tuple of data cut off from end towards root.
            :raises ValueError: If ``num`` is negative.

        """
        if num is not None and num < 0:
            msg = f'SplitEnd.cut: num must be non-negative, got {num}'
            raise ValueError(msg)
        if num is None or num > self._count:
            num = self._count

        data: tuple[D, ...] = ()
        node = self._end
        count = self._count
        n = num
        while n > 0:
            d, node = node.both()
            data = data + (d,)
            n -= 1

        if self._count - num > 1:
            self._end, self._count = node, count - num
        else:
            self._end, self._count = node, 1

        return data

    def extend(self, *ds: D) -> None:
        """
        .. admonition:: extend SplitEnd with data

            Add data onto the tip of the SplitEnd. Like adding
            a hair extension.

            :param ds: data to extend the splitend

        """
        for d in ds:
            node = _SENode(d, self._end)
            self._end, self._count = node, self._count + 1

    def peak(self) -> D:
        """
        .. admonition:: peak at end

            Return the data at end (top) of the SplitEnd
            without consuming it.

            :returns: The data at the end (tip) of the SplitEnd.

        """
        return self._end.data()

    def root(self) -> D:
        """
        .. admonition:: peak at root

            Return the data at the root of the SplitEnd.

            :returns: The data at the root of the SplitEnd.

        """
        return self._root.data()

    def split(self, *ds: D) -> SplitEnd[D]:
        """
        .. admonition:: split

            Create a new SplitEnds with added data.

            :returns: New instance, same data nodes plus
                      additional ones on end. Same root node.

            .. note::

            In a Boolean context, a ``SplitEnd`` is falsy if it just
            consists of its root node, truthy otherwise.

            .. note::

            The split method without additional data is O(1). Otherwise
            it is O(n) in the length of the additional elements.

        """
        se: SplitEnd[D] = SplitEnd(self._root.data())
        se._count, se._end, se._root = self._count, self._end, self._root
        se.extend(*ds)
        return se

    @overload
    def fold[T](self, f: Callable[[D, D], D]) -> D: ...
    @overload
    def fold[T](self, f: Callable[[T, D], T], init: T) -> T: ...

    def fold[T](self, f: Callable[[T, D], T], init: T | _Sentinel = _sentinel) -> T:
        """
        .. admonition:: fold

            Reduce with a function, folding from tip to root.

            :param f: Folding function, first argument
                      is for the accumulator.
            :param init: Optional initial starting value for the fold.
            :returns: Reduced value folding from tip to root
                      in natural LIFO order.

        """
        if init is _sentinel:
            return self._end.fold(f)  # type: ignore
        return self._end.fold(f, cast(T, init))

    @overload
    def rev_fold[T](self, f: Callable[[D, D], D]) -> D: ...
    @overload
    def rev_fold[T](self, f: Callable[[T, D], T], init: T) -> T: ...

    def rev_fold[T](self, f: Callable[[T, D], T], init: T | _Sentinel = _sentinel) -> T:
        """
        .. admonition:: reverse fold

            Reduce with a function, fold from root to tip.

            :param f: Folding function, first argument
                      is for the accumulator.
            :param init: Optional initial starting value for the fold.
            :returns: Reduced value folding from root to tip.

        """
        if init is _sentinel:
            return cast(T, reduce_left(reversed(self), cast(Callable[[D, D], D], f)))
        return fold_left(reversed(self), f, cast(T, init))


class Scalp[D: Hashable]:
    """
    .. admonition:: Scalp

        A data structure to organize a collection of SplitEnds.

        - Two SplitEnd in the collection with the same root node data
          are rooted at the same root node.
        - TODO: SplitEnds can be "combed" together so they share the
          same initial nodes.
        - The Scalp call method returns a set of SplitEnds which share
          the same root nodes.
        -
    """

    __slots__ = '_roots',

    def __init__(self, *roots: D):
        """
        .. admonition:: init

            Initialize a set of root nodes in the Scalp. Associate with
            each a SplitEnd consisting solely of the root node.

            :param roots: Node data for the root nodes of the initial
                          SplitEnds embedded in the Scalp.

            .. note::

                TODO: Add infrastructure to track all all SplitEnds
                attached to the Scalp by their root nodes.

                TODO: Add methods to "comb together" SplitEnds with
                common tails. Not sure if this belongs here or as
                a method on the SplitEnd class. Leaning toward
                the latter.

        """
        self._roots = {d: SplitEnd(d) for d in set(roots)}

    def add_root(self, root: D) -> None:
        self._roots.setdefault(root, SplitEnd(root))

    def roots(self) -> set[SplitEnd[D]]:
        """
        .. admonition:: roots

            Get the set of all the ``SplitEnd`` roots in the ``Scalp``.

            A "SplitEnd root" is just a SplitEnd containing just root
            data.

            :returns: A set of just the root ``SplitEnds`` in the ``Scalp``.
        """
        return set(self._roots.values())

    def __call__(self, d: D) -> SplitEnd[D]:
        """
        .. admonition:: call

            Get the unique ``SplitEnd`` root with given root data.

            :param d: Node data identifying the SplitEnd root in
                      question.
            :returns: A new SplitEnd instance based on the unique
                      ``SplitEnd`` root contained in the ``Scalp``.
            :raises KeyError: If no corresponding SplitEnd root exists
                              in the scalp.

        """
        try:
            return self._roots[d].split()
        except KeyError:
            msg = f'Error Scalp: No Root Splitend in scalp with root data {d}'
            raise KeyError(msg)
