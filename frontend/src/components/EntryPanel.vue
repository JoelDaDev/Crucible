<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, provide, reactive, ref, watch } from 'vue'

import { entryErrors } from '../categories.js'
import { toast } from '../dialogs.js'
import { clone, saveEntry, state } from '../project.js'
import { namespaceRename, renameIn } from '../references.js'
import AppIcon from './AppIcon.vue'

const props = defineProps({
  category: { type: Object, required: true },
  source: { type: Object, default: null }, // the saved entry, or null for a new one
  initial: { type: Object, default: null }, // what a new entry starts with, instead of the defaults
})
const emit = defineEmits(['close'])

const el = ref(null)
const isNew = props.source === null
// A deep copy: nothing reaches the project until it is saved.
const draft = reactive(isNew ? props.initial ?? props.category.create() : clone(props.source))
const attempted = ref(false)
const errors = computed(() =>
  entryErrors(props.category, draft, state.project[props.category.key].filter((e) => e !== props.source)))

provide('entry', { draft, category: props.category, isNew, errors, attempted })

// The project's details can be edited while this panel is open.
watch(() => state.project?.namespace, (now, before) => {
  if (now) renameIn(draft, namespaceRename(state.project, before, now))
})

async function save() {
  attempted.value = true
  const [first] = Object.keys(errors.value)
  if (first) {
    await nextTick()
    el.value.querySelector(`[data-field="${first}"]`).focus()
    return
  }
  const entry = clone(draft)
  props.category.finish?.(entry)
  const updated = saveEntry(props.category.key, props.source, entry)
  if (updated) toast(`Also updated the ID in ${updated} ${updated === 1 ? 'entry that uses' : 'entries that use'} it.`)
  emit('close')
}

function onKeydown(event) {
  if (event.key === 'Escape' && !event.defaultPrevented) emit('close')
}
let opener
onMounted(() => {
  opener = document.activeElement
  window.addEventListener('keydown', onKeydown)
  const name = el.value.querySelector('[data-field="name"]')
  name.focus()
  if (props.initial) name.select() // a copy usually gets another name
})
onBeforeUnmount(() => {
  window.removeEventListener('keydown', onKeydown)
  if (el.value.contains(document.activeElement)) opener?.focus()
})
</script>

<template>
  <aside ref="el" :aria-label="`${isNew ? 'New' : 'Edit'} ${category.singular}`">
    <form novalidate @submit.prevent="save">
      <header>
        <h2>{{ isNew ? 'New' : 'Edit' }} {{ category.singular }}</h2>
        <button type="button" class="icon-btn" aria-label="Close" @click="emit('close')"><AppIcon name="close" /></button>
      </header>
      <div class="body"><component :is="category.panel" :draft="draft" /></div>
      <footer>
        <button type="button" class="btn" @click="emit('close')">Cancel</button>
        <button type="submit" class="btn solid">{{ isNew ? `Create ${category.singular}` : 'Save Changes' }}</button>
      </footer>
    </form>
  </aside>
</template>

<style scoped>
aside { width: 360px; min-height: 0; border-left: 1px solid var(--border); background: var(--surface); }
form { display: flex; flex-direction: column; height: 100%; }
header { display: flex; align-items: center; justify-content: space-between; height: 56px; padding: 0 14px 0 20px; border-bottom: 1px solid var(--border); }
h2 { font-size: 15px; }
.body { flex: 1; overflow-y: auto; }
footer { display: flex; justify-content: flex-end; gap: 8px; padding: 12px 20px; border-top: 1px solid var(--border); }
</style>
