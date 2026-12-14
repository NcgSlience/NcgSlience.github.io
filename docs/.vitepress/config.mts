import { defineConfig } from 'vitepress'
import container from 'markdown-it-container'
import {
  nav,
  industrialSidebar,
  aiSidebar,
  agentSidebar,
  papersSidebar,
  resourcesSidebar,
  aboutSidebar,
  toolsSidebar
} from './data/nav'

const SITE = 'https://ncgslience.github.io'

/**
 * 中文没有空格，默认按空白分词会让整段中文变成一个 token，搜索基本失效。
 * 这里把中文切成「二字组」（bigram），英文/数字按整词，索引与查询使用同一套规则。
 */
function cjkTokenizer(text: string): string[] {
  const out: string[] = []
  const re = /[\u4e00-\u9fa5]+|[a-zA-Z0-9]+/g
  let m: RegExpExecArray | null
  while ((m = re.exec(text))) {
    const t = m[0]
    if (/^[\u4e00-\u9fa5]+$/.test(t)) {
      if (t.length === 1) out.push(t)
      else for (let i = 0; i < t.length - 1; i++) out.push(t.slice(i, i + 2))
    } else {
      out.push(t.toLowerCase())
    }
  }
  return out
}

export default defineConfig({
  lang: 'zh-CN',
  title: '无名的知识宝库',
  titleTemplate: ':title | 无名的知识宝库',
  description: '工业自动化 · AI · Agent · 论文精读，一个能查、能读、能跳转的个人知识库',
  base: '/',
  cleanUrls: false,
  lastUpdated: true,
  head: [
    ['link', { rel: 'icon', href: '/favicon.svg', type: 'image/svg+xml' }],
    ['link', { rel: 'apple-touch-icon', href: '/favicon.svg' }],
    ['meta', { name: 'theme-color', content: '#2563eb' }],
    ['meta', { name: 'author', content: '无名' }],
    ['meta', { name: 'keywords', content: '工业自动化,PLC,供电技术,电力拖动,AI,深度学习,大模型,Agent,智能体,论文精读' }],
    ['meta', { property: 'og:type', content: 'website' }],
    ['meta', { property: 'og:site_name', content: '无名的知识宝库' }],
    ['meta', { property: 'og:title', content: '无名的知识宝库 · 工业自动化 / AI / Agent / 论文' }],
    ['meta', { property: 'og:description', content: '工业自动化、AI、Agent 与论文精读，附带中英对照翻译与全站目录跳转。' }],
    ['meta', { property: 'og:url', content: SITE }]
  ],
  markdown: {
    math: true,
    lineNumbers: true,
    config(md) {
      // 中英对照容器：::: en 与 ::: zh，配合主题里的三态切换
      const makeContainer = (name: string) =>
        md.use(container, name, {
          validate: (params: string) => params.trim().split(' ')[0] === name,
          render: (tokens: any[], idx: number) => {
            if (tokens[idx].nesting === 1) {
              return `<div class="lang-block lang-${name}">\n`
            }
            return '</div>\n'
          }
        })
      makeContainer('en')
      makeContainer('zh')

      // ```mermaid 代码块 → <Mermaid code="base64" />，由主题组件在客户端渲染
      md.core.ruler.push('mermaid-block', (state: any) => {
        for (const token of state.tokens) {
          if (
            token.type === 'fence' &&
            (token.info || '').trim().split(/\s+/)[0] === 'mermaid'
          ) {
            const b64 = Buffer.from(token.content, 'utf8').toString('base64')
            token.type = 'html_block'
            token.tag = ''
            token.nesting = 0
            token.markup = ''
            token.info = ''
            token.meta = null
            token.content = `<Mermaid code="${b64}" />\n`
          }
        }
        return true
      })
    }
  },
  themeConfig: {
    logo: '/logo.svg',
    siteTitle: '无名的知识宝库',
    nav,
    sidebar: {
      '/industrial/': industrialSidebar,
      '/ai/': aiSidebar,
      '/agent/': agentSidebar,
      '/papers/': papersSidebar,
      '/tools/': toolsSidebar,
      '/resources/': resourcesSidebar,
      '/about/': aboutSidebar
    },
    outline: { level: [2, 3], label: '本页目录' },
    docFooter: { prev: '上一篇', next: '下一篇' },
    sidebarMenuLabel: '目录',
    returnToTopLabel: '回到顶部',
    darkModeSwitchLabel: '深色模式',
    lightModeSwitchLabel: '浅色模式',
    lastUpdated: {
      text: '最近更新',
      formatOptions: { dateStyle: 'short', timeStyle: 'short' }
    },
    editLink: {
      pattern: 'https://github.com/NcgSlience/NcgSlience.github.io/edit/main/docs/:path',
      text: '在 GitHub 上编辑此页'
    },
    socialLinks: [{ icon: 'github', link: 'https://github.com/NcgSlience' }],
    footer: {
      message: '内容以「先看懂、再讲清」为目标 · 采用 CC BY-NC-SA 4.0 许可',
      copyright: '© 2024-2026 无名'
    },
    notFound: {
      title: '页面走丢了',
      quote: '这条目录还没写，或者地址敲错了。用下面的搜索框找找看？',
      linkLabel: '回到全站目录',
      linkText: '全站目录'
    },
    search: {
      provider: 'local',
      options: {
        miniSearch: {
          options: {
            tokenize: cjkTokenizer
          },
          searchOptions: {
            fuzzy: 0.2,
            prefix: true,
            boost: { title: 4, text: 2, titles: 1 }
          }
        },
        locales: {
          root: {
            translations: {
              button: { buttonText: '搜索文档', buttonAriaLabel: '搜索文档' },
              modal: {
                noResultsText: '没有找到相关内容',
                resetButtonTitle: '清除条件',
                footer: {
                  selectText: '选择',
                  navigateText: '切换',
                  closeText: '关闭'
                }
              }
            }
          }
        }
      }
    }
  },
  sitemap: { hostname: SITE },
  head_: undefined
})
