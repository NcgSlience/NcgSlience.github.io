---
title: "ReAct: Synergizing Reasoning and Acting in Language Models"
titleZh: ReAct：让语言模型在推理与行动之间协同
authors: Shunyu Yao et al.
venue: ICLR 2023
year: 2023
tags: [Agent, 推理, 提示工程, 工具调用]
pdf: https://arxiv.org/abs/2210.03629
code: https://github.com/ysymyth/ReAct
status: 已读
rating: 5
---
# ReAct：让语言模型在推理与行动之间协同

> ReAct: Synergizing Reasoning and Acting in Language Models · Shunyu Yao et al. · ICLR 2023 · [原文](https://arxiv.org/abs/2210.03629)

## 一句话结论

把「想一步」与「做一步」交错成一条轨迹，用外部观察校正推理，少量示例即可在问答与决策任务上减少幻觉、提升成功率。

## 为什么值得读

- 它定义了今天 tool-use Agent 的最小骨架：Thought → Action → Observation 循环，后续几乎所有 Agent 框架都能追溯到这三行。
- 它把思维链（chain-of-thought, CoT）的结构性缺陷讲清楚了：推理链不与外部世界对齐时，错误会沿链条传播；一次 observation 就是一次「接地」（grounding）。
- 实验设计干净：Standard / CoT / CoT-SC / Act / ReAct 五条基线由同一批示例裁剪而来，消融实验可以直接复用到自己的评测里。
- 失败模式有人工标注（Table 2），比只看总分更能指导工程决策。

## 摘要（中英对照）

::: en
**Abstract.** While large language models (LLMs) have demonstrated impressive capabilities across tasks in language understanding and interactive decision making, their abilities for reasoning (e.g. chain-of-thought prompting) and acting (e.g. action plan generation) have primarily been studied as separate topics. In this paper, we explore the use of LLMs to generate both reasoning traces and task-specific actions in an interleaved manner, allowing for greater synergy between the two: reasoning traces help the model induce, track, and update action plans as well as handle exceptions, while actions allow it to interface with external sources, such as knowledge bases or environments, to gather additional information. We apply our approach, named ReAct, to a diverse set of language and decision making tasks and demonstrate its effectiveness over state-of-the-art baselines, as well as improved human interpretability and trustworthiness over methods without reasoning or acting components. Concretely, on question answering (HotpotQA) and fact verification (Fever), ReAct overcomes issues of hallucination and error propagation prevalent in chain-of-thought reasoning by interacting with a simple Wikipedia API, and generates human-like task-solving trajectories that are more interpretable than baselines without reasoning traces. On two interactive decision making benchmarks (ALFWorld and WebShop), ReAct outperforms imitation and reinforcement learning methods by an absolute success rate of 34% and 10% respectively, while being prompted with only one or two in-context examples. Project site with code: https://react-lm.github.io.
:::

::: zh
**摘要。** 尽管大型语言模型（LLMs）在语言理解与交互式决策等任务上展现出令人印象深刻的能力，但其推理能力（如思维链提示，chain-of-thought prompting）与行动能力（如动作计划生成，action plan generation）此前主要被作为两个独立课题研究。本文探索让 LLM 以交错（interleaved）方式同时生成推理轨迹与任务特定动作，使二者产生更强的协同：推理轨迹帮助模型归纳、跟踪并更新行动计划，并处理异常情况；动作则让模型能够对接知识库或环境等外部来源，以收集额外信息。我们将这一方法命名为 ReAct，并将其应用于多种语言与决策任务，证明它优于当前最优基线，且相比缺少推理或行动组件的方法具有更好的人类可解释性与可信度。具体而言，在问答（HotpotQA）与事实核查（Fever）任务上，ReAct 通过一个简单的 Wikipedia API 进行交互，克服了思维链推理中普遍存在的幻觉与错误传播问题，并生成比无推理轨迹基线更可解释、更接近人类的任务求解轨迹。在两个交互式决策基准（ALFWorld 与 WebShop）上，ReAct 仅用一两个上下文示例提示，成功率就分别比模仿学习与强化学习方法绝对高出 34% 和 10%。项目主页与代码：https://react-lm.github.io。
:::

## 方法与关键设计

1. **扩展动作空间。** 令 `Â = A ∪ L`，其中 `L` 是语言空间。thought（`â_t ∈ L`）不改变环境、不产生 observation，只把上下文更新为 `c_{t+1} = (c_t, â_t)`；真正的 action 才从环境换回 `o_t`。
2. **交错轨迹（稠密 thought）。** 知识型任务几乎每步 action 前都想一句，格式固定：
   ```
   Thought 1: I need to search Colorado orogeny, find the eastern sector.
   Action 1: search[Colorado orogeny]
   Observation 1: The Colorado orogeny was an episode of mountain building...
   Thought 2: It did not mention the eastern sector, so I need to look up it.
   Action 2: lookup[eastern sector]
   ...
   Action N: finish[Answer]
   ```
3. **稀疏 thought。** ALFWorld / WebShop 的动作步数很长，thought 只在关键位置出现、由模型自行决定何时插入；这是与「每步都想」并列的第二种 prompt 策略。
4. **推理与行动互备。** ReAct → CoT-SC：ReAct 在 7 步（FEVER 为 5 步）内没给出答案就回退到 CoT-SC；CoT-SC → ReAct：多数票不足 `n/2` 时回退到检索。两者分别擅长「外部事实」与「推理结构」。
5. **可微调。** 用 3000 条答对的 ReAct 轨迹做 bootstrap，微调 PaLM-8B/62B，让模型把「何时该检索」内化进参数。

## 实验结果

PaLM-540B、few-shot prompting（论文 Table 1）：

| 方法 | HotpotQA (EM) | FEVER (Acc) |
| --- | --- | --- |
| Standard | 28.7 | 57.1 |
| CoT | 29.4 | 56.3 |
| CoT-SC | 33.4 | 60.4 |
| Act | 25.7 | 58.9 |
| ReAct | 27.4 | 60.9 |
| CoT-SC → ReAct | 34.2 | 64.6 |
| ReAct → CoT-SC | 35.1 | 62.0 |

- ALFWorld（134 个任务）：ReAct best-of-6 成功率 **71%**，Act 为 45%，BUTLER 为 37%（绝对提升 34 个点）；ReAct 平均也有 57%。
- WebShop：ReAct 得分 66.6 / 成功率 40.0，IL 为 59.9 / 29.1，IL+RL 为 62.4 / 28.7；人类为 82.1 / 59.6。
- 幻觉分析：CoT 的失败案例中 56% 属于幻觉，ReAct 为 0%；成功案例的假阳性率 CoT 14% vs ReAct 6%。
- 微调后：PaLM-8B + ReAct 超过所有 PaLM-62B 的 prompting 结果，PaLM-62B + ReAct 超过所有 540B 的 prompting 结果。

## 我的笔记

- **可借鉴**：observation 要当成一等公民写进 prompt——明确区分「模型内部知识」与「工具返回证据」，比笼统要求「请检索」有效得多。
- **可借鉴**：论文的失败分类就是今天的 checklist：搜索无信息（占错误案例的 23%）、重复循环、过早 finish。工程上分别对应查询改写、步数上限与去重。
- **局限**：ReAct 在 HotpotQA 的 EM 反而低于 CoT（27.4 vs 29.4），结构化轨迹牺牲了推理自由度；它依赖 540B 级模型的指令跟随能力，小模型 few-shot 时是四种方法里最差的。
- **局限**：Wikipedia API 只有 search / lookup / finish，本质是精确匹配，与现代 dense retriever 不可直接比较。
- **复现第一步**：用 6 条 HotpotQA 示例加一个本地 Wikipedia stub，先跑 20 条轨迹，只统计「是否在 7 步内 finish」与「检索命中率」，不急着看 EM。

## 延伸阅读

1. [ReAct 项目页与代码](https://react-lm.github.io)
2. Reflexion（Shinn et al., 2023）：在 ReAct 轨迹之后加一层语言化自我反思。
3. Toolformer（Schick et al., 2023）：把「何时调用 API」学进模型参数，而不是写在 prompt 里。

## BibTeX

```bibtex
@inproceedings{yao2023react,
  title     = {ReAct: Synergizing Reasoning and Acting in Language Models},
  author    = {Yao, Shunyu and Zhao, Jeffrey and Yu, Dian and Du, Nan and Shafran, Izhak and Narasimhan, Karthik and Cao, Yuan},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2023}
}
```
