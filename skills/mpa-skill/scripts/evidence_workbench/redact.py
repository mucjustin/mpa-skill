"""Local de-identification for exports and text/DOCX shared outside the workspace.

Researcher-supplied terms (names, units, places) are the primary control.
Automatic patterns catch common Chinese identifiers but are a safety net,
not a guarantee: always review redacted output before sharing it.
"""
from __future__ import annotations

import os
import re
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from .core import MAX_BYTES, EvidenceError

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

_DOCX_NAMESPACES = (
    ("w", "http://schemas.openxmlformats.org/wordprocessingml/2006/main"),
    ("r", "http://schemas.openxmlformats.org/officeDocument/2006/relationships"),
    ("wp", "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"),
    ("a", "http://schemas.openxmlformats.org/drawingml/2006/main"),
    ("mc", "http://schemas.openxmlformats.org/markup-compatibility/2006"),
    ("w14", "http://schemas.microsoft.com/office/word/2010/wordml"),
)
for _prefix, _uri in _DOCX_NAMESPACES:
    ET.register_namespace(_prefix, _uri)

AUTO_PATTERNS = (
    ("身份证号", re.compile(r"(?<![0-9A-Za-z])\d{17}[\dXx](?![0-9A-Za-z])")),
    ("统一社会信用代码", re.compile(r"(?<![0-9A-Za-z])[0-9A-HJ-NPQRTUWXY]{2}\d{6}[0-9A-HJ-NPQRTUWXY]{10}(?![0-9A-Za-z])")),
    ("银行卡号", re.compile(r"(?<!\d)(?:62\d{14,17}|(?:4|5[1-5])\d{15})(?!\d)")),
    ("手机号", re.compile(r"(?<!\d)(?:\+?86[- ]?)?1[3-9]\d{9}(?!\d)")),
    ("电话", re.compile(r"(?<!\d)0\d{2,3}-\d{7,8}(?!\d)")),
    ("邮箱", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("文号", re.compile(r"[一-龥]{1,10}[〔\[［(（]\d{4}[〕\]］)）]\s*\d{1,4}\s*号")),
)

TERMS_TEMPLATE = """# 本地脱敏术语表（仅保存在本机，切勿提交到仓库或发给 AI）
# 每行一条规则：
#   原词=替代词    （指定替换文本，支持留空表示删除）
#   原词           （自动编号为 [R01]、[R02]...）
# 最长词优先匹配，单次扫描替换，不会发生二次串味。

# 示例（请替换为真实待脱敏词）：
# 某某市城东街道办事处=A街道办事处
# 城东社区=A社区
# 张三=受访者A
"""


class Redactor:
    def __init__(self, terms=None, auto=True):
        self.terms = []
        self._terms_map = {}
        for original, replacement in (terms or {}).items():
            if original:
                self.terms.append((original, replacement))
                self._terms_map[original] = replacement
        # Longest first so "某某街道办事处" wins over "某某街道".
        self.terms.sort(key=lambda t: len(t[0]), reverse=True)
        self._terms_re = (
            re.compile("|".join(re.escape(orig) for orig, _ in self.terms))
            if self.terms else None
        )
        self.auto = auto
        self.count = 0

    @classmethod
    def from_file(cls, path, auto=True):
        """Lines: `原词=替代词` or just `原词` (gets [R01], [R02] ...). `#` starts a comment."""
        terms, auto_id = {}, 0
        text = Path(path).expanduser().read_text(encoding="utf-8-sig")
        for raw in text.splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                original, replacement = (x.strip() for x in line.split("=", 1))
            else:
                auto_id += 1
                original, replacement = line, f"[R{auto_id:02d}]"
            if not original:
                raise EvidenceError(f"Empty redaction term in line: {raw!r}")
            terms[original] = replacement
        return cls(terms, auto=auto)

    def text(self, value: str) -> str:
        # Single-pass regex prevents replacement values from being re-matched by later rules.
        if self._terms_re is not None:
            def _sub(match):
                self.count += 1
                return self._terms_map[match.group(0)]
            value = self._terms_re.sub(_sub, value)
        if self.auto:
            for label, pattern in AUTO_PATTERNS:
                value, n = pattern.subn(f"[{label}]", value)
                self.count += n
        return value

    def apply(self, data):
        if isinstance(data, str):
            return self.text(data)
        if isinstance(data, list):
            return [self.apply(x) for x in data]
        if isinstance(data, dict):
            return {k: self.apply(v) for k, v in data.items()}
        return data

    def summary(self):
        return {"terms": len(self.terms), "auto_patterns": self.auto,
                "replacements": self.count}


def _docx_target_xml(name: str) -> bool:
    return (
        name in ("word/document.xml", "word/footnotes.xml", "word/endnotes.xml")
        or (name.startswith("word/header") and name.endswith(".xml"))
        or (name.startswith("word/footer") and name.endswith(".xml"))
    )


def _redact_docx_xml(raw_bytes: bytes, redactor: Redactor) -> bytes:
    """Redact XML text parts paragraph-by-paragraph so terms split across <w:r> runs are caught."""
    root = ET.fromstring(raw_bytes)
    changed = False
    for para in root.iter(W_NS + "p"):
        t_nodes = [node for node in para.iter(W_NS + "t")]
        if not t_nodes:
            continue
        combined = "".join(node.text or "" for node in t_nodes)
        if not combined:
            continue
        before = redactor.count
        replaced = redactor.text(combined)
        if replaced != combined or redactor.count != before:
            changed = True
            t_nodes[0].text = replaced
            t_nodes[0].set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            for extra in t_nodes[1:]:
                extra.text = ""
    if not changed:
        return raw_bytes
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def redact_docx(source_path, output_path, redactor: Redactor, overwrite=False) -> Path:
    """Write a de-identified .docx copy preserving archive structure and untouched paragraphs."""
    src = Path(source_path).expanduser().resolve(strict=True)
    if src.stat().st_size > MAX_BYTES:
        raise EvidenceError("Source DOCX exceeds the 30 MiB limit.")
    out = Path(output_path).expanduser().resolve()
    if out == src:
        raise EvidenceError("Refusing to overwrite the original source DOCX in place.")
    if out.exists() and not overwrite:
        raise EvidenceError("Output target exists; use --overwrite explicitly.")
    if not out.parent.is_dir():
        raise EvidenceError("Output parent directory does not exist.")
    handle, temp_name = tempfile.mkstemp(prefix=".mpa-redact-", suffix=".docx", dir=str(out.parent))
    os.close(handle)
    try:
        with zipfile.ZipFile(src, "r") as zin, zipfile.ZipFile(
            temp_name, "w", compression=zipfile.ZIP_DEFLATED
        ) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if _docx_target_xml(item.filename):
                    if item.file_size > MAX_BYTES:
                        raise EvidenceError("DOCX XML exceeds the extraction size limit.")
                    data = _redact_docx_xml(data, redactor)
                zout.writestr(item, data)
        os.replace(temp_name, out)
    except (zipfile.BadZipFile, ET.ParseError) as exc:
        raise EvidenceError("Invalid DOCX file.") from exc
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
    return out
