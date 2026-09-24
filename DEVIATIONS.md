# Deviations

## DEV-001 (S-001, 2026-09-24) — adversarial research pass run by the plan author
Plan: S-001 action 4 asks for a fresh-context Opus agent. This session cannot spawn one, so the author ran rounds 4–5.
Rule applied: Default rule (most reversible; no frozen tests, security, data integrity or public interface affected).
Mitigation: S-002's independent reviewer must also re-examine the research claims, starting with C-030, C-031 and the
narrowed oracle tests T-066/T-073/T-074.

## DEV-002 (S-001, 2026-09-24) — beat-grid decision revised before freeze
D-006 changed from "beat_track + CV warning" to strategy D (C-031) because C-017 was refuted in spike S10. Tests are not
frozen yet, so T-017 was widened to the five S10 fixtures without invoking the Test Challenge rule.
