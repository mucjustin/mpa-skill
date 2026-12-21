# 本地证据工作台：可运行的最小实现

本工具不是论文代写工具，也不是自动事实核查服务。它是一个离线的、来源可追溯的研究材料索引，服务公共管理案例研究与人工复核。**程序能检查文件字节与引文定位是否一致，不等于证明访谈真实性、观点代表性、因果机制或政策效果。**

按步骤走完第一份材料：见[十分钟快速开始](quickstart.md)。

## 能力与限制

- Python 3.10+，macOS / Windows / Linux 均可。TXT/Markdown、UTF-8 CSV、DOCX（正文段落、脚注、尾注）通过标准库解析；PDF 按 `pymupdf` → `pdfplumber` → `pypdf` 优先级选用已安装的可选依赖提取文本（`doctor` 返回 `pdf_backends` 与 `pdf_preferred_backend`）。
- 导入时复制原始文件到本地 .mpa-evidence/sources/，记录 SHA-256 和文件版本 ID。文本定位 L1，CSV 为 row.1，DOCX 正文为 para.1、脚注为 fn.1、尾注为 en.1，PDF 为 p.1。跨行或跨页引文可用范围定位，如 L3-L5、p.2-p.3（同一类型，最多 20 段）。
- 重复导入同内容不会生成新记录，修订后重新导入则生成新文档 ID，旧证据不会被静默重写。
- 引用必须逐字存在于定位段落；默认 unverified。PDF 抽取常在中文句子中插入空格或换行，可显式加 `--normalized`：忽略空白与全半角差异后匹配，但数据库保存的仍是**原文逐字片段**，并标记 `match_mode: normalized` 供人工核对语境。研究者运行 `review` 或离线填写 `review-sheet` 后运行 `review-apply` 才能标为 verified、disputed、rejected。人工复核不是证明学术结论正确。
- audit 识别源文件损坏、引文不符、缺少证据、未复核或争议证据，并在 `info` 保留因果设计审查提示；因果论断没有登记竞争性解释（`claim --rival-of`）或竞争性解释没有证据时会报 `warning`。默认 `ok` 只反映完整性错误；加上 `--strict` 后未决警告（未复核、无证据、无竞争解释）也令 `ok` 为假、退出码 2，便于脚本或 agent 做门禁。`counts` 分别给出 error/warning/info 数量。
- 命令失败时会给出可执行的下一步，而不是只说「找不到」：文档 ID 错误时列出已登记文档，引文错位时指出它所在的实际定位，引文近似时给出最长逐字片段与多余字符。匹配规则本身不会被放宽。
- `list` 只读盘点已登记文档/论断/证据；`claim-update` 修订或附理由软撤回论断；`check-draft` 读取初稿中的 `[C0001]` 标注，默认跳过代码块与参考文献节，报告论断—证据覆盖、未标注的实证因果措辞和过度断言；`progress` 保存研究主线状态与待办；`redact`（支持 `.txt/.md/.csv/.docx` 与 `--init-terms`）与 `export --redact-terms` 在本地脱敏。
- **扫描件 PDF（可选离线 OCR）**：安装 `python -m pip install '.[ocr]'`（PyMuPDF + RapidOCR + ONNX Runtime，模型随 RapidOCR 安装包附带，运行时不联网、不下载模型）后，`ingest <ws> <file.pdf> --ocr` 只对文字层不足 40 字符的页做 OCR；已导入的文档用 `ocr <ws> <D-ID>` 补录，已挂证据的页不会被改动。可用 `--ocr-max-pages`（默认 100）与 `--ocr-dpi`（默认 200，范围 100–400）控制。OCR 页沿用 `p.N` 定位，来源记录在 `ocr_segments` 表（Schema v4）；`segments`、`list`、`export` 标出 `ocr`，`cite` 返回 `ocr_derived`，复核单标【OCR 文本】，`audit` 给出 `info` 级 `ocr_derived_evidence`。OCR 文字是机器识别结果，必须对照原件页面图像核对，匹配成功不等于核验。
- **暂不支持** 加密 PDF、DOCX 真实页码、Excel 工作簿、音视频、来源真实性鉴定、自动因果推断、用户权限验证、云同步和文件加密。
- PDF 定位指物理页序号，可能不同于印刷页码；复杂表格、图片、布局会影响提取。DOCX 仅定位正文段落，文档修订后应使用新的版本 ID。

## 安装与分发

本证据程序内置于 MPA Research Agent，且与 WorkBuddy 交付使用同一份实现。Codex/WorkBuddy 安装步骤请参见 [安装与兼容性指南](install-and-compatibility.md)。未获得持久化资料授权或缺少本地终端时，退化为证据规划。

**本功能已打包进 `skills/mpa-skill/scripts/`**：用户安装单个 `mpa-skill` 后，在具备 Python 3.10+ 与文件/终端权限的环境下，无需额外安装项目即可运行 TXT/MD/CSV/DOCX 证据工作流。请优先阅读安装后 Skill 内置的 `references/evidence-workbench-usage.md`，并从 Skill 实际所在路径运行：

~~~bash
SKILL_ROOT="$HOME/.agents/skills/mpa-skill"   # macOS / Linux
python3 "$SKILL_ROOT/scripts/mpa_evidence.py" doctor
~~~

安装路径仅为示例，应以当前环境中实际安装的 Skill 目录为准。PDF 文本提取是**可选依赖** `pypdf`，仅在用户授权时安装，例如 `python -m pip install 'pypdf>=5,<8'`；无依赖时可处理上述四类文本文件。也可在完整源码仓库执行 `python -m pip install -e '.[pdf]'` 使用兼容的 `python -m evidence_workbench` 命令。Skill 不会自动联网安装依赖。

## 使用示例（占位符，不代表真实资料）

~~~powershell
python (Join-Path $skillRoot 'scripts\mpa_evidence.py') init "C:\MPA-Research"
python (Join-Path $skillRoot 'scripts\mpa_evidence.py') ingest "C:\MPA-Research" "C:\samples\policy.txt"
# 记录返回的 D- 文档编号
python (Join-Path $skillRoot 'scripts\mpa_evidence.py') segments "C:\MPA-Research" "D-实际返回ID" --search "政策"
python (Join-Path $skillRoot 'scripts\mpa_evidence.py') segments "C:\MPA-Research" "D-实际返回ID" --locator L3
python (Join-Path $skillRoot 'scripts\mpa_evidence.py') claim "C:\MPA-Research" --question "政策执行是否存在差异？" --statement "部分组织采用不同执行办法" --kind inference
# 记录返回 C0001，再使用真实定位与原文
python (Join-Path $skillRoot 'scripts\mpa_evidence.py') cite "C:\MPA-Research" --claim C0001 --document "D-实际返回ID" --locator L3 --quote "源文件确实存在的逐字文本" --relation supports
# 仅在人工对照原文后复核
python (Join-Path $skillRoot 'scripts\mpa_evidence.py') review "C:\MPA-Research" E0001 --status verified --reviewer "researcher1" --note "已对照原始材料"
python (Join-Path $skillRoot 'scripts\mpa_evidence.py') audit "C:\MPA-Research" --json
python (Join-Path $skillRoot 'scripts\mpa_evidence.py') export "C:\MPA-Research" --format md --output "C:\MPA-Research\matrix.md"
~~~

上面的编号、定位和引语都是占位符，必须替换为 ingest 和 segments 实际返回的内容。长引语可通过 --quote-file PATH 传入 UTF-8 文件。相反证据用 --relation challenges 留存。导出目标若已存在，需显式 --overwrite；如需连引文导出，额外指定 --include-quotes。

## 研究边界

- 文件 SHA 匹配只证明归档字节未改变，并不说明原始材料真实可信。
- 逐字引用匹配不代表语境完整，也不证明观点正确。
- verified 由研究者手动声明，目前不做身份验证，不能当作第三方学术核证。
- 不同记录可能来自同一来源，不一定构成独立三角互证。
- 事件先后关系与前后对比不能直接证明因果，需要独立研究设计。

## 隐私与测试

本地 .mpa-evidence/ 保存源文件副本、SQLite 数据库和提取的原文。**未加密，也不保证跨用户访问控制**。涉及学生、访谈者、单位内部资料时，必须确认授权并放置于受保护的目录；请勿将该目录提交至公开仓库或公开分享。Git 忽略规则不是数据保密手段，导出前仍需检查主张和其他元数据可能包含的个人信息。

~~~powershell
python -m pip install -e '.[pdf]'
python -m unittest discover -s tests -p 'test_evidence_*.py' -v
~~~

CI 测试只证明软件在合成场景下的行为表现，尚未完成对真实研究质量或使用效率的独立评估。
