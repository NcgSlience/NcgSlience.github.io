---
title: "Toolformer: Language Models Can Teach Themselves to Use Tools"
titleZh: Toolformer：让语言模型自学使用工具
authors: Timo Schick et al.
venue: NeurIPS 2023
year: 2023
tags: [工具调用, 自监督, LLM, API]
pdf: https://arxiv.org/abs/2302.04761
code: ""
status: 已读
rating: 4
---
# Toolformer：让语言模型自学使用工具

> Toolformer: Language Models Can Teach Themselves to Use Tools · Timo Schick et al. · NeurIPS 2023 · [原文](https://arxiv.org/abs/2302.04761)

## 一句话结论

给每个 API 几条示例，模型自标调用并按损失下降过滤，6.7B 微调后在零样本任务上超过 175B GPT-3。

## 为什么值得读

- 它是「工具调用数据自举」的起点：不用人工标注 function call，用模型采样 + 损失过滤就能造出几十万条训练数据。
- 过滤准则把「这次调用有没有用」变成一个可计算的量（损失下降），这个思路可以直接搬到今天的 Agent 轨迹筛选上。
- 它证明学会调用工具不必牺牲语言建模能力，困惑度基本不变——这是当年最容易被质疑的点。
- 它的局限写得很坦诚：无法串联多个工具。而这恰好是后来 Agent 框架要补的洞。

## 摘要（中英对照）

::: en
**Abstract.** Language models (LMs) exhibit remarkable abilities to solve new tasks from just a few examples or textual instructions, especially at scale. They also, paradoxically, struggle with basic functionality, such as arithmetic or factual lookup, where much simpler and smaller models excel. In this paper, we show that LMs can teach themselves to use external tools via simple APIs and achieve the best of both worlds. We introduce Toolformer, a model trained to decide which APIs to call, when to call them, what arguments to pass, and how to best incorporate the results into future token prediction. This is done in a self-supervised way, requiring nothing more than a handful of demonstrations for each API. We incorporate a range of tools, including a calculator, a Q&A system, two different search engines, a translation system, and a calendar. Toolformer achieves substantially improved zero-shot performance across a variety of downstream tasks, often competitive with much larger models, without sacrificing its core language modeling abilities.
:::

::: zh
**摘要。** 语言模型（LMs）仅凭少量示例或文本指令就能解决新任务，在规模扩大时尤其如此。但矛盾的是，它们在算术或事实查询等基础功能上却表现不佳，而这些任务恰恰是更简单、更小的模型所擅长的。本文表明，语言模型可以通过简单的 API 自学使用外部工具，从而兼得两者之长。我们提出 Toolformer，一个被训练来决定调用哪些 API、何时调用、传入什么参数，以及如何最好地把结果融入后续 token 预测的模型。这一过程以自监督方式完成，每个 API 只需少量演示示例。我们接入了多种工具，包括计算器、问答系统、两个不同的搜索引擎、翻译系统和日历。Toolformer 在多种下游任务上取得了显著提升的零样本性能，常常可与大得多的模型相竞争，同时不牺牲其核心语言建模能力。
:::

## 方法与关键设计

1. **把调用写成文本。** 每次 API 调用线性化为 `e(c) = <API> a_c(i_c) </API>`，带结果时为 `e(c, r) = <API> a_c(i_c) → r </API>`；特殊符号用已有 token 序列（`[`、`]`、`->`）表示，不改词表。
2. **采样候选位置。** 用 `p_i = p_M(<API> | P(x), x_{1:i-1})` 估计每个位置发起调用的概率，保留超过阈值 `τ_s` 的位置并取前 `k` 个，每个位置再采样最多 `m` 个具体调用。
3. **按损失下降过滤。** 加权交叉熵 `L_i(z) = -Σ_{j≥i} w_{j-i} · log p_M(x_j | z, x_{1:j-1})`，权重 `w̃_t = max(0, 1 − 0.2t)` 让调用点附近的 token 更重要。只有当调用「带结果」比「不调用」和「只给调用不给结果」都更能降低损失时才保留：
   ```
   L_i⁺ = L_i(e(c_i, r_i))
   L_i⁻ = min(L_i(ε), L_i(e(c_i, ε)))
   保留条件：L_i⁻ − L_i⁺ ≥ τ_f   （论文取 τ_f = 1.0）
   ```
4. **合并后微调。** 保留下来的调用插回原文，得到与原语料内容相同、只多了调用标记的 `C*`，再用标准语言建模目标微调（GPT-J 6.7B，batch 128，lr 1e-5）。最终语料中各 API 的示例数：Wikipedia Search 60,974、Calendar 20,587、QA 18,526、Calculator 994、MT 1,034，合计约 10.2 万条。
5. **推理时按需暂停。** 解码到 `→` 就中断、调用 API、把结果与 `</API>` 插回再继续；每条输入最多一次调用，且当 `<API>` 进入 top-10 就触发，以提高调用倾向。

## 实验结果

LAMA 零样本（准确率，%）；Toolformer 在 98.1% 的样本上选择调用问答工具：

| 模型 | SQuAD | Google-RE | T-REx |
| --- | --- | --- | --- |
| GPT-J 6.7B | 17.8 | 4.9 | 31.9 |
| GPT-J + CC（同语料微调） | 19.2 | 5.6 | 33.2 |
| Toolformer（推理时禁用 API） | 22.1 | 6.3 | 34.9 |
| GPT-3 175B | 26.8 | 7.0 | 39.8 |
| **Toolformer** | **33.8** | **11.5** | **53.5** |

数学零样本（准确率，%），97.9% 的样本调用计算器：

| 模型 | ASDiv | SVAMP | MAWPS |
| --- | --- | --- | --- |
| GPT-J 6.7B | 7.5 | 5.2 | 9.9 |
| Toolformer（禁用 API） | 14.8 | 6.3 | 15.0 |
| **Toolformer** | **40.4** | **29.4** | **44.0** |

即使禁用 API，微调后的模型也明显强于原模型，说明「见过大量调用与结果」本身就提升了算术与事实能力；而允许调用后，三项数学任务的表现都不止翻倍。

## 我的笔记

- **可借鉴**：把「工具是否有用」定义为损失差，是一种不需要人工标注的信用分配（credit assignment）；今天可以换成执行结果校验或小 verifier，成本更低。
- **可借鉴**：训练数据里大量「不调用」的位置让模型学会克制，这也是为什么推理时只允许一次调用仍然够用——「知道何时不用工具」和「会用工具」同样重要。
- **局限**：无法串联。一次输入最多一次调用，不能让计算器的结果再去驱动搜索；论文把 multi-step chaining 明确留给未来工作。
- **局限**：上限由 API 质量决定（问答工具 Atlas 本身会答错），且 `τ_f` 需要逐工具手调，每个 API 还要写一套采样 prompt。
- **复现第一步**：从计算器入手最容易验证——取 1 万条含三个以上数字的文本，用几条示例采样调用，统计 `τ_f = 1.0` 的保留率，再微调 Pythia-1B，只评测 ASDiv。

## 延伸阅读

1. [Toolformer 非官方复现](https://github.com/qqaatw/Toolformer)（非 Meta 官方实现，仅供对照）
2. ReAct（Yao et al., 2023）：不训练模型，用 prompt 让模型交替推理与调用工具。
3. WebGPT（Nakano et al., 2021）：用模仿学习 + 强化学习训练模型浏览网页并引用来源。

## BibTeX

```bibtex
@inproceedings{schick2023toolformer,
  title     = {Toolformer: Language Models Can Teach Themselves to Use Tools},
  author    = {Schick, Timo and Dwivedi-Yu, Jane and Dess{\`\i}, Roberto and Raileanu, Roberta and Lomeli, Maria and Zettlemoyer, Luke and Cancedda, Nicola and Scialom, Thomas},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS)},
  year      = {2023}
}
```
