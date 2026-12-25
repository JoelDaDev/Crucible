<script setup>
import { ref } from 'vue'

import AppIcon from '../components/AppIcon.vue'
import FileField from '../components/FileField.vue'
import IdentityFields from '../components/IdentityFields.vue'
import NumberField from '../components/NumberField.vue'
import PanelSection from '../components/PanelSection.vue'
import SearchSelect from '../components/SearchSelect.vue'
import { PROJECTED_STARTS, spaced, STEPS, TERRAIN_ADAPTATIONS } from '../options.js'
import { biomeOptions } from '../suggestions.js'

const props = defineProps({ draft: { type: Object, required: true } })

const biome = ref('')

function addBiome() {
  const id = biome.value.trim()
  if (id && !props.draft.biomes.includes(id)) props.draft.biomes.push(id)
  biome.value = ''
}
</script>

<template>
  <PanelSection title="Identity">
    <IdentityFields name-label="Name" id-label="Structure ID" name-placeholder="My Structure" id-placeholder="my_structure" />
  </PanelSection>

  <PanelSection title="Structure File">
    <FileField v-model="draft.nbt" label="NBT File" extension=".nbt" />
  </PanelSection>

  <PanelSection title="Generation">
    <label class="field">
      <span class="field-label">Step</span>
      <select v-model="draft.step" class="input">
        <option v-for="option in spaced(STEPS)" :key="option.value" :value="option.value">{{ option.label }}</option>
      </select>
    </label>
    <label class="field">
      <span class="field-label">Terrain Adaptation</span>
      <select v-model="draft.terrainAdaptation" class="input">
        <option v-for="option in spaced(TERRAIN_ADAPTATIONS)" :key="option.value" :value="option.value">{{ option.label }}</option>
      </select>
    </label>
    <label class="field">
      <span class="field-label">Start Height</span>
      <NumberField v-model="draft.startHeight" :fallback="0" />
    </label>
    <label class="field">
      <span class="field-label">Projected Start</span>
      <select v-model="draft.projectedStart" class="input">
        <option v-for="option in spaced(PROJECTED_STARTS)" :key="option.value" :value="option.value">{{ option.label }}</option>
      </select>
    </label>
  </PanelSection>

  <PanelSection title="Placement">
    <div class="row">
      <label class="field">
        <span class="field-label">Spacing</span>
        <NumberField v-model="draft.spacing" :fallback="32" :min="1" />
      </label>
      <label class="field">
        <span class="field-label">Separation</span>
        <NumberField v-model="draft.separation" :fallback="8" :min="0" />
      </label>
    </div>
  </PanelSection>

  <PanelSection title="Biomes">
    <div class="add">
      <SearchSelect v-model="biome" :options="biomeOptions" aria-label="Biome" @enter="addBiome" />
      <button type="button" class="btn" :disabled="!biome.trim()" @click="addBiome">Add</button>
    </div>
    <p v-if="!draft.biomes.length" class="empty">No biomes added yet.</p>
    <ul v-else>
      <li v-for="(id, i) in draft.biomes" :key="id" class="mono">
        <span>{{ id }}</span>
        <button type="button" :aria-label="`Remove ${id}`" @click="draft.biomes.splice(i, 1)"><AppIcon name="close" :size="11" /></button>
      </li>
    </ul>
  </PanelSection>
</template>

<style scoped>
.add { display: flex; gap: 6px; }
.empty { font-size: 12px; }
ul { display: flex; flex-wrap: wrap; gap: 6px; padding: 0; list-style: none; }
li {
  display: flex;
  align-items: center;
  gap: 4px;
  max-width: 100%;
  padding: 3px 4px 3px 8px;
  border-radius: 5px;
  background: var(--accent-bg);
  color: var(--accent);
  font-size: 12px;
}
li span { overflow-wrap: anywhere; }
li button { display: grid; place-items: center; width: 18px; height: 18px; padding: 0; border: 0; border-radius: 4px; background: none; }
li button:hover { color: var(--text-h); }
</style>
