# Copyright 2023-2027 Geoffrey R. Scheller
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
from typing import Final, cast, overload

from pythonic_fp.gadgets.sentinels.flavored import Sentinel
from pythonic_fp.iterables.folding import fold_left, reduce_left

from ._se_node import SENode

__all__ = ['SplitEnd']

type _SecretType = tuple[str, str, str]
_secret_value: Final[_SecretType] = 'split', 'end', '_private'
type _Sentinel = Sentinel[_SecretType]
_sentinel: Final[_Sentinel] = Sentinel(_secret_value)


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
                root_node: SENode[D] = SENode(ds[0])
                ds = ds[1:]
            else:
                msg = 'SplitEnd: No data provided for root node'
                raise ValueError(msg)
        else:
            root_node = SENode(cast(D, root_data))

        end, count = root_node, 1
        for d in ds:
            node = SENode(d, end)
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
            node = SENode(d, self._end)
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
