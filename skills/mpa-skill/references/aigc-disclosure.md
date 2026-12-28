# AI-Use Disclosure Statement

Generate the statement only from tool use that actually happened in this session or that the student attests. The student remains the responsible party (谁使用、谁负责). Current programme, university, supervisor, ethics, formatting, and submission instructions override this file.

## When to generate

| Trigger | Rule |
|---|---|
| thesis, defence, or case-competition deliverable where AI tools were used | draft when the current institutional notice requires one; do not generate unrequested |
| AI tools were not used | state that no AI tool was used; do not generate an empty statement |
| institution provides its own template or portal | fill the institution's template instead of this structure |

## Statement fields

| Field | Source of truth | Empty-field rule |
|---|---|---|
| 工具名称 tool name | tools actually invoked this session | ask the student; never guess a substitute |
| 版本 version | version reported by the tool or session environment | `AUTHOR_INPUT_NEEDED` when no version observed |
| 官方网址 official URL | vendor's official site, fetched or attested by student | never invent or reconstruct a URL |
| 使用用途 purpose | the route and phase in which the tool ran | describe the actual route |
| 具体环节 phases | phases that actually executed | list only phases that ran |
| 参数设置 parameter settings | prompts, models, options the student actually set | attested by student; do not fabricate |
| 验证过程 verification process | checks that actually ran: source re-verification, numeric re-run, citation checks, page-anchored audits | never describe a verification that did not run |

## Unattested sentences

A statement speaks in the student's voice, so a default sentence is a claim. Do not pre-fill any fact the student has not stated, positive or negative, even with a reminder underneath. Leave a blank with the options, for example:

- `【待本人确认：AI 是否参与了编码、归纳或观点提炼？参与／未参与；如参与，写明范围和复核方式】`
- `【待本人确认：受访者是否知情 AI 处理？上传前是否脱敏？工具是本地还是在线？】`

Do not write “未使用 AI 生成……”, “分析与结论由本人独立完成”, “已脱敏”, “已逐条核对” or “上述内容属实” until the student confirms them. If recordings already went to an online service without notice or de-identification, offer wording that discloses it truthfully, and advise telling the supervisor before submission.

## Verification-trace rule

Each verification-process entry must trace to an executed check. If the student cannot attest a check, record `AUTHOR_INPUT_NEEDED`. A statement with unresolved fields is a draft, not a final deliverable.

## Defence preparation

When the route includes defence, prepare one-line answers per tool use: what the tool did, what the student verified, where the verification evidence lives. Distinguish attested facts from recollection.

## Boundaries

- The statement describes AI assistance that occurred; it does not authorize prohibited uses.
- Core arguments, methods, and conclusions remain the student's own work.
- Do not sign, submit, or upload the statement on the student's behalf.
