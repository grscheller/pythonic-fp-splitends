# Pythonic FP - SplitEnds

Package Implementing a mutable singularly linked LIFO queue called
a `SplitEnd`. This data structure can safely share immutable data
nodes between different instances of itself.

PyPI project
[pythonic-fp.splitends](https://pypi.org/project/pythonic-fp-splitends/).
Part of the
[pythonic-fp](https://grscheller.github.io/pythonic-fp)
PyPI projects.

## Documentation

Documentation and other links for this project are hosted on
[GitHub Pages](https://grscheller.github.io/pythonic-fp-splitends).

- each `SplitEnd` is a very simple stateful (mutable) LIFO stack
- data can be "extended" to or "snipped" off its end (tip)
- the "root" value of a `SplitEnd` is fixed and cannot be "snipped off"
- different mutable split ends can safely share the same "tail"
- each `SplitEnd` sees itself as a singularly linked list
- bush-like datastructures can be formed using multiple `SplitEnds`
- the `len` method of `SplitEnd` is O(1), so is `split` when not adding data
- in boolean context returns true if the `SplitEnd` is not just a "root"

## Copyright and License

Copyright (c) 2023-2027 Geoffrey R. Scheller. Licensed under the Apache
License, Version 2.0. See the LICENSE file for details.
