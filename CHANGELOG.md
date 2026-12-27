# CHANGELOG

PyPI **pythonic-fp.splitends** project. Allows multiple LIFO stacks to
safely share data between themselves.

## Release Versioning

A tiered strict 3 digit semantic versioning will be used

- **MAJOR** incremented for incompatible API changes across Pythonic FP libraries
- **MINOR** incremented for backward compatible added functionality
- **PATCH** incremented for backward compatible bug fixes

All versions with the same major release numbers should be
consistent with each other. Note that lower floors will still
be used.

## Releases and Important Milestones

### PyPI Release v7.0.0 - 2026-12-27

Decided to begin "down streaming" the pythonic-fp-splitends, a leaf
project, to its own effort. Created the PyPI project splitends, now at
version 0.0.1. Will move code over when its API is stable enough for
the project to go to the `Development Status :: 4 - Beta` classifier.
First Beta release will be version 0.1.0 and first Production/Stable
release will be for the version 1.0.0 release.

Changes this release,

- added a Towers of Hanoi solver to the test suite
- added an experimental MVP implementation for class Scalp
  - now just tracks "Root SplitEnds"
  - provides a mechanism to grow Splitends with unique common roots
- test suite now only uses public API for testing
  - with the exception of module _se_node testing
- dropped the unused `pythonic-fp-queues` dependency

**Breaking changes**

- `SENode` is now private, module `splitend_node` removed
- `SplitEnd.root()` returns the root's data, not its node
- `SplitEnd.reroot()` removed
- `SplitEnd(..., root=node)` replaced by `root_data=`
- `==` compares only data, no longer requires a shared root node
- node data is now typed as `Hashable`

**Fixes**

- `fold` without `init` counted the root twice on a root-only `SplitEnd`
- `cut` with a negative number corrupted the length, now raises `ValueError`
- `None` can now be used as `init` for `fold` and `rev_fold`

**Versioning policy change**

Now pythonic-fp-splitends is considered a leaf project, one which no
other Pythonic FP project depends on at runtime. Leaf projects may now increase their
major numbers independently of the rolling release series. Currently
leaf projects are

- pythonic-fp-containers
- pythonic-fp-numpy
- pythonic-fp-splitends

The remaining projects, now called core projects, still share the same
major number. All dependencies on Pythonic FP projects remain capped.

**TODO**

- determine if `Scalp` is worth keeping
- consider a data structure tentatively called a `data braid` to
  track the "universe" of possible types of node data
  - make it a part of `Scalp`?

### PyPI Release v6.0.1 - 2026-12-20

Removed `releases.rst` from the docs. Redundant with the PyPI release
history and an ongoing maintenance burden. No API changes.

### PyPI release 6.0.0 - 2026-11-08

No substantive changes were made to this library. Considering more work
before the pythonic-fp `6.0.0` coordinated release.

Going forward, consistent releases of the Pythonic FP libraries will
share a common major release number. Will use caps to keep the major
release lines from mixing.

### PyPI release 3.1.0 - 2026-10-10

Put `<6` caps on dependencies, all pythonic-fp projects will be bumped
up to the `6.0.0` release level, if not already at the `6.x.y` level.
The next pythonic-fp release will be `6.0.0` to track these for
integration testing.

### PyPI 2.0.3 - 2026-05-13

Documentation now in maintenance mode.

### Development Status Reappraisal - 2026-05-05

Maintainer appraised the Development Status for
pythonic-fp-splitends to be `"3 - Alpha"`.

### PyPI 2.0.2 - 2026-01-22

Docstring improvements.

### PyPI 2.0.0 - 2025-09-09

Major API changes.

### PyPI 1.0.2 - 2025-09-09

Docs problems with previous commit.

### PyPI 1.0.1 - 2025-09-09

- Increased required versions fptools >= 5.1.0 
- Increased required versions iterables >= 5.1.0 

### PyPI 1.0.0 - 2025-08-02

API Improvements.

- plugged leaking abstractions from class SENode
- leaning harder into hair analogies.
  - SplitEnd.pop -> SplitEnd.snip
  - SplitEnd.push -> SplitEnd.extend

Sphinx docstring improvements.

### PyPI 0.30.0 - 2025-07-06

First PyPI release as the pythonic-fp.splitends project.

### PyPI 0.28.1 - 2025-04-22

Fixed mistake README.md on last PyPI release.

### PyPI 0.28.0 - 2025-04-22

- first PyPI release as dtools.splitends
- docstring changes
- pyproject.toml standardization

### Version 0.27.1.0 - 2025-04-22 (Devel environment only)

New repo dtools.splitends. Development only.

- first development release
- dtools.splitends split out of dtools.queues
- first PyPI release will be 0.28.0

### PyPI 0.27.0 - 2025-04-07

- first PyPI release as dtools.queues
  - split dtools.datastructures into
    - dtools.queues
    - dtools.tuples
- typing improvements

### PyPI 0.25.0 - 2025-01-17

First release under dtools.datastructures name.

### PyPI 0.22.1 - 2024-10-20

Removed docs from repo. Documentation
for all grscheller namespace projects maintained
[here](https://grscheller.github.io/grscheller-pypi-namespace-docs/).

### PyPI 0.21.0 - 2024-08-20

Got back to a state maintainer is happy with. Many dependencies needed
updating first.

### 0.20.5.1 - 2024-08-19 (Devel environment only)

Datastructures coming back together.

- works with all the current versions of fp and circular-array
- preparing for PyPI 0.21.0 release

### 0.20.2.0 - 2024-08-03 (Devel environment only)

Going down a typing rabbit hole.

- updated to use grscheller.circular-array version 3.3.0 (3.2.3.0)
- updated to use grscheller.fp version 0.3.0 (0.2.3.0)
- removed grscheller.circular-array dependency from datastructures.SplitEnd
- still preparing for the 1.0.0 datastructures release

As I tighten up typing, I find I must do so for dependencies too.
Using `# type: ignore` is a band-aid, use `@overload` and `cast`
instead. Using `@overload` to "untype" optional parameters is the
way to go. Use `cast` only when you have knowledge beyond what
the typechecker can know.

### PyPI 0.19.0 - 2024-07-15

- continuing to prepare for PyPI release 1.0.0
- cleaned up docstrings for a 1.0.0 release
- considering requiring grscheller.fp as a dependency

### 0.18.0.0

Beginning to prepare for PyPI release 1.0.0

- first devel version requiring circular-array 3.1.0
- still some design work to be done
- TODO: Verify flatMap family yields results in "natural" order

### 0.17.0.4

Start of effort to relax None restrictions.

- have begun relaxing the requirement of not storing None as a value
  - completed for queues.py
- requires grscheller.circular-array >= 3.0.3.0
- perhaps next PyPI release will be v1.0.0 ???

### 0.16.0.0

Preparing to support PEP 695 generics. Devel environment only.

- Requires Python >= 3.12
- preparing to support PEP 695 generics
  - will require Python 3.12
  - will not have to import typing for Python 3.12 and beyond
  - BUT... mypy does not support PEP 695 generics yet (Pyright does)
- bumped minimum Python version to >= 3.12 in pyproject.toml
- map methods mutating objects don't play nice with typing
  - map methods now return copies
  - therefore, tests need to be completely overhauled

### 0.14.1.1

Preparing to add TypeVars

- tests working with `grscheller.circular-array >= 3.0.0, < 3.2`
  - lots of mypy complaints
  - first version using TypeVars will be 0.15.0.0

### PyPI 0.14.0 - 2024-03-09

Updated dependency on CircularArray class.

- `dependencies = ["grscheller.circular-array >= 0.2.0, < 2.1"]`
- minor README.md wordsmithing
- keeping project an Alpha release for now

### PyPI 0.13.0 - 2024-01-30

BREAKING API CHANGE - CircularArray class removed.

- CircularArray moved to its own PyPI & GitHub repos
  - https://pypi.org/project/grscheller.circular-array/
  - https://github.com/grscheller/circular-array
- Fix various out-of-date docstrings

### PyPI 0.12.3 - 2024-01-20

Cutting next PyPI release from development (main).

- if experiment works, will drop release branch
- will not include `docs/`
- will not include `.gitignore` and `.github/`
- will include `tests/`
- made pytest >= 7.4 an optional test dependency

### PyPI 0.12.0 - 2024-01-14

Considerable future-proofing for first real Beta release.

### 0.11.3.4 - Devel environment only

Finally decided to make next PyPI release Beta.

- Package structure mature and not subject to change beyond additions
- Will endeavor to keep top level & core module names the same
- API changes will be deprecated before removed

### 0.10.14.0 - 2023-12-09 (Devel environment only)

- Finished massive renaming & repackaging effort
  - to help with future growth
  - name choices more self-documenting
  - top level modules
    - `array`
      - `CLArray`
    - `queue`
      - `FIFOQueue` (formerly `SQueue`)
      - `LIFOQueue` (lifo version of above)
      - `DoubleQueue` (formerly `DQueue`)
    - `stack`
      - `Stack` (formerly `PStack`)
      - `FStack`
    - `tuple_like`
      - `FTuple`

### PyPI 0.10.9 - 2023-11-21

- Bumping requires-python = ">=3.11" in pyproject.toml
  - Currently developing & testing on Python 3.11.5
  - 0.10.7.X will be used on the GitHub pypy3 branch
    - Pypy3 (7.3.13) using Python (3.10.13)
    - tests pass but are 4X slower
    - LSP almost useless due to more primitive typing module

### Version 0.10.7.0 - 2023-11-18 (Devel environment only)

Overhauled `__repr__` and `__str__` methods for all classes.
Tested that `ds == eval(repr(ds))` for all data structures `ds`
in the package. Also, Updated markdown overview documentation.

### Version 0.10.1.0 - 2023-11-11 (Devel environment only)

- Removed flatMap methods from stateful objects
  - `FLArray`, `DQueue`, `SQueue`, `PStack`
  - kept the `map` method for each
- some restructuring so package will scale better in the future

### PyPI 0.9.1 - 2023-11-09

- First Beta release of grscheller.datastructures on PyPI
- Infrastructure stable
- Existing datastructures only should need API additions
- Type annotations working extremely well
- Using Pdoc3 to generate documentation on GitHub
  - see https://grscheller.github.io/datastructures/
- All iterators conform to Python language "iterator protocol"
- Improved docstrings
- Future directions:
  - Develop some "typed" containers
  - Need to use this package in other projects to gain insight

### Version 0.8.6.0 - 2023-11-05 (Devel environment only)

- Finally got queue.py & stack.py inheritance sorted out
- LSP with Pyright working quite well
- Goals for next PyPI release:
  - combine methods
    - `tail` and `tailOr`
    - `cons` and `consOr`
    - `head` and `headOr`

### Version 0.8.3.0 - 2023-11-02 (Devel environment only)

Major API breaking change. `Dqueue` renamed `DQueue`.
Tests now work.

### PyPI 0.8.0.0 - 2023-10-28

- API breaking changes
  - did not find everything returning self upon mutation
- Efforts for future directions
  - decided to use pdoc3 over sphinx to generate API documentation
  - need to resolve tension of package being Pythonic and Functional

### Version 0.7.5.0 - 2023-10-26 (Devel environment only)

- Moved pytest test suite to root of the repo.
  - src/grscheller/datastructures/tests -> tests/
  - seems to be the canonical location for the test suite

### PyPI 0.7.4.0 - 2023-10-25

- More mature
- More Pythonic
- Major API changes
- Still tagging it an Alpha release

### 0.7.2.0 - 2023-10-18

`Queue` & `Dqueue` no longer return `Maybe` objects

- Neither store `None` as a value
- Now safe to return `None` for non-existent values
  - like popping or peaking from an empty `queue` or `dqueue`

### Version 0.7.0.0 - 2023-10-16 (Devel environment only)

- added `Queue` data structure representing a FIFO queue
- renamed two `Dqueue` methods
  - `headR` -> `peakLastIn`
  - `headL` -> `peakNextOut`
- went ahead and removed the `Stack` head method
  - fair since I still labeling releases as alpha releases
  - the API is still a work in progress
- updated README.md
  - foreshadowing making a distinction between
    - objects "sharing" their data -> FP methods return copies
    - objects "contain" their data -> FP methods mutate object
  - added info on class `Queue`

### PyPI 0.6.9.0 - 2023-10-09

- renamed core module to `iterlib` module
  - library just contained functions for manipulating iterators
  - TODO: use `mergeIters` as a guide for an iterator "zip" function
- class Stack better in alignment with:
  - Python lists
    - more natural for Stack to iterate backwards starting from head
    - removed Stack's `__getitem__` method
    - both pop and push/append from end
  - `Dqueue` which wraps a `Circle` instance
    - also `Dqueue` does not have a `__getitem__` method
  - `Circle` implements a circular array with a Python List

### Version 0.6.8.6 - 2023-10-08 (Devel environment only)

Three new methods for class `Circle` and `Dqueue`.

- `mapSelf`, `flatMapSelf`, `mergeMapSelf`
  - these correspond to `map`, `flatMap`, `mergeMap`
  - except they act on the class objects themselves
    - not new instances

Not worth the maintenance effort maintaining two version of `Dqueue`.

- one returning new instances
- the other modifying the object in place

### Version 0.6.8.3 - 2023-10-06 (Devel environment only)

Class `Carray` renamed to `Circle`

- implements a circular array based on a Python List
- resizes itself as needed
- will handle `None` values being pushed and popped from it
- implemented in the grscheller.datastructures.circle module
- O(1) pushing/popping to/from either end
- O(1) length determination
- O(1) indexing for setting and getting values.

Now `Dqueue` is implemented with the `Circle` class
instead of `list` directly. Ensures that `None` is
never pushed to `Stack` and `Dqueue` objects.

### Version 0.6.3.2 - 2023-09-30 (Devel environment only)

- Improved comments and type annotations
- Removed isEmpty method from `Dqueue` class
- Both `Dqueue` & `Stack` objects evaluate true when non-empty
- Beginning preparations for the next PyPI release
  - Want to make next PyPI release a Beta release
  - Need to improve test suite first

### Version 0.6.2.0 - 2023-09-25 (Devel environment only)

Removed `isEmpty` method from `Stack` class.

### Version 0.6.1.0 - 2023-09-25 (Devel environment only)

- Maybe `get()` and `getOrElse()` API changes
- getting a better handle on type annotation
  - work-in-progress
  - erroneous LSP error messages greatly reduced

### PyPI 0.5.2.1 - 2023-09-24

- data structures now support a much more FP style for Python
  - introduces the use of type annotations for this effort
  - much better test coverage

### PyPI 0.3.0.2 - 2023-09-09

- updated class `Dqueue`
  - added `__eq__` method
  - added equality tests to tests/test_dqueue.py
- improved docstrings

### PyPI 0.2.2.2 - 2023-09-04

- decided base package should have no dependencies other than
  - Python version (>=2.10 due to use of Python match statement)
  - Python standard libraries
- made pytest an optional [test] dependency
- added src/ as a top level directory as per
  - `https://packaging.python.org/en/latest/tutorials/packaging-projects/`
  - could not do the same for tests/ if end users are to have access

### PyPI 0.2.1.0 - 2023-09-03

First Version uploaded to PyPI.

- https://pypi.org/project/grscheller.datastructures/
- Install from PyPI
  - `$ pip install grscheller.datastructures==0.2.1.0`
  - `$ pip install grscheller.datastructures # for top level version`
- Install from GitHub
  - `$ pip install git+https://github.com/grscheller/datastructures@v0.2.1.0`
- pytest made a dependency
  - useful & less confusing to developers and end users
    - good for systems I have not tested on
    - prevents another pytest from being picked up from shell $PATH
      - using a different python version
      - giving "package not found" errors
    - for CI/CD pipelines requiring unit testing

### Version 0.2.0.2 - 2023-08-29 (GitHub only)

First installable version of grscheller.datastructures
install from GitHub with pip via:
`$ pip install git+https://github.com/grscheller/datastructures@v0.2.0.2`

### Version 0.2.0.0 - 2023-08-29 (Devel environment only)

- BREAKING API CHANGE!!!
- the Dqueue pushL & pushR methods now return references to self
  - these methods used to return the data being pushed
  - now able to "." chain push methods together
- updated tests - before making API changes
- first version to be "released" on GitHub

### Version 0.1.1.0 - 2023-08-27 (Devel environment only)

- grscheller.datastructures moved to its own GitHub repo
- https://github.com/grscheller/datastructures
  - GitHub and PyPI user names just a happy coincidence

### Version 0.1.0.0 - 2023-08-27 (Devel environment only)

Package implementing data structures which do not throw exceptions

  - `dqueue` - implements a double sided queue class `Dqueue`
  - `stack` - implements a LIFO stack class `Stack`

Did not push to PyPI until version `0.2.1.0`.
