---
title: 工具调用（Function Calling）与工具设计
description: 全流程、schema 设计与错误处理
---

# 工具调用（Function Calling）与工具设计

模型本身只能输出文字，是工具调用（tool use）让它能真的查库、发请求、写文件。多数 Agent 不好用，根因不在模型，而在工具描述含糊、返回臃肿、失败没有兜底。这篇按「一次往返」把链路拆开讲。

## 一次调用的完整往返

所有厂商的流程本质相同：你在请求里带工具定义（schema），模型不执行任何东西，只是返回一个「我想调用这个函数、参数是这些」的结构；由你的代码执行，再把结果以特殊角色回填，模型才继续。四步：

1. 定义 schema：函数名、描述、参数结构。
2. 模型返回 `tool_calls`：名字 + JSON 字符串参数 + 调用 id。
3. 本地执行：解析参数、校验、调真实函数。
4. 回填结果：以 `role: "tool"` 和对应 `tool_call_id` 追加，再次请求。

工具定义示例，可以直接改成你自己的：

```json
[
  {
    "type": "function",
    "function": {
      "name": "search_orders",
      "description": "按邮箱或订单号查订单，返回最近 5 条。用户问订单状态、物流、退款进度时调用；问商品详情不要调用。",
      "parameters": {
        "type": "object",
        "properties": {
          "keyword": {
            "type": "string",
            "description": "用户邮箱，或 12 位订单号，例如 A1B2C3D4E5F6"
          },
          "status": {
            "type": "string",
            "enum": ["paid", "shipped", "refunded", "all"],
            "description": "按状态过滤，默认 all"
          }
        },
        "required": ["keyword"],
        "additionalProperties": false
      }
    }
  }
]
```

一次往返的报文，注意第 2 步的 `arguments` 是**字符串**，不是对象：

```json
{
  "role": "assistant",
  "content": null,
  "tool_calls": [
    {
      "id": "call_01",
      "type": "function",
      "function": {
        "name": "search_orders",
        "arguments": "{\"keyword\":\"a@b.com\",\"status\":\"shipped\"}"
      }
    }
  ]
}
```

回填时保持 id 对应，顺序错了会报 400：

```json
{
  "role": "tool",
  "tool_call_id": "call_01",
  "content": "{\"orders\":[{\"id\":\"A1B2C3D4E5F6\",\"status\":\"shipped\",\"carrier\":\"SF\",\"eta\":\"2026-12-15\"}]}"
}
```

## Schema 设计要点

- **描述写「什么时候用、什么时候不用」**，不是复述函数名。模型选错工具，九成是描述里缺了边界。
- **枚举优先**。状态、类型、操作这类有限取值，用 `enum` 把可选空间收窄，比在描述里列举可靠。
- **必填最小化**。能推断的参数就别必填；`required` 越长，模型编参数的概率越高。
- **参数粒度对齐「一次调用」**。`query_order(keyword)` 比 `query(sql)` 好一百倍：后者等于把数据库权限给了模型。
- 布尔参数要慎用。`dry_run: true` 这种默认值写错一次就是生产事故。

还有一条容易忽略：工具的返回值是写给模型看的，不是给人看的。同一个查询，回 `{"status":"shipped","eta":"2026-12-15"}` 就够了，不必回整条数据库记录。字段名用稳定的短英文名，值保持类型一致，别一次是字符串、一次是数字——模型对类型漂移很敏感。

## 错误处理与重试

三类错误要区别对待：**超时**（可重试，退避 1s/2s/4s，最多 2 次）、**参数非法**（不重试，把校验错误原文回填，让模型自己改）、**结果为空**（不是错误，但必须明确告知「无结果」，否则模型会编）。

```python
def run_tool(call, user_ctx):
    args = json.loads(call.arguments)
    err = validate(args, SCHEMAS[call.name])
    if err:
        return f"INVALID_ARGS: {err}"
    try:
        r = TOOLS[call.name](**args, ctx=user_ctx)
    except TimeoutError:
        return "TIMEOUT: 查询超 10s，请换更窄的条件重试，不要重复相同调用"
    return truncate(json.dumps(r, ensure_ascii=False), 2000)
```

错误信息里带上「下一步怎么办」的提示，比只回 `ERROR 500` 有用得多。

## 并行调用与幂等

模型一轮可能返回多个 `tool_calls`（比如同时查订单和物流）。并行执行能把延迟从串行之和降到最大值，前提是**这些工具互不依赖**。凡是写操作，一律要求幂等（idempotent）：带客户端生成的 `request_id`，服务端去重，避免模型重试导致重复下单、重复发信。

## 工具太多时的检索式选择

工具超过 20 个后，模型选错的概率明显上升。做法是把工具也当成检索对象：先用一句嵌入（embedding）或关键词，从工具库召回 top-5 相关工具，只把这 5 个 schema 放进请求。工具库本身存成「名称 + 描述 + 参数摘要 + 示例问法」，按业务域分租户。

### 常见坑

| 坑 | 表现 | 修法 |
| --- | --- | --- |
| 描述含糊 | 在三个相似工具间反复试 | 描述里写清适用与不适用场景 |
| 返回超长 | 一次回 5 万字 HTML / 全量日志 | 服务端截断，只回摘要字段 + 分页游标 |
| 无鉴权 | 工具用服务账号全权限跑 | 透传用户身份，工具内部再校验一次 |
| 大文件塞回上下文 | 把整份 PDF 文本回填 | 落盘，只回传路径 + 前 500 字摘要 |
| 参数不校验 | 负数页码、越界 limit | 执行前统一 schema 校验 |

延伸阅读：[OpenAI Function Calling 指南](https://platform.openai.com/docs/guides/function-calling)。
