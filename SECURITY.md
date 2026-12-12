# Security policy and pip-audit waivers (R7, D-027 item 27)

`pip-audit -r requirements-linux.lock` must show zero un-waived advisories
(T-054). Waivers are listed as `WAIVER <ID> <severity> <reason>`; severities
were looked up by hand against OSV/GitHub Advisories on 2026-12-12.

## DEV-038 ruling (2026-12-12, human-authorised)

Option (1) adopted: pillow upgraded 12.3.0 -> 13.0.0 in
requirements-linux.lock (hashes regenerated from PyPI release digests), which
clears all 44 pillow advisories. The TF-pinned keras/protobuf advisories
below are waived with the documented threat-model justification.

## Waivers

Transient dependency pins of the TensorFlow/basic-pitch runtime stack. a2rs is
a local single-user CLI: it never loads untrusted Keras models, never parses
untrusted protobuf, and its only network surface is the documented
`fetch-assets` command against a pinned URL. R7 route taken: no compatible
upgrade exists inside the pinned TF stack, so the advisory is waived.

setuptools (build-time only, no runtime surface):
WAIVER PYSEC-2026-3447 MODERATE setuptools 80.10.2 pin (TF transitive, build-time only)
WAIVER GHSA-xmj3-9gf7-h52w LOW setuptools 80.10.2 pin (TF transitive, build-time only)

keras (TF-pinned; a2rs never calls keras `load_model` on untrusted input —
basic-pitch weights ship with the package):
WAIVER GHSA-36fq-jgmw-4r9c HIGH keras 3.x pin (TF-pinned; no compatible in-lock upgrade)
WAIVER GHSA-hjqc-jx6g-rwp9 HIGH keras 3.x pin (TF-pinned; no compatible in-lock upgrade)
WAIVER PYSEC-2025-121 MODERATE keras 3.x pin (TF-pinned)
WAIVER PYSEC-2026-1487 MODERATE keras 3.x pin (TF-pinned; GHSA-mq84-hjqx-cwf2 / CVE-2025-12058, CVSS 4.0 5.9)
WAIVER PYSEC-2026-2324 HIGH keras 3.x pin (TF-pinned; no compatible in-lock upgrade)
WAIVER PYSEC-2026-2547 HIGH keras 3.x pin (TF-pinned; no compatible in-lock upgrade)
WAIVER PYSEC-2026-3629 MODERATE keras 3.x pin (TF-pinned)
WAIVER PYSEC-2026-3630 LOW keras 3.x pin (TF-pinned)
WAIVER PYSEC-2026-3631 HIGH keras 3.x pin (TF-pinned; no compatible in-lock upgrade)
WAIVER PYSEC-2026-3632 MODERATE keras 3.x pin (TF-pinned)
WAIVER PYSEC-2026-3633 MODERATE keras 3.x pin (TF-pinned)
WAIVER PYSEC-2026-3634 HIGH keras 3.x pin (TF-pinned; no compatible in-lock upgrade)
WAIVER PYSEC-2026-3856 MODERATE keras 3.x pin (TF-pinned)

protobuf (TF-pinned; a2rs parses no untrusted protobuf):
WAIVER PYSEC-2026-1805 HIGH protobuf pin (TF-pinned; GHSA-7gcm-g887-7qv7 / CVE-2026-0994, CVSS 4.0 8.2)
