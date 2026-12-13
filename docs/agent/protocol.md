---
title: 协议与生态：MCP、A2A 与安全边界
description: MCP 角色、能力与工具权限设计
---

# 协议与生态：MCP、A2A 与安全边界

每接一个工具就改一次 prompt 和代码，是 2024 年之前的写法。MCP（Model Context Protocol）把「工具接入」变成了标准协议：工具作者写一次 server，所有支持 MCP 的客户端都能用。理解它，才能判断哪些该自己写、哪些该用现成的。

## MCP 解决什么问题

没有协议时，N 个模型客户端 × M 个工具 = N×M 份适配代码。MCP 把这件事变成 N+M：工具方实现一个 server，客户端实现一个 client，双方按 JSON-RPC 通信。它解决的是**集成复杂度**，顺带解决了一部分权限与审计问题——因为你终于有一个地方可以统一管控工具暴露面。

它不解决的是：模型选不选得对、工具返回会不会太长、调用值不值。这些还是你自己的工程问题。

## 三个角色

- **Host（宿主）**：用户直接操作的 AI 应用，比如 IDE、桌面客户端、你的 Agent 服务。
- **Client（客户端）**：Host 内部为每个 server 维护一个连接，负责协议握手与消息收发。
- **Server（服务端）**：真正提供能力的一方，可以是本地进程（stdio）也可以是远程服务（HTTP/SSE）。

一个 Host 可以连多个 server，每个 server 只能看到自己那部分能力，这就是天然的隔离边界。

传输方式决定部署形态：本地 stdio 适合读写本机文件、连本地数据库，零网络暴露、启动快，但只能服务本机；远程 HTTP/SSE 适合团队共享，代价是要处理鉴权、多租户和网络抖动。同一个 server 可以两种都支持，别为了「统一」把本地能力搬上公网。

## 三类能力

| 能力 | 谁主动 | 用途 | 例子 |
| --- | --- | --- | --- |
| tools | 模型决定调用 | 执行动作、查询数据 | 查库、发请求、写文件 |
| resources | 客户端/用户选择 | 提供只读上下文 | 文件内容、表结构、日志片段 |
| prompts | 用户显式触发 | 预置提示词模板 | 「总结这个 PR」 |

关键区别在**控制权**：tools 是模型可能自主触发的（风险最高），resources 由客户端读取后注入（可控），prompts 是用户主动选的（最安全）。设计 server 时，能做成 resource 的别做成 tool。

## 一次调用时序

```text
Client                          Server
  |-- initialize (protocolVersion, capabilities) -->|
  |<-- initialize result ---------------------------|
  |-- tools/list ---------------------------------->|
  |<-- [ {name, description, inputSchema}, ... ] ---|
  |-- tools/call {name, arguments} ---------------->|
  |<-- {content: [...], isError: false} ------------|
```

握手时双方交换 capabilities，客户端据此知道该 server 支持 tools 还是 resources；`tools/list` 的结果通常会被缓存，进入模型上下文时还要经过一次筛选（工具多时只注入相关的几个）。

配置文件长这样，Claude Desktop、Cline 等客户端的格式基本一致：

```json
{
  "mcpServers": {
    "knowledge": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "D:\\knowledge"],
      "env": {}
    },
    "wiki-db": {
      "command": "uvx",
      "args": ["mcp-server-postgres", "postgresql://readonly@localhost:5432/wiki"]
    }
  }
}
```

注意第二个用的是只读账号。这是 MCP 配置里最该养成的习惯。

## 与 function calling 的关系

两者不是竞争关系：**function calling 是模型的能力，MCP 是工具的传输方式**。MCP server 暴露的 `tools/list` 结果，最终还是要转换成模型认识的工具 schema 才能调用；模型返回 tool_call 后，客户端再翻译成 `tools/call` 发给 server。写 MCP server 时你只关心协议，不用管是哪家模型。

## A2A 一句话

A2A（Agent2Agent）想把「Agent 之间互相调用」也标准化：一个 Agent 通过 Agent Card 声明自己的能力，别的 Agent 按协议委托任务。目前生态还在早期，跨厂商互调的实际案例远少于 MCP，把它当方向而不是当依赖。

## 安全边界

MCP 让接入变容易，也让「模型拿到不该拿的权限」变得更容易。四条底线：

1. **最小授权**：每个 server 用独立凭据，只给完成任务必需的权限，默认只读。
2. **暴露面收敛**：不要把所有内部 API 都包成 tool，明确列出白名单。
3. **写操作审批**：删除、发送、付款类 tool 一律走人工确认或双人复核，不由模型直接执行。
4. **沙箱隔离**：本地 server 进程跑在容器或受限用户下，限制可访问目录与网络出口。

### 常见坑

- 直接把生产库连接串写进配置：一旦 server 被利用，就是全库泄露。
- 把 100 个工具全暴露：模型选择困难，还白烧 token，应按任务动态挂载。
- 忽略 `isError`：工具失败被当成正常返回，模型基于错误信息继续推理。
- 信任第三方 server：它拿到的是你的上下文和凭据，装之前至少读一遍源码。

延伸阅读：[MCP 官方文档](https://modelcontextprotocol.io/)、[MCP 规范](https://modelcontextprotocol.io/specification)。
