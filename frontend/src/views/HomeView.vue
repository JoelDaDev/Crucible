<script setup>
import { onMounted, ref } from 'vue'

import { confirmDiscard, loadProject, startProject } from '../actions.js'
import { get } from '../api.js'
import ProjectModal from '../components/ProjectModal.vue'

const version = ref('')
const creating = ref(false)

onMounted(async () => {
  try {
    version.value = (await get('/api/version')).version
  } catch {
    // The page works without it.
  }
})

async function openModal() {
  if (await confirmDiscard()) creating.value = true
}

function create(details) {
  creating.value = false
  startProject(details)
}
</script>

<template>
  <div class="home">
    <h1>Crucible</h1>
    <p class="version mono">{{ version && `version ${version}` }}</p>
    <div class="actions">
      <button type="button" class="btn solid" @click="openModal">New Project</button>
      <button type="button" class="btn outline" @click="loadProject">Load Project</button>
    </div>
    <p class="hint">Create a new project or load a .crucible.json file.</p>
    <ProjectModal v-if="creating" @close="creating = false" @submit="create" />
  </div>
</template>

<style scoped>
.home { display: flex; flex: 1; flex-direction: column; align-items: center; justify-content: center; padding: 32px 16px; text-align: center; }
h1 { font-size: 5rem; font-weight: 700; letter-spacing: -0.05em; line-height: 1; }
.version { min-height: 20px; margin-top: 14px; font-size: 13px; }
.actions { display: flex; gap: 10px; margin: 32px 0 16px; }
.actions .btn { padding: 10px 22px; font-size: 14px; }
.hint { font-size: 12px; }
@media (max-width: 480px) { h1 { font-size: 4rem; } }
</style>
