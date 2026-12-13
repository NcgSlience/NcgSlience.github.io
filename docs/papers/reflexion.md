---
title: "Reflexion: Language Agents with Verbal Reinforcement Learning"
titleZh: Reflexion：用语言化强化学习让智能体从失败中学习
authors: Noah Shinn et al.
venue: NeurIPS 2023
year: 2023
tags: [Agent, 自我反思, 情景记忆, 强化学习]
pdf: https://arxiv.org/abs/2303.11366
code: https://github.com/noahshinn024/reflexion
status: 已读
rating: 4
---
# Reflexion：用语言化强化学习让智能体从失败中学习

> Reflexion: Language Agents with Verbal Reinforcement Learning · Noah Shinn et al. · NeurIPS 2023 · [原文](https://arxiv.org/abs/2303.11366)

## 一句话结论

冻结权重，把失败写成反思存记忆；下次带上它，ReAct 智能体在 ALFWorld 和 HumanEval 上明显提升。

## 为什么值得读

- 它给出「语言化强化学习」的完整三角色抽象：Actor 生成、Evaluator 打分、Self-Reflection 写教训，今天的 Agent 记忆模块基本沿用这套分工。
- 它证明测试时学习可以只靠记忆 + 重试完成，零微调成本，对做产品的人比 RL 友好得多。
- HumanEval 91% pass@1 是「自生成单测 + 反思」的经典结果，且全程不碰隐藏测试。
- 反面教材同样清楚：评估信号不可靠时（MBPP 假阳性率 16.3%）性能会倒退，这提醒我们反思的上限由评估器决定。

## 摘要（中英对照）

::: en
**Abstract.** Large language models (LLMs) have been increasingly used to interact with external environments (e.g., games, compilers, APIs) as goal-driven agents. However, it remains challenging for these language agents to quickly and efficiently learn from trial-and-error as traditional reinforcement learning methods require extensive training samples and expensive model fine-tuning. We propose Reflexion, a novel framework to reinforce language agents not by updating weights, but instead through linguistic feedback. Concretely, Reflexion agents verbally reflect on task feedback signals, then maintain their own reflective text in an episodic memory buffer to induce better decision-making in subsequent trials. Reflexion is flexible enough to incorporate various types (scalar values or free-form language) and sources (external or internally simulated) of feedback signals, and obtains significant improvements over a baseline agent across diverse tasks (sequential decision-making, coding, language reasoning). For example, Reflexion achieves a 91% pass@1 accuracy on the HumanEval coding benchmark, surpassing the previous state-of-the-art GPT-4 that achieves 80%. We also conduct ablation and analysis studies using different feedback signals, feedback incorporation methods, and agent types, and provide insights into how they affect performance.
:::

::: zh
**摘要。** 大型语言模型（LLMs）正越来越多地被用作目标驱动的智能体，与外部环境（如游戏、编译器、API）交互。然而，这些语言智能体仍难以快速、高效地从试错中学习，因为传统强化学习方法需要大量训练样本和昂贵的模型微调。我们提出 Reflexion，一种不通过更新权重、而是通过语言反馈来强化语言智能体的新框架。具体而言，Reflexion 智能体对任务反馈信号进行语言化反思，然后把自己的反思文本保存在情景记忆缓冲区（episodic memory buffer）中，以在后续尝试中引导更好的决策。Reflexion 足够灵活，可以容纳不同类型（标量值或自由文本）和不同来源（外部或内部模拟）的反馈信号，并在多种任务（序列决策、编程、语言推理）上相较基线智能体取得显著提升。例如，Reflexion 在 HumanEval 编程基准上达到 91% 的 pass@1 准确率，超过此前达到 80% 的最先进 GPT-4。我们还使用不同的反馈信号、反馈整合方式和智能体类型进行了消融与分析，并就它们如何影响性能给出了洞见。
:::

## 方法与关键设计

1. **三个角色，各管一段。** Actor `M_a` 生成文本与动作（可用 CoT 或 ReAct 作 backbone）；Evaluator `M_e` 给轨迹打分；Self-Reflection `M_sr` 把分数与轨迹转成一段「下次该改什么」的语言经验。
2. **评估器可插拔。** 推理任务用精确匹配（exact match, EM）给二元信号；ALFWorld 用启发式（同一动作同一响应重复超过 3 轮，或步数超过 30）；编程任务用模型自写的单元测试（最多 6 条，且须构造出合法 AST）。
3. **只记教训，不记全轨迹。** 短期记忆是当前轨迹，长期记忆是历次反思文本，容量 `Ω` 通常取 1–3 条，既压上下文又逼模型写高信息量的总结。
4. **策略 = 参数 + 记忆。** 形式化地写 `θ = {M_a, mem}`，权重冻结，更新只发生在 `mem ← mem ∪ {sr_t}`，因此「强化」发生在上下文里而不是梯度里。
5. **主循环（论文 Algorithm 1 的简化）：**
   ```
   mem ← []
   for t in range(max_trials):
       τ_t ← Actor(x, mem)          # 生成轨迹
       r_t ← Evaluator(τ_t)          # 成功 / 失败
       if r_t == success: break
       sr_t ← SelfReflection(τ_t, r_t, mem)
       mem.append(sr_t); mem ← 最近 Ω 条
   ```

## 实验结果

| 任务 | 强基线 | Reflexion | 说明 |
| --- | --- | --- | --- |
| ALFWorld（134 题） | ReAct | 130/134（约 97%） | 12 轮内绝对提升 22 个点 |
| HumanEval（Python） | GPT-4 单次 80.1 | **91.0** | pass@1，自生成单测 |
| HumanEval（Rust） | GPT-4 60.0 | 68.0 | MultiPL-E 翻译 |
| MBPP（Python） | GPT-4 80.1 | 77.1 | 反而下降 |
| MBPP（Rust） | GPT-4 70.9 | 75.4 | — |
| Leetcode Hard（Python） | GPT-4 7.5 | 15.0 | 新基准，40 题 |

- HotpotQA：摘要口径相对基线提升约 20%；在 CoT（给定金标上下文）设置下提升 14%，其中「反思」比「只加情景记忆」再多 8 个绝对点。
- ALFWorld 上 ReAct-only 的幻觉率收敛在 22%，12 轮内没有恢复迹象；Reflexion 几乎消除了「以为自己拿到了物品」这类错误。
- 消融（HumanEval Rust）：去掉单测生成降到 52%（低于 60% 基线），去掉自我反思则停在 60%，两者缺一不可。

## 我的笔记

- **可借鉴**：Evaluator 与 Actor 解耦，评估信号可以按任务替换（EM、启发式、单测、LLM judge）——这正是今天 verifier / reward model 设计的雏形。
- **可借鉴**：记忆只存「教训」而非完整日志，`Ω = 1–3` 说明少量高质量反思优于大量原始轨迹，对上下文预算紧张的产品很实用。
- **局限**：强依赖可靠评估信号。MBPP Python 的测试假阳性率高达 16.3%（HumanEval 仅 1.4%），导致 77.1 低于 80.1——评估器噪声会直接变成策略退化。
- **局限**：每题多次重试，推理成本随尝试次数线性增长；且没有成功保证，可能收敛到局部最优。
- **复现第一步**：在 ALFWorld 上复用 ReAct 的 few-shot，加上「同动作同响应 3 次或步数超 30 就触发反思」的启发式，记忆只留 3 条，先画 12 轮的累计解决率曲线。

## 延伸阅读

1. [Reflexion 官方代码](https://github.com/noahshinn024/reflexion)
2. Self-Refine（Madaan et al., 2023）：单轮生成内的自我反馈与改写，可看作 Reflexion 的退化版本。
3. Voyager（Wang et al., 2023）：把反思沉淀为可复用「技能库」，是长期记忆的另一条路线。

## BibTeX

```bibtex
@inproceedings{shinn2023reflexion,
  title     = {Reflexion: Language Agents with Verbal Reinforcement Learning},
  author    = {Shinn, Noah and Cassano, Federico and Berman, Edward and Gopinath, Ashwin and Narasimhan, Karthik and Yao, Shunyu},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS)},
  year      = {2023}
}
```
