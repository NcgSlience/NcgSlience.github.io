# 无名的知识宝库

工业自动化 · AI · Agent · 论文精读。基于 [VitePress](https://vitepress.dev) 的纯静态个人知识库，部署在 GitHub Pages。

## 本地开发

需要 Node 18+。

```bash
npm install
npm run docs:dev      # 本地预览 http://localhost:5173
npm run docs:build    # 构建到 docs/.vitepress/dist
npm run docs:preview  # 预览构建结果
```

> 国内安装慢的话，先设置镜像：
> `npm config set registry https://registry.npmmirror.com`

## 目录结构

```
docs/
├─ .vitepress/
│  ├─ config.mts            站点配置：导航、侧栏、搜索、SEO、中英对照容器
│  ├─ data/
│  │  ├─ nav.ts             导航 + 侧栏 + 板块（唯一数据源，/toc 也读它）
│  │  └─ papers.ts          论文清单（列表页与首页精选都读它）
│  └─ theme/
│     ├─ index.ts           继承默认主题，注册全局组件
│     ├─ components/        DonateButton / LangSwitch / PaperList / TocTree / HomeSections
│     └─ styles/custom.css  配色、卡片、首页、双语样式
├─ public/                  静态资源（logo、hero、打赏码）
├─ industrial/              工业自动化
├─ ai/                      AI
├─ agent/                   Agent
├─ papers/                  论文精读
├─ resources/               资料库
├─ about/                   关于、打赏、更新日志
├─ index.md                 首页
├─ toc.md                   全站目录
└─ 404.md
```

## 写一篇新文章

1. 在对应目录新建 `xxx.md`，开头写 frontmatter：

```md
---
title: 文章标题
description: 一句话描述
---
```

2. 正文以 `# 标题` 开始，其余用 `##` / `###`。
3. 把这篇加进侧边栏：编辑 `docs/.vitepress/data/nav.ts` 对应数组，`/toc` 页会自动同步。
4. 如果是论文，再加一条到 `docs/.vitepress/data/papers.ts`，列表页和首页精选会自动出现。

## 中英对照（论文翻译）

页面里用两个容器，主题会自动生成「中文 / English / 中英对照」三态切换：

```md
::: en
**Abstract.** We introduce ...
:::

::: zh
**摘要。** 我们提出……
:::
```

默认显示"中英对照"。读者切换的偏好存在浏览器 `localStorage` 里。

## 图表（Mermaid 与 SVG）

正文里直接写 `mermaid` 代码块即可，主题会把它转成客户端渲染的流程图，并随深浅色主题重绘：

    ```mermaid
    flowchart LR
      A["输入"] --> B["处理"] --> C["输出"]
    ```

写 Mermaid 的三个注意点：

- 节点文字尽量简短；需要换行用 `<br/>`
- 文字里有括号、冒号等符号时用引号包起来，例如 `A["成本（元）"]`
- 渲染失败时会回退显示源码，不会白屏

SVG 配图放在 `docs/public/figures/`，在 Markdown 里用 `![说明](/figures/xxx.svg)` 引用。图由 `tools/make_figures.py` 生成，改完脚本运行 `python tools/make_figures.py` 重新生成。

## 替换打赏二维码

两张图在 `docs/public/images/donate/wechat.png` 与 `alipay.png`，直接同名覆盖即可（建议 600×780 以上，白色背景）。

当前这两张是自绘的赞赏码，扫码会有点小意外。想换成真的收款码，同名覆盖图片即可，不用改代码。

## 部署到 GitHub Pages

仓库：`NcgSlience/NcgSlience.github.io`（用户站点，地址 `https://ncgslience.github.io/`）。

1. 第一次推送：

```bash
git init
git add .
git commit -m "init: rebuild site with VitePress"
git branch -M main
git remote add origin https://github.com/NcgSlience/NcgSlience.github.io.git
git push -u origin main
```

2. 打开仓库 **Settings → Pages → Build and deployment → Source**，选择 **GitHub Actions**。
3. 之后每次 `git push` 到 `main`，`.github/workflows/deploy.yml` 会自动构建并发布。
4. 首次运行可在仓库 **Actions** 标签页看进度，成功后面板会给出站点地址。

> 不需要配置任何 Secret。旧站的 `ACCESS_TOKEN` 方案（`vuepress-deploy.yml`）已经删除。

## 视觉与内容约定

- 主色 `#2563eb`，四个板块各有强调色，深色模式自动适配
- 首页由 `HomeSections.vue` 渲染板块卡、精选论文和快速入口
- 全站目录 `/toc` 由 `TocTree.vue` 读取 `nav.ts` 渲染
- 所有页面免费，打赏是纯心意，不设付费内容

## 许可

文字内容采用 CC BY-NC-SA 4.0；代码部分 MIT。
