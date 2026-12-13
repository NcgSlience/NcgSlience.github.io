---
title: "Attention Is All You Need"
titleZh: 注意力就是你所需要的一切
authors: Vaswani et al.
venue: NeurIPS 2017
year: 2017
tags: [Transformer, 自注意力, 机器翻译]
pdf: https://arxiv.org/abs/1706.03762
code: https://github.com/tensorflow/tensor2tensor
status: 已读
rating: 5
---
# 注意力就是你所需要的一切

> Attention Is All You Need · Vaswani et al. · NeurIPS 2017 · [原文](https://arxiv.org/abs/1706.03762)

## 一句话结论
用纯自注意力搭出 Transformer，去掉循环与卷积，让序列模型可以大规模并行训练，成为此后几乎所有大模型的骨架。

## 为什么值得读
- **它是今天所有 LLM 的骨架。** Q/K/V、多头、残差加 LayerNorm、位置编码，这些零件在这里第一次被组织成一个可训练的完整架构；读 GPT、BERT、T5 的改动前，先要知道被改的是什么。
- **它示范了一次典型的工程取舍。** 把任意两个位置的路径长度压到常数，换掉 RNN 的逐时间步依赖，把"能不能并行"变成"能不能把模型做大"的前置条件；这个思路后来在 MoE、FlashAttention 里反复出现。
- **它和 Agent 的成本直接相关。** 上下文越长，注意力越贵；今天的长上下文、KV Cache、检索增强，本质上都在给这篇的平方复杂度打补丁。
- **它足够简单，适合作为复现练手。** 单卡就能跑通缩小版，是理解 warmup、label smoothing、dropout 这些训练配方的最好入口。

## 摘要（中英对照）
::: en
**Abstract.** The dominant sequence transduction models are based on complex recurrent or convolutional neural networks in an encoder-decoder configuration. The best performing models also connect the encoder and decoder through an attention mechanism. We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely. Experiments on two machine translation tasks show these models to be superior in quality while being more parallelizable and requiring significantly less time to train. Our model achieves 28.4 BLEU on the WMT 2014 English-to-German translation task, improving over the existing best results, including ensembles by over 2 BLEU. On the WMT 2014 English-to-French translation task, our model establishes a new single-model state-of-the-art BLEU score of 41.8 after training for 3.5 days on eight GPUs, a small fraction of the training costs of the best models from the literature. We show that the Transformer generalizes well to other tasks by applying it successfully to English constituency parsing both with large and limited training data.
:::
::: zh
**摘要。** 主流的序列转导（sequence transduction）模型基于复杂的循环或卷积神经网络，采用编码器-解码器（encoder-decoder）结构。表现最好的模型还会通过注意力机制（attention mechanism）把编码器与解码器连接起来。我们提出一种新的简单网络架构——Transformer，它完全基于注意力机制，彻底摒弃了循环与卷积。在两个机器翻译任务上的实验表明，这些模型质量更优，同时并行性更好、训练所需时间显著更少。我们的模型在 WMT 2014 英德（English-to-German）翻译任务上取得 28.4 BLEU，比现有最佳结果（包括集成模型）高出 2 BLEU 以上。在 WMT 2014 英法（English-to-French）翻译任务上，我们的模型在 8 块 GPU 上训练 3.5 天后，取得 41.8 的单模型 BLEU 新纪录，训练成本仅为文献中最佳模型的一小部分。我们还将 Transformer 成功用于英语成分句法分析（constituency parsing），无论训练数据充足还是有限，都表明它能很好地泛化到其他任务。
:::

## 方法与关键设计
1. **缩放点积注意力。** 输入分别投影成 query、key、value，用 $\mathrm{softmax}(QK^\top/\sqrt{d_k})V$ 得到加权和；除以 $\sqrt{d_k}$ 是为了防止维度变大后点积过大、softmax 进入饱和区。
2. **多头并行。** 把 Q/K/V 投影到 h 组低维子空间分别做注意力再拼接，base 取 h=8、d_k=d_v=64，big 取 h=16；不同头可以关注不同的位置关系，单头会限制表达能力。
3. **正弦位置编码。** 注意力本身对顺序不敏感，因此把 $PE_{(pos,2i)}=\sin(pos/10000^{2i/d_{model}})$ 及其余弦版本加到词嵌入上；论文也试过可学习位置嵌入，结果几乎相同，选正弦是希望理论上能外推到更长序列。
4. **残差 + LayerNorm。** 每个子层输出 $\mathrm{LayerNorm}\big(x+\mathrm{Sublayer}(x)\big)$，让梯度能穿过 6 层堆叠；embedding 乘以 $\sqrt{d_{model}}$，并配合 dropout（base 0.1、big 0.3）。
5. **为并行而生的训练配置。** 编码器、解码器各 6 层，base 约 6500 万参数、big 约 2.13 亿参数；Adam 配合 warmup 4000 步，label smoothing 0.1 牺牲一点 perplexity 换 BLEU。

| 结构 | 每层复杂度 | 串行操作 | 最长路径 |
| --- | --- | --- | --- |
| 自注意力 | O(n²·d) | O(1) | O(1) |
| 循环网络 | O(n·d²) | O(n) | O(n) |
| 卷积 | O(k·n·d²) | O(1) | O(log_k n) |

## 实验结果
| 模型 | 数据集（newstest2014） | BLEU | 训练成本 |
| --- | --- | --- | --- |
| Transformer base | WMT14 英→德 | 27.3 | 12 小时 / 8×P100 |
| Transformer big | WMT14 英→德 | 28.4 | 3.5 天 / 8×P100 |
| Transformer big | WMT14 英→法 | 41.8 | 3.5 天 / 8×P100 |

英德 big 比此前最佳结果（含集成）高 2 BLEU 以上；英法 41.8 是当时的单模型最好成绩，训练成本只是文献最佳模型的一小部分。作者还把 4 层 Transformer 用于英语成分句法分析，在 WSJ 上取得约 91 F1，说明它不只对翻译有效。

## 我的笔记
- **27.3 和 28.4 别弄反。** 论文 Table 2 里 base 是 27.3，big 是 28.4；不少二手资料把 27.3 写成 big 的成绩，引用时以原文为准。
- **可复用的是配方，不是代码。** warmup 4000、β2=0.98、label smoothing 0.1、post-LN，这几项在中小规模上依然有效；换任务时先照抄，再逐项消融。
- **局限在长序列。** 注意力对序列长度是平方成本，正弦位置编码的外推也有限；后来的 RoPE、ALiBi、稀疏注意力都在补这两个洞。
- **复现先做什么。** 先用小语料跑通 base（6 层、512 维、8 头），对齐训练曲线与 BLEU，再上 big 和 WMT14；否则调参时无法判断问题出在数据还是结构。
- **对 Agent 的启示。** 并行训练换来的规模，是后来 in-context learning 出现的物质前提；结构选择会决定后面几年能走多远。

## 延伸阅读
1. [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/) — 图解 Q/K/V 与多头，最适合建立直觉。
2. [BERT: Pre-training of Deep Bidirectional Transformers](https://arxiv.org/abs/1810.04805) — 只取编码器、双向预训练的另一条分支。
3. [RoFormer: Enhanced Transformer with Rotary Position Embedding](https://arxiv.org/abs/2104.09864) — 位置编码如何演化到 RoPE。

## BibTeX
```bibtex
@inproceedings{vaswani2017attention,
  title     = {Attention Is All You Need},
  author    = {Vaswani, Ashish and Shazeer, Noam and Parmar, Niki and Uszkoreit, Jakob and Jones, Llion and Gomez, Aidan N. and Kaiser, Lukasz and Polosukhin, Illia},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS)},
  volume    = {30},
  year      = {2017}
}
```
