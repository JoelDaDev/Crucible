<script setup>
import { computed } from 'vue'

import { CATEGORIES } from '../categories.js'
import { state } from '../project.js'
import ModalDialog from './ModalDialog.vue'

// The result of /api/check.
const props = defineProps({ result: { type: Object, required: true } })
const emit = defineEmits(['close', 'export', 'open'])

const LEVELS = [
  { level: 'error', label: 'Errors', hint: 'These break something in the game and can stop a world from loading.' },
  { level: 'warning', label: 'Warnings', hint: 'These work, but may not be what you want.' },
]

const groups = computed(() => LEVELS.map((group) => ({
  ...group,
  problems: props.result.problems.filter((p) => p.level === group.level).map((problem) => {
    const category = CATEGORIES.find((c) => c.key === problem.category)
    return { message: problem.message, category, entry: category && state.project[category.key][problem.index] }
  }),
})).filter((group) => group.problems.length))

const hasErrors = computed(() => groups.value[0]?.level === 'error')
</script>

<template>
  <ModalDialog title="Check before exporting" :width="620" @close="emit('close')">
    <div class="list">
      <section v-for="group in groups" :key="group.level" :class="`${group.level}s`">
        <h3>{{ group.label }} ({{ group.problems.length }})</h3>
        <p>{{ group.hint }}</p>
        <ul>
          <li v-for="(problem, i) in group.problems" :key="i">
            <button v-if="problem.entry" type="button" @click="emit('open', problem.category, problem.entry)">
              <span class="where">{{ problem.category.singular }} · {{ problem.entry.name }}</span>
              {{ problem.message }}
            </button>
            <div v-else>{{ problem.message }}</div>
          </li>
        </ul>
      </section>
    </div>
    <p v-if="!result.idsChecked" class="note">Not all vanilla IDs were checked, because game data is missing or out of date.</p>
    <p v-if="!result.recipesChecked" class="note">Clashes with vanilla recipes were not checked, because game data is missing.</p>
    <p v-if="!result.canExport" class="note">Fix the errors to export the pack.</p>
    <div class="actions">
      <button type="button" class="btn" @click="emit('close')">Back</button>
      <button
        v-if="result.canExport" type="button" class="btn" :class="hasErrors ? 'danger' : 'solid'"
        @click="emit('export')"
      >
        Export Anyway
      </button>
    </div>
  </ModalDialog>
</template>

<style scoped>
.list { display: flex; flex-direction: column; gap: 18px; max-height: 55vh; overflow: auto; }
h3 { font-size: 13px; }
.errors h3 { color: var(--danger); }
.warnings h3 { color: var(--accent); }
section p, .note { font-size: 12px; }
ul { display: flex; flex-direction: column; gap: 6px; margin: 8px 0 0; padding: 0; list-style: none; }
li > * { display: block; width: 100%; padding: 8px 10px; border: 1px solid var(--border); border-radius: 6px; background: var(--surface); color: var(--text-h); font-size: 13px; text-align: left; overflow-wrap: anywhere; }
li button:hover { border-color: var(--border-hover); }
li button:focus-visible { outline-offset: -2px; }
.where { display: block; margin-bottom: 2px; color: var(--text); font-size: 12px; }
.note { margin-top: 14px; }
.actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 22px; }
</style>
