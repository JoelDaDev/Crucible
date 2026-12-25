<script setup>
import { useId } from 'vue'

// Radio buttons, so arrow keys work as expected.
defineProps({ options: { type: Array, required: true }, label: { type: String, required: true } })
const model = defineModel({ type: String, required: true })
const name = useId()
</script>

<template>
  <div class="segmented" role="radiogroup" :aria-label="label">
    <label v-for="option in options" :key="option.value" :class="{ selected: model === option.value }">
      <input v-model="model" type="radio" :name="name" :value="option.value" />
      {{ option.label }}
    </label>
  </div>
</template>

<style scoped>
.segmented { display: flex; border: 1px solid var(--border); border-radius: 6px; background: var(--input); }
label {
  position: relative;
  flex: 1;
  padding: 6px 8px;
  border-radius: 5px;
  color: var(--text);
  font-size: 12px;
  text-align: center;
  cursor: pointer;
  transition: color 0.12s, background-color 0.12s;
}
label + label { border-left: 1px solid var(--border); }
label:hover { color: var(--text-h); }
label.selected { background: var(--accent-bg); color: var(--accent); }
label:has(:focus-visible) { outline: 2px solid var(--accent); outline-offset: 1px; z-index: 1; }
input { position: absolute; inset: 0; margin: 0; opacity: 0; cursor: pointer; }
</style>
