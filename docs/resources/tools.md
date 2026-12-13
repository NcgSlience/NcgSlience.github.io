---
title: 软件与工具
description: 工控软件、AI 工具链、调试工具，一份不踩坑的清单
---

# 软件与工具

工具选错，时间全花在折腾环境上。这份清单按"干什么活"分类，标了免费/收费和上手难度。

## 工业软件

| 工具 | 用途 | 授权 | 上手 |
| --- | --- | --- | --- |
| TIA Portal（博途） | 西门子 S7-1200/1500 编程、组态 | 收费，有试用 | 中 |
| CODESYS | 跨品牌 IEC 61131-3 编程 | 免费（部分功能收费） | 中 |
| STEP 7 / Micro/WIN SMART | 老 S7-300 / S7-200 | 收费 | 中 |
| WinCC / 组态王 / 力控 | SCADA 组态 | 收费，组态王有学习版 | 中 |
| EPLAN Electric P8 | 电气原理图设计 | 收费 | 高 |
| AutoCAD Electrical | 电气图 | 收费 | 中 |
| MATLAB / Simulink | 控制算法仿真、电机建模 | 收费（学校常有授权） | 中 |
| CCS（Code Composer Studio） | TI DSP 开发 | 免费 | 中 |
| Quartus / Vivado | FPGA 开发 | 免费版够用 | 高 |

## 调试与排错

| 工具 | 用途 | 备注 |
| --- | --- | --- |
| Modbus Poll / QModMaster | Modbus 读写测试 | Windows，免费试用 |
| 串口助手（如 SSCOM） | 串口收发 | 简单可靠 |
| Wireshark | 以太网抓包 | 过滤 `modbus`、`profinet` |
| UaExpert | OPC UA 客户端 | 免费，官方推荐 |
| 网络测试仪 | 网线通断、线序 | 现场必备 |
| 万用表 / 钳形表 | 电压、电流 | 安全第一 |

## AI 工具链

| 工具 | 用途 | 备注 |
| --- | --- | --- |
| Python + conda/uv | 环境管理 | uv 更快 |
| PyTorch | 训练与推理 | 先装 CUDA 版 |
| Hugging Face Transformers | 模型加载与微调 | 生态最全 |
| PEFT / TRL | LoRA、SFT、DPO | 微调三件套 |
| vLLM | 高吞吐推理服务 | 需要 GPU |
| Ollama / LM Studio | 本地跑模型 | 上手最快 |
| llama.cpp | CPU/端侧推理 | GGUF 量化 |
| LangChain / LangGraph | Agent 编排 | 图编排更可控 |
| AutoGen / CrewAI | 多智能体 | 先读文档再选 |
| Chroma / Qdrant | 向量库 | 小项目 Chroma 够用 |
| Label Studio | 数据标注 | 自建标注集 |
| Dify / n8n | 低代码编排 | 快速验证流程 |

## 建站与写作

| 工具 | 用途 |
| --- | --- |
| VS Code | 写代码、写 Markdown |
| Obsidian | 本地知识库，双链 |
| VitePress | 本站使用的静态站点框架 |
| Git + GitHub | 版本管理与部署 |

## 环境建议

- **Windows 上做 AI**：装 WSL2 + Ubuntu，CUDA 在 WSL 里可用，坑比原生 Windows 少
- **显存**：7B 模型 fp16 约需 14GB，int4 约 4~6GB；微调 LoRA 还要加优化器状态
- **工控软件**：博途、WinCC 对系统版本挑剔，建议单独一台机器或虚拟机，别和日常环境混
- **杀毒软件**：工控软件常被误杀，装之前先加白名单

## 我实际在用的组合

```
写代码    VS Code + uv + PyTorch
跑模型    Ollama（本地试）→ vLLM（要吞吐）
做 Agent  LangGraph（可控）+ 原生 function calling
画图      draw.io / Excalidraw
记笔记    Markdown + VitePress（就是本站）
工控      TIA Portal + Modbus Poll + Wireshark
```

> 工具不是越多越好。同一类留一个，用熟，比装十个强。
