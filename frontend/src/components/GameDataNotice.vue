<script setup>
import { gamedata, loadGameData } from '../gamedata.js'
</script>

<template>
  <div v-if="gamedata.status === 'unavailable'" class="notice" role="status">
    <span>Vanilla ID lists for {{ gamedata.version }} are unavailable. You can still type any ID.</span>
    <button type="button" class="btn small" @click="loadGameData(gamedata.version)">Retry</button>
  </div>
</template>

<style scoped>
.notice {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 8px 8px 8px 12px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: var(--surface);
  font-size: 12px;
}
</style>
