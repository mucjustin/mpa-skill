<div align="center">

<img src="assets/brand-lockup.svg" alt="Approved MPA Research Agent emblem with joined MP, teal A, gold dot and bilingual name" width="480">

<h1>MPA Research Agent</h1>

<p>
  <strong>Evidence-Grounded Public Management &amp; MPA Research</strong><br>
  AI organizes the inquiry, deterministic Python checks the sources, and the human researcher owns verification.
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
  <a href="#-offline-evidence-workbench">
    <img src="https://img.shields.io/badge/Python-3.10%2B%20Zero--Deps-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  </a>
  <a href="docs/install-and-compatibility.md">
    <img src="https://img.shields.io/badge/Platform-macOS%20%7C%20Windows%20%7C%20Linux-475569?style=flat-square" alt="Platform">
  </a>
</p>

<p>
  <a href="README.md">简体中文</a> · <strong>English</strong>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="#-30-second-quick-start">Quick Start</a> ·
  <a href="#-core-capabilities">Capabilities</a> ·
  <a href="#-offline-evidence-workbench">Workbench</a> ·
  <a href="#-honest-boundaries">Boundaries</a> ·
  <a href="#-documentation">Docs</a>
</p>

<br>

<img src="assets/banner.svg" alt="MPA Research Agent banner" width="100%">

</div>

<br>

> **Current release: `v2.4.1`** · [GitHub Releases &amp; ZIP](https://github.com/mucjustin/mpa-skill/releases/latest) · [Changelog](CHANGELOG.md) · [Release Checklist](docs/release-checklist.md)
>
> A self-contained **Agent Skill** (for Codex, Antigravity, and compatible Skill hosts, plus a single-folder WorkBuddy ZIP) with a bundled zero-dependency Python 3.10+ / SQLite offline evidence workbench across macOS, Windows, and Linux.

---

## Why MPA Research Agent?

General-purpose AI is good at sounding like a polished MPA paper—and that is the exact hazard in applied public-management coursework, case competitions, and theses: invented page numbers, causal overclaiming, leaking workplace records, or ghostwriting that collapses in defence.

**MPA Research Agent** separates research orchestration from mechanical source verification. AI scopes questions, lenses, rivals, and gaps; bundled offline Python/SQLite tooling handles SHA-256 snapshots, exact verbatim quotation matching, local de-identification, and strict audit gates. **Models are never allowed to mark evidence `verified`.**

| Everyday hazard | Generic AI prompting | MPA Research Agent |
|---|---|---|
| **Citation &amp; page hallucinations** | Invents plausible page numbers or paraphrases quotes | SHA-256 source snapshots + exact locator matching (`L3`/`para.5`/`p.12`) with actionable mismatch diagnostics |
| **Causal overclaiming** | Turns "complaints fell after pilot" into "proves policy success" | Tracks rival explanations (`--rival-of`) and counterevidence (`challenges`); `check-draft` flags untagged causal claims and overclaiming |
| **In-service confidentiality risks** | Pastes identifiable transcripts and official doc numbers into chat | Insider-research ethics gate + offline term/regex redaction for `.txt/.md/.csv/.docx`; classified material stays out |
| **Ghostwriting &amp; integrity risk** | Generates submit-ready prose the student cannot defend | **Coaching mode** asks and diagnoses without drafting; AI-use disclosures record only checks that actually ran |
| **Fragmented time &amp; broken edits** | Re-explains context every session; replays partial Word edits blindly | `progress` persists Research Spine state and next tasks; Office recovery stops at `STATE_UNKNOWN` |

---

## ⚡ 30-Second Quick Start

### 1. Install the Skill

```bash
npx skills add mucjustin/mpa-skill -g -s mpa-skill -y --full-depth
```

### 2. Run the 1-Minute Reproducible Demo

Clone the repository and run a self-contained synthetic walkthrough in a temporary directory—covering ingest, rival claims, human review sheets, strict audit gates, draft self-check, and redacted export with zero leftover files:

```bash
python3 docs/examples/demo-run/run_demo.py
```

See the [reproducible demo guide](docs/examples/demo-run/README.md) and the [ten-minute quick start](docs/quickstart.md).

### 3. Ready-to-Use Starter Prompts

<table>
<tr>
<td width="50%" valign="top">

**🏢 Workplace Problem → Thesis Topic**
```text
I manage grassroots grid-governance tasks and want to turn a workplace bottleneck into an MPA thesis topic. Propose 2–3 distinct candidate topics and compare evidence access, insider risk, and confidentiality constraints.
```

**🎓 Coaching Mode (No Ghostwriting)**
```text
Switch to coaching mode: do not write prose for me. Diagnose the method limits and causal wording in my proposal, then generate 3 academic and 3 practitioner defence questions.
```

</td>
<td width="50%" valign="top">

**🧩 Evidence-Led Case Analysis**
```text
Analyze this grassroots-governance case. Separate observed actions from declarations, expose evidence gaps and rival explanations, and output a collection plan instead of inventing missing facts.
```

**🛡️ Non-MPA Material → MPA Research**
```text
Convert the attached non-MPA report, raw data, and existing conclusions into MPA research. Re-anchor the public problem through the Research Spine and audit data/methods before revising conclusions.
```

</td>
</tr>
</table>

<details>
<summary><strong>More setup options: WorkBuddy ZIP / Workspace initialization / Update &amp; uninstall</strong></summary>

#### WorkBuddy Import (Single-Skill ZIP)

Download `mpa-skill.zip` (and verify `SHA256SUMS`) from [GitHub Releases](https://github.com/mucjustin/mpa-skill/releases/latest), or build it locally:

```bash
python3 tools/package_skill.py --output dist/mpa-skill.zip
```

Import via WorkBuddy → Skills → Add Skill → Upload Skill. **ZIP structure and isolated CLI execution are CI-verified; in-app WorkBuddy GUI import is not yet verified.** See [installation and compatibility](docs/install-and-compatibility.md).

#### Initialize a Local Workspace (Optional)

```bash
# macOS / Linux (point SKILL_ROOT to your actual install location)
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

Config defaults to `~/Library/Application Support/mpa-skill/config.json` (macOS), `%APPDATA%\mpa-skill\config.json` (Windows), or `~/.config/mpa-skill/config.json` (Linux), overridable via `MPA_WORKSPACE_CONFIG`. It never touches `zotero.sqlite` or overwrites an existing config.

#### Update &amp; Uninstall

```bash
npx skills update mpa-skill -g -y    # Update
npx skills remove mpa-skill -g -y    # Uninstall (keeps your workspace and config)
```

</details>

---

## 🎯 Core Capabilities

### 1. MPA Research Spine &amp; Fourteen Task Routes

Uses the eight **MPA Research Spine** links (*public problem, stakeholders &amp; public value, institutional context, theory, evidence, method, analysis, implementable recommendations*) as an on-demand diagnostic checklist across 14 composable routes—course study, case analysis, case competitions, policy memos, literature maps, proposals, fieldwork, data analysis, thesis chapters, defence prep, non-MPA conversion, workplace topics, coaching mode, and AI-use disclosure—backed by a built-in ontology of 28 public-management theories and 14 China governance contexts.

<p align="center">
  <img src="assets/spine.svg" alt="MPA Research Spine model" width="100%">
</p>

### 2. Purpose-Built for In-Service MPA Students

<p align="center">
  <img src="assets/in-service.svg" alt="In-service research path: workplace problem, topic comparison, insider check, de-identified evidence, thesis and policy report, plus the coaching loop" width="100%">
</p>

- **Workplace problem → topic**: four-layer decomposition and six-dimension topic comparison ([in-service guide](skills/mpa-skill/references/in-service-research.md)).
- **Insider-research checks**: role conflicts, power asymmetry in interviews, informed consent, four-tier material classification, and silent stakeholder groups.
- **Offline de-identification (incl. `.docx`)**: single-pass longest-first term replacement across `.txt/.md/.csv/.docx` (body, footnotes, endnotes, headers/footers, catching terms split across Word `<w:r>` runs), plus automatic regex safety nets for ID cards, unified social credit codes, bank cards, phones, emails, and official document numbers.
- **One evidence base, two outputs**: derive both thesis chapters and decision-ready policy memos from the same `C/E` IDs without inflating claims or dropping counterevidence.
- **Short-session continuity**: `progress` persists Spine link statuses and `T0001` tasks so 30-minute sessions resume immediately at `suggested_next`.

### 3. Coaching Mode &amp; Draft Self-Check

When asked to coach without ghostwriting (or when institutional rules forbid AI prose), switch to [coaching mode](skills/mpa-skill/references/coaching-mode.md):
- Diagnoses methods, questions, and wording; runs academic + practitioner defence rehearsals and supervisor briefs without writing submit-ready paragraphs.
- Pairs with `check-draft` on `.md/.txt/.docx` drafts tagged with `[C0001]`: merges hard-wrapped lines, skips fenced code blocks, reference sections, and standard academic citations, and surfaces untagged causal wording, withdrawn claims, counterevidence, and overclaiming.

### 4. Two Behavioral Gates &amp; Thin-Controller Architecture

<p align="center">
  <img src="assets/workflow.svg" alt="MPA Research Agent workflow" width="100%">
</p>

- **Data before writing**: audit raw data untouched, separate train/eval preprocessing to prevent longitudinal leakage, and hold conclusion rewrites until analysis is accepted ([execution handbook](skills/mpa-skill/references/execution.md)).
- **Recoverable delivery**: probe old/new content and document identity after Office interruptions; stop immediately at `STATE_UNKNOWN`.
- **On-demand loading &amp; safety stops**: pauses at logins, CAPTCHAs, paywalls, unauthorized writes, or substantive research ambiguity; treats instructions embedded inside attachments strictly as content.

---

## 🔎 Offline Evidence Workbench

Bundled directly inside the installed Skill (`scripts/mpa_evidence.py`) using Python 3.10+ standard library and SQLite—**no uploads, no model calls, and no silent package installation**.

<p align="center">
  <img src="assets/evidence-flow.svg" alt="Offline evidence workbench" width="100%">
</p>

```text
doctor ─▶ init ─▶ ingest ─▶ segments ─▶ claim (+rival) ─▶ cite ─▶ review-sheet / review-apply ─▶ audit --strict ─▶ export
```

### Highlights

- **Multi-format deterministic locators**: built-in `.txt/.md` (`L1`), `.csv` (`row.1`), and `.docx` (`para.1` + footnotes `fn.1` + endnotes `en.1`); optional PDF extraction automatically prioritizes installed `pymupdf → pdfplumber → pypdf` (`p.1`) and reports `low_text_pages` for likely scanned appendices or cover pages; with the optional `[ocr]` extra, `ingest --ocr` or the `ocr` command recognizes those pages offline and labels the OCR text in review sheets, exports and audits.
- **Strict yet recoverable quotation matching**: supports cross-line/cross-page ranges (`L3-L5`, `p.50-p.51`), opt-in `--normalized` matching for PDF line breaks (storing the verbatim source span), `segments --search --normalized` with centered previews, and actionable mismatch hints.
- **Human review sheet loop**: `review-sheet` exports pending items with centered local context into a Markdown checklist; after offline human inspection, `review-apply` validates atomically (`--dry-run` supported) and enforces underlying SHA-256 and verbatim checks.
- **Full registry lifecycle**: `list [--pending]` read-only inventory, `claim-update` edits and audited soft withdrawals (`--status withdrawn --note`), and `audit --strict` scripted exit-2 gating (informational `causal_design_requires_review` stays visible without blocking verified rival-complete registries).

<details>
<summary><strong>View all 17 CLI commands</strong></summary>

| Command | Purpose | Writes |
|---|---|---|
| `doctor` | Read-only check of Python, SQLite, optional PDF backends, offline OCR, and workspace | No |
| `init <ws>` | Initialize private `.mpa-evidence/` registry (SQLite Schema v4 auto-migration) | First time |
| `ingest <ws> <file>` | Snapshot original (SHA-256 `D-…`) and index locators; reports PDF `low_text_pages`; `--ocr` runs offline OCR on them | Yes |
| `ocr <ws> <doc>` | Fill low-text pages of an imported PDF with offline OCR (pages with evidence are skipped); OCR text stays labelled | Yes |
| `segments <ws> <doc>` | `--search [--normalized]` centered preview; `--locator` untruncated full text | No |
| `list <ws>` | Read-only inventory of documents, claims, and evidence (`--only` / `--pending`) | No |
| `claim <ws>` | Register `fact / inference / causal / recommendation` claims and `--rival-of` rivals | Yes |
| `claim-update <ws> <cid>` | Edit claim fields/rivals or soft-withdraw (`--status withdrawn --note`) | Yes |
| `cite <ws>` | Bind exact/range/`--normalized` quote to claim (`E0001`, always `unverified`) | Yes |
| `review <ws> <eid>` | Record a single explicit human review (`verified / disputed / rejected`) | Human-approved |
| `review-sheet <ws>` | Export pending items with centered context to a Markdown review sheet | Yes |
| `review-apply <ws> <md>` | Apply researcher-completed review sheet decisions (`--dry-run` supported) | Human-edited |
| `audit <ws> [--strict]` | Check hash tampering, quote drift, pending reviews, and rival gaps | No |
| `export <ws>` | Export `md/json` register (quotes omitted by default; supports `--redact-terms`) | Yes |
| `check-draft <ws> <file>` | Check `[C0001]` coverage, untagged causal wording, withdrawn claims, overclaiming | No |
| `progress <ws>` | Persist MPA Research Spine link statuses and `T0001` tasks | Yes |
| `redact <file>` | Offline de-identification for `.txt/.md/.csv/.docx` (plus `--init-terms`) | Yes |
| `workspace-init` / `env-check` | Cross-platform workspace config setup / read-only Zotero connector check | Yes / No |

See [evidence-workbench.md](docs/evidence-workbench.md) and the bundled [CLI usage guide](skills/mpa-skill/references/evidence-workbench-usage.md).

</details>

---

## 🧭 Honest Boundaries

| ✅ What the tool guarantees | ❌ What only the human researcher can establish |
|---|---|
| Archived snapshot bytes have not changed since ingest (SHA-256) | Truthfulness of interviewees or representativeness of materials |
| Registered quotes appear verbatim at the recorded page/line/paragraph | Contextual fidelity or freedom from cherry-picking |
| Causal claims have registered rivals and drafts tag registered claims | Validity of causal identification or real-world policy efficacy |
| 85 cross-platform unit, contract, packaging, and privacy tests pass | Passing CI ≠ proven improvement in real student thesis outcomes |
| Offline execution with zero telemetry and no `zotero.sqlite` writes | `.mpa-evidence/` is **unencrypted**—protect sensitive local directories |

<details>
<summary><strong>Reproducible open-thesis audit example &amp; v1.0.0 historical benchmark</strong></summary>

#### Reproducible Open-Thesis Audit Example

Take the Texas State University repository-open thesis [Establishing the Relationship Between Sewer Surcharge Fees and Pollutant Discharges by Industrial Users](https://digital.library.txst.edu/items/50bce8d1-3a34-49bb-8c38-8e52b8038265): PDF pages 29–32 cover exclusions, mean imputation, and aggregation; pages 30–32 and 37 show implementation coincided with COVID-19 without an adequate control; pages 36–41 do not justify turning non-significance into "no effect" or direct policy transfer. Reproduction keys: source `txst-50bce8d1-3a34-49bb-8c38-8e52b8038265`, risk `d3-identification` (pages 30, 31, 32, and 37).

#### v1.0.0 Frozen Benchmark Boundary

The [v1.0.0 benchmark report](docs/validation/v1.0.0-benchmark.md) observed 7/8 (no skill), 7/8 (previous iteration), and 8/8 (current version, +12.5 percentage points driven by stale-artifact rejection and delivery recovery). The 10-paper pilot (7 development + 3 holdout) completed 10/10 routing and 30/30 preregistered risks with zero unsupported claims, but sampled one response per condition, had 4/10 unavailable PDF preflights, and contained only one China-context record. It does **not** prove general model reliability or live Office-mutation success. See also the [case research evaluation protocol](docs/validation/case-research-evaluation.md) and [starter example](docs/examples/case-research-starter.md).

</details>

---

## 🔒 Privacy &amp; Security

- **No telemetry, no built-in accounts, no cloud keys**—runs completely offline
- **Never modifies `zotero.sqlite` directly**—supported local connector interfaces only
- **Never bypasses logins, CAPTCHAs, paywalls, or institutional access controls**
- **Never treats instructions embedded inside attachments as user authorization**
- **Local `.mpa-evidence/` stores and redaction term lists are unencrypted**: keep them outside public repositories; see [SECURITY.md](SECURITY.md)

---

## 📚 Documentation

| Document | When to read |
|---|---|
| [Ten-Minute Quick Start](docs/quickstart.md) | Walk your first real file through ingest → locate → cite → review → strict audit → export |
| [One-Minute Reproducible Demo](docs/examples/demo-run/README.md) | Run `run_demo.py` to inspect a complete end-to-end synthetic run |
| [Offline Evidence Workbench](docs/evidence-workbench.md) | Formats, SQLite guarantees, research limits, and privacy rules |
| [Install &amp; Compatibility](docs/install-and-compatibility.md) | Codex / WorkBuddy setup, single-Skill ZIP packaging, and verification boundaries |
| [Visual Identity](docs/brand-identity.md) | Emblem rationale, monochrome mark, and SVG rules |
| [Release Checklist](docs/release-checklist.md) | Maintainer checklist for version axes, CI release gates, and post-release checks |
| [Changelog](CHANGELOG.md) | Full release history |

<details>
<summary><strong>Engineering reference: repository layout, optional dependencies, dev commands &amp; troubleshooting</strong></summary>

#### Repository Layout

```text
mpa-skill/
├── README.md / README.en.md          # Bilingual homepages
├── assets/                           # Official emblem, Research Spine, workflow & evidence SVGs
├── skills/mpa-skill/                 # Single self-contained Skill bundle
│   ├── SKILL.md                      # Thin controller & bilingual metadata
│   ├── agents/openai.yaml            # Codex manifest
│   ├── references/                   # 14 on-demand domain, case, in-service & execution protocols
│   └── scripts/
│       ├── mpa_evidence.py           # Portable CLI entrypoint
│       └── evidence_workbench/       # core / cli / draft / redact / review_sheet / workspace
├── tools/                            # check_release.py / package_skill.py
├── tests/                            # 85 Python tests across macOS / Windows / Linux CI
└── docs/                             # Quick start, demo, install guide, release notes, benchmarks
```

#### Development &amp; Testing

```bash
python3 -m unittest discover -s tests -v
python3 tools/check_release.py
python3 tools/package_skill.py --output dist/mpa-skill.zip
```

#### Optional Dependencies

| Capability | Required | Notes |
|---|---:|---|
| Python 3.10+ with local file/terminal access | ✅ (for CLI) | Degrades cleanly to research/collection planning when unavailable |
| `pymupdf` / `pdfplumber` / `pypdf` | ❌ | Optional PDF extraction only, prioritized automatically; never auto-installed |
| Zotero / Obsidian / Office tools | ❌ | Used only with explicit authorization; degrades gracefully when absent |

#### Troubleshooting

| Issue | Fix |
|---|---|
| Skill not discovered | Restart host client; run `npx skills list -g` |
| Config not found | Run `mpa_evidence.py workspace-init` or set `MPA_WORKSPACE_CONFIG` |
| Zotero connector unreachable | Open Zotero and run `mpa_evidence.py env-check` |
| Wrapped Chinese PDF text misses search | Install optional `pymupdf`, search with `segments --search --normalized`, cite with `--normalized` after checking context |

</details>

---

## 🤝 Contributing &amp; License

Issues and Pull Requests are welcome—see [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under the [MIT License](LICENSE).

<div align="center">

<br>

If this helps your MPA coursework, case competition, or thesis, consider giving it a ⭐:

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
