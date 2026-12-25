<script setup>
import { computed, inject, ref } from 'vue'

import { slug } from '../categories.js'
import { state } from '../project.js'

// The Name and ID inputs every panel starts with. EntryPanel provides the context.
defineProps({ nameLabel: String, idLabel: String, namePlaceholder: String, idPlaceholder: String })
const { draft, category, isNew, errors, attempted } = inject('entry')

const idEdited = ref(!isNew)

function typeName(event) {
  draft.name = event.target.value
  if (!idEdited.value) draft.id = slug(category, draft.name)
}

function typeId(event) {
  draft.id = event.target.value
  idEdited.value = true
}

// "Required" only shows once saving was attempted; anything else shows as you type.
const shown = computed(() =>
  Object.fromEntries(Object.entries(errors.value)
    .filter(([, error]) => attempted.value || !error.required)
    .map(([key, error]) => [key, error.text])))
</script>

<template>
  <label class="field">
    <span class="field-label">{{ nameLabel }}</span>
    <input
      class="input" data-field="name" :value="draft.name" :placeholder="namePlaceholder"
      :class="{ invalid: shown.name }" :aria-invalid="!!shown.name" @input="typeName"
    />
    <span v-if="shown.name" class="error" role="alert">{{ shown.name }}</span>
  </label>
  <label class="field">
    <span class="field-label">{{ idLabel }}</span>
    <span class="id" :class="{ invalid: shown.id }">
      <span class="prefix mono" :title="state.project.namespace">{{ state.project.namespace }}:</span>
      <input
        class="mono" data-field="id" :value="draft.id" :placeholder="idPlaceholder" spellcheck="false"
        autocomplete="off" :aria-invalid="!!shown.id" @input="typeId"
      />
    </span>
    <span v-if="shown.id" class="error" role="alert">{{ shown.id }}</span>
  </label>
</template>

<style scoped>
.id {
  display: flex;
  overflow: hidden;
  border: 1px solid var(--border);
  border-radius: 5px;
  background: var(--input);
  transition: border-color 0.12s;
}
.id:hover { border-color: var(--border-hover); }
.id:focus-within { border-color: var(--accent-border); }
.id.invalid { border-color: var(--danger); }
.prefix {
  max-width: 50%;
  padding: 7px 0 7px 10px;
  overflow: hidden;
  font-size: 13px;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.id input {
  flex: 1;
  min-width: 0;
  padding: 7px 10px 7px 1px;
  border: 0;
  outline: none;
  background: none;
  color: var(--text-h);
  font-size: 13px;
}
.id input::placeholder { color: var(--text); opacity: 0.6; }
</style>
