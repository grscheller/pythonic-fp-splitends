# Copyright 2024-2026 Geoffrey R. Scheller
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
.. admonition:: Mutable stack objects that can safely share data

    Python package implementing a singularly linked stack of nodes
    called a ``SplitEnd``. The nodes themselves, called ``SENodes``,
    always contain immutable data and are a private implementation
    detail.

    Like one of many "split ends" from shafts of hair, a ``SplitEnd``
    can be "snipped" shorter or "extended" further from the "tip" at the
    top of the stack. Its "root" node, at the bottom of the stack,
    cannot be changed nor extended further down.

    While mutable, ``SplitEnd`` instances can safely share data between
    themselves. The data at the bottom of a ``SplitEnd`` stack is
    immutable and cannot be changed or "snipped off".

    A ``SplitEnd`` can be "split" or duplicated. Bush-like data
    structures can be created from multiple splitends.

    A ``Scalp`` can be optionally used to organizing a collection of
    ``SplitEnd`` instances.

    .. note::

        In computer science, a cactus stack (also known as a spaghetti
        stack, saguaro stack, or parent-pointer tree) is a tree-like
        data structure where every node holds a pointer to its single
        parent, while parent nodes have no pointers to their children.

"""

__author__ = 'Geoffrey R. Scheller'
__copyright__ = 'Copyright (c) 2023-2027 Geoffrey R. Scheller'
__license__ = 'Apache License 2.0'
