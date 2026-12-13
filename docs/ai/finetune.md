---
title: 微调与对齐：什么时候该动模型，怎么动
description: 微调决策、LoRA/QLoRA、SFT 数据与训练日志
---

# 微调与对齐：什么时候该动模型，怎么动

微调（fine-tuning）被严重滥用了：大部分「效果不好」其实靠改提示或加检索就能解决，硬上微调既费卡又容易把模型训坏。这一页先给判断标准，再给单卡可跑的最小配置和数据构造方法。

## 先判断：该不该微调

| 你真正想要的 | 提示工程 | RAG（见 [RAG](./rag)） | 微调 |
| --- | --- | --- | --- |
| 加私有事实、规范条文 | ✗ | ✓ 首选 | △ 能记住但难更新，易编造 |
| 改输出格式、语气、术语表 | △ 能用但脆弱 | ✗ | ✓ 最合适 |
| 固定 JSON 结构 | ✓ 配合 schema 可用 | ✗ | ✓ 更稳，但先试 schema |
| 压成本、降延迟 | ✗ | ✗ | ✓ 小模型 + 微调替代大模型 |
| 提升多步推理 | ✗ | ✗ | △ 需要大量高质量推理数据 |
| 学会一种新的任务类型 | △ | ✗ | ✓ |

**排序原则**：提示 → 检索 → 微调。微调改的是「行为」（怎么说、按什么格式说），RAG 补的是「知识」（说什么）。想用微调灌知识，通常会得到一个自信地编造细节的模型。

## 全参微调 vs LoRA/QLoRA

LoRA（low-rank adaptation）把权重更新拆成两个低秩矩阵 $W + \Delta W = W + BA$，只训练 $B$ 和 $A$；QLoRA 再把基座量化到 4-bit，在量化权重旁挂 LoRA。

| 方案 | 可训练参数 | 7B 训练显存（参考） | 效果上限 | 适用 |
| --- | --- | --- | --- | --- |
| 全参 + Adam | 100%（约 70 亿） | 80 GB 以上，需 ZeRO/多卡 | 最高 | 有万级数据和集群 |
| LoRA（bf16） | 0.1%–1%（约 2000–4000 万） | 16–24 GB | 接近全参 | 单卡首选 |
| QLoRA（4-bit + LoRA） | 同上 | 8–12 GB | 略低于 LoRA | 消费级显卡 / 24 GB 以下 |

显存差异的来源是优化器状态：Adam 对每个参数要存一阶和二阶矩，全参在 fp16 下「权重 + 梯度 + 优化器状态」约是参数量的 16 倍字节。7B 就是 112 GB 起，必须分片。LoRA 只对少量参数做这一步，所以能塞进单卡。

**经验值**：`r=16`、`alpha=32`、`dropout=0.05`、target 覆盖所有线性层（`q,k,v,o,gate,up,down`），在大多数任务上够用；数据少于 1000 条时 `r=8` 就够，调大只会更快过拟合。

## SFT 数据怎么造

监督微调（supervised fine-tuning, SFT）的数据质量决定一切，条数是次要的。

- **格式**：JSONL，一行一条对话。用 `{"messages":[{"role":"system",...},{"role":"user",...},{"role":"assistant",...}]}` 这种结构最通用，能直接对接主流训练框架。
- **条数**：500–3000 条精选就能显著改变格式和语气；少于 100 条只适合极窄任务（如固定模板生成）。
- **质量优先**：答案必须是「你希望模型说出来的那句话」，长度分布要和真实推理场景一致。训练集里全是 800 字长答案，线上就只能产出长答案。
- **去重与配比**：近似去重（编辑距离或向量相似度）；混入 5%–20% 的通用指令数据，能显著缓解下面的灾难性遗忘。
- **划分**：留 5%–10% 做验证集，且**同一来源的样本不能跨集**，否则验证分数虚高。

**经验值**：1000 条人工精选优于 10000 条爬取拼接。SFT 学的是「怎么说」，指望它灌进新知识是最常见的误用。

## 一个 LoRA 配置

下面这份是 LLaMA-Factory 风格的最小可用配置，7B 模型单卡 24 GB 能跑：

```yaml
stage: sft
do_train: true
model_name_or_path: Qwen/Qwen2.5-7B-Instruct
dataset: my_sft_1k              # 需先在 data/dataset_info.json 登记
template: qwen
finetuning_type: lora

lora_rank: 16
lora_alpha: 32
lora_dropout: 0.05
lora_target: all                # 至少覆盖 q_proj,k_proj,v_proj,o_proj

cutoff_len: 2048
per_device_train_batch_size: 2
gradient_accumulation_steps: 8  # 等效 batch size 16
learning_rate: 2.0e-4
num_train_epochs: 3
lr_scheduler_type: cosine
warmup_ratio: 0.05
bf16: true
gradient_checkpointing: true    # 用时间换显存，约省 30%

val_size: 0.05
eval_strategy: steps
eval_steps: 50
save_steps: 100
logging_steps: 5
output_dir: saves/qwen2.5-7b-lora
```

LoRA 的学习率要比全参高一个数量级（全参常用 `1e-5`–`2e-5`，LoRA 用 `1e-4`–`3e-4`）。训练完记得把 adapter 合并（merge）回基座再量化部署，否则推理时要多加载一份。

## DPO/RLHF 的定位

- **RLHF**（reinforcement learning from human feedback）：先训奖励模型，再用 PPO 优化策略。管线重、超参敏感、容易训崩，一般只有大厂做。
- **DPO**（direct preference optimization）：跳过奖励模型，直接拿「偏好对」（同一问题的好答案 / 坏答案）做分类式损失优化。工程上简单得多，**是当前对齐的默认选择**。

一句话记住分工：**SFT 教「怎么答」，DPO 教「更偏好哪种答」**。没有 SFT 打好底子，DPO 基本无效；数据量上 DPO 通常只需要几千到几万条偏好对。

## 训练异常识别：日志看什么

### 灾难性遗忘与过拟合

| 现象 | 识别方法 | 对策 |
| --- | --- | --- |
| 灾难性遗忘（catastrophic forgetting） | 保留 200 条通用问答做对照，微调后掉超过 5 个点 | 降 lr、减 epoch、混入 5%–20% 通用数据、优先 LoRA |
| 过拟合（overfitting） | 训练 loss 掉到 0.5 以下，验证 loss 回升 | 早停、epoch 降到 1–3、增加数据多样性 |
| 措辞依赖 | 同义改写的问题答不出来 | 数据里做同义改写增强 |
| 复读训练样本 | 输出与某条训练数据逐字重合 | 去重，并检查是否把答案长度训成了固定值 |

判断遗忘最快的办法：微调前后各跑一次「200 条通用指令」的通过率。掉点超过 5% 就说明你的数据太窄或学习率太高。

### 六个关键指标

| 指标 | 正常表现 | 异常含义 |
| --- | --- | --- |
| train loss | 平稳下降，最终 0.8–1.5 | 长时间不动：lr 太小、数据格式错、loss 算到了 padding 上 |
| eval loss | 先降后平稳 | 回升即过拟合，回滚到最优 checkpoint |
| grad_norm | 在 0.1–10 之间波动 | 突然到 100 以上：lr 太大或有脏样本 |
| learning rate | 按调度曲线变化 | 一直不变说明调度器没生效 |
| step time / tokens per s | 稳定 | 突然变慢：显存抖动或数据加载成瓶颈 |
| GPU 显存 | 平稳 | 缓慢上涨：有张量没释放 |

**最容易忽略的坑**：SFT 的 loss 必须 mask 掉 prompt 部分，只对 assistant 的 token 计算。忘了 mask，模型会花大量容量去学「复述用户问题」，看起来 loss 很低，实际效果很差。

## 延伸阅读

- [LoRA 论文](https://arxiv.org/abs/2106.09685)：低秩分解的原始推导，公式很短。
- [DPO 论文](https://arxiv.org/abs/2305.18290)：为什么可以不要奖励模型。
- [Hugging Face PEFT 文档](https://huggingface.co/docs/peft)：LoRA 配置项的实际含义。
