"""S12: is CryptographyDeprecationWarning a DeprecationWarning? (R-115). Run: python -I check.py"""
import warnings, cryptography
from cryptography.utils import CryptographyDeprecationWarning as W
print("cryptography", cryptography.__version__)
print("mro:", [c.__name__ for c in W.__mro__])
print("is DeprecationWarning subclass:", issubclass(W, DeprecationWarning))
with warnings.catch_warnings(record=True) as rec:
    warnings.simplefilter("error", DeprecationWarning)
    try:
        warnings.warn("x", W)
        print("filter error::DeprecationWarning did NOT raise")
    except W:
        print("raised")
