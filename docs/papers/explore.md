---
title: 去哪儿挑论文
description: 从追新到倒推经典，一份能长期用的论文入口清单
---

# 去哪儿挑论文

本站只精读了 10 篇，但你要读的远不止 10 篇。这一页不替你选，只告诉你**去哪选、怎么选、怎么判断值不值得读**。

## 三条路径，按目的选

| 你的目的 | 走哪条路 | 主要站点 |
| --- | --- | --- |
| 追最新进展 | 按日期刷预印本 | arXiv、HF Papers、alphaXiv |
| 搞懂某个方向 | 从综述倒推经典 | Semantic Scholar、Connected Papers、Annual Reviews |
| 解决具体任务 | 按任务找 SOTA 与方法 | Papers with Code、各榜单纯碱 |

三条路不要混着走。想"系统入门"却天天刷 arXiv，结果只会是收藏夹爆炸。

## 站点清单

### 预印本与每日更新

| 站点 | 用途 | 说明 |
| --- | --- | --- |
| [arXiv cs.CL](https://arxiv.org/list/cs.CL/recent) | 计算语言学最新 | 每天几百篇，只看标题 |
| [arXiv cs.LG](https://arxiv.org/list/cs.LG/recent) | 机器学习最新 | 同上 |
| [arXiv eess.SY](https://arxiv.org/list/eess.SY/recent) | 系统与控制 | 工业控制方向在这 |
| [Hugging Face Papers](https://huggingface.co/papers) | 每日热门论文 | 有人投票，筛掉大部分水文 |
| [alphaXiv](https://www.alphaxiv.org/) | 论文页面直接讨论 | 看别人的质疑很有价值 |
| [OpenReview](https://openreview.net/) | ICLR / NeurIPS 投稿与评审 | 能看到审稿意见，学怎么批判 |

### 找经典与关系

| 站点 | 用途 |
| --- | --- |
| [Semantic Scholar](https://www.semanticscholar.org/) | 引用数、TLDR、相关论文，免费 |
| [Connected Papers](https://www.connectedpapers.com/) | 输入一篇，画出它的"学术家族" |
| [ResearchRabbit](https://www.researchrabbit.ai/) | 订阅作者/方向，自动推新论文 |
| [Litmaps](https://www.litmaps.com/) | 时间线视角看领域演化 |
| [Elicit](https://elicit.com/) | 用自然语言问"有哪些论文做了 X" |

### 按任务找方法

| 站点 | 用途 |
| --- | --- |
| [Papers with Code](https://paperswithcode.com/) | 数据集 + 排行榜 + 代码，找基线最快 |
| [Papers with Code SOTA](https://paperswithcode.com/sota) | 看某任务当前最好结果 |
| [SWE-bench](https://www.swebench.com/) | 代码修复能力 |
| [LMArena](https://lmarena.ai/) | 模型偏好对比 |

### 正式出版与中文

| 站点 | 用途 |
| --- | --- |
| [ACL Anthology](https://aclanthology.org/) | NLP 顶会全文，免费 |
| [CVF Open Access](https://openaccess.thecvf.com/) | CVPR / ICCV / ECCV 全文 |
| [PMLR](https://proceedings.mlr.press/) | ICML / AISTATS 全文 |
| [NeurIPS Proceedings](https://papers.nips.cc/) | NeurIPS 全文 |
| [IEEE Xplore](https://ieeexplore.ieee.org/) | 工业、电力、控制类期刊 |
| [中国知网](https://www.cnki.net/) | 中文硕博论文，综述入门好用 |
| [机器之心](https://www.jiqizhixin.com/) / [量子位](https://www.qbitai.com/) | 中文解读，看结论不看标题 |

## 顶会日历（按月份）

| 月份 | 会议 | 方向 |
| --- | --- | --- |
| 2 月 | AAAI | 通用 AI |
| 4–5 月 | ICLR | 表征学习、LLM |
| 6 月 | CVPR | 计算机视觉 |
| 7 月 | ICML | 机器学习 |
| 7–8 月 | ACL / IJCAI | NLP / 通用 AI |
| 9–10 月 | ICCV / CoRL | 视觉 / 机器人学习 |
| 11 月 | EMNLP | NLP 应用 |
| 12 月 | NeurIPS | 综合，规模最大 |
| 5 月 | ICRA | 机器人（工业方向重点） |
| 10–11 月 | IECON / ICEMS | 工业电子、电机 |

投稿截止通常在会议前 5–7 个月，追新的话关注 OpenReview 的投稿列表比等论文集快半年。

## 值不值得读：30 秒判断清单

拿到一篇论文，先问这五个问题：

1. **它解决的是我关心的问题吗？** 不是"这个方向火不火"
2. **基线是什么？** 没有强基线，涨点不可信
3. **数据集是公开的吗？** 私有数据的结果无法复现
4. **有代码吗？** 没有代码，方法细节通常藏着坑
5. **作者有没有讲局限？** 通篇只讲好处的，谨慎

五条里中三条以上，再进"三遍法"精读。

## 我接下来想读的 15 篇

按主题分，链接都是 arXiv，自己挑感兴趣的：

**推理与规划**

- Chain-of-Thought Prompting — [2201.11903](https://arxiv.org/abs/2201.11903)
- Tree of Thoughts — [2305.10601](https://arxiv.org/abs/2305.10601)
- Self-Refine — [2303.17651](https://arxiv.org/abs/2303.17651)
- Voyager（具身智能体的终身学习）— [2305.16291](https://arxiv.org/abs/2305.16291)

**记忆与工具**

- MemGPT（操作系统式记忆）— [2310.08560](https://arxiv.org/abs/2310.08560)
- ToolLLM（大规模工具调用）— [2307.16789](https://arxiv.org/abs/2307.16789)
- Generative Agents（小镇实验）— [2304.03442](https://arxiv.org/abs/2304.03442)

**训练与效率**

- LoRA — [2106.09685](https://arxiv.org/abs/2106.09685)
- DPO — [2305.18290](https://arxiv.org/abs/2305.18290)
- Chinchilla（算力最优配比）— [2203.15556](https://arxiv.org/abs/2203.15556)
- FlashAttention — [2205.14135](https://arxiv.org/abs/2205.14135)
- Mamba（状态空间模型）— [2312.00752](https://arxiv.org/abs/2312.00752)

**检索与评测**

- RAG 综述 — [2312.10997](https://arxiv.org/abs/2312.10997)
- GraphRAG — [2404.16130](https://arxiv.org/abs/2404.16130)
- SWE-bench — [2310.06770](https://arxiv.org/abs/2310.06770)

读完哪篇想让我拆，去 [打赏与鸣谢](/about/donate) 留言，我按本站模板写精读页。

## 工业方向怎么找

工业论文和 AI 论文的生态不太一样：

- **期刊为主**：IEEE Transactions on Industrial Electronics / Industrial Informatics / Power Electronics，会议反而次要
- **中文源**：《电力系统自动化》《中国电机工程学报》《电工技术学报》，知网能下
- **综述先行**：故障诊断、剩余寿命预测这类题目，先读一篇 2020 年后的综述，比乱翻十篇强
- **关键词**：fault diagnosis、predictive maintenance、remaining useful life、anomaly detection、digital twin

## 常见坑

- 只看 arXiv 最新，不看经典，重复造轮子
- 把"引用高"当"质量高"，老论文引用高可能只是早
- 下载一堆 PDF 不读，用 Zotero 建了 500 条文献却一篇没精读
- 不看附录，实验细节和超参常藏在附录里
- 用中文二手解读代替原文，结论容易变形

> 建议：每周只挑 1~2 篇真正精读，其余只读摘要。读透一篇，胜过收藏一百篇。
