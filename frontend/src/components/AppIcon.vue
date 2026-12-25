<script setup>
defineProps({ name: { type: String, required: true }, size: { type: Number, default: 16 } })

const PATHS = {
  cube: 'M12 3l8 4.5v9L12 21l-8-4.5v-9L12 3zM4 7.5l8 4.5 8-4.5M12 12v9',
  gem: 'M7 4h10l4 6-9 10L3 10l4-6zM3 10h18M9 10l3 10 3-10-3-6-3 6z',
  grid: 'M4 4h16v16H4zM4 9.33h16M4 14.67h16M9.33 4v16M14.67 4v16',
  image: 'M4 4h16v16H4zM4 16l5-5 4 4 2-2 5 5M15.5 9h.01',
  tower: 'M5 21V8h14v13M3 21h18M5 8V4h3v2h2.5V4h3v2H16V4h3v4M10 21v-5a2 2 0 0 1 4 0v5',
  shield: 'M12 3l8 3v6c0 4.5-3.2 7.6-8 9-4.8-1.4-8-4.5-8-9V6l8-3z',
  upload: 'M12 16V5M7.5 9.5L12 5l4.5 4.5M5 19h14',
  close: 'M6 6l12 12M18 6L6 18',
  plus: 'M12 5v14M5 12h14',
}
</script>

<template>
  <svg
    :width="size" :height="size" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"
  >
    <path :d="PATHS[name]" />
  </svg>
</template>

<style scoped>
svg { flex: none; }
</style>
