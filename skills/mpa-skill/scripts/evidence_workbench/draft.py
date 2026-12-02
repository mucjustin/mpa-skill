"""Draft self-check: map draft sentences to registered claims and evidence status.

The researcher tags sentences with claim IDs such as [C0003] (or 【C0003】).
This is a deterministic, heuristic check of *traceability and wording*, not a
judgement of whether the argument is correct.
"""
from __future__ import annotations

import re
from pathlib import Path

from .core import MAX_BYTES, EvidenceError, connect, extract

CLAIM_TAG = re.compile(r"[\[【](C\d{4,})[\]】]")
# Sentence ends: CJK/ASCII terminators, or an English period followed by whitespace
# or end of text (so decimals such as 3.5 and claim tags like [C0001]. stay intact).
SENTENCE_END = re.compile(r"(?<=[。！？!?；;])|(?<=\.)(?=\s|$)|\n")
# Wording that asserts causation; flagged when not backed by a tagged causal claim.
CAUSAL = re.compile(
    r"导致|造成|引起|促使|使得|归因于|决定了|带来了|推动了|促进了|提升了|提高了|降低了|减少了|增加了|"
    r"由于|得益于|\bcaused?\b|\bled to\b|\bresult(?:ed|s)? in\b|\bdue to\b|\bdrives?\b",
    re.IGNORECASE)
# Non-empirical transition / intent phrases that frequently cause false positives in Chinese drafts.
NON_EMPIRICAL_CAUSAL = re.compile(
    r"由于(?:篇幅|时间|条件|资料|数据|权限|研究范围|客观条件)|"
    r"(?:旨在|试图|力图|希望|拟|用以|以期|以促进|以提升|以提高|为提升|为提高|为促进|能够提高|能够提升|有助于|有利于)"
)
# Wording stronger than an MPA case or survey design can usually carry.
OVERCLAIM = re.compile(r"证明了|充分证明|必然|毫无疑问|彻底解决|根本解决|\bprove[sd]?\b|\bundoubtedly\b",
                       re.IGNORECASE)
REFERENCE_HEADING = re.compile(
    r"^(?:#{1,6}\s*)?(?:参考文献|引用文献|References|Bibliography)\s*$",
    re.IGNORECASE,
)
MD_TABLE_SEP = re.compile(r"^\|?(?:\s*:?-{3,}:?\s*\|)+\s*$")
# Standard academic citation markers (bracketed numeric refs, author-year, or CJK inline footnote numbers).
ACADEMIC_CITATION = re.compile(
    r"\[(?:\d+(?:\s*[-,–]\s*\d+)*)\]|"
    r"[（(][^（）()]{1,40}(?:19|20)\d{2}[a-z]?[^（）()]{0,15}[）)]|"
    r"[一-龥”》）]\d{1,3}(?=[。！？!?；;，,]|$)"
)
TERMINAL_PUNCT = ("。", "！", "？", "!", "?", "；", ";", "：", ":", ".")
BLOCK_START = re.compile(
    r"^(?:#{1,6}\s|[-*+]\s|>\s|\||```|~~~|"
    r"(?:第[一二三四五六七八九十\d]+[章节部分]|[一二三四五六七八九十]+、|（[一二三四五六七八九十\d]+）|\(\d+\)|\d+[.、]\s|\d+\s+))"
)


def _join_wrapped(prev: str, nxt: str) -> str:
    if prev and nxt and prev[-1].isascii() and prev[-1].isalnum() and nxt[0].isascii() and nxt[0].isalnum():
        return prev + " " + nxt
    return prev + nxt


def _merge_paragraphs(segments, include_references=False):
    """Merge hard-wrapped lines inside the same paragraph while preserving starting locator."""
    in_fence = False
    buf_loc = None
    buf_text = ""

    def flush():
        nonlocal buf_loc, buf_text
        if buf_loc is not None and buf_text:
            item = (buf_loc, buf_text)
            buf_loc, buf_text = None, ""
            return item
        return None

    for locator, content in segments:
        stripped = content.strip()
        if stripped.startswith(("```", "~~~")):
            emitted = flush()
            if emitted:
                yield emitted
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if not include_references and REFERENCE_HEADING.match(stripped):
            emitted = flush()
            if emitted:
                yield emitted
            break
        if not stripped or stripped.startswith("#") or MD_TABLE_SEP.match(stripped):
            emitted = flush()
            if emitted:
                yield emitted
            continue
        # Standalone page numbers (common in PDF-extracted drafts) break nothing if ignored.
        if stripped.isdigit() and len(stripped) <= 4:
            continue
        if buf_loc is None:
            buf_loc, buf_text = locator, stripped
        elif (not buf_text.endswith(TERMINAL_PUNCT)
              and not BLOCK_START.match(stripped)
              and not buf_text.endswith(("]", "】"))):
            buf_text = _join_wrapped(buf_text, stripped)
        else:
            yield buf_loc, buf_text
            buf_loc, buf_text = locator, stripped
    emitted = flush()
    if emitted:
        yield emitted


def _draft_sentences(path: Path, include_references=False):
    if path.stat().st_size > MAX_BYTES:
        raise EvidenceError("Draft exceeds the 30 MiB limit.")
    _, segments = extract(path)
    for locator, paragraph in _merge_paragraphs(segments, include_references=include_references):
        for piece in SENTENCE_END.split(paragraph):
            sentence = piece.strip()
            if not sentence or sentence.startswith("#"):
                continue
            yield locator, sentence


def _claim_state(conn):
    states = {}
    for claim in conn.execute("SELECT claim_id, kind, statement, status FROM claims"):
        rows = conn.execute(
            "SELECT status, relation FROM evidence WHERE claim_id=? AND status != 'rejected'",
            (claim["claim_id"],)).fetchall()
        states[f"C{claim['claim_id']:04d}"] = {
            "kind": claim["kind"],
            "statement": claim["statement"],
            "status": claim["status"],
            "evidence": len(rows),
            "verified": sum(r["status"] == "verified" for r in rows),
            "disputed": sum(r["status"] == "disputed" for r in rows),
            "challenges": sum(r["relation"] == "challenges" for r in rows),
        }
    return states


def check_draft(workspace, draft_path, include_references=False):
    path = Path(draft_path).expanduser().resolve(strict=True)
    with connect(workspace) as conn:
        states = _claim_state(conn)
    issues, used, sentences, tagged, lit_skipped = [], {}, 0, 0, 0

    def flag(severity, code, where, sentence, claim=None):
        item = {"severity": severity, "code": code, "where": where, "sentence": sentence[:160]}
        if claim:
            item["claim"] = claim
        issues.append(item)

    for where, sentence in _draft_sentences(path, include_references=include_references):
        sentences += 1
        tags = CLAIM_TAG.findall(sentence)
        causal_words = bool(CAUSAL.search(sentence)) and not bool(NON_EMPIRICAL_CAUSAL.search(sentence))
        if tags:
            tagged += 1
        elif causal_words:
            if ACADEMIC_CITATION.search(sentence):
                lit_skipped += 1
            else:
                flag("warning", "untagged_causal_statement", where, sentence)
        if OVERCLAIM.search(sentence):
            flag("warning", "overclaiming_language", where, sentence)
        for cid in tags:
            used[cid] = used.get(cid, 0) + 1
            state = states.get(cid)
            if state is None:
                flag("error", "unknown_claim", where, sentence, cid)
                continue
            if state["status"] == "withdrawn":
                flag("warning", "withdrawn_claim_cited", where, sentence, cid)
                continue
            if state["evidence"] == 0:
                flag("warning", "claim_without_evidence", where, sentence, cid)
            elif state["verified"] == 0:
                flag("info", "evidence_unreviewed", where, sentence, cid)
            if state["disputed"]:
                flag("warning", "disputed_evidence_cited", where, sentence, cid)
            if state["challenges"]:
                flag("info", "counterevidence_exists", where, sentence, cid)
            if causal_words and state["kind"] != "causal":
                flag("warning", "causal_wording_on_noncausal_claim", where, sentence, cid)
    coverage = [{"claim": cid, "kind": s["kind"], "status": s["status"],
                 "cited_in_draft": used.get(cid, 0),
                 "evidence": s["evidence"], "verified": s["verified"]}
                for cid, s in sorted(states.items())]
    unused = [c["claim"] for c in coverage if c["status"] == "active" and not c["cited_in_draft"]]
    return {
        "draft": path.name,
        "sentences": sentences,
        "tagged_sentences": tagged,
        "literature_citations_skipped": lit_skipped,
        "ok": not any(i["severity"] == "error" for i in issues),
        "claim_coverage": coverage,
        "claims_not_used": unused,
        "issues": issues,
        "note": ("Heuristic traceability check. Untagged sentences are not wrong by default; "
                 "flags mark where a reader may ask 'what is the evidence?'."),
    }
