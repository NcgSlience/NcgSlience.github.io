---
title: 深度学习：从神经元到可跑通的训练循环
description: 反向传播、常见层、优化器与 PyTorch 训练骨架
---

# 深度学习：从神经元到可跑通的训练循环

深度学习的工程问题只有四个：网络怎么搭、梯度怎么传、参数怎么更新、什么时候该停。这一页按这个顺序讲，最后给你一段能直接改数据就用的 PyTorch 训练循环。

## 从单个神经元到多层网络

一个神经元就是加权求和再套一个非线性函数：

$$h = \sigma(w^\top x + b)$$

把很多个这样的 $h$ 并排成一层，再把层叠起来，就是多层感知机（MLP）：

$$h^{(l)} = \sigma\big(W^{(l)} h^{(l-1)} + b^{(l)}\big),\qquad \hat{y} = \text{softmax}\big(W^{(L)} h^{(L-1)}\big)$$

关键在 $\sigma$：如果没有非线性，两层线性叠起来还是线性，深度毫无意义。常用 ReLU（$\max(0,x)$），因为正区间梯度恒为 1，不像 sigmoid 那样两端饱和导致梯度消失（vanishing gradient）。

**形状是第一优先级**：$W^{(l)}$ 的形状是 `[out_features, in_features]`，batch 维在最前面。绝大多数「跑不通」都是形状不匹配，报错信息里的两个数字就是答案。

## 反向传播：链式法则的工程版本

前向是「输入乘权重得到输出」，反向是「输出误差沿原路把责任分摊回去」。对每一层，只需要两件事：

1. 损失对本层输出的偏导 $\partial L / \partial h^{(l)}$；
2. 本层输出对参数的偏导，然后相乘累加。

写成链式法则就是：

$$\frac{\partial L}{\partial W^{(1)}} = \frac{\partial L}{\partial h^{(L)}} \cdot \frac{\partial h^{(L)}}{\partial h^{(L-1)}} \cdots \frac{\partial h^{(1)}}{\partial W^{(1)}}$$

**直觉**：每个参数分到的梯度 = 它在下游造成的影响 × 下游的误差。乘法链越长，梯度越容易趋近 0（消失）或爆炸。残差连接（residual）之所以重要，是因为它给梯度开了一条加法直通车，$\partial h^{(l+1)}/\partial h^{(l)}$ 里多了个 1，深网络才训得动。

PyTorch 里 `loss.backward()` 做完全部这件事，`optimizer.step()` 才真正改参数，两步顺序不能反。

## 常见层与 CNN 的归纳偏置

| 层 | 做什么 | 参数量 | 典型位置 |
| --- | --- | --- | --- |
| 全连接 `Linear` | 任意向量到任意向量 | $C_{in}\times C_{out}$ | 最后的分类头 |
| 卷积 `Conv2d` | 局部窗口加权求和，权重在空间上共享 | $K^2 C_{in} C_{out}$ | 图像、时序前端 |
| 池化 `MaxPool2d` | 局部取最大或平均，降分辨率 | 0 | 卷积之间 |
| `BatchNorm2d` | 按通道在 batch 维归一化，再缩放平移 | $2C$ | 卷积/线性之后、激活之前 |
| `Dropout` | 训练时随机置零一部分激活 | 0 | 全连接层前，防过拟合 |

卷积的输出尺寸：$O = \lfloor (W - K + 2P)/S \rfloor + 1$，$W$ 输入边长、$K$ 卷积核、$P$ padding、$S$ 步长。`padding=1, kernel=3` 是保持尺寸不变的常用组合。

**CNN 的归纳偏置（inductive bias）**是局部性、平移等变性、权重共享三条先验。它把「图像里相邻像素才相关」写进了结构里，所以同样数据量下比全连接强得多、参数少一到两个数量级。代价是：它对长距离关系和旋转、尺度变化并不天然不变，需要数据增强或注意力机制补。

## RNN/LSTM 的瓶颈

循环网络（RNN）按时间步串行处理序列，隐状态 $h_t = f(h_{t-1}, x_t)$。LSTM 用输入门、遗忘门、输出门缓解了梯度消失，能记住更长的依赖。但两个瓶颈解决不了：

- **无法并行**：第 $t$ 步必须等第 $t-1$ 步，GPU 的并行能力用不上，长序列训练极慢。
- **信息压缩在固定维度的隐状态里**：序列再长也只能塞进一个向量，早期信息必然衰减。

这两点正是 Transformer 用注意力（attention）取代循环的动机，详见 [大模型原理](./llm)。

## 优化器与学习率

| 优化器 | 更新规则的核心 | 特点 | 建议 |
| --- | --- | --- | --- |
| SGD | $w \leftarrow w - \eta g$ | 泛化常更好，但对 lr 极敏感、收敛慢 | CV 刷精度时配 momentum 用 |
| Momentum | 累积历史梯度当速度 | 抑制震荡、冲过平坦区 | `momentum=0.9` |
| Adam | 一阶矩 + 二阶矩自适应 | 好调、默认能跑 | `lr=1e-3` 起步 |
| AdamW | Adam + 解耦权重衰减 | 正则不被自适应缩放扭曲 | Transformer 标配，`weight_decay=0.01` |

学习率策略：小模型直接固定 lr；训练超过 10 个 epoch 就用「warmup + cosine 衰减」或 `OneCycleLR`。经验值是 **batch size 翻倍，lr 大致翻倍**；判断 lr 数量级最快的办法是跑 100 步看 loss——loss 变 NaN 说明大了十倍，loss 几乎不动说明小了十倍。

## 一个最小训练循环与过拟合识别

```python
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

device = "cuda" if torch.cuda.is_available() else "cpu"
# X_tr: float32 [N,1,28,28]；y_tr: long [N]；验证集同理
train_loader = DataLoader(TensorDataset(X_tr, y_tr), batch_size=64, shuffle=True)
val_loader = DataLoader(TensorDataset(X_va, y_va), batch_size=256)

model = nn.Sequential(
    nn.Conv2d(1, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2),
    nn.Conv2d(32, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.MaxPool2d(2),
    nn.Flatten(), nn.Dropout(0.3), nn.Linear(64 * 7 * 7, 10),
).to(device)

criterion = nn.CrossEntropyLoss()   # 内部含 softmax，模型输出必须是 logits
optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=0.01)
scheduler = torch.optim.lr_scheduler.OneCycleLR(
    optimizer, max_lr=3e-3, total_steps=len(train_loader) * 20)

for epoch in range(20):
    model.train()
    for xb, yb in train_loader:
        xb, yb = xb.to(device), yb.to(device)
        optimizer.zero_grad()          # 不清零就会累加梯度
        loss = criterion(model(xb), yb)
        loss.backward()
        optimizer.step()
        scheduler.step()

    model.eval()                       # 切 eval，否则 BN/Dropout 行为不一致
    correct = total = 0
    with torch.no_grad():
        for xb, yb in val_loader:
            pred = model(xb.to(device)).argmax(1)
            correct += (pred == yb.to(device)).sum().item()
            total += yb.numel()
    print(f"epoch {epoch:02d} val_acc={correct / total:.4f}")
```

### 跑起来之后：过拟合的 6 个信号

| # | 信号 | 怎么看出来 | 对策 |
| --- | --- | --- | --- |
| 1 | 训练 loss 继续降、验证 loss 回升 | 两条曲线出现「剪刀差」 | 早停，回到验证最优的那轮权重 |
| 2 | 训练准确率与验证差超过 10 个点 | 直接算差值 | 加数据增强、加 Dropout、降模型宽度 |
| 3 | 验证指标剧烈抖动 | 曲线锯齿状 | 降 lr、加大 batch、加 BatchNorm |
| 4 | 训练集上损失也降不下去 | loss 高位不动 | 不是过拟合，是欠拟合或 lr 太小 |
| 5 | 同一张图两次预测不同 | `eval()` 模式前后对比 | 验证时忘了 `model.eval()` |
| 6 | 换一批数据指标崩掉 | 跨批次/跨天测试 | 数据分布漂移，见 [工业 AI](./industrial) |

**常见坑**：把 `model.eval()` 和 `torch.no_grad()` 混为一谈。前者切换层的行为，后者只关掉梯度记录，验证时两个都要。另外 `optimizer.zero_grad()` 放在 `backward()` 之后也常见错误——必须放在前向之前。

## 延伸阅读

- [PyTorch 官方 60 分钟入门](https://pytorch.org/tutorials/beginner/deep_learning_60min_blitz.html)
- [CS231n 卷积网络笔记](https://cs231n.github.io/convolutional-networks/)：卷积参数量与感受野推导讲得最清楚。
