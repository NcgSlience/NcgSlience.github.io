---
title: "Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection"
titleZh: Self-RAG：通过自我反思学习检索、生成与评判
authors: Akari Asai et al.
venue: ICLR 2024
year: 2024
tags: [RAG, 检索增强, 自我评估, 反思token]
pdf: https://arxiv.org/abs/2310.11511
code: https://github.com/AkariAsai/self-rag
status: 已读
rating: 4
---
# Self-RAG：通过自我反思学习检索、生成与评判

> Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection · Akari Asai et al. · ICLR 2024 · [原文](https://arxiv.org/abs/2310.11511)

## 一句话结论

四种反思 token 管检索、相关性、依据与有用性，7B/13B 按需检索自评，事实性与引用准确率超过 ChatGPT。

## 为什么值得读

- 它把 RAG 从「固定 top-k 拼接」改成「模型自己决定何时检索」，是 adaptive RAG 的代表作，直接对应今天 Agent 的「是否该查资料」决策。
- 训练配方可复用：GPT-4 蒸馏 critic → 离线插 token → 端到端训练 generator，推理时丢掉 critic。
- 对做 Agent 的人，它给出一个方向：自评信号可以内化成 token，不必每次调用都外挂 judge。

## 摘要（中英对照）

::: en
**Abstract.** Despite their remarkable capabilities, large language models (LLMs) often produce responses containing factual inaccuracies due to their sole reliance on the parametric knowledge they encapsulate. Retrieval-Augmented Generation (RAG), an ad hoc approach that augments LMs with retrieval of relevant knowledge, decreases such issues. However, indiscriminately retrieving and incorporating a fixed number of retrieved passages, regardless of whether retrieval is necessary, or passages are relevant, diminishes LM versatility or can lead to unhelpful response generation. We introduce a new framework called Self-Reflective Retrieval-Augmented Generation (Self-RAG) that enhances an LM's quality and factuality through retrieval and self-reflection. Our framework trains a single arbitrary LM that adaptively retrieves passages on-demand, and generates and reflects on retrieved passages and its own generations using special tokens, called reflection tokens. Generating reflection tokens makes the LM controllable during the inference phase, enabling it to tailor its behavior to diverse task requirements. Experiments show that Self-RAG (7B and 13B parameters) significantly outperforms state-of-the-art LLMs and retrieval-augmented models on a diverse set of tasks. Specifically, Self-RAG outperforms ChatGPT and retrieval-augmented Llama2-chat on Open-domain QA, reasoning and fact verification tasks, and it shows significant gains in improving factuality and citation accuracy for long-form generations relative to these models.
:::

::: zh
**摘要。** 尽管大型语言模型（LLMs）能力出众，但由于仅依赖其参数化知识（parametric knowledge），它们经常生成事实错误的内容。检索增强生成（Retrieval-Augmented Generation, RAG）——一种用相关知识检索来增强语言模型的临时性方法——减少了此类问题。然而，不加区分地检索并纳入固定数量的检索段落，而不论检索是否必要、段落是否相关，会削弱语言模型的多样性，或导致无益的回答生成。我们提出一个新框架，名为自反思检索增强生成（Self-Reflective Retrieval-Augmented Generation, Self-RAG），通过检索与自我反思提升语言模型的质量与事实性。该框架训练单个任意语言模型，使其按需检索段落，并用称为反思 token（reflection tokens）的特殊 token，生成对检索段落及自身生成内容的反思。生成反思 token 使语言模型在推理阶段可控，从而能针对不同任务需求调整自身行为。实验表明，Self-RAG（7B 与 13B 参数）在多种任务上显著优于最先进的 LLM 与检索增强模型。具体而言，Self-RAG 在开放域问答、推理与事实核查任务上优于 ChatGPT 以及检索增强的 Llama2-chat，并且相对这些模型，在长文本生成的事实性与引用准确性上取得显著提升。
:::

## 方法与关键设计

1. **四类反思 token**，把「检索决策 + 生成质量」拆成可监督的离散标签：

   | 类型 | 输入 | 取值 | 含义 |
   | --- | --- | --- | --- |
   | Retrieve | `x` 或 `x, y` | yes / no / continue | 是否需要调用检索器 |
   | IsRel | `x, d` | relevant / irrelevant | 段落 `d` 对问题是否有用 |
   | IsSup | `x, d, y` | fully / partially / no support | 生成内容是否被段落支持 |
   | IsUse | `x, y` | 5 / 4 / 3 / 2 / 1 | 回答对问题的整体有用程度 |

2. **先训 critic。** 用 GPT-4 按类型指令打标并蒸馏进 Llama2-7B；每类 4k–20k 条监督数据，多数类别与 GPT-4 判断的一致率超过 90%。critic 只在造数据时用，推理时不需要。
3. **再训 generator。** 对每个 segment（实验按句切分），先用 critic 判断是否需要检索；需要则插入 `Retrieve=Yes` 与 top-k 段落，附上 IsRel / IsSup，末尾加 IsUse，得到「文本 + 反思 token」序列；词表扩展出这些 token，用普通下一 token 预测训练（约 15 万条指令数据）。
4. **推理：按需检索 + 分段束搜索。** 每步先解码 Retrieve：为 no 按普通 LM 生成；为 yes 并行处理多个段落（默认 Contriever-MS MARCO 取 top-10），为每个候选 segment 算 IsRel / IsSup / IsUse，以加权线性组合作为 segment 分数做 beam search；也可加硬约束（如只接受 `IsSup = fully supported`）。
5. **可控性来自解码而非重训。** 调高检索权重会更频繁检索，调高 IsSup 权重会让引用更严格；同一份权重可按场景切换。

## 实验结果

论文 Table 2 的零样本结果（准确率 %；Bio 为 FactScore）：

| 模型 | PopQA | TriviaQA | PubHealth | ARC-C | Bio (FS) |
| --- | --- | --- | --- | --- | --- |
| ChatGPT | 29.3 | **74.3** | 70.1 | **75.3** | 71.8 |
| Self-RAG 7B | 54.9 | 66.4 | 72.4 | 67.3 | **81.2** |
| Self-RAG 13B | **55.8** | 69.3 | **74.5** | 73.1 | 80.2 |

- 在 PopQA、PubHealth、Bio 三项上明显领先 ChatGPT，ASQA 的引用精确率上也反超（13B 约 68 / 67，检索段落数不同略有出入）。
- TriviaQA 与 ARC-C 仍不及 ChatGPT，论文归因于这两项更依赖参数化知识，按需检索并非总被触发。
- 7B 在 Bio 上略高于 13B，论文归因于小模型倾向生成更短、更精确落地的输出。
- 相对「固定检索 + Llama2-chat」基线，提升主要来自两处：过滤不相关段落（IsRel）与拒绝无依据句子（IsSup）。

## 我的笔记

- **可借鉴**：把「是否需要检索」做成可学习 token，比外挂 router 少一次模型调用，且与生成共享上下文。
- **可借鉴**：反思 token 概率可直接当解码打分特征，等于把 verifier 内嵌进 LM；工程上可用 IsSup 阈值控制引用保守程度。
- **局限**：推理开销大。每个 segment 并行处理约 10 个段落并做 beam search，延迟与显存均高于标准 RAG。
- **局限**：critic 依赖 GPT-4 蒸馏，换领域或语言需重新打标；引用准确率虽领先，离可核对仍有距离。
- **复现第一步**：先用 Llama2-7B 复现 critic（四类 token 各 1k 样本），再在 1 万条数据上训练 generator，只评测 PopQA 与引用精确率。

## 延伸阅读

1. [Self-RAG 官方代码与模型](https://github.com/AkariAsai/self-rag)
2. Retrieval-Augmented Generation（Lewis et al., 2020）：RAG 的原始形式，固定检索 + 生成。
3. ALCE（Gao et al., 2023）：长文本生成的引用评测基准，本文的引用指标来源之一。

## BibTeX

```bibtex
@inproceedings{asai2024selfrag,
  title     = {Self-{RAG}: Learning to Retrieve, Generate, and Critique through Self-Reflection},
  author    = {Asai, Akari and Wu, Zeqiu and Wang, Yizhong and Sil, Avirup and Hajishirzi, Hannaneh},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2024}
}
```
