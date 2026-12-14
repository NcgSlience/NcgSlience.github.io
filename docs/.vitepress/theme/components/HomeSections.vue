<script setup lang="ts">
import { withBase } from 'vitepress'
import { sections } from '../../data/nav'
import { papers } from '../../data/papers'

const featured = papers.slice(0, 3)
const totalPages = sections.reduce(
  (n, s) => n + s.sidebar.reduce((m: number, g: any) => m + g.items.length, 0),
  0
)
const quick = [
  { icon: '🗂', title: '全站目录', desc: '所有页面一张树图', link: '/toc' },
  { icon: '📄', title: '论文清单', desc: '10 篇，标注推荐指数', link: '/papers/' },
  { icon: '🏆', title: '模型榜单', desc: '权威站点与选型法', link: '/ai/models' },
  { icon: '🔎', title: '挑论文', desc: '去哪儿找、怎么筛', link: '/papers/explore' },
  { icon: '📚', title: '资料库', desc: '书单、工具、常用站点', link: '/resources/' },
  { icon: '☕', title: '打赏说明', desc: '其实全站免费', link: '/about/donate' }
]
</script>

<template>
  <div class="home-sections">
    <div class="home-stat">
      <div><b>{{ totalPages }}</b><span>篇文章</span></div>
      <div><b>{{ papers.length }}</b><span>篇论文精读</span></div>
      <div><b>{{ sections.length }}</b><span>个板块</span></div>
    </div>

    <div class="home-block-head">
      <h2>全部板块</h2>
      <a :href="withBase('/toc')">全站目录 →</a>
    </div>

    <div class="home-grid">
      <a
        v-for="s in sections"
        :key="s.key"
        class="home-card"
        :class="s.color"
        :href="withBase(s.link)"
      >
        <div class="home-card-title">
          {{ s.title }}
          <span class="home-card-count">
            {{ s.sidebar.reduce((m: number, g: any) => m + g.items.length, 0) }} 篇
          </span>
        </div>
        <p class="home-card-desc">{{ s.desc }}</p>
        <div class="home-card-chips">
          <span v-for="g in s.sidebar.slice(1)" :key="g.text">{{ g.text }}</span>
        </div>
        <span class="home-card-more">进入板块 →</span>
      </a>
    </div>

    <div class="home-block-head">
      <h2>精选论文</h2>
      <a :href="withBase('/papers/')">全部论文 →</a>
    </div>
    <div class="home-papers">
      <a
        v-for="p in featured"
        :key="p.href"
        class="home-paper"
        :href="withBase(p.href)"
      >
        <div class="home-paper-venue">{{ p.venue }}</div>
        <div class="home-paper-title">{{ p.titleZh }}</div>
        <div class="home-paper-en">{{ p.title }}</div>
        <div class="home-paper-sum">{{ p.summary }}</div>
      </a>
    </div>

    <div class="home-block-head">
      <h2>快速入口</h2>
    </div>
    <div class="home-quick">
      <a v-for="q in quick" :key="q.link" class="home-quick-item" :href="withBase(q.link)">
        <span class="home-quick-icon">{{ q.icon }}</span>
        <span>
          <b>{{ q.title }}</b>
          <em>{{ q.desc }}</em>
        </span>
      </a>
    </div>
  </div>
</template>

<style scoped>
.home-sections {
  max-width: 1200px;
  margin: 0 auto;
  padding: 8px 24px 40px;
}
.home-block-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin: 40px 0 16px;
}
.home-block-head h2 {
  font-size: 22px;
  font-weight: 800;
  margin: 0;
  border: 0;
  padding: 0;
}
.home-block-head a {
  font-size: 13px;
  color: var(--vp-c-brand-1);
  text-decoration: none;
}
.home-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 16px;
}
@media (min-width: 1200px) {
  .home-grid {
    grid-template-columns: repeat(5, minmax(0, 1fr));
  }
}
.home-card {
  position: relative;
  display: flex;
  flex-direction: column;
  padding: 20px;
  border-radius: 16px;
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg-soft);
  text-decoration: none !important;
  overflow: hidden;
  transition: transform 0.18s ease, box-shadow 0.18s ease;
}
.home-card::before {
  content: '';
  position: absolute;
  inset: 0 0 auto 0;
  height: 3px;
  background: linear-gradient(90deg, #2563eb, #60a5fa);
}
.home-card.violet::before { background: linear-gradient(90deg, #7c3aed, #c4b5fd); }
.home-card.cyan::before { background: linear-gradient(90deg, #0891b2, #67e8f9); }
.home-card.purple::before { background: linear-gradient(90deg, #9333ea, #f0abfc); }
.home-card.teal::before { background: linear-gradient(90deg, #0d9488, #5eead4); }
.home-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 16px 36px rgba(15, 23, 42, 0.12);
}
.home-card-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 17px;
  font-weight: 700;
  color: var(--vp-c-text-1);
}
.home-card-count {
  font-size: 11px;
  font-weight: 500;
  color: var(--vp-c-text-3);
  background: var(--vp-c-default-soft);
  padding: 2px 8px;
  border-radius: 999px;
}
.home-card-desc {
  margin: 8px 0 12px;
  font-size: 13px;
  line-height: 1.6;
  color: var(--vp-c-text-2);
}
.home-card-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 4px;
}
.home-card-chips span {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--vp-c-default-soft);
  color: var(--vp-c-text-2);
}
.home-card-more {
  margin-top: 12px;
  font-size: 12px;
  color: var(--vp-c-brand-1);
  font-weight: 600;
}
.home-stat {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin: 0 0 10px;
  padding: 18px;
  border-radius: 16px;
  background: linear-gradient(135deg, rgba(37, 99, 235, 0.08), rgba(124, 58, 237, 0.08));
  border: 1px solid var(--vp-c-divider);
  text-align: center;
}
.home-stat b {
  display: block;
  font-size: 22px;
  color: var(--vp-c-brand-1);
}
.home-stat span {
  font-size: 12px;
  color: var(--vp-c-text-3);
}
.home-papers {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 16px;
}
.home-paper {
  padding: 18px;
  border-radius: 14px;
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg-soft);
  text-decoration: none !important;
  transition: border-color 0.18s ease, transform 0.18s ease;
}
.home-paper:hover {
  border-color: var(--vp-c-brand-1);
  transform: translateY(-2px);
}
.home-paper-venue {
  font-size: 11px;
  color: var(--vp-c-text-3);
}
.home-paper-title {
  margin-top: 6px;
  font-size: 15px;
  font-weight: 700;
  color: var(--vp-c-text-1);
}
.home-paper-en {
  font-size: 11px;
  font-style: italic;
  color: var(--vp-c-text-3);
  margin: 2px 0 8px;
}
.home-paper-sum {
  font-size: 12px;
  line-height: 1.6;
  color: var(--vp-c-text-2);
}
.home-quick {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 12px;
}
.home-quick-item {
  display: flex;
  gap: 12px;
  align-items: center;
  padding: 14px 16px;
  border-radius: 12px;
  border: 1px solid var(--vp-c-divider);
  text-decoration: none !important;
}
.home-quick-item:hover {
  border-color: var(--vp-c-brand-1);
}
.home-quick-icon {
  font-size: 20px;
}
.home-quick-item b {
  display: block;
  font-size: 14px;
  color: var(--vp-c-text-1);
}
.home-quick-item em {
  display: block;
  font-style: normal;
  font-size: 12px;
  color: var(--vp-c-text-3);
}
@media (max-width: 640px) {
  .home-stat {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
