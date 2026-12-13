---
title: "AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation"
titleZh: AutoGen：用多智能体对话搭应用
authors: Wu et al.
venue: arXiv 2023
year: 2023
tags: [多智能体, 框架]
pdf: https://arxiv.org/abs/2308.08155
code: https://github.com/microsoft/autogen
status: 已读
rating: 4
---

# AutoGen：用多智能体对话搭应用

> AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation · Wu et al. · arXiv 2023 · [原文](https://arxiv.org/abs/2308.08155)

## 一句话结论

把"能对话的智能体"当成可组合的积木，用消息驱动编排，人和工具都能作为一个参与者进入对话——这是 AutoGen 对 Agent 工程化最实在的贡献。

## 为什么值得读

- 它把"多智能体"从概念落到了**可运行、可组合**的框架层，第一次把 `AssistantAgent` / `UserProxyAgent` 这种角色抽象讲清楚
- 人参与（human-in-the-loop）不是外挂，而是编排里的一等公民
- 它给的是一种**编程范式**：用对话协议描述协作，而不是用 if-else 写死流程

## 摘要（中英对照）

::: en
**Abstract（节选）.** AutoGen is an open-source framework that allows developers to build LLM applications via multiple agents that can converse with each other to accomplish tasks. AutoGen agents are customizable, conversable, and can operate in various modes that employ combinations of LLMs, human inputs, and tools. Using AutoGen, developers can also flexibly define agent interaction behaviors. Both natural language and computer code can be used to program flexible conversation patterns for different applications. AutoGen serves as a generic infrastructure to benchmark large language model (LLM) performance and drive a new generation of programming frameworks based on multi-agent conversation.
:::

::: zh
**摘要（节选）。** AutoGen 是一个开源框架，让开发者通过多个能够相互对话的智能体来构建大模型应用。AutoGen 的智能体可定制、可对话，并能以多种模式运行，组合使用大模型、人类输入与工具。开发者还可以灵活定义智能体之间的交互行为：既可以用自然语言，也可以用代码来编排面向不同应用的对话模式。AutoGen 既是评测大模型性能的通用基础设施，也推动了以多智能体对话为基础的新一代编程框架。
:::

## 方法与关键设计

**1. 可对话智能体（Conversable Agent）**
每个 Agent 都实现统一的 `send` / `receive` / `generate_reply` 接口。差异只在"谁来生成回复"：可以是大模型、人类、工具函数，甚至一段规则。

**2. 两种典型角色**

| 角色 | 作用 | 特点 |
| --- | --- | --- |
| AssistantAgent | 写方案、写代码 | 由 LLM 驱动，不执行代码 |
| UserProxyAgent | 执行代码、代表人 | 可执行、可请求人工确认 |
| GroupChatManager | 决定下一个发言者 | 按规则或让模型选择 |

**3. 对话即编排**
两个 Agent 互相对话就能完成"提需求 → 写代码 → 执行 → 报错 → 修"的闭环，不需要显式状态机。GroupChat 把多个 Agent 放进一个共享会话，由 manager 决定发言顺序。

**4. 代码执行**
`UserProxyAgent` 可在本地或 Docker 中执行代码，把执行结果作为消息回填。这就是"能干活"的关键：模型不只是说，还能跑。

**5. 人参与环**
`human_input_mode` 控制何时向人要确认，适合高风险操作（删文件、发邮件、下单）。

## 实验结果

论文以数学解题、代码生成、检索问答、决策等场景做案例研究，重点不在刷榜，而在展示：**多 Agent 对话 + 代码执行**能在少量提示下完成过去需要专门流水线的任务。论文同时报告了不同配置下的成本与效果权衡（具体数值随模型版本变化较大，建议以原文与后续版本为准）。

## 我的笔记

- **最值得抄的是接口设计**：统一 `send/receive`，让"人、模型、工具"能互换位置
- GroupChat 的自由度是双刃剑：发言顺序不可控时，容易跑题、烧 token
- 生产环境建议收窄：固定 2~3 个角色 + 明确的终止条件，比开放式群聊稳
- 代码执行一定要沙箱，别用宿主机权限跑模型写的代码
- 如果只是"一个模型 + 几个工具"，别上多智能体，单 Agent 更便宜也更可控

## 延伸阅读

- [ReAct](/papers/react)：单 Agent 的推理-行动循环
- [MetaGPT](/papers/metagpt)：用 SOP 约束多智能体协作
- AutoGen 官方文档：<https://microsoft.github.io/autogen/>

## BibTeX

```bibtex
@article{wu2023autogen,
  title   = {AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation},
  author  = {Wu, Qingyun and Bansal, Gagan and Zhang, Jieyu and Wu, Yiran and Li, Beibin and Zhu, Erkang and Jiang, Li and Zhang, Xiaoyun and Zhang, Shaokun and Liu, Jiale and Awadallah, Ahmed and White, Ryen W. and Burger, Doug and Wang, Chi},
  journal = {arXiv preprint arXiv:2308.08155},
  year    = {2023}
}
```
