---
title: Agent 的概念与架构
description: 五环结构、状态机视角与终止条件
---

# Agent 的概念与架构

把 Agent 拆开看，它就是一个带状态、有工具、会自己决定下一步的 while 循环。这篇讲清五个环节、单轮与多轮的区别、怎么用状态机描述它，以及终止条件怎么写才不会跑到天荒地老。

## 五个环节

感知（perception）、规划（planning）、记忆（memory）、工具（tool）、执行（execution）。工程上它们对应五块代码，而不是五个模型：

| 环节 | 代码里是什么 | 常见实现 |
| --- | --- | --- |
| 感知 | 把用户输入、文件、网页、工具结果整理成文本 | 解析器、抓取器、格式转换 |
| 规划 | 让模型输出「下一步做什么」 | 提示词、结构化输出 |
| 记忆 | 保存历史与外部知识 | 消息数组、向量库、文件 |
| 工具 | 可被调用的函数集合 | 函数 + JSON Schema |
| 执行 | 真正跑函数、写状态 | 你的 Python 代码 |

关键认知：**这五环里只有「规划」由模型完成，其余四环都是普通工程**。多数项目失败不是模型不行，是另外四环太糙。

```mermaid
flowchart TD
  o["观察 Observation"] --> l["大模型 LLM"]
  l --> p["规划 / 决策"]
  p --> a["行动 Action"]
  a --> e["环境 / 工具"]
  e --> o
  l <--> m[("记忆 Memory")]
  l -->|"最终答案"| f["输出 / 执行"]
```

## 单轮与多轮循环

单轮（single-turn）是一问一答，模型没有机会自己再问一次；多轮循环（agentic loop）是模型输出动作、环境返回观测、模型再决策，直到满足终止条件。

区别不只是「多调几次」，而是**错误可以自我修正**：单轮里第一句错就错了；循环里模型能看到工具报错，下一轮换个参数重试。代价是延迟和成本按步数线性上涨，且步数在拿到结果前不可预测。

## 用状态机描述 Agent

形式化一点，Agent 是五元组：状态（state）、动作空间（action space）、观测（observation）、转移（transition）、终止条件（termination）。写成循环只有四行：

```text
loop:
  a = policy(s)        # 模型根据状态选动作
  o = env.step(a)      # 工具执行，返回观测
  s = update(s, a, o)  # 状态更新
until done(s)
```

这个视角的好处是把「Agent 调试」变成「状态转移调试」：出问题先定位是哪一步的状态不对，而不是笼统地说模型犯傻。线上排查时，你能打出 `s` 的完整快照，基本就赢了一半。

## ReAct 循环

ReAct（Reasoning + Acting）是最经典的实现：每一步先写思考（Thought），再给动作（Action），拿到观测（Observation）后继续。它把「想」和「做」交替放进同一个上下文，模型可以边做边纠错。

```text
messages = [system_prompt, user_task]
for step in range(MAX_STEPS):
    out = llm(messages)                 # 输出 Thought + Action
    if out.is_final_answer:
        return out.answer
    obs = execute(out.action)           # Observation
    messages.append(out.raw)
    messages.append(f"Observation: {truncate(obs, 2000)}")
```

三个工程细节：Thought 必须落盘，否则出错无法复盘；Observation 必须截断，否则第 6 步上下文就爆；Action 必须是结构化字段，靠正则解析自然语言是自找麻烦。

## 终止条件

只靠「模型说完成了」是最危险的终止条件，它几乎永远会说完成了。至少要叠加三层：

| 条件 | 写法 | 失效场景 |
| --- | --- | --- |
| 最大步数 | `steps < 15` | 步数够但方向错，烧完预算才停 |
| 预算上限 | `cost < 0.5` 元 | 单步很贵时仍可能超支 |
| 成功判定 | 跑校验函数 / 查断言 | 判定写松了会假成功 |
| 显式结束信号 | 模型输出 `finish` 字段 | 模型忘了输出，空转 |
| 无进展检测 | 连续 N 步状态无变化 | 阈值太敏感会误杀 |

实践建议：最大步数、预算、无进展检测三件套必配；成功判定能写校验函数就别让模型自己声明。终止时要区分「成功结束」「预算耗尽」「跑偏中止」，三种情况的产品表现完全不同。

还要设计兜底输出：预算耗尽时不要直接抛错，而是返回「已完成的部分 + 卡在哪一步 + 建议下一步」，用户至少能接着手动做完。这是 Agent 和脚本在体验上最大的差别。

## 30 行骨架

不依赖任何框架，`llm` 换成你的 SDK 调用即可：

```python
import json

def run_agent(task, tools, llm, max_steps=10):
    msgs = [{"role": "user", "content": task}]
    last = None
    for step in range(max_steps):
        reply = llm(msgs, tools=tools)
        msgs.append({"role": "assistant", "content": reply.get("content", ""),
                     "tool_calls": reply.get("tool_calls")})
        if not reply.get("tool_calls"):
            return {"status": "done", "answer": reply.get("content")}
        for call in reply["tool_calls"]:
            name, args = call["name"], json.loads(call["arguments"])
            try:
                obs = tools[name]["fn"](**args)
            except Exception as e:
                obs = f"ERROR: {type(e).__name__}: {e}"
            msgs.append({"role": "tool", "tool_call_id": call["id"],
                         "content": str(obs)[:2000]})
        snapshot = json.dumps(msgs[-2:], ensure_ascii=False)
        if snapshot == last:
            return {"status": "aborted", "reason": "no progress"}
        last = snapshot
    return {"status": "aborted", "reason": "max steps"}
```

### 常见坑

- 把 `max_steps` 设成 50 图个保险：真跑满时账单和延迟都不可接受，先设 10，按实际分布再加。
- 工具异常直接抛出：整个 Agent 崩掉。正确做法是把异常变成一条观测喂回去，让模型自己换参数。
- 只存最终答案不存中间步骤：线上出问题时完全瞎，连复现都做不到。
- 用自然语言判断成功：「你完成了吗」得到的永远是「完成了」，要写断言或校验脚本。

延伸阅读：[ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629)。
