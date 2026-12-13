---
title: "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks"
titleZh: 面向知识密集型 NLP 任务的检索增强生成
authors: Lewis et al.
venue: NeurIPS 2020
year: 2020
tags: [RAG, 检索增强生成, 开放域问答]
pdf: https://arxiv.org/abs/2005.11401
code: https://github.com/huggingface/transformers/tree/main/examples/research_projects/rag
status: 已读
rating: 5
---
# 面向知识密集型 NLP 任务的检索增强生成

> Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks · Lewis et al. · NeurIPS 2020 · [原文](https://arxiv.org/abs/2005.11401)

## 一句话结论
把维基百科的稠密向量索引接到 BART 上，让检索器与生成器端到端联合训练，在三个开放域问答任务上刷新 SOTA。

## 为什么值得读
- **它是现代 RAG 的思想源头。** "参数记忆 + 非参数记忆"的框架、检索器与生成器的联合训练，今天主流的"先检索再生成"系统都能追到这里。
- **它讲清了两类推断方式。** RAG-Sequence 整段共用一个文档，RAG-Token 逐 token 换文档；理解这个区别，才能判断任务该用哪种检索粒度。
- **它把知识更新变成换索引。** 不用重训模型，替换 Wikipedia 索引就能更新世界知识；这是 RAG 相对纯参数模型最大的工程卖点。
- **它的局限同样典型。** 检索质量是天花板、索引冻结、评测集混淆，这些问题在今天做企业 RAG 时一个都没消失。

## 摘要（中英对照）
::: en
**Abstract.** Large pre-trained language models have been shown to store factual knowledge in their parameters, and achieve state-of-the-art results when fine-tuned on downstream NLP tasks. However, their ability to access and precisely manipulate knowledge is still limited, and hence on knowledge-intensive tasks, their performance lags behind task-specific architectures. Additionally, providing provenance for their decisions and updating their world knowledge remain open research problems. Pre-trained models with a differentiable access mechanism to explicit non-parametric memory can overcome this issue, but have so far been only investigated for extractive downstream tasks. We explore a general-purpose fine-tuning recipe for retrieval-augmented generation (RAG) -- models which combine pre-trained parametric and non-parametric memory for language generation. We introduce RAG models where the parametric memory is a pre-trained seq2seq model and the non-parametric memory is a dense vector index of Wikipedia, accessed with a pre-trained neural retriever. We compare two RAG formulations, one which conditions on the same retrieved passages across the whole generated sequence, the other can use different passages per token. We fine-tune and evaluate our models on a wide range of knowledge-intensive NLP tasks and set the state-of-the-art on three open domain QA tasks, outperforming parametric seq2seq models and task-specific retrieve-and-extract architectures. For language generation tasks, we find that RAG models generate more specific, diverse and factual language than a state-of-the-art parametric-only seq2seq baseline.
:::
::: zh
**摘要。** 大型预训练语言模型已被证明能将事实知识存储在参数中，并在下游 NLP 任务微调后取得最先进结果。然而，它们访问并精确操作知识的能力仍然有限，因此在知识密集型任务上，其表现落后于任务特定架构。此外，为其决策提供来源（provenance）以及更新其世界知识，仍是开放研究问题。具备对显式非参数记忆的可微访问机制的预训练模型可以克服这一问题，但迄今仅在抽取式下游任务中得到研究。我们探索一种通用微调方案——检索增强生成（RAG）：结合预训练参数记忆与非参数记忆来完成语言生成。我们提出的 RAG 模型中，参数记忆是一个预训练 seq2seq 模型，非参数记忆是维基百科的稠密向量索引，由预训练神经检索器访问。我们比较了两种 RAG 形式：一种在整个生成序列上以相同的检索段落为条件，另一种可以逐 token 使用不同段落。我们在广泛的知识密集型 NLP 任务上微调和评估模型，在三个开放域问答任务上取得最先进结果，优于参数化 seq2seq 模型和任务特定的"检索-抽取"架构。对于语言生成任务，我们发现 RAG 模型生成的文本比最先进的纯参数 seq2seq 基线更具体、更多样、更符合事实。
:::

## 方法与关键设计
1. **检索器 DPR 与非参数记忆。** 双塔 BERT-base，query 与文档分别编码，$p_\eta(z|x)\propto\exp\big(d(z)^\top q(x)\big)$，用 FAISS 的 HNSW 近似做最大内积搜索；记忆是 2018 年 12 月版维基百科按 100 词切成的约 2100 万段，文档编码器与索引固定，检索侧只微调 query 编码器。
2. **生成器 BART。** BART-large（约 4 亿参数）把输入与检索段落拼接后生成；检索器与生成器用负边缘对数似然端到端训练。
3. **RAG-Sequence。** 整条输出共享一个隐变量文档：$\sum_z p_\eta(z|x)\prod_i p_\theta(y_i|x,z,y_{<i})$；每个文档各自 beam search 后再边缘化，分 thorough 与 fast 两种解码。
4. **RAG-Token。** 每个 token 单独边缘化：$\prod_i\sum_z p_\eta(z|x)p_\theta(y_i|x,z,y_{<i})$，可跨文档拼答案，生成任务上更灵活。
5. **训练超参。** 训练时 k∈{5,10}，测试时用 dev 选 k；检索没有直接监督，检索器只从生成损失里学。

## 实验结果
| 数据集 | 指标 | RAG-Seq | RAG-Token | 参照 |
| --- | --- | --- | --- | --- |
| Natural Questions | EM | 44.5 | 44.1 | DPR 41.5；T5-11B 34.5 |
| WebQuestions | EM | 45.2 | 45.5 | DPR 41.1 |
| CuratedTrec | EM | 52.2 | 50.0 | DPR 50.6 |
| TriviaQA（Wiki 测试集） | EM | 68.0 | 66.1 | T5-11B+SSM 60.5 |
| MS-MARCO | R-L | 40.8 | — | BART 38.2 |

NQ、WQ、CT 三个任务刷新 SOTA；FEVER 上与最强的检索监督流水线差 4.3 个点；Jeopardy 生成的事实性与具体性优于 BART。要注意 TriviaQA 有两套测试集，68.0 是 Wiki 子集，不能和 DPR 的 57.9（标准集）直接比。

## 我的笔记
- **RAG 的核心是边缘化，不是"拼接提示"。** 把文档当隐变量，生成时才需要对多篇文档负责；今天多数 RAG 只是把 top-k 塞进 prompt，检索器与生成器的目标并不一致。
- **冻结索引是算力取舍。** 只训 query encoder 与 BART，省掉了 REALM 式周期性重建索引的开销，代价是文档表示不能随任务更新。
- **检索召回是天花板。** k=5/10 时若答案段没被召回，生成器再强也补不回来；做企业 RAG 应先量召回率，再调生成。
- **评测要看清测试集。** TriviaQA 的 68.0 是 Wiki 子集，标准集上 RAG-Seq 只有 56.8，略低于 DPR 的 57.9；论文在 TriviaQA 上宣称的"大幅超越"依赖前者。
- **复现先做什么。** 用 DPR 加开源 BART 在 NQ 子集跑通 RAG-Seq 的训练与 thorough/fast 解码，EM 与论文差 2 个点以内，再换索引或数据。

## 延伸阅读
1. [Dense Passage Retrieval for Open-Domain Question Answering](https://arxiv.org/abs/2004.04906) — RAG 检索器的出处。
2. [REALM: Retrieval-Augmented Language Model Pre-Training](https://arxiv.org/abs/2002.08909) — 另一条可微检索路线，对比看更清楚。
3. [FiD: Leveraging Passage Retrieval with Generative Models](https://arxiv.org/abs/2007.01282) — 多段落融合生成的后续做法。

## BibTeX
```bibtex
@inproceedings{lewis2020retrieval,
  title     = {Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks},
  author    = {Lewis, Patrick and Perez, Ethan and Piktus, Aleksandra and Petroni, Fabio and Karpukhin, Vladimir and Goyal, Naman and K{\"u}ttler, Heinrich and Lewis, Mike and Yih, Wen-tau and Rockt{\"a}schel, Tim and Riedel, Sebastian and Kiela, Douwe},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS)},
  volume    = {33},
  pages     = {9459--9474},
  year      = {2020}
}
```
