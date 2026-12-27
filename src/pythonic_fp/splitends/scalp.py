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
.. admonition:: Module to organize a collection of SplitEnds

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

from collections.abc import Hashable
from typing import Final

from pythonic_fp.gadgets.sentinels.flavored import Sentinel

from .splitend import SplitEnd

__all__ = ['Scalp']

type _SecretType = tuple[str, str, str]
_secret_value: Final[_SecretType] = 'splitend', 'scalp', '_private'
type _Sentinel = Sentinel[_SecretType]
_sentinel: Final[_Sentinel] = Sentinel(_secret_value)


class Scalp[D: Hashable]:
    """
    .. admonition:: Scalp

        A data structure to organize a collection of SplitEnds.

        - Two SplitEnd in the collection with the same root node data
          are rooted at the same root node.
        - TODO: SplitEnds can be "combed" together so they share the
          same initial nodes.
        - The Scalp call method returns a set of SplitEnds which share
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

    def roots(self) -> set[D]:
        """
        .. admonition:: roots

            Get the set of all the root data values used in the
            SplitEnd roots making up the ``Scalp``.

            A "SplitEnd root" is just a SplitEnd containing just root
            data.

            :returns: A set of just the root data values ``SplitEnds`` in the ``Scalp``.
        """
        return set(self._roots)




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
