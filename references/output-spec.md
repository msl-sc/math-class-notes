# 输出规范（v2 canonical spec）

日常唯一格式依据。完整 Lebesgue 范例见可选的 `worked-example.md`，默认不读。

## 1. 标准骨架

```markdown
# <主题> 笔记

## 1. <知识块>

> [!note] <Type> <原文编号（如有）> (<名称（如有）>)
> <完整英文陈述：假设、记号、量词齐全。>

**中文**：<完整中文陈述。>

要点：<随文批注。>

**证明**：
<完整中文证明，补全跳步与关键计算。>

**例 1（<来源或主题>）**：<完整中文例子。>

**补充例题**：<仅原文缺直观算例时补 1 个。>
```

- 框标题只用 Definition / Theorem / Lemma / Proposition / Corollary / Remark，后接原文编号（如有）与名称（如有）；无编号不编造。
- 顺序固定：英文框 → 空行 → `**中文**：` → 空行 → `要点：` → 空行 → `**证明**：`；中文、批注、例子、证明都在框外。
- 批注标签不加粗；极短批注可用紧邻括号。例子、补充例题、证明全用中文，不重复英文。
- 统一用 `要点`，不再用 `即：`。单条写 `要点：……`；多条写 `要点：` 单独一行，下面紧接单层无序列表（每行以 `- ` 开头，不嵌套、条目间不空行），行内数学用 `$...$`。

## 2. 最小片段

```markdown
> [!note] Definition 1 (Lebesgue Number)
> Let $(X,d)$ be a metric space and $\mathcal{A}$ an open cover of $X$. A number $\delta>0$ is a Lebesgue number for $\mathcal{A}$ if every nonempty $C\subseteq X$ with $\operatorname{diam}(C)<\delta$ lies in some $A\in\mathcal{A}$.

**中文**：设 $(X,d)$ 是度量空间，$\mathcal{A}$ 是 $X$ 的开覆盖。若 $\delta>0$ 使每个满足 $\operatorname{diam}(C)<\delta$ 的非空 $C\subseteq X$ 都包含于某个 $A\in\mathcal{A}$，则称 $\delta$ 为 Lebesgue 数。

要点：
- 直观上，直径小于 $\delta$ 的集合不会横跨多个开集。
- 记号上，$\operatorname{diam}(C)=\sup\{d(x,y):x,y\in C\}$ 是 $C$ 的直径。
```

Theorem / Lemma 等同骨架：`> [!note]` → `**中文**：` → `要点：` → `**证明**：`（完整中文，$\square$ 收尾）。

## 3. 正反例

- **批注随文**：`**中文**：……` 后紧跟 `要点：`；禁止 `## 要点汇总` 或文末集中列易错点。
- **多条批注**：`要点：` 单独成行，后接单层 `- ` 条目；条目间不空行、不嵌套缩进。不要再用 `即：`。
- **英文补全前提**：反例 “Every continuous function on a compact space is uniformly continuous.”（缺度量结构与陪域）；正例 “Let $(X,d_X)$ and $(Y,d_Y)$ be metric spaces, and $f:X\to Y$ continuous. If $X$ is compact, then $f$ is uniformly continuous.” 原文中文也这样译全。
- **表格无裸竖线**：`$|x|$` 错，写 `$\lvert x\rvert$`；集合描述 `$\{x\in X\mid x>0\}$`；正文竖线 `\|`。
- **无编号不编号**：原文只写“命题：……”，写成 `> [!note] Proposition (Energy Estimate)`，不写 `Proposition 2.1` 再引用。

## 4. 批注写什么

批注以要点为单位组织，每条聚焦一个作用，简洁、不重复陈述：

| 类型 | 写法 | 示例 |
|---|---|---|
| 直观转译 | 大白话 / 几何画面 | “直径小于 $\delta$ 的集合必被一个开集整体装下。” |
| 记号补全 | 顺手定义辅助记号 | “$\operatorname{diam}(C)=\sup\{d(x,y):x,y\in C\}$。” |
| 关键条件 / 易错点 | 点出不能丢的假设或失效方向 | “$r$ 只依赖 $x,A_0$，与 $n$ 无关，才能让两项同时小于 $r/2$。” |
| 用途 | 后面拿来做什么 | “常用于证明紧空间上的连续函数一致连续。” |

不编造“常见错误”。补充例题框外标 `**补充例题**：`，每概念最多 1 个。

## 5. 其他格式

- 行内 `$...$` / 独立 `$$...$$`；独立公式前后空行，公式内不用 `**`。一个 H1、标题最多 `###`；代码块三反引号；文件名 / 路径 / 函数名行内代码。
- `> [!note]` 框内每行（含空行）以 `>` 开头；框内外段间空行；不把大段内容放进引用块。
