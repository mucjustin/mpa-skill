"""Optional, fully offline OCR for low-text (scanned) PDF pages.

OCR output is machine-recognized text, not a literal extraction of the source.
Every OCR page is recorded in the ``ocr_segments`` table so that exports,
review sheets and audits can tell researchers to check the original page image.

Nothing here downloads models or installs packages: the engine runs only with
the models bundled inside the installed ``rapidocr`` wheel, and refuses to run
when they are missing.
"""
from __future__ import annotations

from importlib.util import find_spec
from pathlib import Path

LOW_TEXT_CHARS = 40
DEFAULT_MAX_PAGES = 100
DEFAULT_DPI = 200
MIN_DPI = 100
MAX_DPI = 400
LOW_CONFIDENCE = 0.80
ENGINE_NAME = "rapidocr"
INSTALL_HINT = "python -m pip install '.[ocr]' (pymupdf + rapidocr + onnxruntime)"


class OcrUnavailable(Exception):
    """OCR dependencies or bundled models are missing."""


def _package_dir(name):
    spec = find_spec(name)
    if spec is None or not spec.submodule_search_locations:
        return None
    return Path(list(spec.submodule_search_locations)[0])


def _bundled_models(package_dir):
    """Return {'det': path, 'rec': path, 'cls': path} for the wheel's bundled ONNX models."""
    models_dir = package_dir / "models"
    found = {}
    for task in ("det", "rec", "cls"):
        matches = sorted(models_dir.glob(f"*{task}*.onnx")) if models_dir.is_dir() else []
        if len(matches) == 1:
            found[task] = matches[0]
    return found


def is_low_text(text):
    return len((text or "").strip()) < LOW_TEXT_CHARS


def ocr_status():
    """Cheap, import-free capability probe used by ``doctor``."""
    renderer = any(find_spec(m) is not None for m in ("pymupdf", "fitz"))
    runtime = find_spec("onnxruntime") is not None
    package_dir = _package_dir(ENGINE_NAME)
    models = _bundled_models(package_dir) if package_dir else {}
    bundled = len(models) == 3
    missing = []
    if not renderer:
        missing.append("pymupdf")
    if package_dir is None:
        missing.append("rapidocr")
    if not runtime:
        missing.append("onnxruntime")
    if package_dir is not None and not bundled:
        missing.append("rapidocr bundled models")
    return {
        "ocr_available": not missing,
        "ocr_engine": ENGINE_NAME if package_dir is not None else None,
        "ocr_models_bundled": bundled,
        "ocr_missing": missing,
    }


def check_dpi(dpi):
    if not isinstance(dpi, int) or not MIN_DPI <= dpi <= MAX_DPI:
        raise ValueError(f"--ocr-dpi must be {MIN_DPI}..{MAX_DPI}.")


class RapidOcrEngine:
    """Render PDF pages with PyMuPDF and recognize them with RapidOCR's bundled models."""

    name = ENGINE_NAME

    def __init__(self):
        status = ocr_status()
        if not status["ocr_available"]:
            raise OcrUnavailable(
                "OCR is unavailable (missing: " + ", ".join(status["ocr_missing"]) + "). "
                f"Install the optional OCR dependencies explicitly: {INSTALL_HINT}. "
                "Models are never downloaded automatically.")
        try:
            import pymupdf as fitz  # type: ignore[import-not-found]
        except ImportError:
            import fitz  # type: ignore[import-not-found]
        import rapidocr  # type: ignore[import-not-found]
        from rapidocr import RapidOCR  # type: ignore[import-not-found]

        models = _bundled_models(Path(rapidocr.__file__).resolve().parent)
        self._fitz = fitz
        self.version = getattr(rapidocr, "__version__", None) or _dist_version("rapidocr")
        self.models = ",".join(models[t].name for t in ("det", "cls", "rec"))
        # Explicit model paths keep RapidOCR from resolving (and downloading) other models.
        self._engine = RapidOCR(params={
            "Det.model_path": str(models["det"]),
            "Cls.model_path": str(models["cls"]),
            "Rec.model_path": str(models["rec"]),
            "Global.log_level": "error",
        })

    def recognize_pages(self, pdf_path, page_numbers, dpi):
        """Yield (page_number, text, mean_score) for 1-based page numbers."""
        doc = self._fitz.open(str(pdf_path))
        try:
            for number in page_numbers:
                pixmap = doc[number - 1].get_pixmap(dpi=dpi)
                result = self._engine(pixmap.tobytes("png"))
                texts = [t for t in (getattr(result, "txts", None) or ()) if t and t.strip()]
                scores = list(getattr(result, "scores", None) or ())[:len(texts)]
                mean = round(sum(scores) / len(scores), 4) if scores else None
                yield number, "\n".join(texts), mean
        finally:
            doc.close()


def _dist_version(name):
    try:
        from importlib.metadata import version
        return version(name)
    except Exception:
        return "unknown"


def load_engine():
    return RapidOcrEngine()


def page_number(locator):
    if not locator.startswith("p.") or not locator[2:].isdigit():
        raise ValueError(f"Not a PDF page locator: {locator}")
    return int(locator[2:])


def run_ocr(engine, pdf_path, locators, dpi, max_pages):
    """OCR the given page locators; return a list of result dicts with nonempty text only."""
    check_dpi(dpi)
    if max_pages <= 0:
        raise ValueError("--ocr-max-pages must be positive.")
    if len(locators) > max_pages:
        raise ValueError(
            f"{len(locators)} low-text pages exceed --ocr-max-pages {max_pages}; "
            "raise the limit explicitly or split the PDF.")
    numbers = [page_number(loc) for loc in locators]
    results = []
    for number, text, score in engine.recognize_pages(pdf_path, numbers, dpi):
        if text.strip():
            results.append({"locator": f"p.{number}", "text": text, "score": score})
    return results
