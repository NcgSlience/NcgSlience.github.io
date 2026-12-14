---
title: 推理与部署：显存、量化与上线清单
description: 显存估算、量化取舍、vLLM/Ollama/llama.cpp 与监控
---

# 推理与部署：显存、量化与上线清单

部署阶段只有三个问题需要回答：模型放得下吗、延迟能否接受、出问题怎么回滚。这一页从显存公式出发，给出量化取舍、推理栈选型和一份可直接打勾的上线清单。

## 先算显存，再选硬件

总显存 ≈ 权重 + KV cache + 运行时开销（CUDA 上下文、激活、碎片，留 1–3 GB）。

$$\text{权重} = P \times b \qquad \text{KV} = 2 \times n_{layers} \times d_{model} \times S \times B \times b$$

$P$ 参数量、$b$ 每参数字节（fp16=2、int8=1、int4=0.5）、$S$ 序列长度、$B$ 并发数。

| 模型 | fp16 权重 | int8 权重 | int4 权重 | 每 token KV（fp16） |
| --- | --- | --- | --- | --- |
| 7B | 14 GB | 7 GB | 3.5 GB | 约 0.5 MB |
| 14B | 28 GB | 14 GB | 7 GB | 约 1 MB |
| 70B | 140 GB | 70 GB | 35 GB | 约 2.6 MB |

算一个实例：7B、fp16、8k 上下文、8 并发 → 14 + 0.5 MB × 8192 × 8 ≈ 14 + 32 = 46 GB，24 GB 卡放不下。同样的 7B 换 int4 → 3.5 + 8（KV 不量化）≈ 12 GB，单卡 24 GB 轻松。**结论：长上下文和高并发首先吃的是 KV cache，不是权重**，所以压 KV（量化 KV、减小 max-model-len、限制并发）往往比压权重更有效。

![不同精度下模型权重占用的显存](/figures/vram.svg)

*图：只算权重时，7B / 14B / 70B 在 fp16、int8、int4 下的显存占用。真实部署还要加上 KV cache 和运行时开销，见下面的算例。*

## 量化：精度换显存的账

| 方案 | 有效位宽 | 精度损失 | 速度 | 适用 |
| --- | --- | --- | --- | --- |
| INT8（bitsandbytes） | 8 | 很小，困惑度通常 <1% | 提升有限 | 快速省显存，在线量化，不用校准 |
| GPTQ | 4 | 1%–3% | decode 约 1.5–2.5 倍 | GPU 批量推理，需校准集 |
| AWQ | 4 | 通常小于 GPTQ | 同量级 | GPU 4-bit 首选，对激活敏感层保护更好 |
| GGUF（Q4_K_M 等） | 4–6 混合 | 小 | CPU 可用，GPU 混合卸载 | 单机、CPU、边缘设备 |

两条容易误解的地方：

- **量化主要省显存和显存带宽**。decode 阶段是 memory-bound，所以 4-bit 能实打实加速；prefill 是 compute-bound，提速有限甚至不变。
- **量化后必须重测任务指标**。困惑度只涨 1%，在你的结构化抽取任务上可能掉 10 个点，尤其是数字、日期、代码。

## 三个推理栈的定位

| 方案 | 定位 | 强项 | 弱项 |
| --- | --- | --- | --- |
| vLLM | GPU 服务端 | PagedAttention + continuous batching，高并发吞吐；OpenAI 兼容 API | 只支持 GPU，部署较重 |
| Ollama | 本机开发、单机演示 | 一条命令拉模型跑起来，自带服务与模型管理 | 并发调度弱，不适合高并发生产 |
| llama.cpp | 极致移植与边缘 | CPU / Apple Silicon / 低配机器可跑，GGUF 生态，可完全离线 | 大规模 GPU 并发不如 vLLM |

两个关键机制值得知道名字：**PagedAttention** 把 KV cache 切成固定大小的块按需分配，像操作系统的虚拟内存分页，消除预分配造成的碎片，显存利用率能从 20%–40% 提到 90% 以上；**continuous batching** 是请求级调度，新请求不必等当前整批结束就插入，短请求不会被长请求拖住。

## 吞吐与延迟由什么决定

| 指标 | 含义 | 主要决定因素 |
| --- | --- | --- |
| TTFT（time to first token） | 首 token 延迟 | prompt 长度（prefill 计算量）、模型大小、排队时间 |
| TPOT（time per output token） | 每输出 token 耗时 | 模型大小、显存带宽、量化位宽、batch size |
| 单请求速度 | 约 $1000/\text{TPOT}$ token/s | 同上 |
| 总吞吐 | 并发数 × 单请求速度 | KV cache 容量、调度策略、batch 上限 |

**decode 的天花板是显存带宽**：每次生成一个 token 都要把全部权重读一遍，所以 4090（约 1 TB/s）和 A100 80G（约 2 TB/s）的差距接近线性。想提高吞吐，优先加并发和加显存，而不是换更快的 CPU。

## 最小调用示例

```bash
# 启动 vLLM 的 OpenAI 兼容服务（Windows / Linux 同一条命令，路径分隔符不用管）
python -m vllm.entrypoints.openai.api_server --model Qwen/Qwen2.5-7B-Instruct --max-model-len 8192 --gpu-memory-utilization 0.90 --port 8000
```

```python
# pip install openai
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:8000/v1", api_key="EMPTY")  # 本地服务 key 随便填
resp = client.chat.completions.create(
    model="Qwen/Qwen2.5-7B-Instruct",
    messages=[{"role": "user", "content": "用一句话解释 PagedAttention"}],
    temperature=0.2,
    max_tokens=128,
)
print(resp.choices[0].message.content)
print(resp.usage)   # prompt_tokens / completion_tokens，用来核算成本
```

```bash
# Windows 上必须写 curl.exe：PowerShell 里 curl 是 Invoke-WebRequest 的别名
# 单行写法在 cmd 和 PowerShell 里都能直接粘贴执行
curl.exe -s http://127.0.0.1:8000/v1/chat/completions -H "Content-Type: application/json" -d "{\"model\":\"Qwen/Qwen2.5-7B-Instruct\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":32}"
```

## 上线前 checklist

### 监控指标

| 指标 | 看什么 | 经验阈值 |
| --- | --- | --- |
| TTFT P95 | 交互体验 | 交互式 < 1 s；批处理可放宽到 5 s |
| TPOT | 生成流畅度 | < 50 ms（约 20 token/s 以上） |
| 总 tokens/s | 吞吐基线 | 与压测基线比，掉 20% 要查 |
| 并发 / 排队时长 | 容量是否打满 | 排队时间突增即超容量 |
| GPU 显存 | 是否会 OOM | < 90%，留余量给峰值 |
| GPU 利用率 | 是否已打满 | 持续 95% 以上说明到顶 |
| 超时率 / 错误率 | 稳定性 | < 0.5% |

### 打勾清单

- 显存按「权重 + KV × 并发 + 2 GB」核算过，`--gpu-memory-utilization` 留 10% 余量
- `max-model-len` 按业务需要设，不要直接设成模型上限
- 用目标并发压测过，TTFT / TPOT 达标且曲线平坦
- 有超时（如 60 s）、重试（指数退避）和熔断
- 有降级路径：换小模型、关闭 rerank、返回排队提示
- 日志脱敏，记录 request id、token 数、各段耗时
- 版本可回滚：模型 hash、推理框架版本、量化方式都写进发布记录
- 健康检查 + 显存/延迟告警接入监控
- 成本核算到「每千 token 多少钱」
- 离线批量任务与在线服务分开部署，别互相抢显存

## 常见坑

- **拿 Ollama 直接上生产高并发**：它是开发工具，不是服务端调度器。
- **只测单请求延迟**：单请求 30 token/s 看着很好，10 并发时可能掉到 5。
- **max-model-len 设成 128k**：KV 预分配直接吃掉全部显存，并发掉到 1。
- **报性能数字不写条件**：不说 batch、prompt 长度、量化方式的 tokens/s 没有比较意义。
- **经验值**：SLO 先定在「TTFT P95 < 1 s、TPOT < 50 ms」，不达标时优先降 prompt 长度和开量化，最后才换卡。

延伸阅读：[vLLM 官方文档](https://docs.vllm.ai/)（PagedAttention 与部署参数）、[llama.cpp 仓库](https://github.com/ggml-org/llama.cpp)（GGUF 量化档位与 CPU 推理实况）。
