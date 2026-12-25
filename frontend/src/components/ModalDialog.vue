<script setup>
import { onBeforeUnmount, onMounted, ref, useId } from 'vue'

// The native <dialog> provides the focus trap, the backdrop and restoring focus.
defineProps({ title: { type: String, required: true }, width: { type: Number, default: 560 } })
const emit = defineEmits(['close'])

const el = ref(null)
const titleId = useId()
onMounted(() => el.value.showModal())
onBeforeUnmount(() => el.value.close())
</script>

<template>
  <!-- Escape must not reach the editor panel behind the dialog. -->
  <dialog
    ref="el" :aria-labelledby="titleId" :style="{ width: `${width}px` }"
    @cancel.prevent="emit('close')" @keydown.esc.stop.prevent="emit('close')"
  >
    <h2 :id="titleId">{{ title }}</h2>
    <slot />
  </dialog>
</template>

<style scoped>
dialog {
  max-width: calc(100vw - 32px);
  max-height: calc(100dvh - 32px);
  padding: 24px;
  overflow: auto;
  border: 1px solid var(--border);
  border-radius: 10px;
  background: var(--input);
  color: var(--text);
  text-align: left;
  box-shadow: 0 16px 48px rgba(0, 0, 0, 0.6);
}
dialog::backdrop { background: rgba(0, 0, 0, 0.65); }
h2 { margin-bottom: 18px; font-size: 17px; }
</style>
