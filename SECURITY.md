# Security policy and pip-audit waivers (R7, D-027 item 27)

`pip-audit -r requirements-linux.lock` must show zero un-waived advisories
(T-054). Waivers are listed as `WAIVER <ID> <severity> <reason>`; severities
were looked up by hand against OSV/GitHub Advisories on 2026-12-12.

## Waivers (LOW/MODERATE)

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
WAIVER PYSEC-2025-121 MODERATE keras 3.x pin (TF-pinned)
WAIVER PYSEC-2026-1487 MODERATE keras 3.x pin (TF-pinned; GHSA-mq84-hjqx-cwf2 / CVE-2025-12058, CVSS 4.0 5.9)
WAIVER PYSEC-2026-3629 MODERATE keras 3.x pin (TF-pinned)
WAIVER PYSEC-2026-3630 LOW keras 3.x pin (TF-pinned)
WAIVER PYSEC-2026-3632 MODERATE keras 3.x pin (TF-pinned)
WAIVER PYSEC-2026-3633 MODERATE keras 3.x pin (TF-pinned)
WAIVER PYSEC-2026-3856 MODERATE keras 3.x pin (TF-pinned)

pillow (transitive pin; a2rs decodes only its own rendered PNG artwork):
WAIVER GHSA-24rc-8hj2-v98c MODERATE pillow 12.3.0 transitive pin
WAIVER GHSA-254f-3936-288h MODERATE pillow 12.3.0 transitive pin
WAIVER GHSA-462x-pgg6-55fp MODERATE pillow 12.3.0 transitive pin
WAIVER GHSA-65qm-jvmh-6pqg MODERATE pillow 12.3.0 transitive pin
WAIVER GHSA-74r2-7ff9-mjj2 MODERATE pillow 12.3.0 transitive pin
WAIVER GHSA-fc9g-5qg7-mf45 MODERATE pillow 12.3.0 transitive pin
WAIVER GHSA-vx6w-vv9f-6gvg MODERATE pillow 12.3.0 transitive pin
WAIVER GHSA-wqgw-9xfh-qf2g MODERATE pillow 12.3.0 transitive pin
WAIVER PYSEC-2026-4336 MODERATE pillow 12.3.0 transitive pin
WAIVER PYSEC-2026-4337 MODERATE pillow 12.3.0 transitive pin
WAIVER PYSEC-2026-4338 MODERATE pillow 12.3.0 transitive pin
WAIVER PYSEC-2026-4340 MODERATE pillow 12.3.0 transitive pin
WAIVER PYSEC-2026-4341 MODERATE pillow 12.3.0 transitive pin
WAIVER PYSEC-2026-4342 MODERATE pillow 12.3.0 transitive pin

## Escalated (HIGH/CRITICAL — pending human ruling; see DEVIATIONS.md DEV-038)

These are intentionally NOT waived, so T-054 stays red until a ruling:

- pillow 12.3.0 advisories fixed only in 13.0.0 (major): GHSA-22hg-r758-rrw9,
  GHSA-5xm2-6676-qcp9, GHSA-78g4-xqwv-q3g8, GHSA-c6hw-5grf-ff96,
  GHSA-f2g6-542v-9j58, GHSA-g7cr-3p24-7wf7, GHSA-gg2r-wvfm-q9rx,
  GHSA-j4m9-6w36-pw47, GHSA-jg86-v3jv-hrpm, GHSA-mrfp-p49p-3hf2,
  GHSA-p4wg-p73j-c528, GHSA-q45j-58j2-45rg, GHSA-xcvg-w56q-r89m,
  GHSA-332p-7hrc-92wf (CRITICAL), GHSA-w889-685w-c8fh (CRITICAL),
  PYSEC-2026-4326, PYSEC-2026-4327, PYSEC-2026-4328, PYSEC-2026-4329,
  PYSEC-2026-4330 (CRITICAL), PYSEC-2026-4331, PYSEC-2026-4332 (CRITICAL),
  PYSEC-2026-4333, PYSEC-2026-4334, PYSEC-2026-4335, PYSEC-2026-4339
  (CRITICAL), PYSEC-2026-4343, PYSEC-2026-4363 (CRITICAL).
  Ruling options: (a) upgrade pillow to 13.0.0 in requirements-linux.lock
  (regenerate hashes; pianoroll/ImageDraw is the only direct use), or
  (b) waive with the keras/protobuf justification above.
- keras (TF-pinned, no compatible upgrade): GHSA-36fq-jgmw-4r9c,
  GHSA-hjqc-jx6g-rwp9, PYSEC-2026-2324, PYSEC-2026-2547, PYSEC-2026-3631,
  PYSEC-2026-3634.
- protobuf (TF-pinned): PYSEC-2026-1805 (GHSA-7gcm-g887-7qv7 / CVE-2026-0994,
  CVSS 4.0 8.2 HIGH).
