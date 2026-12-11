"""a2rs.cli — CLI shell (D-011, D-002 errors; S-011 skeleton, S-018 completes).

Sets the thread env vars of plan/ENVIRONMENT.md at start, before anything
imports TensorFlow. Maps A2RSError subclasses to the D-011 exit-code table;
library functions raise, this module is the only place exit codes exist.
Honours A2RS_FAULT with A2RS_TESTING=1 (D-024 item 16) by delegating to
pipeline.run's fault hook.
"""

from __future__ import annotations

import argparse
import os
import sys

from a2rs.errors import A2RSError

_THREAD_ENV = {
    "OMP_NUM_THREADS": "4",
    "TF_NUM_INTRAOP_THREADS": "4",
    "TF_NUM_INTEROP_THREADS": "1",
    "TF_DETERMINISTIC_OPS": "1",
    "PYTHONHASHSEED": "0",
}


def _set_thread_env() -> None:
    for key, value in _THREAD_ENV.items():
        os.environ.setdefault(key, value)


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="a2rs")
    sub = p.add_subparsers(dest="command")

    def add_build(bp: argparse.ArgumentParser) -> None:
        bp.add_argument("stem")
        # not required: `--resume-from xml` re-emits from the XML alone (T-024)
        bp.add_argument("--instrument", choices=["guitar", "bass"], default=None)
        bp.add_argument("--tuning", default="E")
        bp.add_argument("--capo", type=int, default=0)
        bp.add_argument("--max-fret", type=int, default=22)
        bp.add_argument("--bpm", type=float, default=None)
        bp.add_argument("--first-beat", type=float, default=None)
        bp.add_argument("--time-signature", default="4/4")
        bp.add_argument("--auto-tuning", action="store_true")
        bp.add_argument("--strict", action="store_true")
        bp.add_argument("--force", action="store_true")
        bp.add_argument("--artist", default=None)
        bp.add_argument("--title", default=None)
        bp.add_argument("--album", default=None)
        bp.add_argument("--year", type=int, default=None)
        bp.add_argument("--art", default=None)
        bp.add_argument("--dlc-key", default=None)
        bp.add_argument("--preview-start", type=float, default=None)
        bp.add_argument("--events-json", default=None)
        bp.add_argument("--audio-wem", default=None)
        bp.add_argument("--audio-length", type=float, default=None)
        bp.add_argument("--audio-wem-preview", default=None)
        bp.add_argument("--audio-offset", type=float, default=0.0)
        bp.add_argument("--drop-early-notes", action="store_true")
        bp.add_argument("--wwise-timeout", type=int, default=600)
        bp.add_argument("--new-ids", action="store_true")
        bp.add_argument("--review", action="store_true")
        bp.add_argument("--resume-from", choices=["transcribe", "xml"], default=None)
        bp.add_argument("--out", default="out")
        bp.add_argument("--work", default=None)
        bp.add_argument("--seed", type=int, default=0)

    b = sub.add_parser("build")
    add_build(b)
    sub.add_parser("verify").add_argument("psarc")
    return p


def main(argv: list[str] | None = None) -> int:
    """maps A2RSError subclasses to exit codes (D-011); honours A2RS_FAULT with A2RS_TESTING=1 (D-024 item 16)."""
    _set_thread_env()
    if argv is None:
        argv = sys.argv[1:]
    # `a2rs STEM …` is an alias of `a2rs build STEM …` (D-011); argparse
    # option strings cannot be shared between parser and subparser, so the
    # alias is a plain argv rewrite.
    if argv and argv[0] not in ("build", "verify", "-h", "--help"):
        argv = ["build", *argv]
    args = _build_parser().parse_args(argv)
    try:
        if args.command == "verify":
            from a2rs.verify import run as verify_run
            report = verify_run(args.psarc, getattr(args, "xml", None))
            return 0 if report.ok else 14
        from a2rs.pipeline import RunArgs, run
        from pathlib import Path as _P
        ns = vars(args)
        ns.pop("command", None)
        num, den = (int(x) for x in ns.pop("time_signature").split("/"))
        for k in ("art", "events_json", "audio_wem", "audio_wem_preview"):
            if ns.get(k):
                ns[k] = _P(ns[k])
        run_args = RunArgs(
            stem=_P(ns.pop("stem")),
            instrument=ns.pop("instrument") or "guitar",
            tuning=ns.pop("tuning"), capo=ns.pop("capo"), max_fret=ns.pop("max_fret"),
            bpm=ns.pop("bpm"), first_beat=ns.pop("first_beat"),
            time_signature=(num, den),
            auto_tuning=ns.pop("auto_tuning"), strict=ns.pop("strict"),
            force=ns.pop("force"), artist=ns.pop("artist"), title=ns.pop("title"),
            album=ns.pop("album"), year=ns.pop("year"), art=ns.pop("art"),
            dlc_key=ns.pop("dlc_key"), preview_start=ns.pop("preview_start"),
            events_json=ns.pop("events_json"), audio_wem=ns.pop("audio_wem"),
            audio_length=ns.pop("audio_length"),
            audio_wem_preview=ns.pop("audio_wem_preview"),
            audio_offset=ns.pop("audio_offset"),
            drop_early_notes=ns.pop("drop_early_notes"),
            wwise_timeout=ns.pop("wwise_timeout"), new_ids=ns.pop("new_ids"),
            review=ns.pop("review"), resume_from=ns.pop("resume_from"),
            out=_P(ns.pop("out")),
            work=_P(ns["work"]) if ns.get("work") else None,
            seed=ns.pop("seed"),
        )
        fault_hook = None
        if os.environ.get("A2RS_TESTING") == "1" and os.environ.get("A2RS_FAULT"):
            stage = os.environ["A2RS_FAULT"]

            def fault_hook(s: str) -> None:
                if s == stage:
                    raise RuntimeError(f"A2RS_FAULT injected at {s}")
        run(run_args, fault_hook=fault_hook)
        return 0
    except A2RSError as exc:
        print(f"a2rs: error: {exc}", file=sys.stderr)
        return exc.exit_code
    except NotImplementedError:
        raise
    except Exception as exc:  # noqa: BLE001 - exit 1 is the D-011 table's "unexpected"
        print(f"a2rs: unexpected error: {exc}", file=sys.stderr)
        return 1
