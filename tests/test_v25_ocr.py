"""Tests for v2.5 offline OCR of low-text PDF pages. All sources are synthetic.

Most tests inject a fake OCR engine, so they run without the optional
``[ocr]`` dependencies. ``TestRealOcr`` runs RapidOCR end to end on a PDF page
rendered from synthetic text, and is skipped when OCR is not installed.
"""
import contextlib
import io
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "mpa-skill" / "scripts"))
from evidence_workbench import cli as cli_mod
from evidence_workbench import core
from evidence_workbench import ocr as ocr_mod
from evidence_workbench.cli import main
from evidence_workbench.review_sheet import generate_review_sheet

LONG = "这是一页包含足够多正文内容的正式政策分析报告，超过四十个字符因此不会被标记为低文本页。"
SCAN_TEXT = "附件三：街道办事处于2023年设立网格员共计128名，覆盖全部社区。"


def run_cli(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main([str(a) for a in argv])
    parsed = json.loads(out.getvalue()) if out.getvalue().strip() else None
    return code, parsed, err.getvalue()


class FakeEngine:
    name = "fakeocr"
    version = "9.9"
    models = "det.onnx,cls.onnx,rec.onnx"

    def __init__(self, texts=None, score=0.95):
        self.texts = texts or {}
        self.score = score
        self.calls = []

    def recognize_pages(self, pdf_path, page_numbers, dpi):
        self.calls.append((list(page_numbers), dpi))
        for n in page_numbers:
            yield n, self.texts.get(n, ""), (self.score if self.texts.get(n) else None)


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.ws = self.root / "ws"
        core.initialize(self.ws)

    def fake_pdf(self, name="mixed.pdf", payload=b"%PDF-1.4\n% synthetic\n"):
        p = self.root / name
        p.write_bytes(payload)
        return p

    def ingest(self, pages, engine=None, **kw):
        pdf = self.fake_pdf(payload=b"%PDF-1.4\n%" + repr(pages).encode("utf-8"))
        with mock.patch.object(core, "extract", return_value=("pymupdf-pages-v1", pages)):
            return core.import_document(self.ws, pdf, ocr_engine=engine, **kw)


class TestIngestOcr(Base):
    def test_ocr_fills_only_low_text_pages_and_records_provenance(self):
        engine = FakeEngine({2: SCAN_TEXT}, score=0.93)
        res = self.ingest([("p.1", LONG), ("p.2", ""), ("p.3", LONG)], engine, ocr=True, ocr_dpi=150)
        self.assertEqual(engine.calls, [([2], 150)])
        self.assertEqual(res["ocr_pages"], ["p.2"])
        self.assertEqual(res["ocr_low_confidence_pages"], [])
        self.assertIn("not literal source text", res["ocr_note"])
        doc = res["doc_id"]
        seg = core.list_segments(self.ws, doc, locator="p.2")[0]
        self.assertEqual(seg["content"], SCAN_TEXT)
        self.assertTrue(seg["ocr"])
        self.assertEqual(seg["ocr_score"], 0.93)
        self.assertNotIn("ocr", core.list_segments(self.ws, doc, locator="p.1")[0])
        docs = core.list_registry(self.ws, only="documents")["documents"]
        self.assertEqual(docs[0]["extractor"], "pymupdf-pages-v1+fakeocr-9.9")
        self.assertEqual(docs[0]["ocr_pages"], 1)
        with core.connect(self.ws) as conn:
            row = conn.execute("SELECT * FROM ocr_segments").fetchone()
        self.assertEqual((row["locator"], row["engine"], row["dpi"]), ("p.2", "fakeocr", 150))
        self.assertEqual(row["models"], FakeEngine.models)

    def test_ocr_does_not_change_source_hash_or_doc_id(self):
        pages = [("p.1", LONG), ("p.2", "")]
        pdf = self.fake_pdf(payload=b"%PDF-1.4\n% same bytes\n")
        with mock.patch.object(core, "extract", return_value=("pymupdf-pages-v1", pages)):
            plain = core.import_document(self.root / "ws", pdf)
            core.initialize(self.root / "ws_ocr")
            with_ocr = core.import_document(self.root / "ws_ocr", pdf, ocr=True,
                                            ocr_engine=FakeEngine({2: SCAN_TEXT}))
        self.assertEqual(plain["doc_id"], with_ocr["doc_id"])
        self.assertEqual(plain["snapshot_sha256"], with_ocr["snapshot_sha256"])

    def test_low_confidence_pages_are_reported(self):
        res = self.ingest([("p.1", "")], FakeEngine({1: SCAN_TEXT}, score=0.61), ocr=True)
        self.assertEqual(res["ocr_low_confidence_pages"], ["p.1"])

    def test_without_low_text_pages_engine_is_not_loaded(self):
        with mock.patch.object(ocr_mod, "load_engine", side_effect=AssertionError("loaded")):
            res = self.ingest([("p.1", LONG)], ocr=True)
        self.assertEqual(res["ocr_pages"], [])
        self.assertNotIn("low_text_pages", res)

    def test_default_ingest_never_runs_ocr(self):
        with mock.patch.object(ocr_mod, "load_engine", side_effect=AssertionError("loaded")):
            res = self.ingest([("p.1", LONG), ("p.2", "")])
        self.assertEqual(res["low_text_pages"], ["p.2"])
        self.assertNotIn("ocr_pages", res)
        self.assertIn("run `ocr`", res["note"])

    def test_fully_scanned_pdf_imports_with_ocr(self):
        pdf = self.fake_pdf()
        with mock.patch.object(core, "_extract_pdf", return_value=("pymupdf-pages-v1", [("p.1", " ")])):
            with self.assertRaisesRegex(core.EvidenceError, "--ocr"):
                core.import_document(self.ws, pdf)
            res = core.import_document(self.ws, pdf, ocr=True,
                                       ocr_engine=FakeEngine({1: SCAN_TEXT}))
        self.assertEqual(res["ocr_pages"], ["p.1"])

    def test_scanned_pdf_with_no_recognized_text_fails_cleanly(self):
        pdf = self.fake_pdf()
        with mock.patch.object(core, "_extract_pdf", return_value=("pymupdf-pages-v1", [("p.1", "")])):
            with self.assertRaisesRegex(core.EvidenceError, "OCR recognized none"):
                core.import_document(self.ws, pdf, ocr=True, ocr_engine=FakeEngine())
        self.assertEqual(core.list_registry(self.ws, only="documents")["documents"], [])
        self.assertEqual(list((core.store_path(self.ws) / "sources").iterdir()), [])

    def test_max_pages_limit_aborts_without_partial_import(self):
        pages = [(f"p.{i}", "") for i in range(1, 4)]
        with self.assertRaisesRegex(core.EvidenceError, "exceed --ocr-max-pages 2"):
            self.ingest(pages, FakeEngine({1: SCAN_TEXT}), ocr=True, ocr_max_pages=2)
        self.assertEqual(core.list_registry(self.ws, only="documents")["documents"], [])

    def test_unavailable_ocr_reports_install_hint_and_imports_nothing(self):
        with mock.patch.object(ocr_mod, "ocr_status", return_value={
                "ocr_available": False, "ocr_engine": None, "ocr_models_bundled": False,
                "ocr_missing": ["rapidocr", "onnxruntime"]}):
            with self.assertRaisesRegex(core.EvidenceError, r"\[ocr\].*never downloaded"):
                self.ingest([("p.1", "")], ocr=True)
        self.assertEqual(core.list_registry(self.ws, only="documents")["documents"], [])

    def test_ocr_flag_rejects_non_pdf_and_bad_dpi(self):
        txt = self.root / "a.txt"
        txt.write_text(LONG, encoding="utf-8")
        with self.assertRaisesRegex(core.EvidenceError, "only to PDF"):
            core.import_document(self.ws, txt, ocr=True)
        with self.assertRaisesRegex(core.EvidenceError, "--ocr-dpi"):
            self.ingest([("p.1", "")], FakeEngine(), ocr=True, ocr_dpi=50)

    def test_engine_exception_is_wrapped(self):
        class Broken(FakeEngine):
            def recognize_pages(self, *a):
                raise RuntimeError("onnx boom")
                yield  # pragma: no cover
        with self.assertRaisesRegex(core.EvidenceError, "OCR failed: RuntimeError"):
            self.ingest([("p.1", "")], Broken(), ocr=True)


class TestOcrDocumentCommand(Base):
    def test_fills_existing_document_but_skips_pages_with_evidence(self):
        pages = [("p.1", LONG), ("p.2", "扫描"), ("p.3", ""), ("p.4", "")]
        doc = self.ingest(pages)["doc_id"]
        claim = core.add_claim(self.ws, "q", "s")
        core.add_evidence(self.ws, claim, doc, "p.1-p.2", "扫描")
        engine = FakeEngine({2: "不应写入", 3: SCAN_TEXT, 4: ""})
        res = core.ocr_document(self.ws, doc, engine=engine)
        self.assertEqual(res["skipped_with_evidence"], ["p.2"])
        self.assertEqual(res["candidates"], ["p.3", "p.4"])
        self.assertEqual(res["ocr_pages"], ["p.3"])
        self.assertEqual(core.list_segments(self.ws, doc, locator="p.2")[0]["content"], "扫描")
        self.assertEqual(core.list_segments(self.ws, doc, locator="p.3")[0]["content"], SCAN_TEXT)
        self.assertEqual(core.list_segments(self.ws, doc, locator="p.4")[0]["content"], "")
        self.assertTrue(core.audit(self.ws)["ok"])
        docs = core.list_registry(self.ws, only="documents")["documents"]
        self.assertEqual(docs[0]["extractor"], "pymupdf-pages-v1+fakeocr-9.9")
        again = core.ocr_document(self.ws, doc, engine=FakeEngine({3: "x" * 50}))
        self.assertEqual(again["already_ocr"], ["p.3"])
        self.assertEqual(again["ocr_pages"], [])
        self.assertEqual(core.list_segments(self.ws, doc, locator="p.3")[0]["content"], SCAN_TEXT)
        self.assertEqual(core.list_registry(self.ws, only="documents")["documents"][0]["extractor"],
                         "pymupdf-pages-v1+fakeocr-9.9")

    def test_refuses_non_pdf_and_tampered_snapshot(self):
        txt = self.root / "a.txt"
        txt.write_text(LONG, encoding="utf-8")
        tdoc = core.import_document(self.ws, txt)["doc_id"]
        with self.assertRaisesRegex(core.EvidenceError, "only to PDF"):
            core.ocr_document(self.ws, tdoc, engine=FakeEngine())
        doc = self.ingest([("p.1", "")])["doc_id"]
        snap = next((core.store_path(self.ws) / "sources").glob("*.pdf"))
        snap.write_bytes(b"%PDF-1.4\n tampered")
        with self.assertRaisesRegex(core.EvidenceError, "integrity"):
            core.ocr_document(self.ws, doc, engine=FakeEngine({1: SCAN_TEXT}))

    def test_cli_ocr_and_ingest_options(self):
        doc = self.ingest([("p.1", "")])["doc_id"]
        with mock.patch.object(ocr_mod, "load_engine", return_value=FakeEngine({1: SCAN_TEXT})):
            code, res, err = run_cli("ocr", self.ws, doc, "--ocr-dpi", "120")
        self.assertEqual(code, 0, err)
        self.assertEqual(res["ocr_pages"], ["p.1"])
        code, _, err = run_cli("ocr", self.ws, doc, "--ocr-dpi", "999")
        self.assertEqual(code, 2)
        self.assertIn("--ocr-dpi", err)
        args = cli_mod.parser().parse_args(["ingest", "w", "f.pdf", "--ocr", "--ocr-max-pages", "5"])
        self.assertTrue(args.ocr)
        self.assertEqual((args.ocr_max_pages, args.ocr_dpi), (5, ocr_mod.DEFAULT_DPI))


class TestOcrEvidenceOutputs(Base):
    def setUp(self):
        super().setUp()
        self.doc = self.ingest([("p.1", LONG), ("p.2", "")], FakeEngine({2: SCAN_TEXT}),
                               ocr=True)["doc_id"]
        self.claim = core.add_claim(self.ws, "网格化如何推进", "街道设立了网格员")

    def test_cite_reports_ocr_derived_and_stays_unverified(self):
        code, res, err = run_cli("cite", self.ws, "--claim", self.claim, "--document", self.doc,
                                 "--locator", "p.2", "--quote", "设立网格员共计128名")
        self.assertEqual(code, 0, err)
        self.assertTrue(res["ocr_derived"])
        self.assertEqual(res["ocr_pages"], ["p.2"])
        self.assertIn("not verification", res["note"])
        code, plain, _ = run_cli("cite", self.ws, "--claim", self.claim, "--document", self.doc,
                                 "--locator", "p.1", "--quote", "正式政策分析报告")
        self.assertNotIn("ocr_derived", plain)
        ev = core.list_registry(self.ws, only="evidence")["evidence"]
        self.assertEqual([e["status"] for e in ev], ["unverified", "unverified"])
        self.assertEqual([e["ocr_derived"] for e in ev], [True, False])

    def test_review_sheet_labels_ocr_neighbor_context(self):
        core.add_evidence(self.ws, self.claim, self.doc, "p.1", "正式政策分析报告")
        sheet, _ = generate_review_sheet(self.ws)
        self.assertNotIn("【OCR 文本】", sheet)
        self.assertIn("> `p.2` **[OCR 文本，须对照原件图像]**:", sheet)
        self.assertIn("> `p.1` **[目标定位]**:", sheet)

    def test_range_spanning_ocr_page_is_flagged(self):
        core.add_evidence(self.ws, self.claim, self.doc, "p.1-p.2", "设立网格员")
        ev = core.list_registry(self.ws, only="evidence")["evidence"][0]
        self.assertTrue(ev["ocr_derived"])

    def test_review_sheet_audit_and_export_mark_ocr(self):
        eid = core.add_evidence(self.ws, self.claim, self.doc, "p.2", "设立网格员共计128名")
        sheet, count = generate_review_sheet(self.ws)
        self.assertEqual(count, 1)
        self.assertIn("【OCR 文本】", sheet)
        self.assertIn("p.2 的文字由离线 OCR 识别", sheet)
        report = core.audit(self.ws)
        self.assertIn({"severity": "info", "code": "ocr_derived_evidence", "item": eid},
                      report["issues"])
        payload = json.loads(core.export_registry(self.ws, "json"))
        self.assertTrue(payload["evidence"][0]["ocr_derived"])
        self.assertIn("| p.2 (OCR) |", core.export_registry(self.ws, "md"))
        core.review_evidence(self.ws, eid, "verified", "R1", "对照原件图像核对")
        report = core.audit(self.ws, strict=True)
        self.assertTrue(report["ok"], report)
        self.assertNotIn("ocr_derived_evidence", [i["code"] for i in report["issues"]])


class TestSchemaV4Migration(Base):
    def test_v3_registry_upgrades_in_place(self):
        doc = self.ingest([("p.1", LONG)])["doc_id"]
        claim = core.add_claim(self.ws, "q", "s")
        core.add_evidence(self.ws, claim, doc, "p.1", "正式政策分析报告")
        db = core.store_path(self.ws) / core.DB_FILE
        raw = sqlite3.connect(str(db))
        raw.execute("DROP TABLE ocr_segments")
        raw.execute("PRAGMA user_version = 3")
        raw.commit()
        raw.close()
        listing = core.list_registry(self.ws)
        self.assertEqual(listing["documents"][0]["ocr_pages"], 0)
        self.assertEqual(len(listing["evidence"]), 1)
        raw = sqlite3.connect(str(db))
        self.assertEqual(raw.execute("PRAGMA user_version").fetchone()[0], 4)
        self.assertTrue(raw.execute(
            "SELECT 1 FROM sqlite_master WHERE name='ocr_segments'").fetchone())
        raw.close()
        self.assertTrue(core.audit(self.ws)["ok"])


class TestOcrStatus(unittest.TestCase):
    def test_doctor_reports_ocr_fields(self):
        fake = {"ocr_available": False, "ocr_engine": None, "ocr_models_bundled": False,
                "ocr_missing": ["pymupdf", "rapidocr", "onnxruntime"]}
        with mock.patch.object(ocr_mod, "ocr_status", return_value=fake):
            code, res, _ = run_cli("doctor")
        self.assertEqual(code, 0)
        for key, value in fake.items():
            self.assertEqual(res[key], value)

    def test_bundled_model_discovery_requires_exactly_one_each(self):
        with tempfile.TemporaryDirectory() as tmp:
            pkg = Path(tmp)
            (pkg / "models").mkdir()
            for name in ("a_det_small.onnx", "a_rec_small.onnx", "a_cls_mobile.onnx"):
                (pkg / "models" / name).write_bytes(b"")
            self.assertEqual(set(ocr_mod._bundled_models(pkg)), {"det", "rec", "cls"})
            (pkg / "models" / "b_rec_server.onnx").write_bytes(b"")
            self.assertNotIn("rec", ocr_mod._bundled_models(pkg))


@unittest.skipUnless(ocr_mod.ocr_status()["ocr_available"], "Optional [ocr] extra not installed")
class TestRealOcr(Base):
    def test_rapidocr_reads_synthetic_scanned_page(self):
        import pymupdf  # type: ignore[import-not-found]
        source = pymupdf.open()
        page = source.new_page(width=595, height=842)
        page.insert_text((60, 120), "基层治理改革试点方案", fontname="china-s", fontsize=22)
        page.insert_text((60, 170), "街道办事处于2023年设立网格员共计128名。",
                         fontname="china-s", fontsize=16)
        pixmap = page.get_pixmap(dpi=150)
        scanned = pymupdf.open()
        out_page = scanned.new_page(width=595, height=842)
        out_page.insert_image(out_page.rect, pixmap=pixmap)
        pdf = self.root / "synthetic-scan.pdf"
        scanned.save(str(pdf))
        res = core.import_document(self.ws, pdf, ocr=True)
        self.assertEqual(res["ocr_pages"], ["p.1"])
        hits = core.list_segments(self.ws, res["doc_id"], search="网格员 共计", normalized=True)
        self.assertEqual([h["locator"] for h in hits], ["p.1"])
        self.assertTrue(hits[0]["ocr"])
        docs = core.list_registry(self.ws, only="documents")["documents"]
        self.assertIn("+rapidocr-", docs[0]["extractor"])


if __name__ == "__main__":
    unittest.main()
