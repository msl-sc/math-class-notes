# 输出规范（v2 canonical spec）

日常唯一格式依据。完整 Lebesgue 范例见可选的 `worked-example.md`，默认不读。

## 1. 标准骨架

```markdown
# <主题> 笔记

## 1. <知识块>

> [!note] <Type> <原文编号（如有）> (<名称（如有）>)
> <完整英文陈述：假设、记号、量词齐全。>

**中文**：<完整中文陈述。>

- 即：<直观转译。>
- <类型>：<按需选用，如 关键条件 / 记号补全 / 易错点 / 用途，见 §4。>

**证明**：
<完整中文证明或原文例子解答过程，补全跳步与关键计算，$\square$ 收尾。>

**补充例题**：<可选，原文缺直观算例时补。>
```

- 框标题只用 Definition / Theorem / Lemma / Proposition / Corollary / Remark / Example，后接原文编号（如有）与名称（如有）；无编号不编造；核心陈述与原文例子同用上列骨架。
- 顺序固定：英文框 → 空行 → `**中文**：` → 空行 → 以 `- 即：` 开头的批注列表 → 空行 → `**证明**：`（原文例子同此顺序）；中文、批注、例子过程、证明都在框外。
- 批注写成无序列表，紧跟 `**中文**：` 之后、规则见 §4，每条单独一行、以 `- ` 开头，前缀不加粗；`**证明**：`（含原文例子的解答过程）写完整中文，不重复英文。
- `**补充例题**：` 保持原样：框外标注、不带英文框，写完整中文；原文缺直观算例时可补。

## 2. 最小片段

```markdown
> [!note] Definition 1 (Lebesgue Number)
> Let $(X,d)$ be a metric space and $\mathcal{A}$ an open cover of $X$. A number $\delta>0$ is a Lebesgue number for $\mathcal{A}$ if every nonempty $C\subseteq X$ with $\operatorname{diam}(C)<\delta$ lies in some $A\in\mathcal{A}$.

**中文**：设 $(X,d)$ 是度量空间，$\mathcal{A}$ 是 $X$ 的开覆盖。若 $\delta>0$ 使每个满足 $\operatorname{diam}(C)<\delta$ 的非空 $C\subseteq X$ 都包含于某个 $A\in\mathcal{A}$，则称 $\delta$ 为 Lebesgue 数。

- 即：直径比 $\delta$ 还小的任意非空子集，都不会“横跨”多个开集，而是能被覆盖中的某一个成员整体装下。
- 记号补全：$\operatorname{diam}(C)=\sup\{d(x,y):x,y\in C\}$ 是 $C$ 的直径（diameter）。
```

## 3. 正反例

- **批注随文**：`**中文**：……` 后紧跟批注列表，首条以 `- 即：` 开头。
- **英文补全前提**：反例 “Every continuous function on a compact space is uniformly continuous.”（缺度量结构与陪域）；正例 “Let $(X,d_X)$ and $(Y,d_Y)$ be metric spaces, and $f:X\to Y$ continuous. If $X$ is compact, then $f$ is uniformly continuous.” 原文中文也这样译全。
- **表格无裸竖线**：`$|x|$` 错，写 `$\lvert x\rvert$`；集合描述 `$\{x\in X\mid x>0\}$`；正文竖线 `\|`。
- **无编号不编号**：原文只写“命题：……”，写成 `> [!note] Proposition (Energy Estimate)`，不写 `Proposition 2.1` 再引用。

## 4. 批注写什么

批注是紧跟在 `**中文**：` 后的无序列表：第一条固定为直观转译，以 `- 即：` 开头；后续各条按内容选用合适的中文类型前缀，格式为 `- 类型：`。优先考虑直观转译，其他类型不需要每次全部都一起列出，列出哪些详略视内容需要而定，不换说法重复陈述。

| 类型 | 前缀 | 写法 | 示例 |
|---|---|---|---|
| 直观转译（第一条必写） | `- 即：` | 大白话 / 几何画面 | “直径比 $\delta$ 还小的任意非空子集，都不会“横跨”多个开集，而是能被覆盖中的某一个成员整体装下。” |
| 记号补全 | `- 记号补全：` | 顺手定义辅助记号 | “$\operatorname{diam}(C)=\sup\{d(x,y):x,y\in C\}$。” |
| 关键条件 | `- 关键条件：` | 点出不能丢的假设 | “$r$ 只依赖 $x,A_0$，与 $n$ 无关，才能让两项同时小于 $r/2$。” |
| 易错点 | `- 易错点：` | 点出易错或失效方向 | “$X$ 不紧时结论可能失效，如 $X=(0,1)$ 上取 $\mathcal{A}=\{(1/n,1)\}$。” |
| 用途 | `- 用途：` | 后面拿来做什么 | “常用于证明紧空间上的连续函数一致连续。” |

不编造“常见错误”。

## 5. 其他格式

- 行内 `$...$` / 独立 `$$...$$`；独立公式前后空行，公式内不用 `**`。一个 H1、标题最多 `###`；代码块三反引号；文件名 / 路径 / 函数名行内代码。
- `> [!note]` 框内每行（含空行）以 `>` 开头；框内外段间空行；不把大段内容放进引用块。
