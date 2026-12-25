<script setup>
import { RouterLink } from 'vue-router'

const TOOLS = [
  { tag: 'PT', title: 'Potion Generator', text: 'Build custom potions with effects, colors, and names.', to: '/tools/potion' },
  { tag: 'TX', title: 'Text Generator', text: 'Compose styled text for /tellraw, /title, and /actionbar.', to: '/tools/text' },
  { tag: 'AT', title: 'Armor Trim Preview', text: 'Preview armor trim patterns and palettes on a 3D armor model.' },
]
</script>

<template>
  <div class="tools">
    <h1>Tools</h1>
    <div class="grid">
      <component
        :is="tool.to ? RouterLink : 'div'" v-for="tool in TOOLS" :key="tool.tag" :to="tool.to"
        class="card" :class="{ disabled: !tool.to }" :aria-disabled="tool.to ? undefined : true"
      >
        <span class="tag mono">{{ tool.tag }}</span>
        <div>
          <h2>{{ tool.title }} <span v-if="!tool.to" class="soon">Soon</span></h2>
          <p>{{ tool.text }}</p>
        </div>
      </component>
    </div>
  </div>
</template>

<style scoped>
.tools { width: 100%; max-width: 860px; margin: 0 auto; padding: 40px 24px 56px; }
h1 { margin-bottom: 24px; font-size: 24px; }
.grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
.card { display: flex; gap: 14px; padding: 18px; transition: border-color 0.12s; }
a.card:hover { border-color: var(--border-hover); }
.disabled { opacity: 0.55; cursor: not-allowed; }
.tag { display: grid; flex: none; place-items: center; width: 34px; height: 34px; border: 1px solid var(--accent-border); border-radius: 5px; background: var(--accent-bg); color: var(--accent); font-size: 12px; }
h2 { display: flex; align-items: center; gap: 8px; margin-bottom: 4px; font-size: 14px; }
.card p { font-size: 13px; }
.soon { padding: 1px 6px; border: 1px solid var(--border-hover); border-radius: 4px; color: var(--text); font-size: 10px; font-weight: 500; }
@media (max-width: 640px) {
  .tools { padding: 28px 16px 40px; }
  .grid { grid-template-columns: minmax(0, 1fr); }
}
</style>
