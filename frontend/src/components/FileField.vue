<script setup>
import { computed, ref } from 'vue'

import { pngUrl, useAssetInput } from '../files.js'
import AppIcon from './AppIcon.vue'

const props = defineProps({
  label: { type: String, required: true },
  extension: { type: String, default: '.png' },
})
const model = defineModel({ type: Object, default: null })

const error = ref('')
const { dragging, pick, onDragover, onDragleave, onDrop } =
  useAssetInput(props.extension, error, (asset) => (model.value = asset))

const isPng = computed(() => props.extension === '.png')
</script>

<template>
  <div class="field">
    <span class="field-label">{{ label }}</span>
    <div
      class="drop" :class="{ filled: model, dragging }"
      @dragover="onDragover" @dragleave="onDragleave" @drop="onDrop"
    >
      <button type="button" class="choose" :aria-label="`${label}: ${model ? model.filename : `choose a ${extension} file`}`" @click="pick">
        <img v-if="model && isPng" :key="model.data" :src="pngUrl(model)" alt="" />
        <AppIcon v-else name="upload" :size="14" />
        <span class="name mono" :title="model?.filename">{{ model ? model.filename : extension }}</span>
      </button>
      <button v-if="model" type="button" class="icon-btn" :aria-label="`Remove ${label}`" @click="model = null">
        <AppIcon name="close" :size="13" />
      </button>
    </div>
    <span v-if="error" class="error" role="alert">{{ error }}</span>
  </div>
</template>

<style scoped>
.drop {
  display: flex;
  align-items: center;
  border: 1px dashed var(--border);
  border-radius: 5px;
  background: var(--input);
  transition: border-color 0.12s, background-color 0.12s;
}
.drop:hover { border-color: var(--border-hover); }
.drop.filled { border-style: solid; padding-right: 4px; }
.drop.dragging { border-color: var(--accent); background: var(--accent-bg); }
.choose {
  display: flex;
  flex: 1;
  align-items: center;
  gap: 8px;
  min-width: 0;
  height: 34px;
  padding: 0 8px;
  border: 0;
  border-radius: 5px;
  background: none;
  color: var(--text);
  font-size: 12px;
}
.filled .choose { color: var(--text-h); }
.name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
img { flex: none; width: 22px; height: 22px; object-fit: contain; image-rendering: pixelated; }
</style>
