<script setup>
import { onBeforeUnmount, ref, watch } from 'vue'

import { post } from '../api.js'
import { platform } from '../platform.js'

const props = defineProps({
  endpoint: { type: String, required: true },
  data: { type: Object, required: true },
})

const status = ref('loading') // loading | ready | unwritten | error
const output = ref('')
const copyLabel = ref('Copy')
let timer
let copyTimer
let latest = 0

async function generate(json) {
  const request = ++latest
  let next
  try {
    next = ['ready', (await post(props.endpoint, json)).command]
  } catch (error) {
    next = error.status === 501 ? ['unwritten', 'Generator not written yet'] : ['error', error.message]
  }
  if (request === latest) [status.value, output.value] = next
}

watch(() => JSON.stringify(props.data), (json, previous) => {
  clearTimeout(timer)
  latest++ // whatever is still on its way is outdated
  if (status.value === 'ready') status.value = 'loading'
  timer = setTimeout(generate, previous === undefined ? 0 : 250, json)
}, { immediate: true })

async function copy() {
  try {
    await platform.copyText(output.value)
    copyLabel.value = '✓ Copied'
  } catch {
    copyLabel.value = '✕ Failed'
  }
  clearTimeout(copyTimer)
  copyTimer = setTimeout(() => (copyLabel.value = 'Copy'), 1500)
}

onBeforeUnmount(() => {
  clearTimeout(timer)
  clearTimeout(copyTimer)
})
</script>

<template>
  <section class="card">
    <header>
      <h2 class="section-label">Command</h2>
      <button type="button" class="btn small" :disabled="status !== 'ready'" @click="copy">{{ copyLabel }}</button>
    </header>
    <div class="output" :class="[status, { mono: status === 'ready' || status === 'loading' }]" aria-live="polite">{{ output }}</div>
  </section>
</template>

<style scoped>
header { display: flex; align-items: center; justify-content: space-between; padding: 8px 8px 8px 14px; border-bottom: 1px solid var(--border); }
.output { min-height: 72px; max-height: 50vh; padding: 14px; overflow: auto; font-size: 13px; overflow-wrap: anywhere; white-space: pre-wrap; }
.ready, .loading { color: var(--text-h); }
.error { color: var(--danger); }
</style>
