# Scientific Literature Intelligence（科研文献智能阅读与证据管理助手）

这是一个可由 Codex 调用的 Agent Skill：它将论文按**原始章节**组织成教学式结构化笔记，并将结论回链到可复核的原文锚点。它不是自动判定科学真伪的摘要器，也不会在材料不可读取时猜测内容。

当前版本：**0.1.0（预发布）**。版本记录见 `CHANGELOG.md`；尚未发布 GitHub 仓库。

## 项目结构

```text
scientific-literature-intelligence/
├── SKILL.md, agents/       # Codex 调用规则和界面元数据
├── scripts/                # 文档检查、渲染、Schema/笔记/锚点/证据校验
├── templates/              # JSON Schema 和笔记模板
├── references/             # 字段、证据和质量规则
├── workflows/              # 各类论文阅读流程
├── examples/               # 明确标注为虚构的最小示例
├── evaluation/             # 评测方法和脱敏后的测试记录
└── out/                    # 本机测试产物；默认由 .gitignore 排除
```

## 适用范围与安装

适用于 PDF、DOCX、TXT、Markdown 格式的科研论文，及论文的章节精读、图表精读、主张核验、知识卡片和跨论文比较。将整个 `scientific-literature-intelligence` 文件夹复制到 Codex skills 目录（Windows 通常为 `%USERPROFILE%\.codex\skills\scientific-literature-intelligence`；macOS/Linux 通常为 `~/.codex/skills/scientific-literature-intelligence`），然后重新载入 Codex。也可以从已打开的项目工作区引用此 Skill。

可在 Codex 中输入 `$scientific-literature-intelligence`，再附上任务和论文；也可直接说“帮我阅读附件论文，按原始章节做带证据锚点的笔记”。`agents/openai.yaml` 提供界面名称和默认调用提示。

Python 3.10+ 是运行脚本的必需运行时。安装文档解析、渲染和严格审计依赖：`python -m pip install -r scripts/requirements.txt`。依赖名称、锁定版本、来源、安装方式和适用条件记录在该文件；TXT/Markdown 检查可只用标准库，PDF 文本提取需要 `pypdf`，DOCX 需要 `python-docx`，PDF 页面渲染需要 `PyMuPDF`，完整 Schema/证据审计需要 `jsonschema`。不能安装某个可选组件时，按对应降级说明使用并在结果中保留限制。

## 输入、流程与输出

输入为本地文献路径（推荐）或带页码标识的提取文本；可另附任务、目标章节/Figure 和待核验结论。流程为：文档检查 → 元数据和实际章节识别 → 分段阅读 → 结论/实验/证据关系 → JSON 与 Markdown 笔记 → 锚点和结构验证。不要把未上传的论文、数据库网页或记忆性常识当作原文。

每次运行产生：`<name>.manifest.json`、`<name>.normalized.txt`、`result.json` 和 `notes.md`。manifest 的章节、Figure、Table 定位含 PDF 页和 normalized.txt 行号；Figure 同时保存完整 `caption` 与仅用于显示的 `display_label`。PDF 的 `tables` 只检出以 “Table N” 开头的文本标签，`table_detection.status` 会明确表示它**不具备可靠的表格布局/单元格提取能力**；空数组不能作为“不存在表格”的证据。JSON 以 `templates/result.schema.json` 为准，含 input、task、result（paper_card、sections、knowledge_items、evidence_ledger）、quality_control、runtime、uncertainty。运行状态是 `success`、`partial`、`unable_to_determine` 或 `refused`。Markdown 使用 `templates/paper_card.md` 和 `templates/evidence_ledger.md` 的标题语义。

## 证据锚点和异常

证据记录包含 `evidence_id`、`claim_id`、锚点类型、文件、PDF页/印刷页、章节/小节、段落或 `normalized_line_start`、图表/Panel/公式、短定位短语、关系、置信度和验证状态。关系仅可为 `directly_supports`、`partially_supports`、`contradicts`、`contextualizes`、`does_not_establish`。格式合法、页码存在或定位短语匹配，都不等于语义支持；语义须由 Agent/人工回看原文核验。

准确区分 `material_missing`、`material_unreadable`、`parse_failed`、`not_reported_in_source`、`insufficient_material`、`source_conflict` 和 `runtime_error`。扫描 PDF、OCR 失败、双栏顺序风险、加密/权限、图表/公式提取不足、超长文档会保留警告和人工复核点。

## 运行检查与维护

```powershell
python scripts/document_inspector.py path/to/paper.pdf --output-dir out
python scripts/anchor_validator.py examples/sample_output.json --manifest out/paper.manifest.json
python scripts/note_validator.py examples/sample_output.json --markdown examples/sample_notes.md --skill-root .
python scripts/evidence_audit.py result.json --manifest out/paper.manifest.json --markdown notes.md
python -c "import json,jsonschema; jsonschema.validate(json.load(open('result.json', encoding='utf-8')), json.load(open('templates/result.schema.json', encoding='utf-8')))"
```

`regression_check.py` 只验证本仓库声明的 Gelli 开发 fixture，不是通用语义测试。更新时先修改 Schema 和相应模板/工作流，再运行适用检查；在 CHANGELOG 记录不兼容字段。当前记录的验证包括真实论文解析与定位测试，但不等于平台正式三案例测试；正式案例未提供，比赛评测仍为 `pending`。

### 已实际运行的论文测试

截至 2026-11-28，Gelli 2025 与 Kwon 2026 PDF 解析命令退出码为 0（17 页、43 页）；Hunt 2024 解析出 32 页和 manifest/normalized text，但因三处 U+FFFD 提示以退出码 2 结束。三篇论文的 JSON Schema、note、anchor 和 evidence 格式审计在第七轮记录中均为格式有效；证据审计仍将语义状态标为 `requires_review`。Gelli 专用结构回归检查退出码为 0。Hunt 的双栏阅读顺序和小写 Panel 自动定位仍有已记录限制；Kwon 补充材料缺失。详细命令、退出码和限制见 `out/seventh-round-final-audit/`（本机记录，不纳入公开包）及 `evaluation/` 中的脱敏记录。以上不是正式比赛案例结果，也不代表语义证据自动通过。

已知限制：无需 OCR 的扫描件只能报告不可可靠提取；PDF 图像像素、复杂表格和公式的语义需要视觉/人工复核；解析器不调用任何付费 API。`out/` 仅保存本地生成物和真实论文测试结果，`.gitignore` 会阻止这些内容进入仓库。历史评估记录中的用户本机绝对路径已改为可替换占位符，测试结论和退出状态保留。

## 最小调用示例（虚构示例，非比赛结果）

输入：`examples/minimal_input.md`；指令：“按原始章节阅读该示例，输出结构化笔记并核验它是否报告了对照组。” 预期结构是有效 JSON（见 `examples/sample_output.json`）和 Markdown（见 `examples/sample_notes.md`）。示例仅演示字段、状态与锚点，绝非真实论文或正式案例答案。

## 发布到 GitHub

先审查不含私人论文、密钥或输出，再在新建公开仓库执行 `git init`、`git add .`、`git commit -m "Initial Skill release"`，添加你自己的远程仓库并推送；最后用真实链接替换 `GITHUB_URL.txt` 第一行。
