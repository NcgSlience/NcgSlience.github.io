import { h } from 'vue'
import type { Theme } from 'vitepress'
import DefaultTheme from 'vitepress/theme'
import DonateButton from './components/DonateButton.vue'
import LangSwitch from './components/LangSwitch.vue'
import HomeSections from './components/HomeSections.vue'
import PaperList from './components/PaperList.vue'
import TocTree from './components/TocTree.vue'
import Mermaid from './components/Mermaid.vue'
import './styles/custom.css'

export default {
  extends: DefaultTheme,
  Layout() {
    return h(DefaultTheme.Layout, null, {
      'doc-before': () => h(LangSwitch),
      'layout-bottom': () => h(DonateButton)
    })
  },
  enhanceApp({ app }) {
    app.component('HomeSections', HomeSections)
    app.component('PaperList', PaperList)
    app.component('TocTree', TocTree)
    app.component('Mermaid', Mermaid)
  }
} satisfies Theme
