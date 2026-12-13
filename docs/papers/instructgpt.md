---
title: "Training language models to follow instructions with human feedback"
titleZh: 用人类反馈训练语言模型遵循指令
authors: Ouyang et al.
venue: NeurIPS 2022
year: 2022
tags: [RLHF, 指令微调, 对齐]
pdf: https://arxiv.org/abs/2203.02155
code: ""
status: 已读
rating: 5
---
# 用人类反馈训练语言模型遵循指令

> Training language models to follow instructions with human feedback · Ouyang et al. · NeurIPS 2022 · [原文](https://arxiv.org/abs/2203.02155)

## 一句话结论
用 1.3 万示范、3.3 万偏好数据和 PPO 把 GPT-3 对齐到指令，1.3B 版本比 175B 原版更受偏好。

## 为什么值得读
- **它是 RLHF 的工程蓝图。** SFT → RM → PPO 三阶段、KL 惩罚、PPO-ptx，这套流程后来成了 ChatGPT 类模型的标准做法。
- **它给出了"对齐能换参数"的硬证据。** 1.3B InstructGPT 的输出比 175B GPT-3 更受偏好，产品选型不必只盯参数量。
- **它把 alignment tax 和标注员偏差摆上台面。** 对齐会让 SQuAD、DROP 等任务掉点，而偏好也只是一小群英文标注员的偏好；这两个问题今天仍在。

## 摘要（中英对照）
::: en
**Abstract.** Making language models bigger does not inherently make them better at following a user's intent. For example, large language models can generate outputs that are untruthful, toxic, or simply not helpful to the user. In other words, these models are not aligned with their users. In this paper, we show an avenue for aligning language models with user intent on a wide range of tasks by fine-tuning with human feedback. Starting with a set of labeler-written prompts and prompts submitted through the OpenAI API, we collect a dataset of labeler demonstrations of the desired model behavior, which we use to fine-tune GPT-3 using supervised learning. We then collect a dataset of rankings of model outputs, which we use to further fine-tune this supervised model using reinforcement learning from human feedback. We call the resulting models InstructGPT. In human evaluations on our prompt distribution, outputs from the 1.3B parameter InstructGPT model are preferred to outputs from the 175B GPT-3, despite having 100x fewer parameters. Moreover, InstructGPT models show improvements in truthfulness and reductions in toxic output generation while having minimal performance regressions on public NLP datasets. Even though InstructGPT still makes simple mistakes, our results show that fine-tuning with human feedback is a promising direction for aligning language models with human intent.
:::
::: zh
**摘要。** 把语言模型做大，并不必然让它更善于遵循用户意图。例如，大语言模型可能生成不真实、有毒或对用户毫无帮助的输出。换言之，这些模型并未与用户对齐（aligned）。本文展示了一条途径：通过人类反馈微调，使语言模型在广泛任务上与用户意图对齐。我们从标注员撰写的提示词和通过 OpenAI API 提交的提示词出发，收集标注员对期望模型行为的示范数据集，并用监督学习微调 GPT-3。接着，我们收集模型输出的排序数据集，用基于人类反馈的强化学习（RLHF）进一步微调该监督模型。我们把得到的模型称为 InstructGPT。在针对我们提示词分布的人类评估中，1.3B 参数的 InstructGPT 输出比 175B 的 GPT-3 输出更受偏好，尽管参数量少了 100 倍。此外，InstructGPT 模型在真实性上有所提升、有毒输出有所减少，同时在公开 NLP 数据集上仅有极小的性能回退。尽管 InstructGPT 仍会犯简单错误，结果表明，用人类反馈微调是让语言模型与人类意图对齐的一条有前景的路径。
:::

## 方法与关键设计
1. **SFT。** 13k 条标注员示范（API 提示加自写提示），微调 GPT-3 共 16 个 epoch，dropout 0.2；验证损失 1 个 epoch 后就过拟合，但人类偏好仍在提升。
2. **RM。** 33k 条带排序的提示，每条有 K=4–9 个输出供标注员排序；奖励模型用 6B 而非 175B（后者训练不稳定），损失为 $-\log\sigma\big(r(x,y_w)-r(x,y_l)\big)$。
3. **PPO。** 31k 条无标注提示，以 RM 打分为奖励，并加相对 SFT 模型的 per-token KL 惩罚 $\beta\log\big(\pi^{RL}_\phi(y|x)/\pi^{SFT}(y|x)\big)$，防止策略钻奖励模型的空子。
4. **PPO-ptx。** 把预训练梯度按系数 γ 混入 PPO 目标，抵消公开数据集上的回退；论文中的 InstructGPT 默认指 PPO-ptx。

## 实验结果
| 指标 | 结果 |
| --- | --- |
| 1.3B InstructGPT vs 175B GPT-3 | 人类更偏好前者（参数少 100 倍） |
| 175B InstructGPT vs 175B GPT-3 | 偏好率 85±3% |
| 175B InstructGPT vs few-shot GPT-3 | 偏好率 71±4% |
| 闭域任务幻觉率 | 21%，GPT-3 为 41% |
| 毒性（要求尊重语气） | 约减少 25% |
| 公开数据集 | SQuAD、DROP、HellaSwag、WMT15 法→英有回退，PPO-ptx 明显缓解 |

TruthfulQA 上，InstructGPT 给出既真实又有用回答的频率约为 GPT-3 的两倍；这也是论文强调的 helpful 与 honest 目标的直接体现。

## 我的笔记
- **对齐数据买的是行为分布，不是知识。** 13k 示范加 33k 比较就能改变 175B 模型，杠杆在"挑什么行为"；事实性知识仍来自预训练。
- **奖励模型不必同规模。** 6B RM 足够，175B RM 反而难训；这在大模型对齐里很省钱，但也意味着 RM 的表达能力就是偏好上限。
- **对齐税是真实的。** 抽取式阅读理解掉点，是因为 RLHF 把"对话式回答"的偏好写进了策略；PPO-ptx 用预训练梯度拉回来，后来成了标配。
- **局限在标注员。** 约 40 人、96% 英文、训练时以有用性优先，偏好带着特定群体的价值观；换语言、换文化未必迁移。
- **复现先做什么。** 用 1B 级开源模型加公开偏好数据跑通三阶段，先盯 RM 验证准确率与 KL 曲线，再谈 175B；RM 过优化时偏好分会涨而真实质量会跌。

## 延伸阅读
1. [Deep Reinforcement Learning from Human Preferences](https://arxiv.org/abs/1706.03741) — RLHF 的方法源头。
2. [Learning to Summarize from Human Feedback](https://arxiv.org/abs/2009.01325) — 把 RLHF 用于摘要，InstructGPT 的直接前身。
3. [Training a Helpful and Harmless Assistant with RLHF](https://arxiv.org/abs/2204.05862) — Anthropic 的平行实践与偏好数据。

## BibTeX
```bibtex
@inproceedings{ouyang2022training,
  title     = {Training Language Models to Follow Instructions with Human Feedback},
  author    = {Ouyang, Long and Wu, Jeff and Jiang, Xu and Almeida, Diogo and Wainwright, Carroll L. and Mishkin, Pamela and Zhang, Chong and Agarwal, Sandhini and Slama, Katarina and Ray, Alex and others},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS)},
  volume    = {35},
  pages     = {27730--27744},
  year      = {2022}
}
```
