<script setup>
import { ui } from '../dialogs.js'
import AppIcon from './AppIcon.vue'
</script>

<template>
  <div class="region" role="status">
    <div v-if="ui.toast" class="toast" :class="{ failed: ui.toast.error }">
      <span>{{ ui.toast.text }}</span>
      <button type="button" class="icon-btn" aria-label="Dismiss" @click="ui.toast = null">
        <AppIcon name="close" :size="14" />
      </button>
    </div>
  </div>
</template>

<style scoped>
/* Toasts only appear in the editor: stay between the sidebar and the entry panel at any width. */
.region { position: fixed; bottom: 16px; left: 236px; z-index: 20; width: max-content; max-width: 348px; }
.toast {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 9px 8px 9px 14px;
  border: 1px solid var(--accent-border);
  border-radius: 8px;
  background: var(--input);
  color: var(--text-h);
  font-size: 13px;
}
.toast span { padding-top: 3px; overflow-wrap: anywhere; }
.toast.failed { border-color: var(--danger); }
</style>
