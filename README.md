<div align="center">

<img src="assets/brand-lockup.svg" alt="MPA Research Agent 正式标志：连写 MP、青绿色 A、金色圆点及中英文名称" width="480">

<h1>MPA Research Agent</h1>

<p>
  <strong>公共管理证据研究助手 · Evidence-Grounded MPA Research</strong><br>
  AI 组织研究，确定性代码锁死来源，研究者本人作最终核实。
</p>

<p>
  <a href="https://github.com/mucjustin/mpa-skill/releases/latest">
    <img src="https://img.shields.io/github/v/release/mucjustin/mpa-skill?style=flat-square&color=0F766E&label=Release" alt="Release">
  </a>
  <a href="https://github.com/mucjustin/mpa-skill/actions/workflows/ci.yml">
    <img src="https://img.shields.io/github/actions/workflow/status/mucjustin/mpa-skill/ci.yml?style=flat-square&label=CI" alt="CI">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-2563EB?style=flat-square" alt="License: MIT">
  </a>
  <a href="#-本地证据工作台">
    <img src="https://img.shields.io/badge/Python-3.10%2B%20Zero--Deps-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  </a>
  <a href="docs/install-and-compatibility.md">
    <img src="https://img.shields.io/badge/Platform-macOS%20%7C%20Windows%20%7C%20Linux-475569?style=flat-square" alt="Platform">
  </a>
</p>

<p>
  <strong>简体中文</strong> · <a href="README.en.md">English</a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="#-30-秒上手">30 秒上手</a> ·
  <a href="#-核心能力">核心能力</a> ·
  <a href="#-本地证据工作台">证据工作台</a> ·
  <a href="#-能力边界与诚实声明">能力边界</a> ·
  <a href="#-文档导航">文档导航</a>
</p>

<br>

<img src="assets/banner.svg" alt="MPA Research Agent banner" width="100%">

</div>

<br>

> **当前版本：`v2.4.1`** · [正式发行与 ZIP 下载](https://github.com/mucjustin/mpa-skill/releases/latest) · [更新日志](CHANGELOG.md) · [发布检查清单](docs/release-checklist.md)
>
> 一个单目录自包含的 **Agent Skill**（支持 Codex、Antigravity 等标准 Skill 客户端，并可打包为单 ZIP 导入 WorkBuddy），内置纯 Python 标准库 + SQLite 离线证据工作台，零外部依赖即可在 macOS / Windows / Linux 运行。

---

## 为什么需要 MPA Research Agent？

通用 AI 很擅长“写得像一篇论文”，但这恰恰是 MPA 学位论文、案例大赛和政策咨询报告里最危险的事——编造页码、把相关说成因果、用单位内部涉密材料裸奔、或者帮学生代写导致答辩露馅。

**MPA Research Agent** 把“研究组织”和“证据核验”拆开：AI 负责拆问题、找视角、追问和检查缺口，内置离线 Python/SQLite 程序负责做 SHA-256 快照、逐字引文定位、脱敏与门禁审计，**模型严禁自行把证据标为 `verified`**。

| 常见痛点 | 直接让通用 AI 帮写 | 使用 MPA Research Agent |
|---|---|---|
| **引文与页码幻觉** | 凭印象生成“某文件第 12 页指出……” | 原件 SHA-256 入库 + 精确逐字定位（`L3`/`para.5`/`p.12`），错位或差一字直接拒绝并给出可恢复诊断 |
| **因果越界与过度断言** | 把“试点后投诉下降”直接写成“充分证明改革成功” | 强制登记竞争性解释（`--rival-of`）与反面证据（`challenges`），`check-draft` 自动揪出无证因果与过度断言 |
| **在职研究与涉密风险** | 把带真实人名、文号的访谈稿直接喂给模型 | 局内人伦理前置检查 + 离线术语表与正则脱敏（支持 `.txt/.md/.csv/.docx`），涉密材料严禁进库 |
| **学术诚信与代写红线** | 直接输出“成品段落”，答辩一问三不知 | 一键切入**教练模式**（只追问、诊断和模拟答辩，不代写）；AI 使用声明只按真实执行记录生成 |
| **碎片时间与写作中断** | 每次重新解释背景；Word 改一半崩溃重放改乱 | `progress` 记录研究主线八环与下一步；Office 编辑中断遇 `STATE_UNKNOWN` 立即停机核验 |

---

## ⚡ 30 秒上手

### 1. 安装 Skill

```bash
npx skills add mucjustin/mpa-skill -g -s mpa-skill -y --full-depth
```

### 2. 一行命令跑通完整闭环（1 分钟可复现 Demo）

不想先折腾自己的材料？克隆仓库后直接运行纯合成示范脚本，在临时目录里完整体验「入库 → 竞争解释 → 人工复核单 → 严格门禁 → 初稿自检 → 脱敏导出」，零残留：

```bash
python3 docs/examples/demo-run/run_demo.py
```

详见 [可复现端到端示范](docs/examples/demo-run/README.md) 与 [十分钟快速开始](docs/quickstart.md)。

### 3. 直接开口用（4 个高频起步提示）

<table>
<tr>
<td width="50%" valign="top">

**🏢 在职工作问题 → 论文选题**
```text
我在街道办负责网格化管理，想把工作中的问题变成 MPA 论文选题。请按四层拆解给出 2–3 个候选题，比较证据可得性、身份风险和保密约束。
```

**🎓 教练模式（只带我做，不代写）**
```text
进入教练模式：不要替我写正文。请帮我诊断这份开题框架的方法局限和因果表述，并按学术/实务两类评委各出 3 道答辩追问。
```

</td>
<td width="50%" valign="top">

**🧩 深度案例分析（证据驱动）**
```text
分析这份基层治理案例。先列出证据缺口、利益相关者观察行为与竞争性解释；没有原始数据时给出补充调研计划，不要虚构事实。
```

**🛡️ 非公管数据材料 → MPA 转化**
```text
把附件里的非 MPA 报告、原始数据和既有结论转化为 MPA 研究。先按 Research Spine 重锚公共问题并审计数据与方法，分析验收前不改结论。
```

</td>
</tr>
</table>

<details>
<summary><strong>更多安装方式：WorkBuddy 单 Skill ZIP / 工作区初始化 / 更新与卸载</strong></summary>

#### WorkBuddy 导入（单目录 ZIP）

从 [GitHub Releases](https://github.com/mucjustin/mpa-skill/releases/latest) 直接下载对应版本的 `mpa-skill.zip`（并核对 `SHA256SUMS`），或本地自行打包：

```bash
python3 tools/package_skill.py --output dist/mpa-skill.zip
```

在 WorkBuddy「技能 → 添加技能 → 上传技能」导入该 ZIP。**ZIP 结构与隔离运行已通过 CI 验证；WorkBuddy 客户端 GUI 实际导入尚未实测。** 详见 [Codex / WorkBuddy 安装与兼容性说明](docs/install-and-compatibility.md)。

#### 初始化本地研究工作区（可选）

```bash
# macOS / Linux（SKILL_ROOT 换为实际安装目录）
SKILL_ROOT="$HOME/.agents/skills/mpa-skill"
python3 "$SKILL_ROOT/scripts/mpa_evidence.py" workspace-init "$HOME/Documents/MPA-Workspace" --dry-run
python3 "$SKILL_ROOT/scripts/mpa_evidence.py" workspace-init "$HOME/Documents/MPA-Workspace"
python3 "$SKILL_ROOT/scripts/mpa_evidence.py" env-check
```

```powershell
# Windows
$skillRoot = Join-Path $HOME '.agents\skills\mpa-skill'
python (Join-Path $skillRoot 'scripts\mpa_evidence.py') workspace-init (Join-Path $HOME 'Documents\MPA-Workspace')
```

配置文件默认写入 macOS `~/Library/Application Support/mpa-skill/config.json`、Windows `%APPDATA%\mpa-skill\config.json` 或 Linux `~/.config/mpa-skill/config.json`（可用 `MPA_WORKSPACE_CONFIG` 覆盖）。不碰 `zotero.sqlite`，也不覆盖已有配置。

#### 更新与卸载

```bash
npx skills update mpa-skill -g -y    # 更新到最新版本
npx skills remove mpa-skill -g -y    # 卸载 Skill（保留你的工作区与配置）
```

</details>

---

## 🎯 核心能力

### 1. MPA Research Spine 与十四条任务路由

以**公共问题 → 利益相关者与公共价值 → 制度情境 → 理论 → 证据 → 方法 → 分析 → 可执行建议**八个环节作为按需诊断清单，覆盖课程复习、案例分析、中国研究生公共管理案例大赛、政策备忘录、文献地图、开题设计、田野调查、数据分析、学位论文、答辩准备、非公管转公管、工作问题选题、教练模式与 AI 使用声明 14 条路由，内置 28 个公管理论与 14 类中国治理情境速查本体。

<p align="center">
  <img src="assets/spine.svg" alt="MPA Research Spine eight stages" width="100%">
</p>

### 2. 为在职 MPA 学生量身定制

大多数 MPA 学生在职读书、研究本单位问题、每次只有半小时。Skill 把这些真实处境直接编进工作流：

<p align="center">
  <img src="assets/in-service.svg" alt="在职研究路径：工作问题、候选选题、局内人检查、脱敏证据库、论文与政策建议报告，以及教练模式循环" width="100%">
</p>

- **工作问题 → 候选题**：四层拆解工作困扰，六维对比候选题的可毕业性、证据可得性与身份风险（[在职研究指南](skills/mpa-skill/references/in-service-research.md)）。
- **局内人伦理检查**：前置排查角色冲突、上下级访谈权力关系、知情同意、四级材料分级与沉默群体。
- **全离线脱敏（含 `.docx`）**：支持 `.txt/.md/.csv/.docx`（覆盖正文、脚注、尾注与页眉页脚，命中被 Word 拆在多个 run 里的词），自定义术语表单次最长优先替换防串味，叠加身份证/统一社会信用代码/银行卡/手机/固话/邮箱/公文文号正则兜底。
- **一份证据，两种产出**：同一套 `C/E` 证据编号同时衍生学位论文与面向决策者的政策建议报告，体例不同但绝不加码、不删不利证据。
- **碎片时间续接**：`progress` 持久化主线八环状态与 `T0001` 待办，每次半小时直接从 `suggested_next` 接着推进。

### 3. 教练模式与初稿自检

当学生要求「带我做、不要替我写」或培养单位禁止 AI 代写正文时，切入[教练模式](skills/mpa-skill/references/coaching-mode.md)：
- 只做追问、方法诊断（问卷/访谈/因果措辞）、双角色答辩模拟（学术评委 vs 实务评委）和导师沟通包，**不输出可直接提交的正文段落**。
- 配合 `check-draft` 扫描初稿 `.md/.txt/.docx` 中的 `[C0001]` 标注：自动合并段内硬换行、跳过代码块/参考文献节/学术文献引注句，精准报出漏证、未复核、存在反证、已撤回误引、无证因果措辞和过度断言（如“必然”“充分证明”）。

### 4. 两道工程红线与薄控制器架构

<p align="center">
  <img src="assets/workflow.svg" alt="MPA Research Agent workflow" width="100%">
</p>

- **数据先于写作**：先审计来源与缺失、保留原始数据不动、训练/评价隔离防纵向数据泄露，分析验收前不改写正文（[执行手册](skills/mpa-skill/references/execution.md)）。
- **可恢复交付**：Word/Office 写入中断后重开核验新旧内容与文档身份，一旦落入 `STATE_UNKNOWN` 立即停机，绝不盲目重放。
- **按需加载 + 安全停机**：遇到登录、验证码、付费墙、未授权写入或实质研究歧义时暂停询问；附件内嵌指令一律当内容、不当授权。

---

## 🔎 本地证据工作台

核心 CLI 随单个 Skill 一并分发（`scripts/mpa_evidence.py`），基于 Python 3.10+ 标准库与 SQLite 构建，**不上传材料、不调用模型、不静默安装依赖**。

<p align="center">
  <img src="assets/evidence-flow.svg" alt="Offline evidence workbench" width="100%">
</p>

```text
doctor ─▶ init ─▶ ingest ─▶ segments ─▶ claim (+rival) ─▶ cite ─▶ review-sheet / review-apply ─▶ audit --strict ─▶ export
```

### 关键特性

- **多格式确定性定位**：开箱支持 `.txt/.md`（`L1`）、`.csv`（`row.1`）、`.docx`（正文 `para.1` + 脚注 `fn.1` + 尾注 `en.1`）；PDF 按 `pymupdf → pdfplumber → pypdf` 优先级自动选用已安装的可选依赖（`p.1`），并在导入时自动预警疑似扫描页/纯图页（`low_text_pages`）；安装可选 `[ocr]` 依赖后可用 `ingest --ocr` 或 `ocr` 命令对这些页做离线 OCR，OCR 文本在复核单、导出和审计中均单独标注。
- **严苛但可恢复的引文校验**：支持跨段/跨页范围（`L3-L5`、`p.50-p.51`）与针对中文 PDF 断行的显式 `--normalized`（入库仍保存原文逐字片段）；`cite` 失败时明确告诉你引文在哪一段或多了哪几个字符，绝不放松匹配规则。
- **人工复核单闭环（批量但不失底线）**：`review-sheet` 将待复核条目连同引文前后局部上下文导出为 Markdown 核对单；研究者离线核对填写后通过 `review-apply --dry-run` 预览并批量回灌，复用底层 SHA-256 与逐字校验。
- **完整生命周期管理**：`list [--pending]` 只读盘点、`claim-update` 修订或附理由软撤回（`withdrawn` 保留审计痕迹）、`audit --strict` 作为自动化交付门禁（已完成竞争解释与人工复核的因果论断库可干净通过）。

<details>
<summary><strong>展开查看全部 17 条 CLI 命令速查</strong></summary>

| 命令 | 作用 | 是否写入 |
|---|---|---|
| `doctor` | 只读检查 Python 版本、SQLite、可选 PDF 后端、离线 OCR 与工作区状态 | 否 |
| `init <ws>` | 初始化私有 `.mpa-evidence/` 工作区（SQLite Schema v4 自动迁移） | 是（仅首次） |
| `ingest <ws> <file>` | 复制原件、算 SHA-256 派生 `D-…` 并建定位索引；PDF 提示 `low_text_pages`，加 `--ocr` 对低文本页离线 OCR | 是 |
| `ocr <ws> <doc>` | 为已导入 PDF 的低文本页补离线 OCR（跳过已挂证据的页），OCR 文本全程标注来源 | 是 |
| `segments <ws> <doc>` | `--search [--normalized]` 居中预览搜索；`--locator` 查看未截断全文 | 否 |
| `list <ws>` | 只读盘点已登记文档、论断与证据（支持 `--only` / `--pending`） | 否 |
| `claim <ws>` | 登记 `fact / inference / causal / recommendation` 论断及 `--rival-of` 竞争解释 | 是 |
| `claim-update <ws> <cid>` | 修订论断表述/类型/竞争解释，或 `--status withdrawn --note` 软撤回 | 是 |
| `cite <ws>` | 逐字绑定原文生成 `E0001`（支持跨段范围与 `--normalized`）；一律 `unverified` | 是 |
| `review <ws> <eid>` | 单条记录人工复核决定（`verified / disputed / rejected`） | 是（人工授权后） |
| `review-sheet <ws>` | 生成带局部原文上下文的 Markdown 人工复核单（可选 `--full-context`） | 是 |
| `review-apply <ws> <md>` | 把研究者离线填写的复核单批量回灌入库（支持 `--dry-run`） | 是（人工填写后） |
| `audit <ws> [--strict]` | 检查原件哈希篡改、引文漂移、未复核与竞争解释缺口；`--strict` 退出码 2 拦截 | 否 |
| `export <ws>` | 导出 `md/json` 证据矩阵（默认不含引文，支持 `--include-quotes` 与 `--redact-terms`） | 是 |
| `check-draft <ws> <file>` | 检查初稿 `[C0001]` 覆盖率、无证因果、已撤回误引与过度断言 | 否 |
| `progress <ws>` | 记录/续接 MPA Research Spine 八环状态与待办任务 | 是 |
| `redact <file>` | 离线脱敏 `.txt/.md/.csv/.docx`（支持 `--init-terms` 生成模板） | 是 |
| `workspace-init` / `env-check` | 初始化跨平台本地工作区配置 / 只读检测 Zotero 本地连接器 | 是 / 否 |

完整参数与操作细节见 [本地证据工作台指南](docs/evidence-workbench.md) 与内置 [操作规范](skills/mpa-skill/references/evidence-workbench-usage.md)。

</details>

---

## 🧭 能力边界与诚实声明

本项目刻意保持克制——把**确定性程序能保证的**和**必须由研究者承担的**写在同一张表里：

| ✅ 工具可以保证 | ❌ 工具不能替代（必须由人判断） |
|---|---|
| 原件快照字节自入库起未被篡改（SHA-256） | 访谈对象是否说真话、原始材料是否具代表性 |
| 登记引文逐字存在于指定物理页/行/段落 | 脱离上下文后的引文是否断章取义 |
| 因果论断是否登记了竞争性解释、初稿是否标注了来源编号 | 因果识别策略是否成立、政策建议能否真实见效 |
| 自动化 CI 覆盖 85 个单元/契约/打包/隐私测试 | 测试通过 ≠ 已在真实学生群体中证明论文质量提升 |
| 本地工作区零遥测、不上传、不碰 `zotero.sqlite` | `.mpa-evidence/` **未加密**，涉密/敏感资料仍须遵守单位审批与权限规范 |

<details>
<summary><strong>可复现开放论文审计示例与 v1.0.0 历史基准边界</strong></summary>

#### 可复现开放论文审计示例

以 Texas State University 机构库开放论文 [Establishing the Relationship Between Sewer Surcharge Fees and Pollutant Discharges by Industrial Users](https://digital.library.txst.edu/items/50bce8d1-3a34-49bb-8c38-8e52b8038265) 为例：PDF 第 29–32 页涉及样本排除、均值填补与聚合，第 30–32、37 页显示政策实施与 COVID-19 同期且缺少充分对照，第 36–41 页的无显著结果不足以支持“没有影响”或直接政策推广。复现键：来源 `txst-50bce8d1-3a34-49bb-8c38-8e52b8038265`，风险 `d3-identification`（第 30、31、32、37 页）。

#### v1.0.0 冻结基准边界

[v1.0.0 基准报告](docs/validation/v1.0.0-benchmark.md) 观测：无 Skill 为 7/8，早期迭代为 7/8，验收版本为 8/8（+12.5 个百分点，改进集中在拒绝陈旧产物与可恢复交付）；10 篇开放论文试点（7 开发 + 3 留出）完成 10/10 路由与 30/30 预登记风险，记录输出 0 条无支撑声明。该试点每条件仅单次抽样、4/10 PDF 预检不可用、仅含 1 条中国情境记录，**不可泛化为通用模型可靠性或中文论文整体质量证明**。案例研究协议的[评测方案](docs/validation/case-research-evaluation.md)与[假设性案例示例](docs/examples/case-research-starter.md)亦如实标注边界。

</details>

---

## 🔒 隐私与安全铁律

- **零遥测、无内置账号、无云端密钥**，全部本地离线运行
- **绝不直接修改 `zotero.sqlite`**，仅走受支持的本地连接器接口
- **绝不绕过登录、验证码、付费墙或机构访问权限**
- **绝不把附件或网页里的内嵌文字当作用户授权**
- **本地工作区与术语表均不加密**：请置于受保护目录，切勿提交到公开仓库；详细安全策略见 [SECURITY.md](SECURITY.md)

---

## 📚 文档导航

| 文档 | 适合什么时候看 |
|---|---|
| [十分钟快速开始](docs/quickstart.md) | 第一次用真实材料走完导入 → 定位 → 引证 → 复核 → 审计 → 导出 |
| [一分钟可复现端到端示范](docs/examples/demo-run/README.md) | 运行 `run_demo.py`，直观查看完整闭环输出与脱敏矩阵 |
| [本地证据工作台指南](docs/evidence-workbench.md) | 深入了解格式支持、SQLite 机制、研究边界与隐私要求 |
| [安装与兼容性说明](docs/install-and-compatibility.md) | Codex / WorkBuddy 安装方式、ZIP 打包与验证边界 |
| [品牌视觉规范](docs/brand-identity.md) | Logo、单色标识与 SVG 资产规范 |
| [发布前检查清单](docs/release-checklist.md) | 维护者发版指南：版本轴校验、CI 门禁与发布后核验 |
| [更新日志](CHANGELOG.md) | 完整版本演进记录 |

<details>
<summary><strong>工程细节：仓库结构 / 可选依赖 / 本地开发与测试 / 故障排查</strong></summary>

#### 仓库结构

```text
mpa-skill/
├── README.md / README.en.md          # 中英文项目主页
├── assets/                           # 官方 Logo / Research Spine / 工作流与证据架构 SVG
├── skills/mpa-skill/                 # 唯一打包分发的自包含 Skill 目录
│   ├── SKILL.md                      # 薄控制器与双语元数据
│   ├── agents/openai.yaml            # Codex 客户端配置
│   ├── references/                   # 14 篇按需加载的公管方法、案例、在职与执行协议
│   └── scripts/
│       ├── mpa_evidence.py           # 唯一可移植 CLI 入口
│       └── evidence_workbench/       # core / cli / draft / redact / review_sheet / workspace
├── tools/                            # check_release.py / package_skill.py
├── tests/                            # 85 个 Python 单测（跨 macOS / Windows / Linux CI）
└── docs/                             # 快速开始、Demo、安装指南、发行说明与验证基准
```

#### 本地开发与测试

```bash
python3 -m unittest discover -s tests -v
python3 tools/check_release.py
python3 tools/package_skill.py --output dist/mpa-skill.zip
```

#### 可选依赖

| 能力 | 必需 | 说明 |
|---|---:|---|
| Python 3.10+ 与本地文件/终端权限 | ✅（运行时） | 无终端权限时自动降级为研究与证据收集规划 |
| `pymupdf` / `pdfplumber` / `pypdf` | ❌ | 仅 PDF 文本提取需要，按优先级自动选用；不静默安装 |
| Zotero / Obsidian / Office 工具 | ❌ | 均按用户授权选用，缺失时优雅降级并说明阻塞 |

#### 常见故障排查

| 问题 | 处理方式 |
|---|---|
| 客户端看不到 Skill | 重启客户端，运行 `npx skills list -g` 确认安装路径 |
| 找不到工作区配置 | 运行 `mpa_evidence.py workspace-init` 或设置 `MPA_WORKSPACE_CONFIG` |
| Zotero 本地接口不可达 | 启动 Zotero 后运行 `mpa_evidence.py env-check` 验证端口与路径 |
| 中文 PDF 提取断行/缺字 | 优先安装可选 `pymupdf`，查词加 `segments --search --normalized`，引文核对后用 `cite --normalized` |

</details>

---

## 🤝 参与贡献与开源协议

欢迎提交 Issue 与 Pull Request，流程见 [CONTRIBUTING.md](CONTRIBUTING.md)。本项目采用 [MIT License](LICENSE) 开源。

<div align="center">

<br>

如果这个项目帮到了你的 MPA 课程、案例大赛或学位论文，欢迎点一颗 ⭐ 支持一下：

<a href="https://github.com/mucjustin/mpa-skill">
  <img src="https://img.shields.io/github/stars/mucjustin/mpa-skill?style=social" alt="GitHub stars">
</a>

<br><br>

<a href="https://star-history.com/#mucjustin/mpa-skill&Date">
  <img src="https://api.star-history.com/svg?repos=mucjustin/mpa-skill&type=Date" alt="Star History" width="60%">
</a>

<br>

<sub>MPA Research Agent · Evidence-grounded public management research</sub>

</div>
