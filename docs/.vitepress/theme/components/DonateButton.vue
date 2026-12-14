<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { withBase } from 'vitepress'

const open = ref(false)
const tab = ref<'wechat' | 'alipay'>('wechat')

const tabs = [
  { key: 'wechat', label: '微信', qr: '/images/donate/wechat.png', hint: '微信扫一扫' },
  { key: 'alipay', label: '支付宝', qr: '/images/donate/alipay.png', hint: '支付宝扫一扫' }
] as const

function close() {
  open.value = false
}
function onKey(e: KeyboardEvent) {
  if (e.key === 'Escape') close()
}

watch(open, (v) => {
  document.body.style.overflow = v ? 'hidden' : ''
})

onMounted(() => window.addEventListener('keydown', onKey))
onBeforeUnmount(() => {
  window.removeEventListener('keydown', onKey)
  document.body.style.overflow = ''
})
</script>

<template>
  <div class="donate-fab-wrap">
    <button class="donate-fab" title="支持一下" @click="open = true">
      <span class="cup">☕</span>
      <span class="txt">支持我</span>
    </button>
  </div>

  <Teleport to="body">
    <div v-if="open" class="donate-mask" @click.self="close">
      <div class="donate-card" role="dialog" aria-modal="true" aria-label="打赏">
        <button class="donate-close" aria-label="关闭" @click="close">×</button>
        <div class="donate-head">
          <div class="donate-title">请作者喝杯咖啡</div>
          <div class="donate-sub">本站所有内容免费开放，打赏纯属心意，不扫也没关系。</div>
        </div>

        <div class="donate-tabs">
          <button
            v-for="t in tabs"
            :key="t.key"
            :class="{ on: tab === t.key }"
            @click="tab = t.key"
          >
            {{ t.label }}
          </button>
        </div>

        <div class="donate-body">
          <img
            v-for="t in tabs"
            v-show="tab === t.key"
            :key="t.key"
            :src="withBase(t.qr)"
            :alt="`${t.label}收款码`"
            class="donate-qr"
          />
          <p class="donate-hint">{{ tab === 'wechat' ? '微信扫一扫' : '支付宝扫一扫' }}</p>
        </div>

        <div class="donate-foot">
          感谢每一位愿意支持的人，作者头发 ++
          <a :href="withBase('/about/donate')">打赏说明</a>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
.donate-fab-wrap {
  position: fixed;
  right: 18px;
  bottom: 24px;
  z-index: 30;
}
.donate-fab {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 16px;
  border: 0;
  border-radius: 999px;
  background: linear-gradient(135deg, #2563eb, #7c3aed);
  color: #fff;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 8px 24px rgba(37, 99, 235, 0.35);
  transition: transform 0.18s ease, box-shadow 0.18s ease;
}
.donate-fab:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 30px rgba(37, 99, 235, 0.45);
}
.cup {
  font-size: 15px;
}
.donate-mask {
  position: fixed;
  inset: 0;
  z-index: 100;
  background: rgba(15, 23, 42, 0.55);
  backdrop-filter: blur(6px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}
.donate-card {
  position: relative;
  width: min(420px, 100%);
  background: var(--vp-c-bg);
  border-radius: 18px;
  padding: 26px 26px 18px;
  box-shadow: 0 30px 80px rgba(0, 0, 0, 0.3);
  border: 1px solid var(--vp-c-divider);
}
.donate-close {
  position: absolute;
  right: 12px;
  top: 8px;
  border: 0;
  background: transparent;
  font-size: 24px;
  line-height: 1;
  color: var(--vp-c-text-3);
  cursor: pointer;
}
.donate-title {
  font-size: 20px;
  font-weight: 700;
}
.donate-sub {
  margin-top: 6px;
  font-size: 13px;
  color: var(--vp-c-text-2);
  line-height: 1.6;
}
.donate-tabs {
  display: flex;
  gap: 8px;
  margin: 18px 0 12px;
}
.donate-tabs button {
  flex: 1;
  padding: 8px 0;
  border-radius: 10px;
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg-soft);
  color: var(--vp-c-text-2);
  cursor: pointer;
  font-size: 13px;
}
.donate-tabs button.on {
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-soft);
  font-weight: 600;
}
.donate-body {
  text-align: center;
}
.donate-qr {
  width: 264px;
  max-width: 100%;
  border-radius: 12px;
  border: 1px solid var(--vp-c-divider);
}
.donate-hint {
  margin-top: 10px;
  font-size: 12px;
  color: var(--vp-c-text-3);
}
.donate-foot {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px dashed var(--vp-c-divider);
  font-size: 12px;
  color: var(--vp-c-text-3);
  display: flex;
  justify-content: space-between;
  gap: 10px;
}
.donate-foot a {
  color: var(--vp-c-brand-1);
  white-space: nowrap;
}
@media (max-width: 640px) {
  .donate-fab-wrap {
    bottom: 16px;
    right: 12px;
  }
  .donate-fab .txt {
    display: none;
  }
  .donate-fab {
    padding: 12px;
    border-radius: 50%;
  }
}
</style>
