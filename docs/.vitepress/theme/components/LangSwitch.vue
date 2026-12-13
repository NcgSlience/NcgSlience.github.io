<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vitepress'

type Mode = 'zh' | 'en' | 'both'

const route = useRoute()
const mode = ref<Mode>('both')
const hasBlocks = ref(false)

function apply(m: Mode) {
  document.documentElement.setAttribute('data-lang', m)
}

function setMode(m: Mode, persist = true) {
  mode.value = m
  apply(m)
  if (persist) localStorage.setItem('paper-lang', m)
}

function detect() {
  hasBlocks.value = !!document.querySelector('.lang-block')
}

onMounted(() => {
  const saved = localStorage.getItem('paper-lang') as Mode | null
  setMode(saved ?? 'both', false)
  detect()
  watch(
    () => route.path,
    () =>
      nextTick(() => {
        setTimeout(detect, 80)
      })
  )
})
</script>

<template>
  <div v-if="hasBlocks" class="lang-switch" role="group" aria-label="中英对照显示模式">
    <span class="lang-switch-label">阅读模式</span>
    <button :class="{ on: mode === 'zh' }" @click="setMode('zh')">中文</button>
    <button :class="{ on: mode === 'en' }" @click="setMode('en')">English</button>
    <button :class="{ on: mode === 'both' }" @click="setMode('both')">中英对照</button>
  </div>
</template>

<style scoped>
.lang-switch {
  display: flex;
  align-items: center;
  gap: 4px;
  margin: 0 0 20px;
  padding: 6px 8px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 999px;
  background: var(--vp-c-bg-soft);
  width: fit-content;
  font-size: 12px;
}
.lang-switch-label {
  color: var(--vp-c-text-3);
  padding: 0 6px 0 4px;
}
.lang-switch button {
  border: 0;
  background: transparent;
  color: var(--vp-c-text-2);
  padding: 4px 10px;
  border-radius: 999px;
  cursor: pointer;
  font-size: 12px;
  transition: all 0.18s ease;
}
.lang-switch button:hover {
  color: var(--vp-c-brand-1);
}
.lang-switch button.on {
  background: var(--vp-c-brand-1);
  color: #fff;
}
</style>
