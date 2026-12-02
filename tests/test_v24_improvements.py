"""Tests for P0/P1 workbench improvements: strict causal gate, single-pass redaction,
DOCX redaction, list/claim-update (schema v3), check-draft noise reduction, and review sheets.
All sources are synthetic.
"""
import contextlib
import io
import json
import sqlite3
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "mpa-skill" / "scripts"))
from evidence_workbench import cli as cli_mod
from evidence_workbench import core
from evidence_workbench.cli import main
from evidence_workbench.draft import check_draft
from evidence_workbench.redact import Redactor, redact_docx
from evidence_workbench.review_sheet import apply_review_sheet, generate_review_sheet

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def run_cli(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main([str(a) for a in argv])
    parsed = json.loads(out.getvalue()) if out.getvalue().strip() else None
    return code, parsed, err.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.ws = self.root / "ws"
        core.initialize(self.ws)

    def source(self, name, text):
        p = self.root / name
        p.write_text(text, encoding="utf-8")
        return core.import_document(self.ws, p)["doc_id"]


class TestStrictCausalGate(Base):
    def test_causal_claim_with_verified_rival_passes_strict_audit(self):
        doc = self.source("case.txt", "试点社区投诉下降。\n同期上级加大督查力度。\n")
        main_c = core.add_claim(self.ws, "为何下降", "试点导致投诉下降", "causal")
        rival_c = core.add_claim(self.ws, "为何下降", "督查导致投诉下降", "causal", rival_of=main_c)
        e1 = core.add_evidence(self.ws, main_c, doc, "L1", "投诉下降")
        e2 = core.add_evidence(self.ws, rival_c, doc, "L2", "加大督查力度")
        # Still unverified -> strict must fail.
        self.assertFalse(core.audit(self.ws, strict=True)["ok"])
        core.review_evidence(self.ws, e1, "verified", "R1", "核对原文")
        core.review_evidence(self.ws, e2, "verified", "R1", "核对原文")
        report = core.audit(self.ws, strict=True)
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["counts"]["error"], 0)
        self.assertEqual(report["counts"]["warning"], 0)
        self.assertGreaterEqual(report["counts"]["info"], 2)
        self.assertIn("causal_design_requires_review", [i["code"] for i in report["issues"]])
        code, _, err = run_cli("audit", self.ws, "--strict")
        self.assertEqual(code, 0, err)


class TestRedactionUpgrades(Base):
    def test_single_pass_prevents_chained_replacement_collision(self):
        r = Redactor({"张伟": "科长A", "科长": "[职位]"}, auto=False)
        out = r.text("张伟向科长汇报工作。")
        self.assertEqual(out, "科长A向[职位]汇报工作。")
        self.assertEqual(r.summary()["replacements"], 2)

    def test_extended_auto_patterns_uscc_and_bank_card(self):
        r = Redactor(auto=True)
        text = "单位信用代码 91110108MA0123456X，专用账户 6222021001123456789，普通年份2024统计值12345678。"
        cleaned = r.text(text)
        self.assertIn("[统一社会信用代码]", cleaned)
        self.assertIn("[银行卡号]", cleaned)
        self.assertNotIn("91110108MA0123456X", cleaned)
        self.assertNotIn("6222021001123456789", cleaned)
        self.assertIn("12345678", cleaned)

    def test_docx_redaction_catches_terms_split_across_runs(self):
        src = self.root / "interview.docx"
        body = (
            f'<w:document xmlns:w="{W}"><w:body>'
            '<w:p><w:r><w:t>受访人张</w:t></w:r><w:r><w:t>三（13812345678）</w:t></w:r></w:p>'
            '<w:p><w:r><w:t>无敏感信息段落。</w:t></w:r></w:p>'
            '</w:body></w:document>'
        )
        fn = (
            f'<w:footnotes xmlns:w="{W}">'
            '<w:footnote w:id="1"><w:p><w:r><w:t>城东街道备忘录</w:t></w:r></w:p></w:footnote>'
            '</w:footnotes>'
        )
        with zipfile.ZipFile(src, "w") as zf:
            zf.writestr("word/document.xml", body)
            zf.writestr("word/footnotes.xml", fn)
        terms = self.root / "terms.txt"
        terms.write_text("张三=受访者A\n城东街道=A街道\n", encoding="utf-8")
        out = self.root / "interview.redacted.docx"
        code, result, err = run_cli("redact", src, "--output", out, "--redact-terms", terms)
        self.assertEqual(code, 0, err)
        self.assertGreaterEqual(result["replacements"], 3)
        with zipfile.ZipFile(out, "r") as zf:
            doc_xml = zf.read("word/document.xml").decode("utf-8")
            fn_xml = zf.read("word/footnotes.xml").decode("utf-8")
        self.assertIn("受访者A", doc_xml)
        self.assertIn("[手机号]", doc_xml)
        self.assertNotIn("13812345678", doc_xml)
        self.assertIn("A街道", fn_xml)
        self.assertNotIn("城东街道", fn_xml)
        # Re-extract via core to make sure the redacted DOCX remains valid for ingest.
        _, segments = core.extract(out)
        self.assertEqual(segments[0][1], "受访人受访者A（[手机号]）")

    def test_init_terms_template_and_in_place_refusal(self):
        tpl = self.root / "starter-terms.txt"
        code, result, err = run_cli("redact", "--init-terms", tpl)
        self.assertEqual(code, 0, err)
        self.assertTrue(tpl.is_file())
        self.assertIn("原词=替代词", tpl.read_text(encoding="utf-8"))
        # Refusing in-place overwrite on DOCX
        src = self.root / "same.docx"
        with zipfile.ZipFile(src, "w") as zf:
            zf.writestr("word/document.xml", f'<w:document xmlns:w="{W}"><w:body><w:p/></w:body></w:document>')
        with self.assertRaisesRegex(core.EvidenceError, "in place"):
            redact_docx(src, src, Redactor(auto=True), overwrite=True)


class TestListClaimUpdateAndMigration(Base):
    def test_list_and_claim_update_with_soft_withdraw(self):
        doc = self.source("policy.txt", "试点区启动流程再造。\n")
        c1 = core.add_claim(self.ws, "是否启动", "试点区启动了流程再造", "fact")
        c2 = core.add_claim(self.ws, "误录", "待删除的误录论断", "causal")
        e1 = core.add_evidence(self.ws, c1, doc, "L1", "启动流程再造")

        code, inv, err = run_cli("list", self.ws, "--pending")
        self.assertEqual(code, 0, err)
        self.assertEqual(len(inv["evidence"]), 1)
        self.assertEqual(inv["evidence"][0]["evidence_id"], e1)

        # Update c1 wording & kind
        code, updated, err = run_cli(
            "claim-update", self.ws, c1, "--kind", "inference", "--statement", "试点区推进流程再造"
        )
        self.assertEqual(code, 0, err)
        self.assertEqual(updated["kind"], "inference")
        self.assertEqual(updated["statement"], "试点区推进流程再造")

        # Withdraw requires note
        code, _, _ = run_cli("claim-update", self.ws, c2, "--status", "withdrawn")
        self.assertEqual(code, 2)
        code, withdrawn, err = run_cli(
            "claim-update", self.ws, c2, "--status", "withdrawn", "--note", "录入重复，改用 C0001"
        )
        self.assertEqual(code, 0, err)
        self.assertEqual(withdrawn["status"], "withdrawn")

        # After verifying e1, strict audit passes even though c2 had no evidence/rival
        core.review_evidence(self.ws, e1, "verified", "R1")
        report = core.audit(self.ws, strict=True)
        self.assertTrue(report["ok"], report)
        md = core.export_registry(self.ws, "md")
        self.assertIn("[withdrawn] 待删除的误录论断", md)

    def test_v2_registry_migrates_to_v3(self):
        legacy = self.root / "v2_ws"
        store = legacy / core.STORE
        (store / "sources").mkdir(parents=True)
        conn = sqlite3.connect(store / core.DB_FILE)
        conn.executescript("""
            CREATE TABLE documents (doc_id TEXT PRIMARY KEY, sha256 TEXT NOT NULL UNIQUE, name TEXT NOT NULL,
              format TEXT NOT NULL, extractor TEXT NOT NULL, imported_at TEXT NOT NULL, relative_source TEXT NOT NULL);
            CREATE TABLE segments (doc_id TEXT NOT NULL, locator TEXT NOT NULL, content TEXT NOT NULL,
              PRIMARY KEY (doc_id, locator));
            CREATE TABLE claims (claim_id INTEGER PRIMARY KEY AUTOINCREMENT, question TEXT NOT NULL,
              statement TEXT NOT NULL, kind TEXT NOT NULL, created_at TEXT NOT NULL, rival_of INTEGER);
            CREATE TABLE evidence (evidence_id INTEGER PRIMARY KEY AUTOINCREMENT, claim_id INTEGER NOT NULL,
              doc_id TEXT NOT NULL, locator TEXT NOT NULL, quote TEXT NOT NULL, relation TEXT NOT NULL,
              status TEXT NOT NULL DEFAULT 'unverified', reviewer TEXT, reviewed_at TEXT,
              note TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL, locator_end TEXT,
              match_mode TEXT NOT NULL DEFAULT 'exact');
            CREATE TABLE spine_progress (link TEXT PRIMARY KEY, status TEXT NOT NULL, note TEXT NOT NULL DEFAULT '',
              updated_at TEXT NOT NULL);
            CREATE TABLE tasks (task_id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT NOT NULL,
              status TEXT NOT NULL DEFAULT 'open', is_next INTEGER NOT NULL DEFAULT 0,
              created_at TEXT NOT NULL, done_at TEXT);
            INSERT INTO claims(question,statement,kind,created_at) VALUES ('q','s','fact','t');
            PRAGMA user_version = 2;
        """)
        conn.commit()
        conn.close()
        inv = core.list_registry(legacy, only="claims")
        self.assertEqual(inv["claims"][0]["status"], "active")
        with core.connect(legacy) as conn2:
            self.assertEqual(conn2.execute("PRAGMA user_version").fetchone()[0], core.SCHEMA_VERSION)


class TestDraftNoiseReduction(Base):
    def test_skips_code_blocks_references_and_non_empirical_transitions(self):
        doc = self.source("src.txt", "流程压缩至一天。\n")
        c1 = core.add_claim(self.ws, "耗时", "流程压缩", "fact")
        c2 = core.add_claim(self.ws, "废弃", "废弃论断", "fact")
        core.update_claim(self.ws, c2, status="withdrawn", note="不再采用")
        core.add_evidence(self.ws, c1, doc, "L1", "流程压缩至一天")
        draft = self.root / "paper.md"
        draft.write_text(
            "# 第一章\n"
            "由于篇幅所限，本文仅讨论基层窗口。\n"
            "该政策旨在提升政务服务效率。\n"
            f"窗口办理耗时缩短[{c1}]。\n"
            f"误引了已撤回论断[{c2}]。\n"
            "```python\n"
            "# 代码导致变量增加\n"
            "```\n"
            "| 指标 | 说明 |\n"
            "|---|---|\n"
            "## 参考文献\n"
            "[1] 张某某. 数字化改革如何提升了基层治理效能[J]. 中国行政管理, 2024.\n",
            encoding="utf-8",
        )
        report = check_draft(self.ws, draft)
        codes = [i["code"] for i in report["issues"]]
        self.assertNotIn("untagged_causal_statement", codes)
        self.assertIn("withdrawn_claim_cited", codes)
        # Opting into --include-references catches the reference line
        report_with_refs = check_draft(self.ws, draft, include_references=True)
        self.assertIn("untagged_causal_statement", [i["code"] for i in report_with_refs["issues"]])


class TestReviewSheetWorkflow(Base):
    def test_generate_dry_run_and_apply_review_sheet(self):
        doc = self.source("minutes.md", "背景说明第一行。\n会议决定设立协调小组。\n后续跟进第三行。\n")
        c1 = core.add_claim(self.ws, "是否设立小组", "会议决定设立协调小组", "fact")
        e1 = core.add_evidence(self.ws, c1, doc, "L2", "设立协调小组")
        e2 = core.add_evidence(self.ws, c1, doc, "L2", "会议决定设立协调小组", "context")

        sheet = self.root / "review.md"
        code, gen, err = run_cli("review-sheet", self.ws, "--output", sheet, "--context", "1")
        self.assertEqual(code, 0, err)
        self.assertEqual(gen["items"], 2)
        text = sheet.read_text(encoding="utf-8")
        self.assertIn("背景说明第一行。", text)
        self.assertIn("**[目标定位]**", text)
        self.assertIn("后续跟进第三行。", text)

        # Simulate researcher editing the sheet: verify E0001, dispute E0002 with note
        edited = text.replace(
            f"<!-- REVIEW_ITEM: {e1} -->\n- Decision: pending\n- Note: ",
            f"<!-- REVIEW_ITEM: {e1} -->\n- Decision: verified\n- Note: 已核对原始纪要第2行",
        ).replace(
            f"<!-- REVIEW_ITEM: {e2} -->\n- Decision: pending\n- Note: ",
            f"<!-- REVIEW_ITEM: {e2} -->\n- Decision: disputed\n- Note: 需核实签发日期",
        )
        sheet.write_text(edited, encoding="utf-8")

        # Dry run does not mutate DB
        code, preview, err = run_cli("review-apply", self.ws, sheet, "--reviewer", "研究者甲", "--dry-run")
        self.assertEqual(code, 0, err)
        self.assertEqual(len(preview["would_apply"]), 2)
        self.assertEqual(core.list_registry(self.ws, only="evidence", pending_only=True)["evidence"][0]["status"], "unverified")

        # Actual apply
        code, applied, err = run_cli("review-apply", self.ws, sheet, "--reviewer", "研究者甲")
        self.assertEqual(code, 0, err)
        self.assertEqual(len(applied["applied"]), 2)
        evs = {e["evidence_id"]: e for e in core.list_registry(self.ws, only="evidence")["evidence"]}
        self.assertEqual(evs[e1]["status"], "verified")
        self.assertEqual(evs[e2]["status"], "disputed")
        self.assertEqual(evs[e2]["note"], "需核实签发日期")

    def test_review_apply_rejects_disputed_without_note_atomically(self):
        doc = self.source("m.md", "原文内容。\n")
        c1 = core.add_claim(self.ws, "问题", "陈述")
        e1 = core.add_evidence(self.ws, c1, doc, "L1", "原文内容")
        md, _ = generate_review_sheet(self.ws)
        bad = md.replace("- Decision: pending", "- Decision: disputed")
        sheet = self.root / "bad-review.md"
        sheet.write_text(bad, encoding="utf-8")
        with self.assertRaisesRegex(core.EvidenceError, "non-empty Note"):
            apply_review_sheet(self.ws, sheet, "研究者甲")
        self.assertEqual(core.list_registry(self.ws, only="evidence")["evidence"][0]["status"], "unverified")


class TestPdfBackendPriority(Base):
    def test_doctor_reports_pdf_backends_and_priority(self):
        with mock.patch.object(cli_mod, "available_pdf_backends", return_value=["pymupdf", "pypdf"]):
            code, res, err = run_cli("doctor")
        self.assertEqual(code, 0, err)
        self.assertTrue(res["pdf_text_available"])
        self.assertEqual(res["pdf_backends"], ["pymupdf", "pypdf"])
        self.assertEqual(res["pdf_preferred_backend"], "pymupdf")

        with mock.patch.object(cli_mod, "available_pdf_backends", return_value=[]):
            code, res_empty, err = run_cli("doctor")
        self.assertEqual(code, 0, err)
        self.assertFalse(res_empty["pdf_text_available"])
        self.assertEqual(res_empty["pdf_backends"], [])
        self.assertIsNone(res_empty["pdf_preferred_backend"])

    def test_extract_pdf_selects_highest_priority_backend(self):
        fake_pdf = self.root / "sample.pdf"
        fake_pdf.write_bytes(b"%PDF-1.4\n")
        with mock.patch.object(core, "available_pdf_backends", return_value=["pymupdf", "pdfplumber", "pypdf"]), \
             mock.patch.object(core, "_extract_pdf_pymupdf", return_value=("pymupdf-pages-v1", [("p.1", "政策正文")])) as m_fitz:
            extractor, segs = core.extract(fake_pdf)
        self.assertEqual(extractor, "pymupdf-pages-v1")
        self.assertEqual(segs, [("p.1", "政策正文")])
        m_fitz.assert_called_once()

        with mock.patch.object(core, "available_pdf_backends", return_value=["pdfplumber", "pypdf"]), \
             mock.patch.object(core, "_extract_pdf_pdfplumber", return_value=("pdfplumber-pages-v1", [("p.1", "正文")])) as m_plumb:
            extractor2, _ = core.extract(fake_pdf)
        self.assertEqual(extractor2, "pdfplumber-pages-v1")
        m_plumb.assert_called_once()

        with mock.patch.object(core, "available_pdf_backends", return_value=[]):
            with self.assertRaisesRegex(core.EvidenceError, "pymupdf, pdfplumber, or pypdf"):
                core.extract(fake_pdf)


class TestV241FieldPolish(Base):
    def test_pdf_ingest_reports_low_text_pages(self):
        fake_pdf = self.root / "mixed.pdf"
        fake_pdf.write_bytes(b"%PDF-1.4\n")
        pages = [
            ("p.1", "封面标题"),
            ("p.2", "这是一页包含足够多正文内容的正式政策分析报告，超过四十个字符因此不会被标记为低文本页。"),
            ("p.3", "附录二：扫描件"),
        ]
        with mock.patch.object(core, "extract", return_value=("pymupdf-pages-v1", pages)):
            res = core.import_document(self.ws, fake_pdf)
        self.assertEqual(res["low_text_pages"], ["p.1", "p.3"])
        self.assertIn("scanned", res["note"])

    def test_segments_normalized_search_and_centered_preview(self):
        long_text = ("前文填充" * 120) + "政府动用政治维稳\n经费支出垫付。" + ("后文填充" * 120)
        doc = self.source("wrapped.txt", long_text)
        # Exact search fails on line break, normalized succeeds and centers preview on match
        p_exact = core.list_segments(self.ws, doc, search="政治维稳经费")
        self.assertEqual(p_exact, [])
        # Put the wrapped text inside a single multi-line PDF-style segment to verify normalized match
        with core.connect(self.ws) as conn:
            conn.execute("INSERT INTO segments VALUES (?,?,?)", (doc, "p.99", long_text))
        code, hits, err = run_cli("segments", self.ws, doc, "--search", "政治维稳经费", "--normalized")
        self.assertEqual(code, 0, err)
        self.assertEqual([h["locator"] for h in hits], ["p.99"])
        self.assertIn("政治维稳", hits[0]["content"])
        self.assertIn("preview only", hits[0]["content"])

    def test_review_sheet_centers_long_target_and_supports_full_context(self):
        prev_page = "前页开头。" + ("甲" * 300) + "前页结尾关键句。"
        target_page = ("乙" * 320) + "目标逐字引文在这里。" + ("丙" * 320)
        next_page = "后页开头关键句。" + ("丁" * 300) + "后页结尾。"
        doc = self.source("dummy.txt", "占位\n")
        with core.connect(self.ws) as conn:
            conn.execute("DELETE FROM segments WHERE doc_id=?", (doc,))
            conn.executemany(
                "INSERT INTO segments VALUES (?,?,?)",
                [(doc, "p.1", prev_page), (doc, "p.2", target_page), (doc, "p.3", next_page)],
            )
        c1 = core.add_claim(self.ws, "测试", "长页摘录")
        core.add_evidence(self.ws, c1, doc, "p.2", "目标逐字引文在这里。")
        compact, _ = generate_review_sheet(self.ws, context_segments=1, full_context=False)
        full, _ = generate_review_sheet(self.ws, context_segments=1, full_context=True)
        self.assertIn("目标逐字引文在这里。", compact)
        self.assertIn("前页结尾关键句。", compact)
        self.assertIn("后页开头关键句。", compact)
        self.assertIn("preceding text omitted", compact)
        self.assertLess(len(compact), len(full))

    def test_check_draft_merges_wrapped_lines_and_skips_academic_citations(self):
        doc = self.source("s.txt", "流程耗时下降。\n")
        c1 = core.add_claim(self.ws, "耗时", "耗时下降", "causal")
        core.add_evidence(self.ws, c1, doc, "L1", "流程耗时下降")
        draft = self.root / "wrapped-draft.md"
        draft.write_text(
            "利益相关者的多样性导致了政策分歧[1]。\n"
            "价值冲突导致问题的抗解化10。\n"
            "地方政府的选择性应对推动了矛盾积累（郁建兴，2016）。\n"
            "单一的治理手段\n"
            f"导致事件的解决陷入停滞[{c1}]。\n"
            "这种机制必然有效。\n",
            encoding="utf-8",
        )
        rep = check_draft(self.ws, draft)
        codes = [i["code"] for i in rep["issues"]]
        self.assertEqual(rep["literature_citations_skipped"], 3)
        self.assertEqual(rep["tagged_sentences"], 1)
        self.assertNotIn("untagged_causal_statement", codes)
        self.assertIn("overclaiming_language", codes)


if __name__ == "__main__":
    unittest.main()
