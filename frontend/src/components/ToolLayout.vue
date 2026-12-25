<script setup>
defineProps({ title: { type: String, required: true } })
</script>

<template>
  <div class="tool">
    <RouterLink to="/tools" class="back">← Tools</RouterLink>
    <h1>{{ title }}</h1>
    <div class="columns">
      <div class="controls"><slot /></div>
      <div class="side"><slot name="side" /></div>
    </div>
  </div>
</template>

<style scoped>
.tool { width: 100%; max-width: 1140px; margin: 0 auto; padding: 32px 24px 56px; }
.back { font-size: 13px; transition: color 0.12s; }
.back:hover { color: var(--accent); }
h1 { margin: 10px 0 24px; font-size: 24px; }
.columns { display: grid; grid-template-columns: minmax(0, 1fr) 380px; gap: 28px; align-items: start; }
.controls { display: flex; flex-direction: column; gap: 18px; }
.side { position: sticky; top: 76px; display: flex; flex-direction: column; gap: 16px; }
@media (max-width: 860px) {
  .columns { grid-template-columns: minmax(0, 1fr); }
  .side { position: static; }
}
@media (max-width: 480px) { .tool { padding: 24px 16px 40px; } }
</style>
