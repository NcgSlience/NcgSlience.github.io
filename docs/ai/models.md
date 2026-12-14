---
title: 模型对比与榜单
description: 看权威榜单选模型，再花一小时用自己的题验证
---

# 模型对比与榜单

"哪个模型最强"这个问题没有稳定答案：榜单每周在变，你的任务却只有一种。靠谱的做法是**先用权威榜单缩小范围，再用自己的题做最终判断**。

这一页给两样东西：一份可以长期收藏的榜单清单，一套一小时能跑完的自测流程。

## 先说结论

- **综合能力**看 LMArena 和 Artificial Analysis，前者是真人盲测偏好，后者是速度、价格、质量的横评
- **写代码**看 SWE-bench（真实仓库修 bug）和 Aider 的 Polyglot 榜（多语言改写）
- **调工具**看 Berkeley Function Calling Leaderboard，Agent 项目尤其要看
- **中文**看 SuperCLUE，但只作参考，它的题库和你的业务差别很大
- **私有化/端侧**看 Hugging Face 的开源榜和 llama.cpp 社区实测，别看厂商发布会

## 权威榜单清单

| 站点 | 测什么 | 什么时候看 | 注意 |
| --- | --- | --- | --- |
| [LMArena](https://lmarena.ai/) | 真人盲测两两对比，Elo 分 | 想知道"大家觉得谁好用" | 偏好 ≠ 正确率，长回答有优势 |
| [Artificial Analysis](https://artificialanalysis.ai/) | 质量、速度、价格三维对比 | 选型第一站，看性价比 | 质量分是它的自有评测集 |
| [OpenRouter Rankings](https://openrouter.ai/rankings) | 真实 API 调用量排名 | 想知道"大家在用什么" | 反映的是开发者选择，不是能力 |
| [SWE-bench](https://www.swebench.com/) | 真实 GitHub issue 修复率 | 评估写代码、改仓库 | 有 contamination 争议，看新版 Verified |
| [Aider Leaderboards](https://aider.chat/docs/leaderboards/) | 多语言代码改写、编辑格式遵循 | 评估"能不能听话地改文件" | 任务偏编辑，不是从零写 |
| [Berkeley Function Calling](https://gorilla.cs.berkeley.edu/leaderboard.html) | 工具调用准确率、并行调用 | 做 Agent / MCP 必看 | 关注多轮、并行两项 |
| [LiveCodeBench](https://livecodebench.github.io/) | 用新题防刷榜的代码评测 | 判断代码能力是否真进步 | 题库按时间滚动更新 |
| [HF Open LLM Leaderboard](https://huggingface.co/spaces/open-llm-leaderboard/open_llm_leaderboard) | 开源模型综合分 | 选可私有化部署的模型 | 分数高不等于好微调 |
| [HELM](https://crfm.stanford.edu/helm/) | 多维度标准化评测 | 做学术对比、写报告 | 更新慢，胜在方法透明 |
| [SuperCLUE](https://www.superclueai.com/) | 中文能力综合榜 | 中文场景初筛 | 题库固定，容易过拟合 |
| [Papers with Code SOTA](https://paperswithcode.com/sota) | 各数据集历史 SOTA | 查某个具体任务的上限 | 很多条目已不再更新 |

> 榜单是地图，不是终点。任何榜单都只能回答"在它的题上谁强"。

## 榜单怎么读才不被带偏

1. **看置信区间，不看小数点**。Elo 差 10 分基本在噪声内，差 50 分才值得换模型。
2. **看版本号**。同一家模型的 `-preview`、`-latest`、日期版本能力可能差一档，选型要锁具体快照。
3. **看成本一起看**。质量高 5%、价格贵 10 倍，大多数业务不划算。
4. **看是否针对榜单优化**。题库公开、更新慢的榜（MMLU、GSM8K）参考价值在下降。
5. **看失败案例**。榜单只给平均分，你的业务往往死在某个具体短板上（长文档、表格、方言、工具参数）。

## 选型决策树

```mermaid
flowchart TD
  q{"私有化部署？"}
  q -->|要| o["开源权重<br/>Llama / Qwen / DeepSeek"]
  q -->|不要| a["用 API"]
  o --> o1["显存够吗？<br/>7B~14B 单卡，70B 多卡或量化"]
  a --> t1["写代码<br/>SWE-bench / Aider"]
  a --> t2["工具调用<br/>BFCL / 长上下文"]
  a --> t3["中文文档<br/>SuperCLUE + 自建测试"]
  a --> t4["成本敏感<br/>Artificial Analysis"]
```

## 一小时自建对比（强烈建议做一次）

**第 1 步：从业务里抽 20 道题**，覆盖你真实会遇到的情况：

| 类型 | 数量 | 例子 |
| --- | --- | --- |
| 常见问题 | 8 | 工单里最高频的 8 类 |
| 边界情况 | 4 | 空输入、超长输入、带表格 |
| 需要拒答 | 3 | 问它不知道的内部信息 |
| 需要工具 | 3 | 查库存、算参数 |
| 格式要求 | 2 | 必须输出 JSON |

**第 2 步：写评分标准**。别用"感觉好不好"，用可勾选的项：正确性（0/1）、格式合规（0/1）、是否编造（0/1）、延迟（秒）、token 数。

**第 3 步：跑一遍**，两个模型各跑一次，记录在同一张表里：

```python
import json, time
from openai import OpenAI

client = OpenAI(base_url="https://api.example.com/v1", api_key="...")
cases = [{"id": 1, "prompt": "...", "must_json": True}]
rows = []

for m in ["model-a", "model-b"]:
    for c in cases:
        t0 = time.time()
        r = client.chat.completions.create(
            model=m,
            messages=[{"role": "user", "content": c["prompt"]}],
            temperature=0,
        )
        rows.append({
            "model": m, "case": c["id"],
            "latency": round(time.time() - t0, 2),
            "tokens": r.usage.total_tokens,
            "output": r.choices[0].message.content,
        })

json.dump(rows, open("eval.json", "w"), ensure_ascii=False, indent=2)
```

**第 4 步：算钱**。单价按每百万 token 计：

$$\text{单次成本} = \frac{\text{输入 token}}{10^6}\times P_{in} + \frac{\text{输出 token}}{10^6}\times P_{out}$$

再乘日均调用量，就是月成本。很多"更强"的模型在这步就被淘汰了。

## 成本与延迟的现实约束

- **首 token 延迟（TTFT）** 决定用户等多久，**输出速度（tokens/s）** 决定回答多快写完
- 长上下文不是免费的：32k 上下文的成本可能是 4k 的 8 倍
- 缓存（prompt caching）能把重复系统提示的成本降一个数量级
- 小模型分流：80% 简单请求走小模型，20% 难的走大模型，成本常能降一半

## 常见坑

- 只看总分，不看自己任务那一列
- 用 `latest` 标签跑评测，两周后模型悄悄换了，结论失效
- 拿公开题库当验收集，模型"背过答案"
- 忽略流式输出：非流式的体感延迟完全不同
- 只测一次：温度、网络、负载都会让结果波动，至少跑 3 轮取中位数

## 延伸

- [工业 AI](/ai/industrial)：模型进车间要考虑的额外约束
- [推理与部署](/ai/deploy)：自建推理的成本账
- [Agent 评测与安全](/agent/eval)：工具调用怎么评
