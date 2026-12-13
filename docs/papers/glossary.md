---
title: 术语表（中英对照）
description: 读 AI 论文最常卡住的 50 个词，一句话解释
---

# 术语表（中英对照）

读英文论文卡住，九成是因为几个词没对上号。这张表按主题分组，每个词给一个能用的解释，不追求严谨定义。

## 模型与结构

| 英文 | 中文 | 一句话解释 |
| --- | --- | --- |
| Large Language Model (LLM) | 大语言模型 | 在海量文本上预训练、参数量很大的语言模型 |
| Transformer | 变换器 | 以自注意力为核心的序列建模架构 |
| Self-Attention | 自注意力 | 序列中每个位置都去"看"其他位置并加权求和 |
| Multi-Head Attention | 多头注意力 | 多组注意力并行，捕捉不同子空间的关系 |
| Feed-Forward Network (FFN) | 前馈网络 | Transformer 里逐位置的两层全连接 |
| Residual Connection | 残差连接 | 把输入直接加到输出上，缓解深层退化 |
| Layer Normalization | 层归一化 | 对每个样本的特征维度做归一化 |
| Positional Encoding | 位置编码 | 给模型注入顺序信息 |
| Token | 词元 | 模型处理的最小文本单位 |
| Tokenizer | 分词器 | 把文本切成 token 的工具 |
| Embedding | 嵌入 / 向量表示 | 把离散对象映射成稠密向量 |
| Mixture of Experts (MoE) | 混合专家 | 每个 token 只激活部分专家，省算力 |
| Context Window | 上下文窗口 | 模型一次能看的最长 token 数 |

## 训练与对齐

| 英文 | 中文 | 一句话解释 |
| --- | --- | --- |
| Pre-training | 预训练 | 用海量无标注数据学语言规律 |
| Fine-tuning | 微调 | 在特定数据上继续训练 |
| Supervised Fine-Tuning (SFT) | 监督微调 | 用"指令-回答"对训练模型听指令 |
| RLHF | 基于人类反馈的强化学习 | 用人类偏好训练奖励模型，再优化策略 |
| Reward Model | 奖励模型 | 给回答打分的模型 |
| PPO | 近端策略优化 | 常用的强化学习算法 |
| DPO | 直接偏好优化 | 跳过奖励模型，直接用偏好对优化 |
| LoRA | 低秩适配 | 只训练低秩增量矩阵，省显存 |
| QLoRA | 量化 LoRA | 基座量化后再挂 LoRA |
| Distillation | 蒸馏 | 用大模型教小模型 |
| Alignment | 对齐 | 让模型行为符合人类意图与价值观 |
| Catastrophic Forgetting | 灾难性遗忘 | 学新任务时把旧能力忘了 |

## 推理与部署

| 英文 | 中文 | 一句话解释 |
| --- | --- | --- |
| Inference | 推理 | 用训练好的模型生成结果 |
| Quantization | 量化 | 用低精度表示权重/激活，省显存 |
| KV Cache | 键值缓存 | 缓存历史 token 的 K/V，避免重复计算 |
| Throughput | 吞吐 | 单位时间处理的 token 数 |
| Latency | 延迟 | 一次请求的响应时间 |
| TTFT | 首 token 延迟 | 从请求到吐出第一个 token 的时间 |
| Continuous Batching | 连续批处理 | 请求动态进出批次，提高利用率 |
| Speculative Decoding | 投机解码 | 小模型先猜，大模型批量验证 |

## 检索与知识

| 英文 | 中文 | 一句话解释 |
| --- | --- | --- |
| Retrieval-Augmented Generation (RAG) | 检索增强生成 | 先检索文档，再让模型基于文档回答 |
| Chunk | 文本块 | 切分后的检索单元 |
| Vector Database | 向量库 | 存向量并做近邻检索的数据库 |
| Embedding Model | 嵌入模型 | 把文本编码成向量的模型 |
| Recall | 召回率 | 应找到的文档里实际找到的比例 |
| Rerank | 重排 | 对召回结果再做一次精细排序 |
| Hallucination | 幻觉 | 模型编造看似合理但不真实的内容 |
| Grounding | 落地 / 有据可依 | 回答能追溯到证据 |
| Citation | 引用 | 给出答案依据的来源 |

## Agent 与交互

| 英文 | 中文 | 一句话解释 |
| --- | --- | --- |
| Agent | 智能体 | 能规划、调工具、执行多步任务的系统 |
| Tool Use / Function Calling | 工具调用 | 模型输出结构化调用，由外部执行 |
| Chain-of-Thought (CoT) | 思维链 | 让模型先写推理步骤再给答案 |
| ReAct | 推理+行动 | 交替"想一想"和"做一步" |
| Reflection | 反思 | 让模型检查自己的输出并改进 |
| Planning | 规划 | 把任务拆成可执行的步骤 |
| Memory | 记忆 | 跨轮次保存和检索信息 |
| Multi-Agent | 多智能体 | 多个 Agent 分工协作 |
| Orchestration | 编排 | 决定谁在什么时候做什么 |
| MCP | 模型上下文协议 | 标准化模型与外部工具/数据的连接 |
| Prompt Injection | 提示注入 | 恶意内容混入上下文，劫持模型行为 |
| Guardrail | 护栏 | 限制模型输入输出的安全机制 |
| Sandbox | 沙箱 | 隔离执行环境，防止越权 |
| Trajectory | 轨迹 | Agent 一次任务的完整步骤序列 |
| Benchmark | 基准测试 | 评测模型能力的标准数据集 |
| Ablation Study | 消融实验 | 去掉某模块看效果变化 |
| Baseline | 基线 | 用来对比的参照方法 |
| State of the Art (SOTA) | 最高水平 | 当前最好成绩 |

## 评测常用指标

| 英文 | 中文 | 说明 |
| --- | --- | --- |
| Accuracy | 准确率 | 分对的比例 |
| Precision | 精确率 | 预测为正里真正为正的比例 |
| Recall | 召回率 | 真正为正里被找出来的比例 |
| F1 | F1 值 | 精确率与召回率的调和平均 |
| BLEU / ROUGE | 机器翻译/摘要指标 | 与参考文本的 n-gram 重合度 |
| Pass@k | k 次通过率 | 生成 k 个结果里至少一个正确的概率 |
| Exact Match | 完全匹配 | 与标准答案完全一致 |

> 这张表会持续补。遇到没收录的词，直接在 GitHub 提 issue。
