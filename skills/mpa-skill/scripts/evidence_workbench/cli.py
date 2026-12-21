"""Command line interface for offline MPA evidence workbench."""
import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

from . import ocr as ocr_mod
from .core import (CLAIM_STATUSES, KINDS, SPINE_LINKS, EvidenceError, add_claim, add_evidence,
                   audit, available_pdf_backends, connect, evidence_ocr_pages, export_registry,
                   import_document, initialize, list_registry, list_segments, ocr_document,
                   progress, review_evidence, split_range, update_claim)
from .draft import check_draft
from .redact import TERMS_TEMPLATE, Redactor, redact_docx
from .review_sheet import apply_review_sheet, generate_review_sheet
from .workspace import initialize_workspace, inspect_environment


SUPPORTED_PYTHON = (3, 10)  # tested and supported minimum
RUNNABLE_PYTHON = (3, 8)  # runnable floor: the bundle uses no 3.10-only syntax


def python_status():
    """Describe the interpreter honestly: supported, merely runnable, or too old."""
    current = sys.version_info
    version = f"{current.major}.{current.minor}.{current.micro}"
    supported = current >= SUPPORTED_PYTHON
    usable = current >= RUNNABLE_PYTHON
    floor = ".".join(map(str, RUNNABLE_PYTHON))
    ceiling = ".".join(map(str, SUPPORTED_PYTHON))
    if supported:
        reason, warnings = "Matches the tested and supported minimum.", []
    elif usable:
        reason = (f"Runs every bundled command (no 3.10-only syntax) but Python {version} "
                  "is below the tested minimum.")
        warnings = [f"Python {version} is below the declared minimum {ceiling}. "
                    "Commands work here, but this interpreter is untested: install "
                    "Python 3.10+ before relying on the result."]
    else:
        reason, warnings = f"Below the runnable floor {floor}.", [
            f"Python {version} is below the runnable floor {floor}; install Python 3.10+."]
    return {"python": version, "python_supported": supported, "python_minimum": ceiling,
            "python_usable": usable, "python_status": reason, "warnings": warnings}


def parser():
    p = argparse.ArgumentParser(prog="mpa-evidence",
        description="Offline evidence registry. Source match is not a causal validity check.")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("doctor", help="Read-only capability and workspace preflight")
    s.add_argument("--workspace", help="Optional existing workspace to inspect")

    s = sub.add_parser("init", help="Initialize private local registry")
    s.add_argument("workspace")

    s = sub.add_parser("ingest", help="Snapshot and index a source")
    s.add_argument("workspace")
    s.add_argument("file")
    s.add_argument("--ocr", action="store_true",
                   help="Offline OCR for low-text PDF pages (needs the optional [ocr] extra)")
    add_ocr_options(s)

    s = sub.add_parser("ocr", help="Fill low-text pages of an imported PDF with offline OCR")
    s.add_argument("workspace")
    s.add_argument("document")
    add_ocr_options(s)

    s = sub.add_parser("segments", help="Search/show exact source locators")
    s.add_argument("workspace")
    s.add_argument("document")
    s.add_argument("--search")
    s.add_argument("--locator")
    s.add_argument("--limit", type=int, default=25)
    s.add_argument("--normalized", action="store_true",
                   help="Ignore whitespace and full/half-width differences when using --search")

    s = sub.add_parser("list", help="Read-only inventory of documents, claims and evidence")
    s.add_argument("workspace")
    s.add_argument("--only", choices=["all", "documents", "claims", "evidence"], default="all")
    s.add_argument("--pending", action="store_true",
                   help="Show only unreviewed evidence or active claims still needing evidence/review")

    s = sub.add_parser("claim", help="Register a research claim or hypothesis")
    s.add_argument("workspace")
    s.add_argument("--question", required=True)
    s.add_argument("--statement", required=True)
    s.add_argument("--kind", choices=sorted(KINDS), default="fact")
    s.add_argument("--rival-of", help="Register this claim as a rival explanation of C####")

    s = sub.add_parser("claim-update", help="Update a claim or mark it withdrawn with a note")
    s.add_argument("workspace")
    s.add_argument("claim")
    s.add_argument("--question")
    s.add_argument("--statement")
    s.add_argument("--kind", choices=sorted(KINDS))
    r_group = s.add_mutually_exclusive_group()
    r_group.add_argument("--rival-of", help="Link this claim as a rival explanation of C####")
    r_group.add_argument("--clear-rival", action="store_true", help="Remove rival link")
    s.add_argument("--status", choices=sorted(CLAIM_STATUSES))
    s.add_argument("--note", help="Audit note (required when withdrawing a claim)")

    s = sub.add_parser("cite", help="Link an exact source quote to a claim")
    s.add_argument("workspace")
    s.add_argument("--claim", required=True)
    s.add_argument("--document", required=True)
    s.add_argument("--locator", required=True,
                   help="Single locator (L3, p.2, para.5, fn.1) or a range such as L3-L5")
    q = s.add_mutually_exclusive_group(required=True)
    q.add_argument("--quote")
    q.add_argument("--quote-file", help="UTF-8 text file holding an exact quote")
    s.add_argument("--relation", choices=["supports", "challenges", "context"],
                   default="supports")
    s.add_argument("--normalized", action="store_true",
                   help="Allow a match that ignores whitespace and full/half-width differences; "
                        "the verbatim source span is stored")

    s = sub.add_parser("review", help="Explicitly record a human review decision")
    s.add_argument("workspace")
    s.add_argument("evidence")
    s.add_argument("--status", choices=["verified", "disputed", "rejected"], required=True)
    s.add_argument("--reviewer", required=True)
    s.add_argument("--note", default="")

    s = sub.add_parser("review-sheet", help="Generate a Markdown review sheet for human verification")
    s.add_argument("workspace")
    s.add_argument("--output", required=True)
    s.add_argument("--all", action="store_true", help="Include already reviewed evidence items")
    s.add_argument("--context", type=int, default=1, help="Adjacent segments before/after target (0..5)")
    s.add_argument("--full-context", action="store_true",
                   help="Include full pages/segments instead of centered excerpts for long segments")
    s.add_argument("--overwrite", action="store_true")

    s = sub.add_parser("review-apply", help="Apply researcher decisions from a completed review sheet")
    s.add_argument("workspace")
    s.add_argument("sheet", help="Completed Markdown review sheet")
    s.add_argument("--reviewer", required=True)
    s.add_argument("--dry-run", action="store_true", help="Preview updates without writing to registry")

    s = sub.add_parser("audit", help="Check source integrity and unresolved gaps")
    s.add_argument("workspace")
    s.add_argument("--json", action="store_true")
    s.add_argument("--strict", action="store_true",
                   help="Also fail (exit 2) when unresolved warnings remain, "
                        "e.g. evidence pending review or a claim without evidence")

    s = sub.add_parser("export", help="Export a privacy-conscious evidence register")
    s.add_argument("workspace")
    s.add_argument("--format", choices=["md", "json"], default="md")
    s.add_argument("--output", required=True)
    s.add_argument("--include-quotes", action="store_true")
    s.add_argument("--overwrite", action="store_true")
    add_redaction_options(s)

    s = sub.add_parser("check-draft", help="Check a draft's [C####] tags against the registry")
    s.add_argument("workspace")
    s.add_argument("draft", help="Draft file (.md, .txt or .docx)")
    s.add_argument("--include-references", action="store_true",
                   help="Also scan lines after a References / 参考文献 heading")

    s = sub.add_parser("progress", help="Show or update MPA Research Spine progress and tasks")
    s.add_argument("workspace")
    s.add_argument("--set", action="append", default=[], metavar="LINK=STATUS",
                   help=f"Links: {', '.join(SPINE_LINKS)}; "
                        "statuses: missing, partial, established, out_of_scope")
    s.add_argument("--note", default="")
    s.add_argument("--todo", help="Add an open task")
    s.add_argument("--done", help="Close task T####")
    s.add_argument("--next", dest="next_task", help="Mark open task T#### as the next step")

    s = sub.add_parser("redact", help="Write a de-identified copy of a UTF-8 text or DOCX file")
    s.add_argument("file", nargs="?", help="Source .txt, .md, .csv or .docx file")
    s.add_argument("--output", help="Destination path for redacted copy")
    s.add_argument("--init-terms", help="Write a starter local redaction terms template to this path")
    s.add_argument("--overwrite", action="store_true")
    add_redaction_options(s, required=True)

    s = sub.add_parser("workspace-init", help="Create workspace folders and a local config file")
    s.add_argument("workspace_root")
    s.add_argument("--config", help="Config path (default: platform config directory)")
    s.add_argument("--zotero", help="Zotero application/executable path")
    s.add_argument("--dry-run", action="store_true")

    s = sub.add_parser("env-check", help="Read-only check of workspace config and Zotero")
    s.add_argument("--config")
    s.add_argument("--no-zotero-probe", action="store_true")
    return p


def add_ocr_options(s):
    s.add_argument("--ocr-max-pages", type=int, default=ocr_mod.DEFAULT_MAX_PAGES,
                   help=f"Refuse to OCR more pages than this (default {ocr_mod.DEFAULT_MAX_PAGES})")
    s.add_argument("--ocr-dpi", type=int, default=ocr_mod.DEFAULT_DPI,
                   help=f"Page render resolution {ocr_mod.MIN_DPI}..{ocr_mod.MAX_DPI} "
                        f"(default {ocr_mod.DEFAULT_DPI})")


def add_redaction_options(s, required=False):
    s.add_argument("--redact", action="store_true", default=required,
                   help="Replace common identifiers (ID, phone, email, document numbers)")
    s.add_argument("--redact-terms",
                   help="UTF-8 file: one term per line, optionally 原词=替代词")
    s.add_argument("--no-auto-patterns", action="store_true",
                   help="Use only --redact-terms, skip automatic patterns")


def build_redactor(args):
    if not (args.redact or args.redact_terms):
        return None
    auto = not args.no_auto_patterns
    if args.redact_terms:
        return Redactor.from_file(args.redact_terms, auto=auto)
    return Redactor(auto=auto)


def write_atomic(output, payload, overwrite):
    out = Path(output).expanduser().resolve()
    if out.exists() and not overwrite:
        raise EvidenceError("Output target exists; use --overwrite explicitly.")
    if not out.parent.is_dir():
        raise EvidenceError("Output parent directory does not exist.")
    handle, temp_name = tempfile.mkstemp(prefix=".mpa-export-", dir=str(out.parent))
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(payload)
        os.replace(temp_name, out)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
    return out


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.command == "doctor":
            root = Path(__file__).resolve().parent.parent
            workspace_db = None
            if args.workspace is not None:
                workspace_db = (
                    Path(args.workspace).expanduser().resolve() /
                    ".mpa-evidence" / "registry.sqlite3"
                )
            pdf_backends = available_pdf_backends()
            result = {
                **python_status(),
                "sqlite_available": True,
                "bundled_scripts": str(root),
                "text_formats": [".txt", ".md", ".csv", ".docx"],
                "pdf_text_available": bool(pdf_backends),
                "pdf_backends": pdf_backends,
                "pdf_preferred_backend": pdf_backends[0] if pdf_backends else None,
                "pdf_requires_optional_dependency": True,
                **ocr_mod.ocr_status(),
                "workspace_initialized": (
                    workspace_db.is_file() if workspace_db is not None else None
                ),
                "read_only": True,
            }
        elif args.command == "init":
            result = {"registry": initialize(args.workspace)}
        elif args.command == "ingest":
            result = import_document(args.workspace, args.file, ocr=args.ocr,
                                     ocr_max_pages=args.ocr_max_pages, ocr_dpi=args.ocr_dpi)
        elif args.command == "ocr":
            result = ocr_document(args.workspace, args.document,
                                  max_pages=args.ocr_max_pages, dpi=args.ocr_dpi)
        elif args.command == "segments":
            if args.limit <= 0 or args.limit > 1000:
                raise EvidenceError("--limit must be 1..1000.")
            result = list_segments(args.workspace, args.document,
                                   args.search, args.locator, args.limit,
                                   normalized=args.normalized)
        elif args.command == "list":
            result = list_registry(args.workspace, only=args.only, pending_only=args.pending)
        elif args.command == "claim":
            result = {"claim_id": add_claim(args.workspace, args.question,
                                            args.statement, args.kind, args.rival_of)}
        elif args.command == "claim-update":
            result = update_claim(
                args.workspace, args.claim,
                question=args.question, statement=args.statement, kind=args.kind,
                rival_of=args.rival_of, clear_rival=args.clear_rival,
                status=args.status, note=args.note,
            )
        elif args.command == "cite":
            quote = args.quote if args.quote is not None else Path(args.quote_file).read_text(encoding="utf-8-sig")
            evidence_id = add_evidence(args.workspace, args.claim, args.document, args.locator,
                                       quote, args.relation, normalized=args.normalized)
            result = {"evidence_id": evidence_id}
            start, end = split_range(args.locator)
            with connect(args.workspace) as conn:
                ocr_pages = evidence_ocr_pages(conn, args.document, start, end)
            if ocr_pages:
                result.update({"ocr_derived": True, "ocr_pages": ocr_pages,
                               "note": "Quote comes from OCR-recognized text; check it against "
                                       "the original page image. A match is not verification."})
        elif args.command == "review":
            result = {"evidence_id": review_evidence(args.workspace, args.evidence, args.status,
                                                     args.reviewer, args.note), "status": args.status}
        elif args.command == "review-sheet":
            payload, count = generate_review_sheet(
                args.workspace, include_all=args.all, context_segments=args.context,
                full_context=args.full_context,
            )
            out = write_atomic(args.output, payload, args.overwrite)
            result = {"sheet": str(out), "items": count, "include_all": args.all,
                      "note": "Fill Decision fields manually after checking originals; models must not mark verified."}
        elif args.command == "review-apply":
            result = apply_review_sheet(
                args.workspace, args.sheet, args.reviewer, dry_run=args.dry_run
            )
        elif args.command == "audit":
            result = audit(args.workspace, strict=args.strict)
        elif args.command == "export":
            redactor = build_redactor(args)
            payload = export_registry(args.workspace, args.format, args.include_quotes, redactor)
            out = write_atomic(args.output, payload, args.overwrite)
            result = {"exported": str(out), "format": args.format,
                      "quotes_included": args.include_quotes,
                      "redaction": redactor.summary() if redactor else None}
        elif args.command == "check-draft":
            result = check_draft(args.workspace, args.draft,
                                 include_references=args.include_references)
        elif args.command == "progress":
            result = progress(args.workspace, args.set, args.note, args.todo, args.done,
                              args.next_task)
        elif args.command == "redact":
            if args.init_terms:
                out = write_atomic(args.init_terms, TERMS_TEMPLATE, args.overwrite)
                result = {"terms_template": str(out),
                          "note": "Keep this terms file private and outside public repositories."}
            else:
                if not args.file or not args.output:
                    raise EvidenceError("redact requires FILE and --output (or use --init-terms PATH).")
                source = Path(args.file).expanduser()
                ext = source.suffix.lower()
                if ext not in (".txt", ".md", ".csv", ".docx"):
                    raise EvidenceError("redact accepts UTF-8 .txt, .md, .csv or .docx files.")
                redactor = build_redactor(args)
                if ext == ".docx":
                    out = redact_docx(source, args.output, redactor, args.overwrite)
                else:
                    out = write_atomic(args.output,
                                       redactor.text(source.read_text(encoding="utf-8-sig")),
                                       args.overwrite)
                result = {"redacted": str(out), **redactor.summary(),
                          "note": "Review the output before sharing; patterns are not exhaustive."}
        elif args.command == "workspace-init":
            result = initialize_workspace(args.workspace_root, args.config, args.zotero,
                                          args.dry_run)
        else:
            result = inspect_environment(args.config, probe_zotero=not args.no_zotero_probe)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if args.command in ("audit", "check-draft") and not result["ok"]:
            return 2
        return 0
    except (EvidenceError, FileNotFoundError, PermissionError, OSError,
            UnicodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
