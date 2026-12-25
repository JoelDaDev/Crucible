<script setup>
defineProps({ title: { type: String, required: true } })
</script>

<template>
  <section>
    <h3 class="section-label">{{ title }}</h3>
    <div class="stack"><slot /></div>
  </section>
</template>

<style scoped>
section { padding: 18px 20px; }
section + section { border-top: 1px solid var(--border); }
h3 { margin-bottom: 12px; }
</style>
