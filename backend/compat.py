"""Compatibility shim for Experta on Python 3.10+.

Experta pins ``frozendict==1.2``, which subclasses ``collections.Mapping``.
That alias was removed from ``collections`` in Python 3.10, so we restore the
missing names from ``collections.abc`` before Experta is imported.

Import this module before any ``experta`` import.
"""

import collections
import collections.abc

_ALIASED_NAMES = (
    "Mapping",
    "MutableMapping",
    "Sequence",
    "Iterable",
    "Hashable",
    "Callable",
)

for _name in _ALIASED_NAMES:
    if not hasattr(collections, _name):
        setattr(collections, _name, getattr(collections.abc, _name))
