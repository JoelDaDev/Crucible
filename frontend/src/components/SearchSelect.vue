<script setup>
import { computed, nextTick, onBeforeUnmount, ref, useId, watch } from 'vue'

// A text input with suggestions. Any typed value is accepted; without options it is
// simply a text input.
defineOptions({ inheritAttrs: false })
const props = defineProps({
  modelValue: { type: String, required: true },
  options: { type: Array, default: () => [] },
})
const emit = defineEmits(['update:modelValue', 'enter'])

const LIMIT = 60
const listId = useId()
const input = ref(null)
const list = ref(null)
const open = ref(false)
const query = ref('') // what was typed since opening; an existing value does not filter
const active = ref(-1)
const place = ref({})

const matches = computed(() => {
  if (!open.value) return []
  const wanted = query.value.trim().toLowerCase().replace(/\s+/g, '_')
  if (!wanted) return props.options.slice(0, LIMIT)
  // `#planks` finds `#minecraft:planks`.
  const tagsOnly = wanted.startsWith('#') && !wanted.includes(':')
  const text = tagsOnly ? wanted.slice(1) : wanted
  const starts = []
  const contains = []
  for (const option of props.options) {
    if (tagsOnly && !option.startsWith('#')) continue
    const at = option.indexOf(text)
    if (at < 0) continue
    if (at === 0 || option[at - 1] === ':') starts.push(option)
    else contains.push(option)
    if (starts.length === LIMIT) break
  }
  return [...starts, ...contains].slice(0, LIMIT)
})
const showing = computed(() => matches.value.length > 0)

function position() {
  const box = input.value.getBoundingClientRect()
  const width = Math.max(box.width, 240)
  const below = innerHeight - box.bottom - 12
  const above = box.top - 12
  const up = below < 200 && above > below
  place.value = {
    left: `${Math.max(8, Math.min(box.left, innerWidth - width - 8))}px`,
    width: `${width}px`,
    maxHeight: `${Math.min(260, up ? above : below)}px`,
    ...(up ? { bottom: `${innerHeight - box.top + 4}px` } : { top: `${box.bottom + 4}px` }),
  }
}

function show() {
  if (open.value) return
  query.value = ''
  active.value = -1
  open.value = true
  position()
}

function type(event) {
  emit('update:modelValue', event.target.value)
  show()
  query.value = event.target.value
  active.value = -1
}

function pick(option) {
  emit('update:modelValue', option)
  open.value = false
}

async function move(step) {
  if (!open.value) show()
  const count = matches.value.length
  if (!count) return
  active.value = active.value < 0 ? (step > 0 ? 0 : count - 1) : (active.value + step + count) % count
  await nextTick()
  list.value?.children[active.value]?.scrollIntoView({ block: 'nearest' })
}

function enter() {
  if (showing.value && active.value >= 0) {
    pick(matches.value[active.value])
  } else {
    open.value = false
    emit('enter')
  }
}

function escape(event) {
  if (!showing.value) return
  event.stopPropagation() // close only the dropdown, not the panel around it
  event.preventDefault()
  open.value = false
}

function toggleListeners(on) {
  const change = on ? addEventListener : removeEventListener
  change('scroll', position, true)
  change('resize', position)
}
watch(open, toggleListeners)
onBeforeUnmount(() => toggleListeners(false))
</script>

<template>
  <input
    ref="input" v-bind="$attrs" class="input mono" type="text" autocomplete="off" spellcheck="false"
    role="combobox" aria-autocomplete="list" :aria-expanded="showing" :aria-controls="listId"
    :aria-activedescendant="showing && active >= 0 ? `${listId}-${active}` : undefined"
    :value="modelValue"
    @input="type" @focus="show" @click="show" @blur="open = false"
    @keydown.down.prevent="move(1)" @keydown.up.prevent="move(-1)"
    @keydown.enter.prevent="enter" @keydown.esc="escape"
  />
  <Teleport to="body">
    <ul v-if="showing" :id="listId" ref="list" role="listbox" class="options mono" :style="place" @mousedown.prevent>
      <li
        v-for="(option, i) in matches" :id="`${listId}-${i}`" :key="option" role="option"
        :aria-selected="i === active" :class="{ active: i === active }"
        @click="pick(option)" @mousemove="active = i"
      >{{ option }}</li>
    </ul>
  </Teleport>
</template>

<style scoped>
.input { font-size: 12px; }
.options {
  position: fixed;
  z-index: 30;
  margin: 0;
  padding: 4px;
  overflow-y: auto;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: var(--input);
  color: var(--text-h);
  font-size: 12px;
  list-style: none;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
}
li { padding: 5px 8px; border-radius: 4px; cursor: pointer; overflow-wrap: anywhere; }
li.active { background: var(--accent-bg); color: var(--accent); }
</style>
