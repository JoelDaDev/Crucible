<script setup>
import { nextTick, ref, watch } from 'vue'

// Always emits a valid number: an empty input means the default, and out-of-range values
// are clamped. The visible text only snaps to that number on blur.
const props = defineProps({
  modelValue: { type: Number, required: true },
  fallback: { type: Number, required: true },
  min: { type: Number, default: -Number.MAX_SAFE_INTEGER },
  max: { type: Number, default: Number.MAX_SAFE_INTEGER },
  step: { type: Number, default: 1 },
  decimal: Boolean,
})
const emit = defineEmits(['update:modelValue'])

const text = ref(String(props.modelValue))

function parse(value) {
  let number = Number.parseFloat(value)
  if (!Number.isFinite(number)) return props.fallback
  if (!props.decimal) number = Math.round(number)
  return Math.min(props.max, Math.max(props.min, number))
}

watch(() => props.modelValue, (value) => {
  if (parse(text.value) !== value) text.value = String(value)
})

function type(event) {
  text.value = event.target.value
  emit('update:modelValue', parse(text.value))
}

async function blur(event) {
  const value = parse(event.target.value)
  emit('update:modelValue', value)
  text.value = String(value)
  await nextTick()
  event.target.value = text.value // covers input the browser reports as "", such as "-"
}
</script>

<template>
  <input
    type="number" class="input" :value="text" :step="step" :inputmode="decimal ? 'decimal' : 'numeric'"
    :min="min === -Number.MAX_SAFE_INTEGER ? undefined : min"
    :max="max === Number.MAX_SAFE_INTEGER ? undefined : max"
    @input="type" @blur="blur"
  />
</template>
