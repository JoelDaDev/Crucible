<script setup>
import { answer, ui } from '../dialogs.js'
import ModalDialog from './ModalDialog.vue'
</script>

<template>
  <ModalDialog v-if="ui.dialog" :title="ui.dialog.title" :width="440" @close="answer(false)">
    <p v-if="ui.dialog.message">{{ ui.dialog.message }}</p>
    <ul v-if="ui.dialog.list">
      <li v-for="(line, i) in ui.dialog.list" :key="i">{{ line }}</li>
    </ul>
    <div class="actions">
      <button v-if="ui.dialog.cancel" type="button" class="btn" @click="answer(false)">{{ ui.dialog.cancel }}</button>
      <button type="button" class="btn" :class="ui.dialog.danger ? 'danger' : 'solid'" @click="answer(true)">
        {{ ui.dialog.confirm }}
      </button>
    </div>
  </ModalDialog>
</template>

<style scoped>
p { overflow-wrap: anywhere; }
ul { max-height: 40vh; margin-top: 12px; padding-left: 18px; overflow: auto; color: var(--text-h); font-size: 13px; overflow-wrap: anywhere; }
li + li { margin-top: 6px; }
.actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 22px; }
</style>
