# 完整范例（可选参考）

> 可选风格参考：默认不读，只在首次校准、规则有歧义或结构特别复杂时查看。范例只定「怎么写」，不限制章节数、标题名或例子数量，也不代表固定主题。
> 取自 v2 的 Lebesgue 数主题，已核对数学表述并修正原示例里「反例对比」的含混之处。

```markdown
# 紧致度量空间与 Lebesgue 数

## 1. 基本定义与定理

> [!note] Definition 1 (Lebesgue Number)
> Let $(X,d)$ be a metric space and let $\mathcal{A}$ be an open cover of $X$. A real number $\delta>0$ is called a **Lebesgue number** for $\mathcal{A}$ if for every nonempty subset $C\subseteq X$ with $\operatorname{diam}(C)<\delta$, there exists $A\in\mathcal{A}$ such that $C\subseteq A$.

**中文**：设 $(X,d)$ 是度量空间，$\mathcal{A}$ 是 $X$ 的一个开覆盖。若实数 $\delta>0$ 满足：对任意非空子集 $C\subseteq X$，只要 $\operatorname{diam}(C)<\delta$，就存在 $A\in\mathcal{A}$ 使得 $C\subseteq A$，则称 $\delta$ 是 $\mathcal{A}$ 的一个 **Lebesgue 数**（Lebesgue number）。

要点：
- 直观上，直径比 $\delta$ 还小的任意非空子集，都不会“横跨”多个开集，而是能被覆盖中的某一个成员整体装下。
- 记号上，$\operatorname{diam}(C)=\sup\{d(x,y):x,y\in C\}$ 是 $C$ 的直径（diameter）。

> [!note] Theorem 1 (Lebesgue Number Lemma)
> Every open cover of a compact metric space has a Lebesgue number.

**中文**：紧度量空间（compact metric space）的每一个开覆盖都存在 Lebesgue 数。

要点：空间紧，则“足够小”的集合必能落进覆盖中的某个单一开集。这个引理常用来证明紧空间上的连续函数一致连续（uniformly continuous）。

**证明**：
反证法。设 $(X,d)$ 是紧度量空间，$\mathcal{A}$ 是 $X$ 的开覆盖，且 $\mathcal{A}$ 没有 Lebesgue 数。
1. 对每个 $n\in\mathbb{N}^+$，$\delta=\frac{1}{n}$ 不是 Lebesgue 数，因此存在非空子集 $C_n\subseteq X$，满足
   $$\operatorname{diam}(C_n)<\frac{1}{n},$$
   但 $C_n$ 不被 $\mathcal{A}$ 中任何单个成员包含。
2. 在每个 $C_n$ 中取一点 $x_n\in C_n$。紧度量空间是序列紧的（sequentially compact），所以序列 $(x_n)$ 有收敛子列 $x_{n_k}\to x\in X$。
3. 由于 $\mathcal{A}$ 覆盖 $X$，存在 $A_0\in\mathcal{A}$ 使 $x\in A_0$。$A_0$ 是开集，故存在 $r>0$ 使开球 $B(x,r)\subseteq A_0$。
4. 取足够大的 $k$，使 $\frac{1}{n_k}<\frac{r}{2}$ 且 $d(x_{n_k},x)<\frac{r}{2}$。于是对任意 $y\in C_{n_k}$，由三角不等式，
   $$d(y,x)\le d(y,x_{n_k})+d(x_{n_k},x)\le \operatorname{diam}(C_{n_k})+d(x_{n_k},x)<\frac{r}{2}+\frac{r}{2}=r.$$
   因此 $C_{n_k}\subseteq B(x,r)\subseteq A_0$，这与 $C_{n_k}$ 不被任何单一开集包含矛盾。$\square$

要点：矛盾的关键是两项都小于 $\frac{r}{2}$：一项控制 $C_{n_k}$ 的直径，一项控制 $x_{n_k}$ 到 $x$ 的距离，合起来就把整个 $C_{n_k}$ 塞进 $B(x,r)$。

## 2. 例子与补充说明

**例 1（非紧空间上开覆盖可以没有 Lebesgue 数）**：取 $X=(0,1)$，赋予通常度量，令
$$\mathcal{A}=\left\{\left(\frac{1}{n},1\right):n\ge 2\right\}.$$
这是 $X$ 的一个开覆盖。任取 $\delta>0$，取 $0<\varepsilon<\min\{\delta,1\}$，并令 $C=(0,\varepsilon)$。则 $\operatorname{diam}(C)=\varepsilon<\delta$，但任何 $\left(\frac{1}{n},1\right)$ 都有正的下界 $\frac{1}{n}$，而 $C$ 含有任意接近 $0$ 的点，所以 $C$ 不被其中任何一个成员包含。因此 $\mathcal{A}$ 没有 Lebesgue 数。

要点：失败的原因不是“集合太小”，而是 $C$ 总往 $0$ 的方向漏出去；$0$ 不在 $X$ 里，紧性被破坏了。

**补充例题（在紧区间上直接验证）**：在 $X=[0,1]$ 上取开覆盖
$$\mathcal{A}=\{(-0.1,\,0.1),\ (0.05,\,1.1)\}.$$
可以验证 $\delta=0.05$ 是它的 Lebesgue 数：若 $C\subseteq[0,1]$ 不被第一个区间包含，则存在 $y\in C$ 满足 $y\ge 0.1$；若也不被第二个区间包含，则存在 $z\in C$ 满足 $z\le 0.05$。于是
$$\operatorname{diam}(C)\ge \lvert y-z\rvert\ge 0.05,$$
这与 $\operatorname{diam}(C)<0.05$ 矛盾。故直径小于 $0.05$ 的 $C$ 必整体落入这两个开区间之一。

> [!note] Remark 1 (Role of the Metric)
> The Lebesgue number lemma, in the form stated here, relies on the metric $d$: the diameter $\operatorname{diam}(C)$ is defined from $d$, and sequential compactness is available in metric spaces. A general topological space has no notion of diameter; analogous results require additional structure, such as a uniform space (where star refinements are used instead).

**中文**：这里陈述的 Lebesgue 数引理依赖于度量 $d$：直径 $\operatorname{diam}(C)$ 由 $d$ 定义，序列紧性也在度量空间中才可直接使用。一般拓扑空间（topological space）没有“直径”的概念；要得到类似结论，需要一致空间（uniform space）等额外结构，并用星形加细（star refinement）替代直径。

要点：不要把结论直接搬到一般拓扑空间；“开覆盖 + 很小”在拓扑空间里没有度量意义。
```
