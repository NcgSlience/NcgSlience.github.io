---
title: 大模型原理：token、注意力与采样参数
description: 从 tokenizer 到 KV cache，讲清 Transformer 的工程含义
---

# 大模型原理：token、注意力与采样参数

这一页不推导论文，只回答工程上真正会遇到的四个问题：为什么按 token 计费、为什么长上下文又贵又慢、为什么同一段 prompt 输出会飘、为什么推理服务器吃显存。每个问题都会落到一个具体公式或一个可调的参数上。

## tokenizer：模型看到的不是字

分词器（tokenizer）把文本切成子词单元（subword），主流算法是 BPE（byte pair encoding）：从字符开始，反复把最高频的相邻对合并成一个新 token。结果是常见词一个 token，生僻词拆成几段。

**估算**：中文约 1 个汉字 ≈ 1–2 个 token；英文约 1 个单词 ≈ 1.3 个 token；代码和数字切得更碎，长数字常被拆成一位一个 token。预算紧张时按「中文 1 字 = 1.5 token」估最保险。

| 内容 | 粗略 token 数 |
| --- | --- |
| 1000 字中文文档 | 1200–1600 |
| 500 行 Python | 4000–7000 |
| 一张 1024×1024 图片（视觉模型） | 数百到上千，取决于切块策略 |

工程含义：按 token 计费就是按「字数的 1.2–1.5 倍」计费；同一个意思写得更短就是省钱，prompt 里删掉客套话的收益是实打实的。

## 自注意力与 Transformer block

自注意力（self-attention）把每个 token 投影成三个向量：查询（query, $Q$）、键（key, $K$）、值（value, $V$），然后让每个位置去「查」所有位置：$\text{Attention}(Q,K,V) = \text{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}}\right)V$。

三个细节值得记住：

- **除以 $\sqrt{d_k}$**：点积的方差随维度线性增长，不除的话 softmax 会饱和成 one-hot，梯度接近 0，训练不动。
- **$QK^\top$ 是 $n\times n$ 矩阵**：$n$ 是序列长度，所以注意力的时间和显存随长度**平方**增长。这是长上下文贵的根本原因，不是实现问题。
- **多头（multi-head）**：把 $d_{model}$ 切成 $h$ 份并行做注意力，每头在自己的子空间里学一种关系（指代、语法、位置邻近），最后拼接再投影。多头的意义是「同时看多种关系」，不是单纯堆参数。

一个 Transformer block 的组合方式是固定的：

```text
x = x + Attention(LayerNorm(x))     # 残差 + 注意力（pre-norm）
x = x + FFN(LayerNorm(x))           # 残差 + 前馈网络
```

前馈网络（FFN）是两层线性加激活，中间维度通常是 $4d_{model}$，占整个模型参数量的约 2/3。用 LayerNorm 而不是 BatchNorm，是因为序列长度可变、batch 又小，按 batch 统计量归一化不稳定。

## 预训练目标与 scaling law

预训练（pre-training）的目标只有一个：**预测下一个 token**（next token prediction）。损失就是交叉熵：

$$L = -\sum_{t} \log p_\theta(x_t \mid x_{<t})$$

这个目标看起来简单，但要把它做好，模型必须隐式学会语法、事实、推理和代码结构。互联网文本本身就是标签，所以数据规模可以无限大——这是大模型能成立的前提。

缩放定律（scaling law）的结论式表述，记住这三条就够用：

1. 损失随参数量 $N$、数据量 $D$、算力 $C$ 呈幂律下降，在双对数坐标下是直线。
2. 给定算力预算，参数量和数据量要**同步增长**；Chinchilla 的经验比例约为每个参数 20 个 token。
3. 能力随规模平滑提升，但部分能力（多步推理、指令遵循）要跨过某个规模阈值才明显出现。

实践含义：如果你的任务在 7B 上差一点点，通常不是「再调调 prompt」能解决的，换更大的模型或补数据更有效。

## 上下文窗口、位置编码与 KV cache

上下文窗口（context window）是模型单次能看到的 token 上限。位置信息靠位置编码（positional encoding）注入，现在主流是旋转位置编码（RoPE, rotary position embedding），它把位置写成旋转角度，天然表达相对距离。

三个工程事实：

- **超出训练长度会退化**：外推能力有限，128k 窗口在 100k 处的表现通常明显弱于前 10k。
- **中间会丢**（lost in the middle）：长上下文里，开头和结尾的信息召回率高，中间段落容易被忽略。所以最重要的指令放最前，其次放最后。
- **成本是平方的**：4k 到 32k 是 8 倍长度、约 64 倍注意力计算量。能检索就不要硬塞，见 [RAG](./rag)。

## 采样参数怎么调

模型输出的是下一个 token 的概率分布，采样策略决定怎么从这个分布里挑：

- **temperature**：$p_i \propto \exp(\text{logit}_i / T)$。$T\to 0$ 退化成贪心（每次选最大），$T>1$ 更随机。
- **top_p**（核采样，nucleus sampling）：只在累计概率达到 $p$ 的最小集合里采样。默认 0.9–0.95。
- **top_k**：只保留概率最高的 $k$ 个候选。
- **repetition_penalty**：对已出现过的 token 降权，抑制复读。超过 1.1 通常开始损害表达质量。

| 场景 | temperature | top_p | repetition_penalty | 说明 |
| --- | --- | --- | --- | --- |
| 事实问答、信息抽取 | 0–0.2 | 0.9 | 1.0 | 要确定性，可复现 |
| 结构化 JSON 输出 | 0 | 1.0 | 1.0 | 配 schema 约束，别让它自由发挥 |
| 代码生成/修改 | 0.2 | 0.95 | 1.0 | 太低会僵硬，太高会改错行 |
| 翻译 | 0.3 | 0.9 | 1.0 | 保准确性 |
| 文案、头脑风暴 | 0.8–1.0 | 0.95 | 1.05 | 要多样性 |
| 长文摘要 | 0.3 | 0.9 | 1.0 | 抑制编造细节 |

**不要同时调 top_p 和 top_k**：两者都是截断，叠加会让候选集过窄、输出变得机械。固定一个，另一个关掉。

### KV cache 为什么能加速

自回归生成是逐 token 的。第 $t$ 步要算注意力，需要前 $t-1$ 个 token 的 $K$ 和 $V$。而这些 $K,V$ **不会因为后面生成新 token 而改变**，所以可以缓存起来，每步只计算新 token 的 $Q,K,V$。

效果：单步计算从「重算整个前缀」的 $O(n^2)$ 降到 $O(n)$，生成长文本时提速几倍到几十倍。

代价是显存，每个 token 的 KV cache 大小：

$$\text{bytes/token} = 2 \times n_{layers} \times d_{model} \times \text{bytes\_per\_elem}$$

以 Llama-2-7B 为例（32 层、$d_{model}=4096$、fp16）：$2 \times 32 \times 4096 \times 2 \approx 0.5$ MB/token，4096 token 的上下文就是 2 GB。并发 16 路直接 32 GB——这就是推理服务器显存的主要消耗者，也是 PagedAttention 和量化 KV cache 的动机，详见 [推理与部署](./deploy)。

## 常见坑

- **拿字符数当 token 数**去算成本，会低估 30%–50%。
- **temperature 设为 0 就以为完全确定性**：GPU 浮点累加顺序、batch 内其他请求都会带来微小差异，严格复现得固定 seed。
- **把长文档一股脑塞进上下文**：又贵又容易「中间丢失」，先检索再拼接。
- **经验值**：判断一个模型能否胜任，先看它在你的任务上的「一次通过率」；低于 70% 时优先换模型或改任务拆解，而不是继续调 temperature。

## 延伸阅读

- [Attention Is All You Need](https://arxiv.org/abs/1706.03762)：Transformer 原始论文，公式就那一个。
- [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/)：图解注意力与多头，入门最省时间的一篇。
