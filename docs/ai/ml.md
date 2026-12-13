---
title: 机器学习基础：从损失函数到评估指标
description: 机器学习核心概念、常见模型与可跑的 sklearn 示例
---

# 机器学习基础：从损失函数到评估指标

这一页把「监督学习到底在优化什么」讲清楚，并给出一份能直接跑通的代码骨架。读完后你应该能对任意一个表格数据任务，说出该选什么模型、看什么指标、怎么判断过拟合——而不只是调 `fit()`。

## 三种学习范式

| 范式 | 数据长什么样 | 目标 | 典型任务 |
| --- | --- | --- | --- |
| 监督学习（supervised learning） | 有输入 $x$ 和标签 $y$ | 学 $p(y\mid x)$ 或 $f(x)$ | 分类、回归、缺陷检测 |
| 无监督学习（unsupervised learning） | 只有 $x$ | 找结构 | 聚类、降维、异常检测 |
| 自监督学习（self-supervised learning） | 只有 $x$，标签从数据本身造 | 学可迁移的表示 | 掩码语言模型、对比学习 |

自监督是当前主流做法：把句子中的词遮住让模型猜，标签免费获得。它属于「预训练」，之后接少量标注做「微调」（fine-tuning），这就是今天所有大模型的基本套路。

## 偏差、方差与过拟合

模型的期望误差可拆成三部分：偏差²、方差、不可约噪声。欠拟合（underfitting）是偏差大，训练集和测试集都差；过拟合（overfitting）是方差大，训练集很好、测试集明显差。

判断方法只有一个：**拿同一份数据同时看训练误差和验证误差**。

| 现象 | 训练误差 | 验证误差 | 处理 |
| --- | --- | --- | --- |
| 欠拟合 | 高 | 高 | 加特征、加模型容量、减正则、多训几轮 |
| 过拟合 | 低 | 高 | 加数据、加正则、早停、降容量、特征选择 |
| 正常 | 低 | 略高 | 不要再动，先固定 baseline |

验证集和测试集要分开：验证集用来选超参，测试集只在最后开一次，反复看测试集会把它「训练」成验证集。

### 正则化

正则化（regularization）就是在损失上加惩罚项，压制参数幅度：

$$L_{\text{reg}} = L(w) + \lambda \lVert w \rVert_2^2 \quad(\text{L2}) \qquad L_{\text{reg}} = L(w) + \lambda \lVert w \rVert_1 \quad(\text{L1})$$

L2 让权重整体变小、分布平滑，对应 `Ridge`；L1 会把部分权重压到 0，自带特征选择，对应 `Lasso`。$\lambda$ 越大正则越强，通常在对数尺度上搜 `1e-4` 到 `1e2`。树模型不用 L2，用 `max_depth`、`min_samples_leaf` 控复杂度；深度学习里还有 Dropout 和早停（early stopping）。

## 两个线性模型

线性回归（linear regression）假设输出是输入的线性组合，用均方误差（MSE）：$\hat{y} = w^\top x + b$，损失为 $L(w,b) = \frac{1}{n}\sum_{i=1}^{n}(y_i - \hat{y}_i)^2$。

逻辑回归（logistic regression）名字里有「回归」，但做的是二分类：把线性输出压到 0–1 之间当概率，$p = \sigma(w^\top x + b) = \frac{1}{1 + e^{-(w^\top x + b)}}$，损失用交叉熵（cross entropy）：$L = -\frac{1}{n}\sum_{i=1}^{n}\big[y_i \log p_i + (1-y_i)\log(1-p_i)\big]$。

**别用 MSE 训分类器**：$\sigma$ 两端梯度接近 0，加上平方后梯度更小，训练会几乎不动。这是新手最常见的错误之一。

## 树模型家族、SVM 与 K-means

- **决策树（decision tree）**：每次挑一个特征和一个阈值，按信息增益或基尼不纯度（Gini impurity）切分，直到纯或到深度上限。单棵树方差极大，基本不单独用，但可解释性最好。
- **随机森林（random forest）**：bagging 思路，并行训练多棵树，每棵只用随机样本子集和随机特征子集，最后投票。对超参不敏感、几乎不用调、天然给特征重要性，是表格数据的默认首选。
- **GBDT（gradient boosting decision tree）**：串行，每棵新树拟合上一步的残差（负梯度方向），学习率小、树多。表格数据上通常精度最高，实现看 XGBoost / LightGBM / CatBoost。
- **SVM（support vector machine）**：核技巧（kernel trick）一句话——不显式做高维映射，直接把样本内积替换成核函数 $K(x_i, x_j)$，从而在低维空间里算出高维的相似度，用 RBF 核就能切非线性边界。**必须标准化**，否则核函数被量纲大的特征支配。
- **K-means**：初始化 $k$ 个中心（用 `k-means++`），交替「把点分给最近中心」和「把中心更新为簇均值」直到收敛。对量纲敏感，必须先标准化；只能找凸的球形簇；$k$ 用肘部法或轮廓系数（silhouette）选。

## 评估指标与不平衡问题

| 任务 | 指标 | 含义 | 什么时候看 |
| --- | --- | --- | --- |
| 分类 | accuracy | 预测对的占比 | 类别均衡时的粗看指标 |
| 分类 | precision | 预测为正的里真正为正的比例 | 误报代价高（如报警泛滥） |
| 分类 | recall | 真正为正的里被找出来的比例 | 漏报代价高（如缺陷、故障） |
| 分类 | F1 | precision 与 recall 的调和平均 | 两者都要兼顾时 |
| 分类 | AUC | 排序能力，阈值无关 | 比较模型整体强弱 |
| 回归 | MAE | 绝对误差均值，与原单位同量纲 | 有离群点、要好解释 |
| 回归 | RMSE | 平方误差开根，惩罚大误差 | 大误差不可接受时 |
| 回归 | R² | 解释了多少方差，0 等于猜均值 | 快速看拟合质量 |

**类别不平衡时**（99% 正常、1% 缺陷）：accuracy 会骗人，全猜多数类也有 99%。此时看这三样——**PR-AUC**（比 ROC-AUC 更敏感）、**固定 precision 下的 recall**（如「误报率不超过 5% 时能抓多少」）、**混淆矩阵的绝对数量**（漏了几个、误报几个，直接用个数跟现场沟通）。采样层面可用 `class_weight="balanced"`，先试这个再考虑过采样（SMOTE）。

## 最小可跑示例

```python
# pip install scikit-learn pandas
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix

df = pd.read_csv("data.csv")          # 约定：label 列是 0/1 标签
X, y = df.drop(columns=["label"]), df["label"]

# stratify 保证训练/测试集正负比例一致；random_state 保证可复现
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

# 用 pipeline 把标准化包进去，避免在划分前 fit 造成数据泄漏
model = make_pipeline(
    StandardScaler(),
    RandomForestClassifier(n_estimators=300, min_samples_leaf=2,
                           class_weight="balanced", n_jobs=-1, random_state=42),
)
model.fit(X_train, y_train)

proba = model.predict_proba(X_test)[:, 1]
pred = (proba >= 0.5).astype(int)
print(classification_report(y_test, pred, digits=3))
print("AUC:", round(roc_auc_score(y_test, proba), 4))
print(confusion_matrix(y_test, pred))
```

## 常见坑

- **数据泄漏（leakage）**：先对全量数据做标准化或填缺失再划分，验证分数会虚高。正确做法是像上面一样用 `Pipeline`，让 `fit` 只发生在训练折上。
- **时间序列随机划分**：工况数据有时间顺序，随机划分等于偷看未来。必须按时间切：前 80% 训练，后 20% 测试。
- **调参调在测试集上**：测试集只看一次，中间用交叉验证（`cross_val_score`）选超参。
- **经验值**：表格数据先跑随机森林当 baseline，再试 LightGBM；如果两者差不到 1 个点，别费劲调 GBDT，把时间花在特征和标签质量上。

延伸阅读：[scikit-learn 监督学习指南](https://scikit-learn.org/stable/supervised_learning.html)、[Google 机器学习速成课程](https://developers.google.com/machine-learning/crash-course)（偏差-方差与指标部分讲得最直观）。
