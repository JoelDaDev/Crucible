<script setup>
import { computed, onBeforeUnmount, ref, shallowRef, watch } from 'vue'

import { checkProject, exportPack, saveProject } from '../actions.js'
import { badges, CATEGORIES } from '../categories.js'
import AppIcon from '../components/AppIcon.vue'
import EntryPanel from '../components/EntryPanel.vue'
import EntryThumbnail from '../components/EntryThumbnail.vue'
import GameDataNotice from '../components/GameDataNotice.vue'
import ProblemsDialog from '../components/ProblemsDialog.vue'
import ProjectModal from '../components/ProjectModal.vue'
import { ask, toast } from '../dialogs.js'
import { loadGameData } from '../gamedata.js'
import { isDesktop } from '../platform.js'
import { deleteEntry, dirty, duplicateEntry, state, updateDetails } from '../project.js'

const category = shallowRef(CATEGORIES[0])
const entries = computed(() => state.project?.[category.value.key])
const noun = computed(() => category.value.singular.toLowerCase())

// --- Search and sorting only affect what is shown, never the project.
const SORTS = {
  added: { label: 'Order added' },
  newest: { label: 'Newest first', apply: (list) => list.reverse() },
  name: { label: 'Name', apply: (list) => list.sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true })) },
  id: { label: 'ID', apply: (list) => list.sort((a, b) => a.id.localeCompare(b.id, undefined, { numeric: true })) },
}
const query = ref('')
const sort = ref('added')

/** Every word has to appear in the name or the ID. */
function matches(entry) {
  const text = `${entry.name} ${entry.id}`.toLowerCase()
  const words = query.value.toLowerCase().replace(`${state.project.namespace}:`, '').split(/\s+/)
  return words.every((word) => text.includes(word))
}
const shown = computed(() => {
  const list = entries.value.filter(matches)
  return SORTS[sort.value].apply?.(list) ?? list
})
// A new entry should not be hidden by the search.
watch(() => entries.value?.length, (now, before) => {
  if (now > before && !matches(entries.value.at(-1))) query.value = ''
})

watch(() => state.project?.version, (version) => version && loadGameData(version), { immediate: true })

// --- Editor panel. `id` remounts it, so every opening starts from a fresh copy.
const panel = shallowRef(null) // { id, source, initial }
let panelId = 0
const openPanel = (source, initial = null) => (panel.value = { id: ++panelId, source, initial })
const duplicate = (entry) => openPanel(null, duplicateEntry(category.value.key, entry))
const closePanel = () => (panel.value = null)

function show(next) {
  if (next === category.value) return
  closePanel()
  query.value = ''
  category.value = next
}

async function remove(entry) {
  const confirmed = await ask({
    title: `Delete ${noun.value}?`,
    message: `"${entry.name}" will be removed from the project.`,
    confirm: 'Delete',
    danger: true,
  })
  if (!confirmed) return
  if (panel.value?.source === entry) closePanel()
  deleteEntry(category.value.key, entry)
}

// --- Sidebar actions
const editingDetails = ref(false)
function saveDetails(details) {
  updateDetails(details)
  editingDetails.value = false
}

const exporting = ref(false)
const checkResult = shallowRef(null) // shown in a dialog if there are problems
async function runExport({ check = true } = {}) {
  exporting.value = true
  checkResult.value = null
  const result = check ? await checkProject() : null
  if (result?.problems.length) checkResult.value = result
  else if (result || !check) await exportPack({ idsChecked: result?.idsChecked })
  exporting.value = false
}

function openProblem(target, entry) {
  checkResult.value = null
  show(target)
  query.value = ''
  openPanel(entry)
}

const saving = ref(false)
const saveResult = ref('')
let resultTimer
async function save(saveAs) {
  saving.value = true
  try {
    saveResult.value = (await saveProject(saveAs)) ? '✓ Saved' : ''
  } catch (error) {
    saveResult.value = '✕ Failed'
    toast(`Could not save. ${error.message}`, { error: true })
  }
  saving.value = false
  clearTimeout(resultTimer)
  resultTimer = setTimeout(() => (saveResult.value = ''), 1800)
}
onBeforeUnmount(() => clearTimeout(resultTimer))
</script>

<template>
  <div v-if="state.project" class="editor">
    <aside class="sidebar">
      <button type="button" class="project" title="Edit project details" @click="editingDetails = true">
        <span class="name">
          <span>{{ state.project.name }}</span>
          <span v-if="dirty" class="dot" role="img" aria-label="Unsaved changes" title="Unsaved changes" />
        </span>
        <span class="namespace mono">{{ state.project.namespace }}</span>
      </button>

      <nav aria-label="Categories">
        <button
          v-for="item in CATEGORIES" :key="item.key" type="button" :class="{ selected: item === category }"
          :aria-current="item === category ? 'page' : undefined" @click="show(item)"
        >
          <AppIcon :name="item.icon" />
          <span class="label">{{ item.label }}</span>
          <span v-if="state.project[item.key].length" class="count mono">{{ state.project[item.key].length }}</span>
        </button>
      </nav>

      <div class="actions">
        <button type="button" class="btn solid" :disabled="exporting" @click="runExport()">
          {{ exporting ? 'Exporting…' : 'Export Pack' }}
        </button>
        <button type="button" class="btn outline" :disabled="saving" aria-live="polite" @click="save(false)">
          {{ saveResult || 'Save Project' }}
        </button>
        <button v-if="isDesktop" type="button" class="btn" :disabled="saving" @click="save(true)">Save As</button>
        <RouterLink to="/" class="home">← Home</RouterLink>
      </div>
    </aside>

    <main>
      <header>
        <h1>{{ category.label }}</h1>
        <button type="button" class="btn solid" @click="openPanel(null)">+ New {{ category.singular }}</button>
      </header>
      <div class="content">
        <GameDataNotice />
        <div v-if="entries.length" class="filters">
          <input
            v-model="query" type="search" class="input" :placeholder="`Search ${category.label.toLowerCase()}`"
            :aria-label="`Search ${category.label.toLowerCase()}`" autocomplete="off" spellcheck="false"
            @keydown.esc="query && ($event.preventDefault(), (query = ''))"
          />
          <select v-model="sort" class="input" aria-label="Sort by">
            <option v-for="({ label }, key) in SORTS" :key="key" :value="key">{{ label }}</option>
          </select>
        </div>
        <p v-if="entries.length && !shown.length" class="none" role="status">Nothing matches "{{ query.trim() }}".</p>
        <div v-if="entries.length" class="grid">
          <article v-for="entry in shown" :key="entry.id" class="card" :class="{ editing: panel?.source === entry }">
            <div class="title">
              <div>
                <h2>{{ entry.name }}</h2>
                <p class="id mono">{{ state.project.namespace }}:{{ entry.id }}</p>
              </div>
              <EntryThumbnail v-if="category.thumbnail?.(entry)" :asset="category.thumbnail(entry)" />
            </div>
            <p v-if="badges(category, entry).length" class="badges">
              <span v-for="badge in badges(category, entry)" :key="badge" class="mono">{{ badge }}</span>
            </p>
            <p class="summary">{{ category.summary(entry) }}</p>
            <div class="buttons">
              <button type="button" class="btn small" :aria-label="`Edit ${entry.name}`" @click="openPanel(entry)">Edit</button>
              <button type="button" class="btn small" :aria-label="`Duplicate ${entry.name}`" @click="duplicate(entry)">Duplicate</button>
              <button type="button" class="btn small danger" :aria-label="`Delete ${entry.name}`" @click="remove(entry)">Delete</button>
            </div>
          </article>
        </div>
        <div v-else class="empty">
          <AppIcon :name="category.icon" :size="44" />
          <h2>No {{ category.label.toLowerCase() }} yet</h2>
          <p>Click the button above to add your first {{ noun }}.</p>
        </div>
      </div>
    </main>

    <EntryPanel
      v-if="panel" :key="panel.id" :category="category" :source="panel.source" :initial="panel.initial"
      @close="closePanel"
    />
    <ProblemsDialog
      v-if="checkResult" :result="checkResult" @close="checkResult = null" @export="runExport({ check: false })"
      @open="openProblem"
    />
    <ProjectModal v-if="editingDetails" :project="state.project" @close="editingDetails = false" @submit="saveDetails" />
  </div>
</template>

<style scoped>
.editor { display: flex; height: 100dvh; overflow: hidden; }

.sidebar { display: flex; flex: none; flex-direction: column; width: 220px; border-right: 1px solid var(--border); background: var(--surface); overflow-y: auto; }
.project { flex: none; padding: 14px 16px; border: 0; border-bottom: 1px solid var(--border); background: none; text-align: left; }
.project:hover { background: var(--input); }
.project:focus-visible, nav button:focus-visible { outline-offset: -2px; }
.name { display: flex; align-items: center; gap: 7px; color: var(--text-h); font-weight: 600; }
.name span:first-child, .namespace { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.namespace { display: block; font-size: 12px; }
.dot { flex: none; width: 7px; height: 7px; border-radius: 50%; background: var(--accent); }

nav { display: flex; flex: 1; flex-direction: column; gap: 2px; padding: 10px 8px; }
nav button { display: flex; align-items: center; gap: 10px; padding: 7px 10px; border: 0; border-radius: 6px; background: none; font-size: 13px; text-align: left; transition: color 0.12s, background-color 0.12s; }
nav button:hover { color: var(--text-h); }
nav button.selected { background: var(--accent-bg); color: var(--accent); }
.label { flex: 1; }
.count { font-size: 11px; }

.actions { display: flex; flex-direction: column; gap: 8px; padding: 14px 16px; border-top: 1px solid var(--border); }
.home { padding: 4px; font-size: 13px; text-align: center; transition: color 0.12s; }
.home:hover { color: var(--text-h); }

main { flex: 1; min-width: 0; overflow-y: auto; }
main header { position: sticky; top: 0; z-index: 5; display: flex; align-items: center; justify-content: space-between; gap: 12px; height: 56px; padding: 0 20px; border-bottom: 1px solid var(--border); background: var(--bg); }
h1 { font-size: 16px; }
.content { display: flex; flex-direction: column; gap: 16px; padding: 20px; }

.filters { display: flex; flex-wrap: wrap; gap: 8px; }
.filters input { flex: 1 1 160px; max-width: 320px; }
.filters select { flex: 0 1 150px; }
.none { font-size: 13px; }

.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(250px, 100%), 1fr)); gap: 12px; }
.card { display: flex; flex-direction: column; min-width: 0; padding: 14px; transition: border-color 0.12s; }
.card:hover { border-color: var(--border-hover); }
.card.editing { border-color: var(--accent-border); }
.title { display: flex; justify-content: space-between; gap: 10px; }
.title > div { min-width: 0; }
.card h2 { font-size: 14px; overflow-wrap: anywhere; }
.id { font-size: 12px; overflow-wrap: anywhere; }
.badges { display: flex; gap: 5px; margin-top: 8px; }
.badges span { padding: 1px 6px; border-radius: 4px; background: var(--accent-bg); color: var(--accent); font-size: 10px; }
.summary { margin-top: 8px; font-size: 12px; overflow-wrap: anywhere; }
.buttons { display: flex; flex-wrap: wrap; gap: 6px; margin-top: auto; padding-top: 12px; }

.empty { display: flex; flex-direction: column; align-items: center; padding: 14vh 16px 0; text-align: center; font-size: 13px; }
.empty svg { opacity: 0.35; }
.empty h2 { margin: 14px 0 4px; font-size: 15px; }
</style>
