---
name: math-class-notes
description: >-
  Turn blackboard/handwritten-note photos or lecture slides (PDF, screenshots,
  .pptx) into a Markdown math note: English > [!note] statement + Chinese + annotation;
  Chinese proofs/examples. 整理板书、课堂笔记、课件、PPT 转 Markdown。Not OCR/translation.
version: 1.0.0
agent_created: true
---

# 数学课堂笔记（Math Class Notes）

## 用途

面向本科数学系课程，把一次课的数学内容整理成严谨、简练、可复习的 Markdown 笔记。只信本轮照片 / 截图 / 课件；**不读、不参考任何已有 `.md` 笔记**。格式依据：[`references/output-spec.md`](references/output-spec.md)。

适用：多张板书 / 手写照片；课件 PDF、逐页截图、`.pptx`；要求整理课堂笔记。不适用：纯 OCR / 翻译 / 只总结几页；带习题答案的完整讲义 PDF（交给 `math-lecture-pdf-to-markdown`）。

## 工作流（约 5 轮，别加戏）

1. **预处理（1 次命令）**：照片免命令。PDF 运行 `python scripts/render_pdf.py "<课件.pdf>" "<工作目录>/render"`（默认 144 dpi；stdout 给摘要 + 每页目录，manifest / outline 不必再读）；拼贴 / 密集小字页加跑 `python scripts/tile_pdf.py "<课件.pdf>" "<工作目录>/tiles" --pages <页号，如 3-4>`（默认 180 dpi）。脚本直接跑，**不读源码**。
2. **批量读图（1 轮）**：**一条消息里并行看完全部所需照片 / 页面 / tiles**，不逐张等。每张只看一次；边看边写草稿与覆盖清单（第 N 张/页/片：定义、定理、证明、例子、图、跳过原因），只留草稿。确有不清时最多 **1 批**局部补裁剪并并行看；仍不清写 `[?]`，不猜。
3. **写笔记（1 次）**：读 `output-spec.md` 与输入分支，按草稿一次写完 `.md`。默认当前工作区根目录 `<讲次或主题>-笔记.md`；用户指定则服从；**不覆盖旧文件**（重名加 `-2` 或先问）。
4. **检查（1 次）**：`python scripts/check_note.py "<笔记.md>"`，只改报错点；不整篇重写或重读成品，按草稿抽查 3 处核心陈述。
5. **交付**：只回路径、覆盖概况（各类数量）、待核对项；不贴全文、不写寒暄。

读图轮次 ≤ 2（正常 1）：不先整页看再几十次裁剪，不抽内嵌原图逐张复核，不二次整批看图，不整篇复查成品。不启用子代理重看图，除非 > 40 图或 > 60 页（仅回收文字清单）。

## 输出契约（细节以 output-spec 为准）

- 核心陈述（Definition / Theorem / Lemma / Proposition / Corollary / Remark）：`> [!note] 类型 + 原文编号（如有）+ 名称（如有）` 内放**完整英文陈述**（补全缩写 / 省略前提；原文中文则完整英译；无编号不编造）；框外紧接 `**中文**：……`，再紧接 `要点：……` 随文批注；极短批注可用紧邻括号。
- 多条批注：`要点：` 单独一行，下面紧接单层无序列表（每行以 `- ` 开头，不嵌套、条目间不空行）；行内数学用 `$...$`。统一用 `要点`，不用 `即：`。
- 例子 / 证明只写完整中文（`**例 N**：`、`**补充例题**：`、`**证明**：`），补全跳步、关键计算与逻辑；概念抽象且原文缺算例时每条最多补 1 个。
- 批注随文，以要点为单位组织，每条聚焦一个作用（直观转译 / 记号补全 / 易错点、关键条件 / 用途），简洁、不重复陈述；**禁止把要点集中到文末**。只用本轮材料或更早学过的结果，**严禁越级**；术语首次出现中英对照；记号 / 编号服从原文。
- 读不清写 `[?]` / `（原文不清）`，文末「待核对」列出（没有就不写）；图用文字说明，不重画；只保留数学内容，跳过纯行政 / 过渡页。
- 格式：`$...$` / `$$...$$`（禁 `\(...\)` / `\[...\]`）；表格无裸 `|`（`\lvert...\rvert`、`\mid`）；`> [!note]` 框内每行含空行以 `>` 开头；一个 H1、最多 `###`；其余见 `output-spec.md`。

## 完成前自检（静默）

- 覆盖：草稿每块在成品出现一次；跳过项确无数学内容。
- 结构：核心陈述三段式齐全、批注紧贴、例子 / 证明完整中文。
- 准确：假设、量词、定义域、边界、上下标、方向与原文一致；英文中文同义；无越级或伪编号。
- 交付：`check_note.py` 无 ERROR；未覆盖旧文件；检查后不重读全文。

## 资源与 DPI

- 日常必读：`references/output-spec.md` + [`photos.md`](references/photos.md)（照片 / 手写）或 [`slides.md`](references/slides.md)（PDF / 截图 / `.pptx`）；混合才都读。可选 [`worked-example.md`](references/worked-example.md) 按需，默认不读。
- DPI：普通页 144；密集整页 150–160；切片 180（不清只对该页回 200 或 `--grid 2x3`）；不把 120 以下当默认。
- 脚本：[`render_pdf.py`](scripts/render_pdf.py)（144 dpi）、[`tile_pdf.py`](scripts/tile_pdf.py)（180 dpi）、[`check_note.py`](scripts/check_note.py)。
