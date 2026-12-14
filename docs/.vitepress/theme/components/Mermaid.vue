<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { useData } from 'vitepress'

const props = defineProps<{ code: string }>()
const { isDark } = useData()

const svg = ref('')
const raw = ref('')
const err = ref('')
let seq = 0

function b64ToText(b64: string) {
  const bin = atob(b64)
  const bytes = Uint8Array.from(bin, (c) => c.charCodeAt(0))
  return new TextDecoder().decode(bytes)
}

let loader: Promise<any> | null = null
function loadMermaid() {
  if (!loader) loader = import('mermaid').then((m) => m.default)
  return loader
}

async function render() {
  if (typeof window === 'undefined' || !props.code) return
  try {
    const mermaid = await loadMermaid()
    mermaid.initialize({
      startOnLoad: false,
      securityLevel: 'loose',
      theme: isDark.value ? 'dark' : 'default',
      fontFamily: "'Inter','Noto Sans SC','PingFang SC','Microsoft YaHei',sans-serif",
      flowchart: {
        useMaxWidth: false,
        curve: 'basis',
        htmlLabels: false,
        padding: 14,
        wrappingWidth: 100000
      },
      sequence: { useMaxWidth: false },
      gantt: { useMaxWidth: false },
      themeVariables: isDark.value
        ? {
            fontSize: '16px',
            clusterBkg: '#1e293b',
            clusterBorder: '#334155',
            edgeLabelBackground: '#0f172a'
          }
        : {
            fontSize: '16px',
            primaryColor: '#eef2ff',
            primaryBorderColor: '#4f46e5',
            primaryTextColor: '#1e1b4b',
            lineColor: '#64748b',
            secondaryColor: '#ecfeff',
            tertiaryColor: '#f8fafc',
            clusterBkg: '#f8fafc',
            clusterBorder: '#cbd5e1',
            edgeLabelBackground: '#ffffff'
          }
    })
    seq += 1
    const id = `mermaid-${Date.now().toString(36)}-${seq}`
    const { svg: out } = await mermaid.render(id, raw.value)
    svg.value = out
    err.value = ''
  } catch (e: any) {
    err.value = e?.message || String(e)
    svg.value = ''
  }
}

onMounted(() => {
  raw.value = props.code ? b64ToText(props.code) : ''
  render()
})

watch(isDark, () => render())
</script>

<template>
  <figure class="mermaid-figure">
    <div v-if="svg" class="mermaid-svg" v-html="svg" />
    <div v-else-if="!err" class="mermaid-loading">图表加载中…</div>
    <template v-if="err">
      <div class="mermaid-error">Mermaid 渲染失败：{{ err }}</div>
      <pre class="mermaid-fallback"><code>{{ raw }}</code></pre>
    </template>
  </figure>
</template>
