"""Human-friendly Markdown review sheet for batch researcher verification.

The sheet presents each pending evidence link alongside its surrounding source
context so the researcher can inspect and decide offline, then apply decisions
back through `review-apply`. Models must NEVER fill `Decision: verified` on the
researcher's behalf.
"""
from __future__ import annotations

import re
from pathlib import Path

from .core import (EvidenceError, connect, evidence_ocr_pages, format_locator, ocr_locators,
                   review_evidence)

ITEM_MARKER = re.compile(r"<!--\s*REVIEW_ITEM:\s*(E\d{4,})\s*-->")
DECISION_LINE = re.compile(r"^\s*-\s*Decision\s*:\s*(.*)$", re.IGNORECASE)
NOTE_LINE = re.compile(r"^\s*-\s*Note\s*:\s*(.*)$", re.IGNORECASE)
VALID_DECISIONS = {"pending", "verified", "disputed", "rejected"}
MAX_NEIGHBOR_CHARS = 240
TARGET_EXCERPT_THRESHOLD = 450
TARGET_EXCERPT_RADIUS = 180


def _excerpt_target(text: str, quote: str, full_context: bool) -> str:
    if full_context or len(text) <= TARGET_EXCERPT_THRESHOLD:
        return text
    idx = text.find(quote)
    if idx < 0:
        return text[:TARGET_EXCERPT_THRESHOLD] + " [excerpt truncated; use --full-context for full page]"
    start = max(0, idx - TARGET_EXCERPT_RADIUS)
    end = min(len(text), idx + len(quote) + TARGET_EXCERPT_RADIUS)
    prefix = "[... preceding text omitted] " if start > 0 else ""
    suffix = " [following text omitted ...]" if end < len(text) else ""
    return f"{prefix}{text[start:end]}{suffix}"


def _excerpt_neighbor(text: str, position: str, full_context: bool) -> str:
    if full_context or len(text) <= MAX_NEIGHBOR_CHARS:
        return text
    if position == "before":
        return "[... earlier text omitted] " + text[-MAX_NEIGHBOR_CHARS:]
    return text[:MAX_NEIGHBOR_CHARS] + " [later text omitted ...]"


def _context_window(conn, doc_id: str, start_locator: str, end_locator: str | None,
                    context_segments: int, quote: str = "",
                    full_context: bool = False) -> list[tuple[str, str, bool]]:
    start_row = conn.execute(
        "SELECT rowid FROM segments WHERE doc_id=? AND locator=?",
        (doc_id, start_locator),
    ).fetchone()
    if start_row is None:
        return []
    end_id = start_row["rowid"]
    if end_locator:
        end_row = conn.execute(
            "SELECT rowid FROM segments WHERE doc_id=? AND locator=?",
            (doc_id, end_locator),
        ).fetchone()
        if end_row is not None:
            end_id = end_row["rowid"]
    lo = max(1, start_row["rowid"] - context_segments)
    hi = end_id + context_segments
    rows = conn.execute(
        "SELECT rowid, locator, content FROM segments "
        "WHERE doc_id=? AND rowid BETWEEN ? AND ? ORDER BY rowid",
        (doc_id, lo, hi),
    ).fetchall()
    out = []
    for row in rows:
        is_target = start_row["rowid"] <= row["rowid"] <= end_id
        text = row["content"]
        if is_target:
            text = _excerpt_target(text, quote, full_context)
        elif row["rowid"] < start_row["rowid"]:
            text = _excerpt_neighbor(text, "before", full_context)
        else:
            text = _excerpt_neighbor(text, "after", full_context)
        out.append((row["locator"], text, is_target))
    return out


def generate_review_sheet(workspace, *, include_all: bool = False,
                          context_segments: int = 1,
                          full_context: bool = False) -> tuple[str, int]:
    """Build a Markdown review sheet for human verification; return (markdown, item_count)."""
    if context_segments < 0 or context_segments > 5:
        raise EvidenceError("--context must be between 0 and 5.")
    with connect(workspace) as conn:
        rows = conn.execute(
            """SELECT e.*, d.name AS doc_name, c.question, c.statement, c.kind, c.status AS claim_status
               FROM evidence e
               JOIN documents d ON d.doc_id = e.doc_id
               JOIN claims c ON c.claim_id = e.claim_id
               WHERE c.status = 'active'
               ORDER BY e.evidence_id"""
        ).fetchall()
        selected = [r for r in rows if include_all or r["status"] == "unverified"]
        lines = [
            "# 人工证据复核单 (Evidence Review Sheet)",
            "",
            "> **复核铁律**：仅研究者本人对照原始材料核实后填写 `Decision`（可填 `pending` / `verified` / `disputed` / `rejected`）。",
            "> 选 `disputed` 或 `rejected` 时必须在 `Note` 写明理由。**模型不得代替研究者填写 `verified`。**",
            "> 填好后运行：`python \"<skill-root>/scripts/mpa_evidence.py\" review-apply \"<workspace>\" \"<本文件>\" --reviewer \"你的署名\"`",
            "",
            f"待复核条目数：{len(selected)}",
            "",
        ]
        if not selected:
            lines.append("当前没有需要人工复核的条目。")
            return "\n".join(lines) + "\n", 0

        for row in selected:
            eid = f"E{row['evidence_id']:04d}"
            cid = f"C{row['claim_id']:04d}"
            loc = format_locator(row["locator"], row["locator_end"])
            current_decision = "pending" if row["status"] == "unverified" else row["status"]
            lines += [
                "---",
                "",
                f"## {eid} → {cid} ({row['kind']} · {row['relation']})",
                f"- **研究问题**：{row['question']}",
                f"- **论断陈述**：{row['statement']}",
                f"- **来源文档**：`{row['doc_id']}` ({row['doc_name']})",
                f"- **定位**：`{loc}` · 匹配模式：`{row['match_mode']}` · 当前状态：`{row['status']}`",
            ]
            ocr_pages = evidence_ocr_pages(conn, row["doc_id"], row["locator"], row["locator_end"])
            if ocr_pages:
                lines.append(
                    f"- **【OCR 文本】**：{', '.join(ocr_pages)} 的文字由离线 OCR 识别，不是原文文字层。"
                    "请打开原 PDF 对应页的图像逐字核对，识别错误时选 `disputed` 或 `rejected` 并写明。")
            if row["match_mode"] == "normalized":
                lines.append("- **特别提示**：该引文经 `--normalized` 忽略空白/全半角匹配，请务必核对原文语境无歧义。")
            lines += [
                "",
                "**登记引文**：",
                "",
                "```text",
                row["quote"],
                "```",
                "",
                "**原文定位及上下文**：",
                "",
            ]
            window = _context_window(
                conn, row["doc_id"], row["locator"], row["locator_end"],
                context_segments, quote=row["quote"], full_context=full_context,
            )
            ocr_locs = ocr_locators(conn, row["doc_id"])
            for seg_loc, seg_text, is_target in window:
                tag = " **[目标定位]**" if is_target else ""
                if seg_loc in ocr_locs:
                    tag += " **[OCR 文本，须对照原件图像]**"
                safe_text = seg_text.replace("\n", "\n> ")
                lines.append(f"> `{seg_loc}`{tag}: {safe_text}")
            lines += [
                "",
                f"<!-- REVIEW_ITEM: {eid} -->",
                f"- Decision: {current_decision}",
                f"- Note: {row['note']}",
                "",
            ]
        return "\n".join(lines) + "\n", len(selected)


def parse_review_sheet(text: str) -> list[dict]:
    """Parse REVIEW_ITEM blocks from a researcher-edited Markdown review sheet."""
    entries = []
    seen = set()
    current = None
    for raw_line in text.splitlines():
        marker = ITEM_MARKER.search(raw_line)
        if marker:
            if current is not None:
                entries.append(current)
            eid = marker.group(1)
            if eid in seen:
                raise EvidenceError(f"Duplicate review item in sheet: {eid}")
            seen.add(eid)
            current = {"evidence_id": eid, "decision": None, "note": ""}
            continue
        if current is None:
            continue
        if raw_line.strip() == "---" or raw_line.startswith("## "):
            entries.append(current)
            current = None
            continue
        m_dec = DECISION_LINE.match(raw_line)
        if m_dec:
            raw_val = m_dec.group(1).strip().strip("`").lower()
            if raw_val not in VALID_DECISIONS:
                raise EvidenceError(
                    f"Invalid Decision {raw_val!r} for {current['evidence_id']}. "
                    f"Use one of: {', '.join(sorted(VALID_DECISIONS))}."
                )
            current["decision"] = raw_val
            continue
        m_note = NOTE_LINE.match(raw_line)
        if m_note:
            current["note"] = m_note.group(1).strip()
    if current is not None:
        entries.append(current)
    if not entries:
        raise EvidenceError("No <!-- REVIEW_ITEM: E#### --> blocks found in review sheet.")
    return entries


def apply_review_sheet(workspace, sheet_path, reviewer: str, dry_run: bool = False) -> dict:
    """Apply researcher decisions from a Markdown review sheet into the registry."""
    if not reviewer or not reviewer.strip():
        raise EvidenceError("Reviewer name is required for review-apply.")
    path = Path(sheet_path).expanduser().resolve(strict=True)
    entries = parse_review_sheet(path.read_text(encoding="utf-8-sig"))
    applied, skipped = [], []
    # Validate all entries up front before mutating anything so a bad row fails atomically.
    pending_updates = []
    for item in entries:
        decision = item["decision"]
        if decision is None or decision == "pending":
            skipped.append({"evidence_id": item["evidence_id"], "reason": "pending"})
            continue
        if decision in ("disputed", "rejected") and not item["note"]:
            raise EvidenceError(
                f"{item['evidence_id']} marked {decision!r} requires a non-empty Note."
            )
        pending_updates.append(item)

    if dry_run:
        return {
            "sheet": path.name,
            "reviewer": reviewer.strip(),
            "dry_run": True,
            "would_apply": [
                {"evidence_id": i["evidence_id"], "status": i["decision"], "note": i["note"]}
                for i in pending_updates
            ],
            "skipped": skipped,
        }

    for item in pending_updates:
        eid = review_evidence(
            workspace, item["evidence_id"], item["decision"], reviewer.strip(), item["note"]
        )
        applied.append({"evidence_id": eid, "status": item["decision"], "note": item["note"]})
    return {
        "sheet": path.name,
        "reviewer": reviewer.strip(),
        "dry_run": False,
        "applied": applied,
        "skipped": skipped,
    }
