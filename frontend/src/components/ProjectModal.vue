<script setup>
import { computed, reactive } from 'vue'

import { newProject } from '../defaults.js'
import { VERSIONS } from '../options.js'
import { DETAILS } from '../project.js'
import ModalDialog from './ModalDialog.vue'

const props = defineProps({ project: { type: Object, default: null } }) // null = new project
const emit = defineEmits(['close', 'submit'])

const source = props.project ?? newProject()
const form = reactive(Object.fromEntries(DETAILS.map((key) => [key, source[key]])))

const namespaceOk = computed(() => /^[a-z0-9_]+$/.test(form.namespace))
const valid = computed(() => form.name.trim() !== '' && namespaceOk.value)

function submit() {
  if (valid.value) emit('submit', { ...form })
}
</script>

<template>
  <ModalDialog :title="project ? 'Edit Project' : 'New Project'" @close="emit('close')">
    <form class="stack" novalidate @submit.prevent="submit">
      <div class="row">
        <label class="field">
          <span class="field-label">Pack Name</span>
          <input v-model="form.name" class="input" placeholder="My Pack" required autofocus />
        </label>
        <label class="field">
          <span class="field-label">Namespace</span>
          <input
            v-model="form.namespace" class="input mono" placeholder="my_pack" required spellcheck="false"
            :class="{ invalid: form.namespace && !namespaceOk }" :aria-invalid="!!form.namespace && !namespaceOk"
          />
          <span v-if="form.namespace && !namespaceOk" class="error" role="alert">
            Only lowercase letters, digits and underscores
          </span>
        </label>
      </div>
      <div class="row">
        <label class="field">
          <span class="field-label">Pack Version</span>
          <select v-model="form.version" class="input mono">
            <option v-for="version in VERSIONS" :key="version">{{ version }}</option>
          </select>
        </label>
        <label class="field">
          <span class="field-label">Author</span>
          <input v-model="form.author" class="input" placeholder="Your name" />
        </label>
      </div>
      <label class="field">
        <span class="field-label">Description</span>
        <textarea v-model="form.description" class="input" rows="3" placeholder="What does this pack do?" />
      </label>
      <div class="actions">
        <button type="button" class="btn" @click="emit('close')">Cancel</button>
        <button type="submit" class="btn solid" :disabled="!valid">{{ project ? 'Save Changes' : 'Create' }}</button>
      </div>
    </form>
  </ModalDialog>
</template>

<style scoped>
.actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 8px; }
@media (max-width: 480px) { .row { grid-template-columns: 1fr; } }
</style>
