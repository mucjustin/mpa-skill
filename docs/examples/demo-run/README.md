# 可复现端到端示范（合成材料）

本目录提供一份零隐私风险的合成基层治理示范材料，用于 1 分钟完整跑通 **MPA Research Agent** 本地证据工作台全闭环（v2.4.0 及以上）：

> `doctor → init → ingest → claim (+rival) → cite (supports + challenges) → list --pending → review-sheet → review-apply → audit --strict → check-draft → export --redact-terms`

## 目录内容

- `sources/policy-notice.md`：合成试点方案节选（含目标时限与同期增派人员信息）
- `sources/field-notes.md`：合成一线访谈摘要（含提速数据、竞争性解释线索与老年群体反面反馈）
- `draft-excerpt.md`：带 `[C0001]`–`[C0003]` 标注的初稿片段（含「由于篇幅/旨在」非实证套话与参考文献节，用来观察 `check-draft` 降噪效果）
- `run_demo.py`：在系统临时目录中自动跑完全流程，不在仓库内留下 `.mpa-evidence/`

## 一键运行

需要完整仓库（单独的 Skill ZIP 不含本目录）。在仓库根目录执行：

```bash
python3 docs/examples/demo-run/run_demo.py
```

## 你会看到的关键机制

1. **未复核时严格门禁拦截**：在研究者核对前，`audit --strict` 返回退出码 `2`（因存在 4 条 `pending_manual_review`）。
2. **人工复核单闭环**：`review-sheet` 生成带上下文的 Markdown 核对单；示例脚本模拟研究者离线填写后通过 `review-apply --dry-run` 预览并回灌（实际研究时必须由研究者本人填写，模型不得代填 `verified`）。
3. **因果论断与竞争解释共存**：登记主因果论断 `C0002` 与竞争解释 `C0003`（`--rival-of C0002`）并保留反面证据 `E0004`（`--relation challenges`）后，`audit --strict` 干净通过（`ok: true`，同时在 `info` 保留 `causal_design_requires_review` 提醒）。
4. **初稿自检降噪**：`check-draft` 自动跳过 `draft-excerpt.md` 中的「由于篇幅所限」「旨在提升」以及 `## 参考文献` 之后的标题，同时精准提示 `C0002` 存在 `counterevidence_exists`（有反面证据需在正文中正面回应）。
5. **离线脱敏导出**：`export --include-quotes --redact-terms` 在本地把地名与受访人替换后再写出证据矩阵。

## 换成你自己的真实材料

1. 把 `workspace` 设在受保护的本地目录（切勿放进公开 Git 仓库）。
2. 用 `redact --init-terms terms.txt` 生成私有术语表，对 `.txt/.md/.csv/.docx` 访谈稿先脱敏再交给 AI 协助分析。
3. 完整操作步骤见[十分钟快速开始](../../quickstart.md)。
