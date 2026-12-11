"""a2rs error hierarchy (D-002, D-011).

`A2RSError` carries an `exit_code`; `cli.main` maps errors to exit codes and
library functions raise them (they never call sys.exit).
"""

from __future__ import annotations


class A2RSError(Exception):
    exit_code: int = 1  # unexpected error


class InputError(A2RSError):
    exit_code = 2


class BeatGridError(A2RSError):
    exit_code = 3


class RangeError(A2RSError):
    exit_code = 4


class NoNotesError(A2RSError):
    exit_code = 5


class QualityError(A2RSError):
    exit_code = 7


class ValidationError(A2RSError):
    exit_code = 10


class WwiseNotFound(A2RSError):
    exit_code = 11


class WwiseFailed(A2RSError):
    exit_code = 12


class PackageError(A2RSError):
    exit_code = 13


class VerifyError(A2RSError):
    exit_code = 14
