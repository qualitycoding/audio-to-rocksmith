# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-060: PSARC opens, TOC decrypts (AES-CFB), all entries decompress (each <= 512 MB).

Req: C-001. Runs a2rs.verify.run's toc check on the historic reference package
(psarc_test_p); the a2rs-written package side is covered by T-078's verify stage.
"""

from a2rs.verify import run as verify_run
from tests.helpers import paths


def test_T060_reference_package_toc():
    report = verify_run(paths.resolve("psarc_test_p"), None)
    toc = next((c for c in report.checks if c.id == "toc"), None)
    assert toc is not None and toc.passed, toc
