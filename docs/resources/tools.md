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

## 工具链搭一套最小环境

目标：一台干净的 Windows 10/11，从零到"能跑 GPU 训练、能提交代码、能起容器"。按顺序装，每步验证过了再进下一步。

| 顺序 | 装什么 | 验证命令 | 预期输出 |
| --- | --- | --- | --- |
| 1 | NVIDIA 显卡驱动（官网装，不必单独装 CUDA Toolkit） | `nvidia-smi` | 出现驱动版本和 `CUDA Version: 12.x`，下方有显卡型号与显存 |
| 2 | Python 3.11 + uv（装时勾选加入 PATH） | `python --version` / `uv --version` | `Python 3.11.x`；uv 打印版本号 |
| 3 | 建虚拟环境，别装在系统 Python 里 | `uv venv .venv` | 生成 `.venv` 目录并提示激活命令 |
| 4 | PyTorch（CUDA 版，按官网命令选 cu124） | `uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cu124` | 结尾 `Installed N packages`，无 ERROR |
| 5 | 验证 GPU 可用 | `python -c "import torch;print(torch.__version__,torch.cuda.is_available())"` | 形如 `2.5.1+cu124 True`，`True` 是关键 |
| 6 | VS Code 与本页插件 | `code --install-extension ms-python.python` | `Extension 'ms-python.python' was successfully installed.` |
| 7 | Git | `git --version`，再 `git config --global user.name "你的名字"` | `git version 2.4x.x.windows.1`；第二条无输出即成功 |
| 8 | Docker Desktop（WSL2 后端，安装时勾选） | `docker run --rm hello-world` | `Hello from Docker!` 一段欢迎语 |

VS Code 插件只装这几个就够：Python、Pylance、Jupyter、Ruff、Docker、GitLens、Remote - WSL。装完把 `python.defaultInterpreterPath` 指向 `.venv\Scripts\python.exe`，否则终端里跑得通、编辑器里还报找不到包。

两个常见卡点：`torch.cuda.is_available()` 返回 `False`，九成是 index-url 漏了装成 CPU 版，或驱动太旧；`nvidia-smi` 里的 CUDA Version 是驱动支持的上限，不是你装的版本，不需要再单独装 Toolkit。

## 工控软件装机的坑

- **版本兼容**：博途的项目文件向下不完全兼容，新版本工程用旧版本打不开；WinCC 与博途版本号必须配套。装之前先问清现场用的版本，别默认装最新。
- **系统版本**：博途 V16 及更早对 Win11 支持差，STEP 7 Micro/WIN SMART 依赖老旧环境。查官网兼容列表，别在主力机上硬试。
- **授权**：西门子走 Automation License Manager，授权与网卡/硬盘绑定，换机器要重新申请。学校授权或试用版足够学习用；破解补丁常被杀毒软件当木马删掉，反而更费时间。
- **虚拟机**：工控软件建议单独虚拟机，装完立刻打快照。虚拟机默认拿不到真实网卡，与 PLC 联调要走桥接模式；USB 转串口和编程电缆要在虚拟机设置里显式挂载。
- **杀毒误杀**：安装包里的注册组件和老 VB6 运行库最容易被拦，装前把安装目录加白名单，装完再恢复防护；实时扫描会明显拖慢编译，调试时可临时关闭。
- **路径与权限**：安装路径别带空格和中文，用管理员身份安装；装完先跑一次官方示例，确认不是环境问题再去怀疑硬件。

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
