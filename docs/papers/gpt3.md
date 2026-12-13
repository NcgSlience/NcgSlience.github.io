---
title: "Language Models are Few-Shot Learners"
titleZh: 语言模型是少样本学习者
authors: Brown et al.
venue: NeurIPS 2020
year: 2020
tags: [大语言模型, 上下文学习, 规模扩展]
pdf: https://arxiv.org/abs/2005.14165
code: ""
status: 已读
rating: 5
---
# 语言模型是少样本学习者

> Language Models are Few-Shot Learners · Brown et al. · NeurIPS 2020 · [原文](https://arxiv.org/abs/2005.14165)

## 一句话结论
把语言模型扩到 1750 亿参数后发现：不改参数、只给几个示例，它就能完成大量任务，开启上下文学习范式。

## 为什么值得读
- **它把"提示"变成了产品接口。** 此前 NLP 的主流是"一任务一微调"；这篇证明同一个模型能用自然语言指令切换任务，prompt engineering 由此成为通用接口。
- **它给出了 scaling 的实证曲线。** 从 1.25 亿到 1750 亿共 8 个尺寸，few-shot 能力随规模平滑提升，而非突然出现。
- **它诚实地展示了能力不均衡。** 翻译、问答很强，常识、长文生成仍弱，且存在数据污染；做 Agent 必须按任务路由，不能假设"通用"。

## 摘要（中英对照）
::: en
**Abstract.** Recent work has demonstrated substantial gains on many NLP tasks and benchmarks by pre-training on a large corpus of text followed by fine-tuning on a specific task. While typically task-agnostic in architecture, this method still requires task-specific fine-tuning datasets of thousands or tens of thousands of examples. By contrast, humans can generally perform a new language task from only a few examples or from simple instructions - something which current NLP systems still largely struggle to do. Here we show that scaling up language models greatly improves task-agnostic, few-shot performance, sometimes even reaching competitiveness with prior state-of-the-art fine-tuning approaches. Specifically, we train GPT-3, an autoregressive language model with 175 billion parameters, 10x more than any previous non-sparse language model, and test its performance in the few-shot setting. For all tasks, GPT-3 is applied without any gradient updates or fine-tuning, with tasks and few-shot demonstrations specified purely via text interaction with the model. GPT-3 achieves strong performance on many NLP datasets, including translation, question-answering, and cloze tasks, as well as several tasks that require on-the-fly reasoning or domain adaptation, such as unscrambling words, using a novel word in a sentence, or performing 3-digit arithmetic. At the same time, we also identify some datasets where GPT-3's few-shot learning still struggles, as well as some datasets where GPT-3 faces methodological issues related to training on large web corpora. Finally, we find that GPT-3 can generate samples of news articles which human evaluators have difficulty distinguishing from articles written by humans. We discuss broader societal impacts of this finding and of GPT-3 in general.
:::
::: zh
**摘要。** 近期工作表明，在大量文本语料上预训练、再针对特定任务微调，能在许多 NLP 任务和基准上带来显著提升。这类方法虽然在架构上通常与任务无关，但仍需要成千上万个任务特定的微调样本。相比之下，人类通常只需几个例子或简单指令就能完成一个新的语言任务——而当前 NLP 系统在这方面仍普遍吃力。本文表明，扩大语言模型规模能极大提升与任务无关的少样本（few-shot）表现，有时甚至能与此前最先进的微调方法相竞争。具体而言，我们训练了 GPT-3——一个拥有 1750 亿参数的自回归语言模型，参数量比此前任何非稀疏语言模型多 10 倍，并在少样本设置下测试其表现。对所有任务，GPT-3 都不做任何梯度更新或微调，任务与少样本示例完全通过文本交互指定。GPT-3 在许多 NLP 数据集上表现强劲，包括翻译、问答和完形填空任务，以及若干需要即时推理或领域适应的任务，例如还原被打乱的单词、在句子中使用新词、进行三位数算术。同时，我们也发现了一些 GPT-3 少样本学习仍然吃力的数据集，以及一些因在大规模网络语料上训练而存在方法论问题的数据集。最后，我们发现 GPT-3 能生成让人类评估者难以将其与人类撰写文章区分开的新闻样本。我们讨论了这一发现以及 GPT-3 的更广泛社会影响。
:::

## 方法与关键设计
1. **模型与训练规模。** 自回归 Transformer，1750 亿参数、96 层、d_model=12288、96 个注意力头、上下文 2048；训练 300B token，batch 3.2M token，算力约 3.14×10^23 FLOPs。
2. **三种推理设置。** zero-shot 只给任务描述；one-shot 给一个示例；few-shot 通常给 10–100 个示例。三种设置都不做梯度更新，任务完全靠文本拼接指定。
3. **数据混合。** Common Crawl 过滤后约 410B token（采样权重 60%）、WebText2（22%）、Books1（8%）、Books2（8%）、Wikipedia（3%），按权重采样，共训 300B token。
4. **稀疏注意力。** 交替使用稠密注意力与局部带状稀疏注意力（Sparse Transformer 的思路），把 2048 上下文的显存压到可训练范围。
5. **规模越大，越会用示例。** 小模型给示例几乎无收益，大模型的 few-shot 相对 zero-shot 提升更大——"识别任务"本身是一种随规模增强的能力。

## 实验结果
| 数据集 / 任务 | 指标 | 175B few-shot | 参照 |
| --- | --- | --- | --- |
| LAMBADA | 准确率 | 86.4 | 微调 SOTA 68.0 |
| TriviaQA | 准确率 | 71.2 | 闭卷问答 |
| HellaSwag | 准确率 | 79.3 | 微调 SOTA 85.6 |
| SuperGLUE | 准确率 | 71.8 | 微调 SOTA 89.8 |
| 新闻生成 | 人类分辨准确率 | 52% | 随机猜测 50% |

LAMBADA 的 zero-shot 也有 76.2，升到 86.4 说明示例确实在"定位任务"；但 SuperGLUE 仍落后微调约 18 个点，in-context learning 补不上任务特定监督的缺口。新闻生成最值得警惕：人类仅 52% 能分清作者。

## 我的笔记
- **ICL 更像检索，而不是学习。** 示例的作用是把预训练里已有的模式"指"出来，不是注入新知识；所以示例格式一变，准确率就大幅波动。
- **数据污染要打折看。** 训练语料来自网页，测试集很可能被见过；复现时先做 n-gram 去污染再比较 few-shot 数字，否则会高估能力。
- **长文本和常识是硬短板。** 生成长文会重复、跑题；涉及物理直觉的问题（例如"布弄湿后会更湿吗"）接近随机。做 Agent 时这两类应交给工具或人工确认。
- **复现不现实，但可以复用结论。** 3.14×10^23 FLOPs 不是个人能承担的；更实际的是用开源同规模模型做"示例数量 vs 准确率"的消融；产品里还要按 token 预算管理示例。

## 延伸阅读
1. [Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf)（GPT-2）— 零样本多任务的先声。
2. [Scaling Laws for Neural Language Models](https://arxiv.org/abs/2001.08361) — 把"越大越好"量化成幂律。
3. [Chain-of-Thought Prompting Elicits Reasoning in Large Language Models](https://arxiv.org/abs/2201.11903) — 在 few-shot 之上再加推理链。

## BibTeX
```bibtex
@inproceedings{brown2020language,
  title     = {Language Models are Few-Shot Learners},
  author    = {Brown, Tom B. and Mann, Benjamin and Ryder, Nick and Subbiah, Melanie and Kaplan, Jared and Dhariwal, Prafulla and Neelakantan, Arvind and Shyam, Pranav and Sastry, Girish and Askell, Amanda and others},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS)},
  volume    = {33},
  pages     = {1877--1901},
  year      = {2020}
}
```
