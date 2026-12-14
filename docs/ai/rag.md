---
title: RAG：让模型回答你自己文档里的内容
description: 检索增强的完整链路、切分参数、评估与常见坑
---

# RAG：让模型回答你自己文档里的内容

检索增强生成（retrieval-augmented generation, RAG）想解决的问题很具体：模型没见过你的私有文档，训练数据还有截止日期。它的做法是每次提问先去你的文档里找依据，把依据拼进上下文再让模型回答。这一页给出完整链路、可直接套用的参数，以及会让效果崩掉的几个坑。

## 为什么用 RAG，而不是微调

RAG 不是唯一选项。三者的分工决定了你该选哪个：

| 方案 | 能解决 | 解决不了 |
| --- | --- | --- |
| 直接问模型 | 通用知识 | 你的私有文档、上月更新的规范 |
| 微调（见 [微调与对齐](./finetune)） | 风格、固定格式、领域语感 | 事实的实时更新、精确引用 |
| RAG | 知识时效、私有数据、可溯源 | 模型本身的推理能力上限 |

RAG 的隐性价值是**可溯源**：每条结论都能指到原文某一段。工业、医疗、法务场景里，没有引用的答案没人敢用。

```mermaid
flowchart TD
  a["文档 / 网页 / 手册"] --> b["解析 → 切分 chunk → embedding"]
  b --> c[("向量库")]
  c --> d["混合检索：向量 + BM25"]
  q["用户问题"] --> d
  d --> e["重排 rerank"]
  e --> f["拼接上下文与指令"]
  f --> g["大模型生成"]
  g --> h["回答 + 引用"]
  classDef off fill:#ecfeff,stroke:#0891b2,color:#164e63;
  classDef on fill:#eef2ff,stroke:#4f46e5,color:#1e1b4b;
  class a,b,c off;
  class d,e,f,g,h,q on;
```

### 八个步骤

| 步骤 | 做什么 | 常用选择 | 做坏的后果 |
| --- | --- | --- | --- |
| 解析 | 把 PDF/Word/HTML 转成文本并保留结构 | pypdf、unstructured、markitdown | 表格错行、段落顺序乱 |
| 切分 | 切成 300–800 字的块 | 先按标题层级切，再按长度切 | 块太大混主题，太小丢上下文 |
| 向量化 | 文本转成向量（embedding） | bge-m3、gte、text-embedding-3 | 查询和文档不在同一语义空间 |
| 入库 | 存入向量库并建索引 | Chroma、Qdrant、Milvus、pgvector | 数据量上来后检索慢 |
| 召回 | 取 top-k 候选 | k=20~50，带元数据过滤 | 漏掉关键段落 |
| 重排 | 精排到 3–8 条 | bge-reranker、cross-encoder | 噪声挤掉正确段落 |
| 拼上下文 | 编号 + 来源 + 指令 | 模板化，注明「资料不足就说不知道」 | 模型无视资料自己编 |
| 生成 | 输出答案并标注引用 | temperature 0–0.3 | 幻觉、张冠李戴 |

前四步是离线索引，可以慢、可以批量重跑；后四步在线，对延迟敏感，必须快。两条链路分开部署。

## 切分策略与参数

切分（chunking）是 RAG 里投入产出比最高的一环。

- **长度**：中文 300–800 字。低于 200 字容易丢前提（「它」指什么），高于 1000 字会混进多个主题，向量被平均掉。
- **重叠**（overlap）：10%–20%，即 50–150 字。目的是防止一句话被切断在两块之间。
- **优先级**：先按标题层级切（一级标题→二级标题），再按段落，最后才按固定长度硬切。**表格、代码块、公式不要从中间切断**。
- **元数据必带**：来源文件名、章节标题、页码、更新时间、权限标签。缺了页码就无法引用，缺了权限就没法做多租户隔离。

## 检索：向量、BM25 与混合

**向量检索**擅长语义相似（问「轴承过热怎么处理」能召回「温度异常的原因分析」），但对精确字符串很弱：型号 `S7-1200`、标准号 `GB/T 755`、错误码 `E1042` 这类词，向量经常排不到前面。

**BM25** 是经典的关键词打分（词频 × 逆文档频率，带长度归一化），恰好补上这一块：字面命中就有分。

**混合检索**（hybrid search）就是两路都跑，再融合排序。融合用 RRF（reciprocal rank fusion）最简单：

$$\text{score}(d) = \sum_{r \in \{\text{vec},\text{bm25}\}} \frac{1}{k + \text{rank}_r(d)},\qquad k = 60$$

只看名次不看原始分数，所以两路分值尺子不同也能直接相加。**这是工业场景的默认配置**，因为设备型号、料号、错误码恰恰是最常被问的东西。

**重排（rerank）** 是第二阶段精排：用 cross-encoder 把「查询 + 候选段落」成对输入打分，比向量点积准得多。成本是延迟，所以只对召回的 20–50 条做。典型收益：命中率提升 10–20 个百分点，代价是每批几十毫秒。**如果只能加一个优化，加 rerank。**

## 评估：把检索和生成分开测

RAG 坏掉时最常见的错误是「整体效果差」就换模型，其实八成是检索没召回。所以要分层测：

| 指标 | 在哪层 | 怎么算 | 目标 |
| --- | --- | --- | --- |
| 召回率 recall@k | 检索 | 正确段落是否出现在 top-k 里 | k=10 时 85% 以上 |
| 命中率 hit rate | 检索 | 至少有一条正确段落的提问占比 | 90% 以上 |
| 上下文精度 | 重排 | top-5 里相关段落占比 | 60% 以上 |
| 答案忠实度 faithfulness | 生成 | 答案每句能否被引用段落支撑 | 95% 以上 |
| 拒答正确率 | 生成 | 文档没答案时是否说「不知道」 | 接近 100% |

做法：攒 50–200 条真实问题，每条标注 ground-truth 的 chunk id 和一句话标准答案。检索层用 recall@k 自动算，生成层人工抽查。**没有这套评测集，任何改动都无法判断价值。**

## 最小伪代码

```python
"""最小 RAG 骨架：只用标准库，余弦相似度暴力检索。
真实项目把 embed() 换成 bge-m3，把 search() 换成向量库 + BM25 混合 + rerank。"""

import math
import pathlib
import re

def split(doc: str, size: int = 600, overlap: int = 90) -> list[str]:
    """按空行切段，再合并到目标长度；overlap 防止句子被切断。"""
    paras = [p.strip() for p in re.split(r"\n\s*\n", doc) if p.strip()]
    chunks, buf = [], ""
    for p in paras:
        if len(buf) + len(p) <= size:
            buf = (buf + "\n" + p).strip()
        else:
            if buf:
                chunks.append(buf)
            buf = (buf[-overlap:] + "\n" + p).strip() if overlap else p
    if buf:
        chunks.append(buf)
    return chunks

def embed(text: str) -> list[float]:
    raise NotImplementedError("接真实 embedding 模型")

def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    return dot / (na * nb + 1e-9)

def build_index(folder: str) -> list[dict]:
    index = []
    for path in sorted(pathlib.Path(folder).glob("*.md")):
        for j, chunk in enumerate(split(path.read_text(encoding="utf-8"))):
            index.append({"id": f"{path.stem}-{j}", "source": path.name,
                          "text": chunk, "vec": embed(chunk)})
    return index

def search(index: list[dict], query: str, k: int = 8) -> list[dict]:
    qv = embed(query)
    return sorted(index, key=lambda d: cosine(qv, d["vec"]), reverse=True)[:k]

THRESHOLD = 0.25   # 经验值：低于此分视为没找到，宁可拒答

def answer(query: str, index: list[dict], llm) -> str:
    hits = search(index, query)
    if not hits or cosine(embed(query), hits[0]["vec"]) < THRESHOLD:
        return "资料中没有找到依据，建议换个问法或补充文档。"
    context = "\n\n".join(f"[{i}] ({h['source']}) {h['text']}" for i, h in enumerate(hits, 1))
    prompt = (
        "只根据下列资料回答，每个结论后用 [编号] 标注来源。\n"
        "资料不足时回答「资料中未提及」，禁止补充常识。\n\n"
        f"资料：\n{context}\n\n问题：{query}"
    )
    return llm(prompt)
```

## 常见坑

| 坑 | 表现 | 修法 |
| --- | --- | --- |
| chunk 太大 | 召回了，但答非所问 | 降到 300–800 字，按标题切 |
| 丢元数据 | 无法引用、无法按权限过滤 | 每块都存 source/page/时间/权限 |
| 只做向量召回 | 型号、编号、错误码查不到 | 加 BM25，用 RRF 融合 |
| 忽略「不知道」 | 检索为空也硬编答案 | 加相似度阈值 + 明确拒答话术 |
| top-k 开太大 | 上下文塞满噪声，正确段落被淹没 | 召回 30 条、rerank 后只留 3–8 条 |
| 索引不更新 | 文档改了答案还是旧的 | 增量重建 + 文档版本号 |

**经验值**：先用 100 篇文档、50 条问题把链路跑通再上量。文档量到 1 万篇以内，单机向量库加 BM25 足够，别一上来就上分布式集群。

## 延伸阅读

- [RAG 原始论文](https://arxiv.org/abs/2005.11401)：检索与生成联合训练的出发点。
- [LlamaIndex 文档](https://docs.llamaindex.ai/)：切分、索引、检索的组件划分参考。
