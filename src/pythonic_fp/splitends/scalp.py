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

    - A ``Scalp`` keeps track of unique ``SplitEnd`` roots.
    - Each root is identified by the data it contains.
    - Used to grow multiple ``SplitEnds`` from common roots.

    .. warning::

        Experimental. May change or be removed in a future release.

"""

from collections.abc import Hashable

from .splitend import SplitEnd

__all__ = ['Scalp']


class Scalp[D: Hashable]:
    """
    .. admonition:: Scalp

        A data structure to organize a collection of SplitEnds.

        - SplitEnds obtained from the Scalp with the same root data
          share the same root node.
        - The Scalp call method returns a new SplitEnd, consisting of
          just the root, for the given root data.
        - TODO: SplitEnds can be "combed" together so they share the
          same initial nodes.

    """

    __slots__ = ('_roots',)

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

            :returns: A set of just the root data values in the ``Scalp``.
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
