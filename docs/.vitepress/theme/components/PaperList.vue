<script setup lang="ts">
import { computed, ref } from 'vue'
import { withBase } from 'vitepress'
import { papers } from '../../data/papers'

const props = defineProps<{ limit?: number }>()

const q = ref('')
const tag = ref('全部')
const status = ref('全部')

const allTags = computed(() => {
  const s = new Set<string>()
  papers.forEach((p) => p.tags.forEach((t) => s.add(t)))
  return ['全部', ...Array.from(s)]
})
const allStatus = computed(() => {
  const s = new Set<string>()
  papers.forEach((p) => p.status && s.add(p.status))
  return ['全部', ...Array.from(s)]
})

const list = computed(() => {
  let out = papers.filter((p) => {
    const hay = `${p.title} ${p.titleZh} ${p.authors} ${p.venue} ${p.summary} ${p.tags.join(' ')}`.toLowerCase()
    const okQ = !q.value || hay.includes(q.value.toLowerCase())
    const okTag = tag.value === '全部' || p.tags.includes(tag.value)
    const okStatus = status.value === '全部' || p.status === status.value
    return okQ && okTag && okStatus
  })
  return props.limit ? out.slice(0, props.limit) : out
})
</script>

<template>
  <div class="paper-list">
    <div v-if="!limit" class="paper-filters">
      <input v-model="q" class="paper-search" type="search" placeholder="搜索标题、作者、关键词…" />
      <div class="paper-chips">
        <span class="chip-label">标签</span>
        <button
          v-for="t in allTags"
          :key="t"
          :class="{ on: tag === t }"
          @click="tag = t"
        >
          {{ t }}
        </button>
      </div>
      <div class="paper-chips">
        <span class="chip-label">状态</span>
        <button
          v-for="s in allStatus"
          :key="s"
          :class="{ on: status === s }"
          @click="status = s"
        >
          {{ s }}
        </button>
      </div>
    </div>

    <div class="paper-grid">
      <a v-for="p in list" :key="p.href" class="paper-card" :href="withBase(p.href)">
        <div class="paper-card-top">
          <span class="paper-venue">{{ p.venue }}</span>
          <span class="paper-stars" :title="`推荐指数 ${p.rating}/5`">
            {{ '★'.repeat(p.rating) }}{{ '☆'.repeat(5 - p.rating) }}
          </span>
        </div>
        <div class="paper-title">{{ p.titleZh }}</div>
        <div class="paper-en">{{ p.title }}</div>
        <div class="paper-summary">{{ p.summary }}</div>
        <div class="paper-tags">
          <span v-for="t in p.tags" :key="t">{{ t }}</span>
          <span v-if="p.status" class="paper-status">{{ p.status }}</span>
        </div>
      </a>
    </div>
    <p v-if="!list.length" class="paper-empty">没有匹配的论文，换个关键词试试。</p>
  </div>
</template>

<style scoped>
.paper-filters {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin: 18px 0 22px;
}
.paper-search {
  width: 100%;
  padding: 10px 14px;
  border-radius: 10px;
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg-soft);
  color: var(--vp-c-text-1);
  font-size: 14px;
  outline: none;
}
.paper-search:focus {
  border-color: var(--vp-c-brand-1);
}
.paper-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}
.chip-label {
  font-size: 12px;
  color: var(--vp-c-text-3);
  min-width: 28px;
}
.paper-chips button {
  padding: 4px 12px;
  border-radius: 999px;
  border: 1px solid var(--vp-c-divider);
  background: transparent;
  color: var(--vp-c-text-2);
  font-size: 12px;
  cursor: pointer;
}
.paper-chips button.on {
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-soft);
}
.paper-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}
.paper-card {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 18px;
  border-radius: 14px;
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg-soft);
  text-decoration: none !important;
  transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
}
.paper-card:hover {
  transform: translateY(-3px);
  border-color: var(--vp-c-brand-1);
  box-shadow: 0 12px 28px rgba(37, 99, 235, 0.12);
}
.paper-card-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: var(--vp-c-text-3);
}
.paper-stars {
  color: #f59e0b;
  letter-spacing: 1px;
}
.paper-title {
  font-size: 16px;
  font-weight: 700;
  color: var(--vp-c-text-1);
  line-height: 1.4;
}
.paper-en {
  font-size: 12px;
  color: var(--vp-c-text-3);
  font-style: italic;
}
.paper-summary {
  font-size: 13px;
  color: var(--vp-c-text-2);
  line-height: 1.65;
}
.paper-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 4px;
}
.paper-tags span {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 6px;
  background: var(--vp-c-brand-soft);
  color: var(--vp-c-brand-1);
}
.paper-tags .paper-status {
  background: rgba(16, 185, 129, 0.12);
  color: #059669;
}
.paper-empty {
  color: var(--vp-c-text-3);
  font-size: 13px;
}
</style>
