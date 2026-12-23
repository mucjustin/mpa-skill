#!/usr/bin/env python3
"""Run a complete, reproducible evidence-workbench demo (v2.4.0+) in a temporary directory.

Uses only synthetic materials inside docs/examples/demo-run/ and leaves no
.mpa-evidence/ registry behind in the repository.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent
REPO_ROOT = DEMO_DIR.parents[2]
CLI = REPO_ROOT / "skills" / "mpa-skill" / "scripts" / "mpa_evidence.py"


def run_cli(*args: str, expected: int = 0) -> dict:
    proc = subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
    )
    if proc.returncode != expected:
        raise RuntimeError(
            f"Command failed (rc={proc.returncode}, expected={expected}): {args}\n"
            f"STDERR: {proc.stderr}\nSTDOUT: {proc.stdout}"
        )
    return json.loads(proc.stdout) if proc.stdout.strip() else {}


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="mpa-demo-") as td:
        root = Path(td)
        ws = root / "workspace"
        print("1. doctor:", json.dumps(run_cli("doctor"), ensure_ascii=False))
        run_cli("init", str(ws))

        d_policy = run_cli("ingest", str(ws), str(DEMO_DIR / "sources" / "policy-notice.md"))["doc_id"]
        d_field = run_cli("ingest", str(ws), str(DEMO_DIR / "sources" / "field-notes.md"))["doc_id"]

        c1 = run_cli(
            "claim", str(ws),
            "--question", "东城街道试点后平均办结时长是否下降？",
            "--statement", "东城街道窗口平均单件办结由 4.8 天降至 2.1 天",
            "--kind", "fact",
        )["claim_id"]
        c2 = run_cli(
            "claim", str(ws),
            "--question", "办结时长为何下降？",
            "--statement", "一窗通办流程再造推动办结时长下降",
            "--kind", "causal",
        )["claim_id"]
        c3 = run_cli(
            "claim", str(ws),
            "--question", "办结时长为何下降？",
            "--statement", "试点期临时增派后台审批员与周度督办推动办结提速",
            "--kind", "causal",
            "--rival-of", c2,
        )["claim_id"]

        e1 = run_cli(
            "cite", str(ws), "--claim", c1, "--document", d_field, "--locator", "L3",
            "--quote", "平均单件办结由 4.8 天降至 2.1 天", "--relation", "supports",
        )["evidence_id"]
        e2 = run_cli(
            "cite", str(ws), "--claim", c2, "--document", d_policy, "--locator", "L5",
            "--quote", "由 5 个工作日压缩至 2 个工作日", "--relation", "supports",
        )["evidence_id"]
        e3 = run_cli(
            "cite", str(ws), "--claim", c3, "--document", d_field, "--locator", "L4",
            "--quote", "得益于试点期临时增派的 4 名后台人员与区级周度督办", "--relation", "supports",
        )["evidence_id"]
        e4 = run_cli(
            "cite", str(ws), "--claim", c2, "--document", d_field, "--locator", "L5",
            "--quote", "未感受到流程明显简化", "--relation", "challenges",
        )["evidence_id"]

        print("2. list --pending:", json.dumps(run_cli("list", str(ws), "--pending"), ensure_ascii=False))

        # Strict audit fails while items remain unverified.
        strict_before = run_cli("audit", str(ws), "--strict", expected=2)
        print("3. audit --strict (before review):", json.dumps(strict_before["counts"], ensure_ascii=False))

        # Generate a human review sheet, then simulate a researcher's offline edits.
        sheet = root / "review-sheet.md"
        run_cli("review-sheet", str(ws), "--output", str(sheet), "--context", "1")
        edited = sheet.read_text(encoding="utf-8")
        for eid, note in (
            (e1, "已核对合成访谈摘要第3行"),
            (e2, "已核对试点方案第5行"),
            (e3, "已核对竞争性解释原文"),
            (e4, "保留老年群体反面感受"),
        ):
            edited = edited.replace(
                f"<!-- REVIEW_ITEM: {eid} -->\n- Decision: pending\n- Note: ",
                f"<!-- REVIEW_ITEM: {eid} -->\n- Decision: verified\n- Note: {note}",
            )
        sheet.write_text(edited, encoding="utf-8")

        preview = run_cli("review-apply", str(ws), str(sheet), "--reviewer", "示例研究者", "--dry-run")
        print("4. review-apply --dry-run:", len(preview["would_apply"]), "items ready")
        run_cli("review-apply", str(ws), str(sheet), "--reviewer", "示例研究者")

        # Strict audit now passes even with causal claims (causal_design_requires_review is info).
        strict_after = run_cli("audit", str(ws), "--strict", expected=0)
        print("5. audit --strict (after review):", json.dumps({
            "ok": strict_after["ok"],
            "counts": strict_after["counts"],
        }, ensure_ascii=False))

        draft_report = run_cli("check-draft", str(ws), str(DEMO_DIR / "draft-excerpt.md"))
        print("6. check-draft:", json.dumps({
            "ok": draft_report["ok"],
            "sentences": draft_report["sentences"],
            "tagged_sentences": draft_report["tagged_sentences"],
            "issues": draft_report["issues"],
        }, ensure_ascii=False))

        terms = root / "terms.txt"
        terms.write_text("东城街道=A街道\n西郊镇=B镇\n王某=受访者W\n", encoding="utf-8")
        matrix = root / "evidence-matrix.md"
        exp = run_cli(
            "export", str(ws), "--format", "md", "--output", str(matrix),
            "--include-quotes", "--redact-terms", str(terms),
        )
        print("7. export (redacted):", json.dumps(exp, ensure_ascii=False))
        print("\n--- Exported Matrix Preview (first 25 lines) ---")
        print("\n".join(matrix.read_text(encoding="utf-8").splitlines()[:25]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
