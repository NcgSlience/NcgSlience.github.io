---
title: 常用网站
description: 论文、文档、社区、标准查询，按用途整理的高频站点
---

# 常用网站

只列真正会反复打开的。加⭐的是我每周都会用到的。

## 论文与学术

| 站点 | 地址 | 用途 |
| --- | --- | --- |
| arXiv ⭐ | <https://arxiv.org> | 最新预印本，AI 论文第一站 |
| Papers with Code | <https://paperswithcode.com> | 论文 + 代码 + 排行榜 |
| Semantic Scholar | <https://www.semanticscholar.org> | 引用关系、相关论文 |
| Connected Papers | <https://www.connectedpapers.com> | 画论文关系图，找综述 |
| ar5iv | <https://ar5iv.labs.arxiv.org> | 把 arXiv 论文渲染成网页，手机可读 |
| Google Scholar | <https://scholar.google.com> | 查引用、查版本 |

## AI 与开源

| 站点 | 地址 | 用途 |
| --- | --- | --- |
| Hugging Face ⭐ | <https://huggingface.co> | 模型、数据集、Demo |
| GitHub ⭐ | <https://github.com> | 代码与 issue |
| PyTorch 文档 | <https://pytorch.org/docs> | API 查询 |
| vLLM 文档 | <https://docs.vllm.ai> | 部署与调优 |
| Ollama | <https://ollama.com> | 本地模型 |
| MCP 规范 | <https://modelcontextprotocol.io> | 工具协议 |
| Lil'Log | <https://lilianweng.github.io> | 综述型长文 |

## 工控与电气

| 站点 | 地址 | 用途 |
| --- | --- | --- |
| 西门子支持中心 | <https://support.industry.siemens.com> | 手册、固件、FAQ |
| 施耐德下载中心 | <https://www.se.com> | 样本、手册 |
| 三菱 FA | <https://www.mitsubishielectric.com/fa> | PLC、伺服资料 |
| 汇川技术 | <https://www.inovance.com> | 国产变频、伺服手册 |
| 中国工控网 | <https://www.gongkong.com> | 行业资讯、论坛 |
| 国家标准全文公开系统 | <https://openstd.samr.gov.cn> | 查 GB 标准 |
| Modbus 规范 | <https://modbus.org> | 协议原文 |

## 社区与问答

| 站点 | 用途 |
| --- | --- |
| Stack Overflow | 编程问题，英文搜索质量最高 |
| 知乎 | 中文技术讨论，注意甄别 |
| B 站 | 软件操作、实验演示 |
| Reddit r/MachineLearning | 英文前沿讨论 |
| GitHub Issues | 库的具体问题，往往已有答案 |

## 搜索技巧

这几个语法直接决定第一页有没有答案，比"报错原样搜"更细一层。

| 语法 | 例子 | 用途 |
| --- | --- | --- |
| `site:` | `site:github.com vitepress 中文搜索` | 只在某个站内找，绕开内容农场 |
| 英文关键词 | `torch cuda out of memory inference` | 同一问题英文结果多一个量级，中文多是二手翻译 |
| 版本号 | `TIA Portal V18 安装 报错 1603` | 不带版本号会搜到 V13 的老答案 |
| 引号 | `"No module named 'torch'"` | 精确匹配整句，防止被拆词 |
| 减号 | `modbus 调试 -招聘 -培训` | 排除电商、招聘与培训机构页面 |
| `filetype:` | `filetype:pdf PROFINET 安装规范` | 直接找手册与标准原文 |

issue 搜索是效率最高的一招：在仓库 Issues 页搜报错关键词，或直接 `site:github.com/组织/仓库/issues 关键词`；结果多时用 `is:issue is:open` 收窄。提问前先翻 closed issue，"升级后崩了"这类问题基本都有人贴过绕法。

再补三条实战经验：

- 搜手册别用中文全名：`S7-1200 system manual pdf` 比 `西门子 S7-1200 系统手册` 命中率高，还能直接落到官方 PDF。
- 搜论文先加 `survey` 或 `review` 拿综述，再用 Connected Papers 顺藤摸瓜，省掉硬读十篇的时间。
- 结果页只看两点：发布时间是否晚于你的软件版本、有没有复现步骤；只有结论没有命令的帖子先存疑。

镜像站不是搜索引擎，但找安装包、模型、依赖时比官网快得多，见下一节。

## 国内访问慢的替代方案

镜像地址会失效，用前先点开确认能访问；公司内网可能还要另配代理。

| 对象 | 替代地址 | 怎么用 |
| --- | --- | --- |
| GitHub 网页 | <https://kkgithub.com>、<https://gitclone.com> | 把链接里的 `github.com` 换成镜像域名；`git clone https://gitclone.com/github.com/用户/仓库` |
| GitHub Release 加速 | <https://gh-proxy.com>、<https://mirror.ghproxy.com> | 在原下载链接前拼代理前缀；这类站换得勤，失效就换一个 |
| GitHub 全局加速 | Watt Toolkit（原 Steam++） | 本地反代，勾选 GitHub 后浏览器直接打开 |
| Hugging Face | <https://hf-mirror.com> | 设环境变量 `HF_ENDPOINT=https://hf-mirror.com` 再跑 `huggingface-cli download` |
| Hugging Face 备用 | <https://modelscope.cn> | 国内直连，常用模型多有同权重复制 |
| PyPI | <https://pypi.tuna.tsinghua.edu.cn/simple>、<https://mirrors.aliyun.com/pypi/simple/> | `pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple` |
| npm | <https://registry.npmmirror.com> | `npm config set registry https://registry.npmmirror.com` |
| conda | <https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/main> | 写进 `.condarc` 的 `channels` 段 |

换源只影响下载速度，不改变依赖的版本约束。装完用 `pip config list` 或 `npm config get registry` 确认真的生效，别等报错时才发现还是官方源。

## 怎么搜才有效

1. **报错信息原样搜**，去掉路径和变量名
2. 加站点限定：`site:github.com`、`site:stackoverflow.com`
3. 加版本号：`TIA Portal V18 下载` 比 `博途下载` 准
4. 英文关键词 + `docs`：`vitepress docs` 直接到官方文档
5. 找不到就查 issue，多数坑别人已经踩过

> 一个习惯：查到答案后，把关键链接记到自己的笔记里，下次不用重新搜。
