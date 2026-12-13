---
title: "MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework"
titleZh: MetaGPT：用 SOP 约束多智能体协作
authors: Hong et al.
venue: ICLR 2024
year: 2024
tags: [多智能体, SOP]
pdf: https://arxiv.org/abs/2308.00352
code: https://github.com/geekan/MetaGPT
status: 已读
rating: 3
---

# MetaGPT：用 SOP 约束多智能体协作

> MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework · Hong et al. · ICLR 2024 · [原文](https://arxiv.org/abs/2308.00352)

## 一句话结论

把软件公司的标准作业流程（SOP）编码进多智能体：产品经理出需求文档、架构师出设计、工程师写代码、测试写用例——用**中间产物**约束协作，减少"各说各话"。

## 为什么值得读

- 它回答了一个真问题：多智能体为什么经常越聊越乱？因为缺**结构化的中间产物**
- "角色 + 产物 + 流程"这套设计，比自由群聊更接近真实工程
- 对做工业软件、做交付的人来说，SOP 的思路可以直接迁移

## 摘要（中英对照）

::: en
**Abstract（节选）.** ... we introduce MetaGPT, an innovative meta-programming framework incorporating efficient human workflows into LLM-based multi-agent collaborations. MetaGPT encodes Standardized Operating Procedures (SOPs) into prompt sequences for more streamlined workflows, thus allowing agents with human-like domain expertise to verify intermediate results and reduce errors. MetaGPT utilizes an assembly line paradigm to assign diverse roles to various agents, efficiently breaking down complex tasks into subtasks involving many agents working together. ... On collaborative software engineering benchmarks, MetaGPT generates more coherent solutions than previous chat-based multi-agent systems.
:::

::: zh
**摘要（节选）。** ……我们提出 MetaGPT，一个把高效的人类工作流引入大模型多智能体协作的元编程框架。MetaGPT 将标准作业流程（SOP）编码为提示词序列，使流程更顺畅，并让具备类人领域专长的智能体去校验中间结果、减少错误。它采用流水线范式，为不同智能体分配不同角色，从而高效地把复杂任务拆成多个智能体协作的子任务。……在协作式软件工程基准上，MetaGPT 生成的方案比此前基于聊天式的多智能体系统更连贯。
:::

## 方法与关键设计

**1. 角色 = 职责 + 产物格式**
每个角色（产品经理、架构师、项目经理、工程师、QA）都有固定的输出模板。产物不是自由文本，而是结构化文档。

**2. 流水线（assembly line）**
上游产物作为下游输入，形成"需求 → 设计 → 任务拆解 → 代码 → 测试"的链条。任务分解用结构化格式（文件、类、函数级别），而不是"你去写个登录页"。

**3. 共享消息池 + 订阅机制**
Agent 按角色订阅自己关心的消息，避免所有人被所有消息淹没。这是它比"无脑群聊"更工程化的地方。

**4. 可执行反馈**
代码写完会尝试运行，报错回填给工程师角色，形成"写-跑-修"的局部闭环。

## 实验结果

在协作式软件生成基准（如 SoftwareDev）与代码生成基准（HumanEval、MBPP）上，MetaGPT 报告的通过率明显高于此前的聊天式多智能体方案；论文同时给出消融实验，说明**结构化产物与角色分工**是收益的主要来源。具体数字随基座模型与版本变化较大，引用时请核对原文与仓库最新结果。

## 我的笔记

- **核心不是"多"，是"有产物"**：只要中间产物结构化，单 Agent 串行也能得到类似收益
- SOP 编码得好不好，直接决定效果；这活儿更像"流程设计"而不是"提示词调优"
- 成本不低：一条完整流水线要跑很多轮，token 消耗是单 Agent 的数倍
- 对工业场景的启发：把"需求评审 → 方案 → 编程 → 调试 → 文档"做成角色与模板，比让模型自由发挥可靠
- 局限：真实项目的需求是模糊的，SOP 太硬会僵化；适合需求相对明确的交付型任务

## 延伸阅读

- [AutoGen](/papers/autogen)：另一种多智能体编排思路
- [Reflexion](/papers/reflexion)：让单个 Agent 从失败中学习
- MetaGPT 仓库：<https://github.com/geekan/MetaGPT>

## BibTeX

```bibtex
@inproceedings{hong2024metagpt,
  title     = {MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework},
  author    = {Hong, Sirui and Zhuge, Mingchen and Chen, Jonathan and Zheng, Xiawu and Cheng, Yuheng and Zhang, Ceyao and Wang, Jinlin and Wang, Zili and Yau, Steven Ka Shing and Lin, Zijuan and Zhou, Liyang and Ran, Chenyu and Xiao, Lingfeng and Wu, Chenglin and Schmidhuber, J{\"u}rgen},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2024}
}
```
