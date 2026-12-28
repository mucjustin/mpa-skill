# Changelog

<p align="center">
  <a href="https://github.com/mucjustin/mpa-skill/releases">
    <img src="https://img.shields.io/github/v/release/mucjustin/mpa-skill?color=brightgreen" alt="Release">
  </a>
  <a href="https://keepachangelog.com/zh-CN/1.1.0/">
    <img src="https://img.shields.io/badge/Keep%20a%20Changelog-1.1.0-4A90E2.svg" alt="Keep a Changelog">
  </a>
  <a href="https://semver.org/lang/zh-CN/">
    <img src="https://img.shields.io/badge/SemVer-specification-6f42c1.svg" alt="Semantic Versioning">
  </a>
</p>

本项目所有显著变更均记录在本文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循[语义化版本](https://semver.org/lang/zh-CN/)。

---

## [Unreleased]

### Changed

- `SKILL.md` 新增“Before delivering”五项交付前检查，按任务需要取用，短回答不加载参考文件时同样适用：
  - 可直接粘贴的文字：学生没有提供的问题、原因、成效和数字口径在正文内标明，不只写在文后提醒里；润色不改原意、不添内容；签字类文书逐项留空。
  - 取样渠道、指标口径、篇幅（“以内”按限额约 85% 起草，“左右”按目标字数上下 10%）、单一主理论。
- `templates.md`：田野调查清单补充难接触人群、反面案例、备用渠道与收窄方案；数据报告补充指标口径表，区分发放、回收与有效样本；政策备忘录补充篇幅预算。
- `aigc-disclosure.md`：学生未确认的事实一律留空，不预填“未使用”“独立完成”“已脱敏”等断言。
- `bureaucracy-theory.md`：推荐理论前先查前提，全文只留一个主理论。

## [2.5.0] - 2026-12-28

### Added

- 新增 `references/bureaucracy-theory.md`：面向形式主义、基层减负、层层加码、条块关系、窗口裁量、行政负担、数字政务等组织运行问题，提供“现象—机制—可观察含义—反证”诊断表、理论还原三关、竞争解释对照、指标局限与引用误读检查。内容是分析候选，不作为引文证据。
- `mpa-knowledge.md` 理论地图新增“科层组织与规则”一组 10 个理论；案例、开题、论文、在职选题路由和教练追问按需引用上述诊断。
- 新增 `references/policy-domains.md`：覆盖河湖与环境、协同与公众参与、数字政府、住房与社区更新、教育五个领域的“现象—机制—可观察含义—反证”诊断，另有政策效果证据七问和 MPA 论文常见短板。内容是分析候选，不作为引文证据。
- `evidence-readiness.md` 新增阅读笔记的使用边界：标明阅读范围，区分作者发现与笔记者引申，核对笔记内部数字，不转发用户私人笔记。

### Changed

- `bureaucracy-theory.md` 补充专项整治常态化、配套资金缺口、领导更替三种现象，并要求理论超出原作范围时标明是引申。
- `mpa-knowledge.md` 理论地图新增“领域机制”一组 5 个理论；相关路由按需引用领域诊断。

## [2.4.3] - 2026-12-23

### Fixed

- `mpa-skill-workbuddy.zip` 改为最多两级目录（`mpa-skill/<目录>/<文件>`），修复 WorkBuddy 开放平台上传时的「目录层级超限」错误。包内 Python 模块移到 `mpa-skill/evidence_workbench/`，入口仍是 `scripts/mpa_evidence.py`；源码和标准包的目录结构不变。

## [2.4.2] - 2026-12-23

### Added

- 打包工具新增 `--target workbuddy`，生成 `mpa-skill-workbuddy.zip`：仅把展示字段提升到 frontmatter 顶层，使 WorkBuddy 技能卡片显示中文名称和描述；`SKILL.md` 源文件与标准包不变。Release 同时附带两个 ZIP。

### Changed

- 文档记录 WorkBuddy 5.13.2（macOS）GUI 导入与合成材料试用的实测结果和未覆盖范围。

## [2.4.1] - 2026-12-02

### Added

- `ingest` 导入 PDF 时自动检测极低文本页（`< 40` 字符）并在返回中给出 `low_text_pages` 与提示，便于第一时间发现扫描件附录、纯图页或封面页。
- `segments --search` 新增 `--normalized` 选项（忽略空白与全半角差异，解决中文 PDF 跨行断词搜不到的问题），并围绕命中词居中截取 300 字预览窗口。
- `review-sheet` 新增 `--full-context` 选项；默认对长段落/整页 PDF 按引文位置前后 ±180 字居中摘录，邻页按边界取前页末尾/后页开头（≤240 字），大幅压缩 PDF 复核单阅读体积。
- `check-draft` 新增 `literature_citations_skipped` 统计字段：自动合并段内硬换行，并跳过带学术引文标记（`[1]`、`（作者，年份）`、中文句尾脚注号）的文献转述句，降低长文自检噪音（过度断言 `overclaiming_language` 仍照常检查）。

### Validation

- 本地双环境（系统 Python 与含 `pymupdf/pdfplumber/pypdf` 的 Python 3.12 环境）85 个单元测试、`tools/check_release.py`、`tools/package_skill.py` 与真实 51 页中文案例 PDF 复测全部通过。

## [2.4.0] - 2026-12-01

### Added

- 新增 `list` 只读盘点命令（支持 `--only documents|claims|evidence` 与 `--pending`），无需导出即可查看已登记资料、论断与待复核证据。
- 新增 `claim-update` 命令与 Schema v3 自动迁移：支持修订论断表述/类型/竞争解释，或附理由软撤回（`--status withdrawn --note`），保留审计痕迹。
- 新增 `review-sheet` 与 `review-apply`（支持 `--dry-run`）：将待复核证据连同前后上下文导出为 Markdown 人工核对单，由研究者离线核对后批量回灌，依旧严禁模型代签 `verified`。
- `redact` 新增 `.docx` 脱敏（支持跨 `<w:r>` 拆分词命中并保留原文档结构）与 `--init-terms` 术语表模板生成；自动脱敏模式补充统一社会信用代码与银行卡号。
- PDF 文本提取新增多后端优先级：`pymupdf` → `pdfplumber` → `pypdf`（均保持可选、不静默安装），`doctor` 新增 `pdf_backends` 与 `pdf_preferred_backend` 字段；`pyproject.toml` 新增 `[pdf-cjk]` 可选依赖组。
- 新增可一键复现的端到端示范目录 `docs/examples/demo-run/`（纯合成基层治理材料 + `run_demo.py`）。
- 新增[发布前检查清单](docs/release-checklist.md)：六处版本轴的对齐要求、本地三道预检、打包内容自检、`publish-release` 的三条分支、发布后核验命令、发错版本的处理方式，以及 `check_release.py` 全部报错的对照表。

### Changed

- `check-draft` 降噪：默认跳过 Markdown 代码块、表格分隔行、`参考文献/References` 章节（可用 `--include-references` 开启）以及「由于篇幅/旨在/试图」等非实证过渡套话，并检查是否引用了已撤回论断（`withdrawn_claim_cited`）。

### Fixed

- 修复 `audit --strict` 门禁死结：将常驻提示 `causal_design_requires_review` 的严重级别调整为 `info`，使完成竞争解释与人工复核的因果论断库能够干净通过 `--strict` 门禁。
- 修复 `Redactor.text()` 顺序链式替换可能把前一条替代词被后续规则二次误伤的问题，改为最长词优先的单次正则扫描替换。

### Validation

- 本地全量单元测试（81 例，新增 `tests/test_v24_improvements.py` 12 例）、`tools/check_release.py`、`tools/package_skill.py` 与 `docs/examples/demo-run/run_demo.py` 全部通过，并在独立 Python 3.12 环境实测 `pymupdf` 抽取中文 PDF。测试通过不等于研究质量已被证明。

## [2.3.2] - 2026-11-20

### Added

- `audit --strict`：未决警告（待复核、论断无证据、因果论断无竞争解释）同样令 `ok` 为假并返回退出码 2，便于脚本与 agent 做门禁；`audit` 输出新增 `counts`（error/warning/info）与 `strict` 字段，默认严格度不变。
- `doctor` 新增 `python_minimum`、`python_usable`、`python_status`、`warnings`：把「受测下限」与「本机能否实际运行」分开报告，不再用一个布尔值同时表达两件事。
- 新增[十分钟快速开始](docs/quickstart.md)：一份材料从预检、导入、定位、引证、人工复核、门禁审计到导出的完整路径，附失败信息对照表。

### Changed

- `cite` 的失败信息改为可执行：引文错位时指出它实际所在的定位；引文近似时给出最长逐字片段与多余字符；无法匹配时给出可直接复制的 `segments` 检查命令。匹配规则不变，仍是逐字匹配、仍拒绝近似替换。
- 「未知文档 ID」错误改为列出已登记文档并提示 `ingest`；文档 ID 由内容哈希派生，无法靠格式猜测。
- `pyproject.toml` 版本与 Skill 版本统一为 2.3.2，`tools/check_release.py` 交叉校验打包版本，避免两条版本轴静默漂移。

### Fixed

- `tests/test_skill_portability.py` 不再假定解释器一定受支持：`python_supported` 的期望值由 `sys.version_info` 推导，并断言 `python_usable` 与 `warnings` 一致（此前在 Python 3.9 上必然失败）。

### Removed

- 删除 `.github/workflows/release-recovery.yml`：它是 v2.3.1 发布补救用的一次性工作流，版本写死在该发行上，保留只会在手动触发时失败。正常发行仍由 `ci.yml` 的 `publish-release` 承担。

### Validation

- 本地 Python 3.9.6 下 69 个测试全部通过（新增 `tests/test_diagnostics.py` 12 例、发行元数据 2 例）；`tools/check_release.py` 与 `tools/package_skill.py` 均通过。测试通过不等于研究质量已被证明。

## [2.3.1] - 2026-11-09

### Changed

- 已授权的只读任务直接执行；Zotero/Obsidian 仅按请求或既有授权使用，外部写入和来源持久化继续遵守授权范围与人工复核规则。
- 将 Research Spine 用作按需诊断清单；新增本地文献库证据就绪规则，显式检查方法标签与原文角色冲突、阅读范围和项目数据可行性。
- 修复通用 Skill frontmatter 兼容性：版本、作者、双语名称、描述和示例移入标准 `metadata` 的字符串字段；发行工具和安装包测试同步读取 `metadata.version`。
- 修复纵向预测中的全样本预处理要求，明确训练／评价隔离；文档编辑改为使用当前工具 schema，未知写入状态先停止并核验；理论地图明确其候选性质与来源核验边界。

### Validation

- Mac 本地 Python 3.12 下 55 个项目测试通过；两例合成材料独立模型回归试跑 2/2 通过，见 `docs/validation/v230-evidence-flow-results.md`。修复元数据后，源码与解包后的安装包均通过通用 Skill 校验，发行元数据检查通过。
- 执行手册追加两例独立模型回归试跑，分别覆盖未来数据泄露和当前文档工具合约，2/2 通过，见 `docs/validation/execution-repair-results.md`。均为单次合成开发案例，不代表一般可靠性。

## [2.3.0] - 2026-11-08

### Added — 面向在职 MPA 学生
- 新增 `references/in-service-research.md`：工作问题 → 选题（四层拆解、候选题六维比较）、局内人研究检查（角色冲突、权力关系、知情同意、材料分级、沉默群体）、本地脱敏流程、论文与政策建议报告同源产出、碎片时间续接。
- 新增 `references/coaching-mode.md`：只追问与诊断、不代写；按研究主线追问、问卷/访谈/结论措辞诊断、`check-draft` 结果解读、答辩模拟、导师沟通包。
- 路由新增「工作问题选题」与「教练模式」两条路线及「工作 → 论文」组合序列。
- 证据工作台新增 `check-draft`、`progress`、`redact`、`export --redact`/`--redact-terms`、`workspace-init`、`env-check` 命令。
- 引文支持跨行/跨页范围定位（`L3-L5`）、显式 `--normalized` 匹配（保存原文逐字片段并标记 `match_mode`）、DOCX 脚注 `fn.N` 与尾注 `en.N`。
- `claim --rival-of` 登记竞争性解释；审计新增 `no_rival_explanation`、`rival_untested`、`normalized_match_check_context`。
- 新增说明图 `assets/in-service.svg`（在职研究路径与教练模式循环）；更新 `workflow.svg`、`evidence-flow.svg` 的功能文字。正式 Logo 保持不变。

### Changed
- `SKILL.md` 的 `description` 加入中文触发关键词，并说明在职研究与教练模式入口。
- 证据库结构升级为版本 2，打开旧工作区时自动迁移，已有证据与复核状态不变。
- 工作区配置改为跨平台：macOS `~/Library/Application Support/mpa-skill/config.json`、Windows `%APPDATA%\mpa-skill\config.json`、Linux `~/.config/mpa-skill/config.json`。
- CI 改为 macOS / Windows / Linux × Python 3.10 / 3.13 矩阵，全部测试使用 Python。
- Skill 契约测试改写为 `tests/test_skill_contract.py`：只锁定安全红线、引用关系、场景结构与隐私扫描，不再用约 200 条正则冻结普通措辞。

### Removed
- PowerShell 工作区脚本与 PowerShell 测试（由 Python 实现替代）。
- 与 Skill 无关的 `ml-analysis/` 旧实验代码。

### Validation
- 新功能均以合成数据通过单元与 CLI 测试；尚未进行真实学生使用评估。v1.0.0 基准报告保持历史口径，不代表本版本。

## [2.2.3] - 2026-10-26

### Fixed — 恢复用户已选定的品牌图形
- 修正 v2.2.2 误将用户提供的品牌图片视为参考方向而自行重画的问题。将正式 Logo 恢复为基于上传稿轮廓描摹的连写 M/P、青绿色 A、白色上升路径与金色圆点。
- 同步 README Logo、项目横幅、完整中英文字组合版、单色图形及品牌规范，并加入锁定关键符号的自动化检查，降低后续被无意替换的风险。
- 保留所有研究工具与 Skill 安装 ID；只做视觉与说明修正。

## [2.2.2] - 2026-10-26

### Changed — MPA 字母品牌标志
- 根据新的品牌反馈，将「证据之河」替换为清晰的 **MPA** 几何字母标志（M 内青绿色数据柱、A 内研究上升弧线），移除不直观的复杂具象元素。
- 更新 `assets/logo.svg`、`assets/banner.svg`、`assets/logo-mono.svg` 及中英文品牌说明；核心字母采用 SVG 路径，在 32/64 像素下仍可辨认。
- 保持 Codex/WorkBuddy 安装标识、Python/SQLite 证据工具与协议不变；通过自动发布流程更新 v2.2.2 安装 ZIP 和完整性校验文件。

## [2.2.1] - 2026-10-26

### Changed — 视觉标识优化
- 将通用书本加对勾图形替换为「证据之河」主题标识，用研究路径连接公共治理、知识源与利益主体节点，并优化 GitHub 头像等小尺寸场景的识别。
- 更新 SVG Logo 和项目 Banner，新增不含文字的单色 SVG，以及可维护的品牌使用指南。
- 保留研究工具、工作流和现有安装标识；这是视觉改进补丁，不宣称新增科研效果或客户端适配测试。

## [2.2.0] - 2026-10-26

### Added — 研究与工具
- **Case Research Engine**：研究视角诊断、动态利益主体、事件链、机制与替代解释核对、证据缺口管理，短任务保持轻量。
- **Evidence Protocol**：区分来源原文、观察事实、解释推断和建议，保留缺失、矛盾和待核验信息。
- **离线证据工作台（实验性）**：随 Skill 分发 Python/SQLite 命令行工具；支持 TXT、Markdown、CSV、DOCX 和可提取文字的 PDF（需可选 pypdf）；具备 SHA-256 快照、来源定位、主张—证据链接、人工复核、审计与 Markdown/JSON 导出。
- **Codex/WorkBuddy 双客户端分发**：单 Skill ZIP、双语展示信息、只读 doctor 预检、脱离完整 Git 仓库的可移植性测试。
- **设计与品牌**：MPA Research Agent（公共管理证据研究助手），新版 Logo、Banner、Research Spine、工作流程和证据架构 SVG。

### Changed — 结构、文档与分发
- 保留 `mucjustin/mpa-skill` 仓库和 `mpa-skill` Skill ID，保障原安装命令兼容。
- 证据 Python 核心仅保留在 `skills/mpa-skill/scripts/evidence_workbench/`；工作区 PowerShell 辅助工具继续保留。
- 更新 README 中英文、安全政策、贡献指南、安装兼容性说明；删除不再使用的旧插画和可重建的历史图表产物，保留研究历史与分析源码。
- 增加版本与发布说明同步检查；由通过测试的主分支发布带 Skill ZIP 和 SHA-256 文件的 GitHub Release。

### Validation & limitations
- CI 的程序、ZIP、隔离安装、SVG、链接、PowerShell 检查证明的是**软件行为**，不是研究结论的实证准确性。
- 哈希与逐字引用不证明来源真实性、样本代表性或因果结论；已验证状态需要研究者明确人工确认。
- 本地证据库未加密；WorkBuddy GUI 安装以及真实研究质量 A/B 评估尚未完成。

## [2.1.0] - 2026-08-25

### Added（模板弹性与覆盖检查）

- **模板弹性规则**：用户指定格式、请求非标准交付物或明确要求简短输出时，模板骨架降级为检查清单——结构从用户，必填维度从模板
- **备选方案覆盖检查**：案例分析模板新增检查行——供给侧工具 / 需求侧评估 / 信息与问责机制（含如实上报的激励与容错）三类至少各考虑一项，考虑后排除须说明理由
- **分层标记**：案例分析模板各节标注 [证据]/[推断]/[建议]，交付时保留标记或以等价方式区分
- **A/B 回归对比方法**（`docs/validation/a-b-regression.md`）：发布前用同题双版本隔离对照检测行为漂移（安全决策等价 + 模板聚焦偏差）；已记录 2026-08-24 v1.0.0 vs v2.0.0 对照结果

### Validation

- 行为契约无变化（仅模板与验证文档新增，无 SKILL.md 与路由改动）；契约测试新增模板弹性条款、覆盖检查、分层标记与 A/B 回归文档断言

## [2.0.0] - 2026-08-24

### Changed（架构精简与能力增强）

- **引用文件从 13 个精简为 8 个**：合并四个 MPA 知识文件（理论地图、中国情境、思维清单、课程映射）为统一的 `mpa-knowledge.md`；合并四个执行规则文件（真实数据工作流、本地 Office 编辑、依赖管理、工作区配置）为统一的 `execution.md`
- **SKILL.md 从 48 行精简为 36 行**：用单一「引用加载表」替代分散在 3 段中的 "Read X before Y" 指令
- **routing.md 简化为路由表 + 决策树**：移除冗余的加载指令，用紧凑的表格组织 12 条路由

### Added（新增能力）

- **`templates.md` 实用模板库**：8 种路由的落地模板（案例分析、政策备忘录、文献综述、研究设计、田野调查清单、数据分析报告、答辩准备、课程笔记），每个模板含结构骨架和检查清单
- **知识库扩展**：理论地图新增运动式治理、目标责任制、公共选择理论、网络治理、民主行政、政策终结、间断均衡 7 个理论（共 26 个 → 33 个）；中国情境库新增区域协同、营商环境优化、生态环境治理、数据治理与隐私保护 4 个情境（共 10 个 → 14 个）；思维清单新增政策评估意识原则
- **方法选择决策树**：按数据特征和研究问题类型自动推荐定量/定性/混合方法

### Removed

- 删除 `mpa-theory-map.md`、`mpa-china-contexts.md`、`mpa-thinking-checklist.md`、`mpa-course-map.md`（合并入 `mpa-knowledge.md`）
- 删除 `real-data-workflow.md`、`local-office-editing.md`、`dependencies.md`、`workspace-configuration.md`（合并入 `execution.md`）

### Migration

- 旧版本引用的文件路径已变更：`real-data-workflow.md` → `execution.md`（数据工作流章节）、`local-office-editing.md` → `execution.md`（Office 编辑章节）、`dependencies.md` + `workspace-configuration.md` → `execution.md`（依赖管理 + 工作区配置章节）、四个知识文件 → `mpa-knowledge.md`（对应章节）
- `SKILL.md` 的引用加载表完整映射了新路径

### Validation

- 继承 [v1.0.0 基准](docs/validation/v1.0.0-benchmark.md)：本次为架构重构（文件合并与模板新增），未改变研究行为，因此基准数据无需重跑
- README 证据边界仍引用 v1.0.0 冻结基准，因为该基准对应的行为契约未变

---

## [1.0.0] - 2026-08-24

首个公开发布版本。开发过程中的内部迭代标签（含基准条件 `previous` / `current` 的对应关系）见[基准报告](docs/validation/v1.0.0-benchmark.md)的命名说明。

### Added

- MPA Research Spine 研究主线：公共问题 → 利益相关者 → 制度语境 → 理论 → 证据 → 方法 → 分析 → 建议
- 13 条路由（双语关键词）：课程、案例分析、案例大赛、政策备忘录、文献综述、研究设计、田野调查、数据分析、学位论文、论文答辩、非公管转公管、理论接地、中国情境检验
- 四份 MPA 知识本体文件：
  - `mpa-theory-map.md`：理论地图（政策执行与基层 / 制度与激励 / 治理与制度主义 / 政策过程）
  - `mpa-china-contexts.md`：中国治理情境库
  - `mpa-thinking-checklist.md`：公管思维清单（13 项原则 + 反模式）
  - `mpa-course-map.md`：课程-能力映射
- 可靠性层：数据先于写作、STATE_UNKNOWN 安全停止、双向验收
- Provider-neutral Office 编辑规则：能力预检 → 变更事务 → 恢复 → 条件兼容 → 验收
- 真实数据工作流：标准化解释边界、来源/数据/数值审计
- 案例竞赛规则：三件套结构、叙事弧、访谈证据、理论适用性、AIGC 边界
- 非 MPA → MPA 转化路由：研究设计处理，改写前经 Research Spine 重锚
- 通用 AIGC 披露规则
- AI 使用声明生成器（`skills/mpa-skill/references/aigc-disclosure.md`）：工具名称、版本、官方网址、使用用途、具体环节、参数设置、验证过程七字段仅取自实际发生的工具使用，未核实字段保留 `AUTHOR_INPUT_NEEDED`，不写入未执行的验证，且不代签、不代交声明；SKILL.md、routing.md、mpa-deliverables.md 与双语 README 同步挂载
- 公开基准资产：论文清单（`docs/validation/mpa-thesis-corpus.json`）、机器可读结果（`docs/validation/v1.0.0-results.json`）、基准报告（`docs/validation/v1.0.0-benchmark.md`）
- GitHub Actions CI：契约测试 + 可靠性场景 + 论文清单 + 工作区脚本
- 工作区初始化与环境检查脚本（PowerShell，支持 WhatIf 预览）
- Issue 模板、PR 模板、贡献指南
- MIT 许可证与安全披露政策

### Changed

- 路由采用双语关键词匹配，中文查询准确率从 14% 提升至 93%
- README 中英文版同步加入数据先于写作、可恢复 Office 交付、开放论文审计示例、三个起步提示及证据边界；中文版在功能区前置基准局限摘要与 AI 使用合规叙事
- Office 交付在中断后重新获取文档身份、核对新旧内容并恢复到可验证状态，无法判定时停在 `STATE_UNKNOWN`

### Validation

- 冻结候选在合成场景中为 8/8；无 Skill 与早期内部迭代均为 7/8，差值均为 +1/8（+12.5 个百分点）；
- 真实论文验证为 7 篇开发集加 3 篇留出集。两个版本均完成 10/10 路由、找出 30/30 个预登记风险，记录输出中的不受支持声明为 0；观察到的改进限于陈旧产物拒绝和可恢复交付，不代表论文诊断更优；
- 限制：每个条件仅一次响应；4/10 个 PDF 结构预检为 `UNAVAILABLE`；10 篇试点不是总体估计；只有 1 条中国情境记录；来源链接可能漂移。
- AI 使用声明断言已纳入 `tests/Test-PublicSkill.ps1`（文件清单、七字段、防捏造、验证溯源、责任边界、README 双语链接、隐私扫描），契约测试与可靠性场景测试各连续 5 轮通过；
- PowerShell 5.1 兼容。
