<script setup>
import { pngUrl, useAssetInput } from '../files.js'
import AppIcon from './AppIcon.vue'

defineProps({ label: { type: String, required: true } })
const model = defineModel({ type: Object, default: null })
const error = defineModel('error', { type: String, required: true }) // shared by the whole net

const { dragging, pick, onDragover, onDragleave, onDrop } =
  useAssetInput('.png', error, (asset) => (model.value = asset))
</script>

<template>
  <div
    class="cell" :class="{ filled: model, dragging }"
    @dragover="onDragover" @dragleave="onDragleave" @drop="onDrop"
  >
    <button
      type="button" class="choose" :title="model ? `${label}: ${model.filename}` : label"
      :aria-label="`${label}: ${model ? model.filename : 'choose a .png file'}`" @click="pick"
    >
      <img v-if="model" :key="model.data" :src="pngUrl(model)" alt="" />
      <template v-else><AppIcon name="upload" :size="14" />{{ label }}</template>
    </button>
    <button v-if="model" type="button" class="remove" :aria-label="`Remove ${label}`" @click="model = null">
      <AppIcon name="close" :size="11" />
    </button>
  </div>
</template>

<style scoped>
.cell {
  position: relative;
  width: 52px;
  height: 52px;
  border: 1px dashed var(--border-hover);
  border-radius: 5px;
  background: var(--input);
  transition: border-color 0.12s, background-color 0.12s;
}
.cell:hover, .cell.dragging { border-color: var(--accent); }
.cell.dragging { background: var(--accent-bg); }
.cell.filled { border: 1px solid var(--accent); }
.choose {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  width: 100%;
  height: 100%;
  padding: 0;
  overflow: hidden;
  border: 0;
  border-radius: 4px;
  background: none;
  color: var(--text);
  font-size: 10px;
}
img { width: 100%; height: 100%; object-fit: cover; image-rendering: pixelated; }
.remove {
  position: absolute;
  top: 2px;
  right: 2px;
  display: grid;
  place-items: center;
  width: 18px;
  height: 18px;
  padding: 0;
  border: 0;
  border-radius: 4px;
  background: var(--bg);
  color: var(--text-h);
  opacity: 0;
  transition: opacity 0.12s;
}
.cell:hover .remove, .remove:focus-visible { opacity: 1; }
@media (hover: none) { .remove { opacity: 1; } }
</style>
