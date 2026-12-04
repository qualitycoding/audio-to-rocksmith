# Working protocol (self-contained; replaces references to an external planning protocol)

**Tiers.** "Tier: Opus / Sonnet / Haiku / Fable (Mythos)" in a step is a *hint* for which model size to use for sub-agents or for the
session; it is not a requirement to switch models. "Fable (Mythos)" marks steps that need a human decision or judgement.
**Phases.** The planning protocol had phases 0–5: 0 intake, 1 research loop, 2 test specification, 3 plan construction + cold read,
4 pre-mortem rounds, 5 push. They are already complete or recorded in `.checkpoints/state.json`; implementers start at the first step
whose status is not `done`.
**Test Challenge Rule.** A frozen test is never edited. If an implementer believes a frozen test is wrong, write `BLOCKED.md` with the evidence and stop
the dependent steps; only the human can authorise a new freeze (new `FROZEN_MANIFEST.sha256`, logged in DEVIATIONS.md).
**BLOCKED.md.** Repo root; sections: `Step`, `What failed (command + output)`, `Evidence`, `Options (≥ 2)`, `Recommended option`. Stop the blocked
step and every step that depends on it; independent steps may continue. The human is told in chat (or the PR/issue thread when unattended) and
answers there; the answer is copied verbatim into `plan/GATE_LOG.md` (gates) or `DEVIATIONS.md` (everything else).
**CI and push capability.** Workflow files need a token with the `workflow` scope; if the session's token lacks it, workflows are committed but CI-dependent done-whens are verified locally (`scripts/ci_local.sh`) and the human confirms CI later. The `plan-frozen` tag is created by S-002's last action.
**Internal helpers.** Modules/functions prefixed `_` are not public interfaces (D-002); test comparison helpers live in frozen `tests/helpers/` (D-023 item 1).
**Independence of S-002.** The reviewers must be fresh-context agents that have not seen the authoring conversation. If the session cannot spawn
them, S-002 is BLOCKED (independence is the point; DEV-001 was an exception that DEV-003 showed to be unreliable).
**Rounds and counts.** S-002 allows at most 5 independent reviewer *runs* of each kind (pre-mortem, cold read, mechanical check); a run may contain several internal rounds (pre-mortem: `round-2-independent.md` = run 1, `round-4-independent.md` = 2, `round-6-independent.md` = 3, `round-8-independent.md` = 4; cold read: `COLD_READ.md` passes 1–2, `COLD_READ_PASS3.md`, `COLD_READ_PASS4.md`; mechanical: `MECHANICAL_CHECK.md` passes 1–2, `_PASS3`, `_PASS4`; the highest-numbered file is authoritative). Author rounds 1/1b do not count. An item counts as "open" when its register status is `open`, `residual` or `mitigated … awaiting independent confirmation`; only `mitigated (confirmed in run N)` and `accepted (human)` do not.
**Cold-read item format.** `CR-nnn [blocking|major|minor] title` + evidence + the two competing readings. Only items that an implementer could not resolve by reading the
repo are listed. Questions that need the human are marked `(human)`.
**Branches and commits.** Planning branch: `review/plan-v3` (this branch). Implementation happens on `impl/main`, created from the commit tagged `plan-frozen` after S-002
passes. One commit per step: `S-0nn: <title>` with the step's checkpoint updated in `.checkpoints/state.json` in the same commit. `S-033` tags `v0.1.0-rc1` on
`impl/main` and pushes the tag; it does **not** create a GitHub release. The `origin/review/plan-v2-…` branch (which holds a separate v3.9 addendum with a .NET design)
is superseded by this plan for packaging; reconciling it is a human decision (DEVIATIONS.md DEV-005); nothing on that branch binds the implementer.
**Checkpoint schema** (`.checkpoints/state.json`): `steps.<S-id> = {"status": "pending|in_progress|done|blocked", "date": ISO, "notes": "…"}`;
other keys: `gates.<G-id> = {decision, date, record}`, `freeze.hash`, `env.locks`, `oracle.manifest`, `oracle.mode` (`pending|exact|structural`; S-005 writes `exact` or `structural`), `benchmark.done`, `benchmark.f1`, `wwise.hosts`, `premortem.rounds`, `coldread.passes`, plus top-level `plan_version`, `status`, `awaiting`, `updated_utc`, `phases`, `research`. Anything else a step wants to record goes in `steps.<S-id>.notes` (free text). Step files in PLAN.md write "Checkpoint: steps.S-0nn" meaning this object.
**Reference conventions (used by the mechanical check).** A range `A..B` means every *defined* ID in the span; a bare `T-053`/`T-072` means all its lettered variants; gap step IDs are reserved and never defined; the historical logs (`COLD_READ*.md`, `MECHANICAL_CHECK*.md`, `REVIEW.md`, `premortem/round-*.md`) are quotations and are excluded from reference checks; short paths `rocksmith/…` and `res/…` mean `a2rs/_vendor/…`.
**Precedence.** `plan/DECISIONS.md` D-024 > D-023 > earlier sections; where a SPEC row and a decision differ, the decision wins and the row is a defect to fix. Register statuses: `open`, `residual`, `mitigated … awaiting independent confirmation` (counts as open), `mitigated (confirmed in run N)`, `superseded by D-nnn`, `accepted (human)`. Runtime directories (`work/`, `out/`, `refs/`, `results/` outputs) and paths created by a step's Outputs are not required to exist before that step. Gate entries in `state.json` appear only once decided.
**Step numbering.** Gaps (S-006..S-009, S-015, S-026..S-029) are intentional; IDs are never reused.
**Reference sources.** `scripts/fetch_refs.sh` (S-004) clones Rocksmith2014.NET @ b87c9a3 and 0x0L/rocksmith @ d21b70b into `refs/` (git-ignored); needs network to GitHub.
**Credentials.** None are stored in the repo. Pushing uses the session's configured git remote; GitHub Actions need only the default `GITHUB_TOKEN`. A Windows host with Wwise
(Audiokinetic account), and ideally a macOS and a Linux+Wine host, are *human-provided* (S-023/G-002); a stolen or pasted token must never be committed (R-010).
**Human hand-off.** Binaries are never committed, except the fixtures listed in the manifests (`tests/fixtures/rsnet/MANIFEST.sha256`, `tests/oracle/ORACLE_MANIFEST.sha256`). The implementer places packages in `out/` of the working session and sends them with the chat file tool, or as GitHub Actions artifacts, together
with `out/README-G002.txt`. Loading instructions (G-002): Rocksmith 2014 Remastered (Steam, PC) with a CDLC-enabling mod that the human chooses and names (name and version recorded in `GATE_LOG.md`); copy the `_p.psarc` to `Rocksmith2014/dlc/`.
