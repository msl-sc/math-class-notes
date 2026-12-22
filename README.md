# math-class-notes

数学课堂笔记技能：把多张课堂板书 / 手写笔记照片，或上课课件（PDF、逐页截图、`.pptx`）整理成一份严谨、简练、可复习的 Markdown 笔记。

## 输出契约

- **核心陈述**（Definition / Theorem / Lemma / Proposition / Corollary / Remark）与**原文例子**（Example）：先给 `> [!note]` 内的**完整英文陈述**，再给 `**中文**：……`，最后是紧邻的批注列表：首条 `- 即：` 写直观转译，后续按需用 `- 记号补全：` / `- 关键条件：` / `- 易错点：` / `- 用途：` 等类型前缀。
- **原文例子的解答过程与证明**：同样写在 `**证明**：` 下，完整中文，补全关键计算、跳步与逻辑衔接；`**补充例题**：` 保持原样，框外标 `**补充例题**：`、只写完整中文。
- **只保留数学内容**：跳过封面、目录、过渡页和纯行政通知。
- 读不清的地方标记 `[?]` 并在文末「待核对」列出，不猜公式；不编造编号或引用；不越级使用高级定理。
- 完整笔记写入当前工作区根目录的 `<讲次或主题>-笔记.md`（不覆盖已有文件）；对话只回路径、覆盖概况和待核对项。

## 特点

- **照片**：多张板书照片并行一次看完，边看边转写，重叠拍摄去重。
- **课件 PDF**：默认 144 dpi（16:9 → 1920×1080），stdout 输出摘要和每页目录，用于先跳过非数学页。
- **密集 / 拼贴页**：`scripts/tile_pdf.py` 把页面切成重叠 tiles（默认 2×2、180 dpi、12% 重叠），一次生成、一次批量看；不清时仅对该页用 200/220 dpi 或 `--grid 2x3`，不逐处裁剪，不抽取内嵌原图逐张复核。
- **不被旧笔记带偏**：不读取、不参考任何已有 `.md` 笔记，每次从本轮原始材料生成。
- **可复用的规范**：`references/output-spec.md` 是日常格式依据；完整范例在可选的 `references/worked-example.md`。

## 安装

仓库根目录就是技能目录，克隆到用户级 skills 目录即可。

macOS / Linux：

```bash
git clone https://github.com/msl-sc/math-class-notes.git ~/.workbuddy/skills/math-class-notes
```

Windows PowerShell：

```powershell
git clone https://github.com/msl-sc/math-class-notes.git "$env:USERPROFILE\.workbuddy\skills\math-class-notes"
```

依赖：

- Python 3.9+
- `pip install pymupdf`（仅 PDF 渲染 / 切片脚本需要；`check_note.py` 只用标准库）

安装后新开一个会话生效。

## 使用

把本轮材料（照片或 PDF / 截图）发进来，然后说：

```text
用 math-class-notes 把这些板书照片整理成课堂笔记
```

或直接说：

```text
把这些课件截图整理成 Markdown 笔记
```

- 技能会自动触发，也可以手动指定 `math-class-notes`。
- 同一篇笔记的修改直接继续对话；**下一篇新课的笔记建议新开会话**，避免旧材料和旧笔记占用上下文。
- 完整讲义 PDF（含课后习题 / 答案）不归本技能；若环境中有 `math-lecture-pdf-to-markdown`，交给它更合适。

## 目录

```text
.
├── SKILL.md                      # 技能入口：工作流、轮次纪律、输出契约、资源
├── README.md
├── references/
│   ├── output-spec.md            # 日常格式规范：骨架、最小片段、正反例
│   ├── photos.md                 # 板书 / 手写照片分支
│   ├── slides.md                 # PDF / 截图 / .pptx 分支
│   └── worked-example.md         # 完整范例（可选参考，默认不读）
└── scripts/
    ├── render_pdf.py             # PDF → 逐页 PNG + 紧凑目录（默认 144 dpi）
    ├── tile_pdf.py               # 密集页 → 重叠 tiles（默认 180 dpi）
    └── check_note.py             # Markdown / LaTeX 格式与结构检查
```

## 脚本速查

```bash
# 1) 普通课件 PDF：逐页 PNG + 摘要 + 每页目录（默认 144 dpi）
python scripts/render_pdf.py "<课件.pdf>" "<工作目录>/render"

# 2) 拼贴 / 密集小字页：重叠切片（默认 2x2、180 dpi、0.12 重叠）
python scripts/tile_pdf.py "<课件.pdf>" "<工作目录>/tiles" --pages 3-4
# 单片仍不清：只对该页提高 DPI，或改用 2 行 3 列
python scripts/tile_pdf.py "<课件.pdf>" "<工作目录>/tiles" --pages 3 --dpi 200
python scripts/tile_pdf.py "<课件.pdf>" "<工作目录>/tiles" --pages 3 --grid 2x3

# 3) 检查生成的笔记（有 ERROR 时退出码 1）
python scripts/check_note.py "<笔记.md>"
```

实际可读性取决于原始照片 / 课件的清晰度：切片或整页仍看不清时，优先调整该页的 DPI / 切片网格，而不是继续降低分辨率。
