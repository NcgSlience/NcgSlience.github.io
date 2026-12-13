<script setup lang="ts">
import { withBase } from 'vitepress'
import { sections, resourcesSidebar, aboutSidebar } from '../../data/nav'

const extra = [
  { title: '资料库', sidebar: resourcesSidebar, link: '/resources/' },
  { title: '关于本站', sidebar: aboutSidebar, link: '/about/' }
]
</script>

<template>
  <div class="toc-tree">
    <section v-for="s in sections" :key="s.key" class="toc-section">
      <a class="toc-section-head" :href="withBase(s.link)">
        <span class="dot" :class="s.color"></span>
        <span class="toc-section-title">{{ s.title }}</span>
        <span class="toc-section-desc">{{ s.desc }}</span>
      </a>
      <div class="toc-groups">
        <div v-for="g in s.sidebar" :key="g.text" class="toc-group">
          <div class="toc-group-title">{{ g.text }}</div>
          <ul>
            <li v-for="it in g.items" :key="it.link">
              <a :href="withBase(it.link)">{{ it.text }}</a>
            </li>
          </ul>
        </div>
      </div>
    </section>

    <section v-for="e in extra" :key="e.title" class="toc-section">
      <a class="toc-section-head" :href="withBase(e.link)">
        <span class="dot gray"></span>
        <span class="toc-section-title">{{ e.title }}</span>
      </a>
      <div class="toc-groups">
        <div v-for="g in e.sidebar" :key="g.text" class="toc-group">
          <ul>
            <li v-for="it in g.items" :key="it.link">
              <a :href="withBase(it.link)">{{ it.text }}</a>
            </li>
          </ul>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.toc-tree {
  display: flex;
  flex-direction: column;
  gap: 22px;
  margin-top: 24px;
}
.toc-section {
  border: 1px solid var(--vp-c-divider);
  border-radius: 16px;
  padding: 18px 20px;
  background: var(--vp-c-bg-soft);
}
.toc-section-head {
  display: flex;
  align-items: baseline;
  gap: 10px;
  text-decoration: none !important;
  flex-wrap: wrap;
}
.dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  display: inline-block;
  background: #2563eb;
  transform: translateY(-2px);
}
.dot.violet { background: #7c3aed; }
.dot.cyan { background: #0891b2; }
.dot.purple { background: #9333ea; }
.dot.gray { background: #94a3b8; }
.toc-section-title {
  font-size: 18px;
  font-weight: 700;
  color: var(--vp-c-text-1);
}
.toc-section-desc {
  font-size: 12px;
  color: var(--vp-c-text-3);
}
.toc-groups {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 12px 24px;
  margin-top: 14px;
}
.toc-group-title {
  font-size: 12px;
  font-weight: 600;
  color: var(--vp-c-text-3);
  margin-bottom: 6px;
  letter-spacing: 0.04em;
}
.toc-group ul {
  list-style: none;
  margin: 0;
  padding: 0;
}
.toc-group li {
  margin: 4px 0;
  font-size: 14px;
}
.toc-group a {
  color: var(--vp-c-text-2);
  text-decoration: none;
}
.toc-group a:hover {
  color: var(--vp-c-brand-1);
  text-decoration: underline;
}
</style>
