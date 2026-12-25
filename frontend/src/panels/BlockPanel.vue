<script setup>
import CubeNet from '../components/CubeNet.vue'
import FileField from '../components/FileField.vue'
import IdentityFields from '../components/IdentityFields.vue'
import PanelSection from '../components/PanelSection.vue'
import SearchSelect from '../components/SearchSelect.vue'
import SegmentedControl from '../components/SegmentedControl.vue'
import { gamedata } from '../gamedata.js'
import { dropOptions } from '../suggestions.js'

defineProps({ draft: { type: Object, required: true } })

const MODEL_TYPES = [{ value: 'block', label: 'Block' }, { value: 'custom', label: 'Custom' }]
</script>

<template>
  <PanelSection title="Identity">
    <IdentityFields name-label="Name" id-label="ID" name-placeholder="My Block" id-placeholder="my_block" />
    <label class="field">
      <span class="field-label">Base Block (inherits properties)</span>
      <SearchSelect v-model="draft.baseBlock" :options="gamedata.lists.blocks" placeholder="minecraft:stone" />
    </label>
  </PanelSection>

  <PanelSection title="Behaviour">
    <label class="field">
      <span class="field-label">Drop</span>
      <SearchSelect v-model="draft.drop" :options="dropOptions" placeholder="namespace:item_id" />
    </label>
    <label class="field">
      <span class="field-label">Place Sound</span>
      <SearchSelect v-model="draft.placeSound" :options="gamedata.lists.sound_events" placeholder="minecraft:block.stone.place" />
    </label>
    <label class="check"><input v-model="draft.directional" type="checkbox" /> Directional</label>
    <label class="field">
      <span class="field-label">Luminance <span class="mono">{{ draft.luminance }} / 15</span></span>
      <input v-model.number="draft.luminance" type="range" min="0" max="15" step="1" />
    </label>
  </PanelSection>

  <PanelSection title="Model & Textures">
    <div class="field">
      <span class="field-label">Model Type</span>
      <SegmentedControl v-model="draft.modelType" :options="MODEL_TYPES" label="Model Type" />
    </div>
    <CubeNet v-if="draft.modelType === 'block'" :textures="draft.textures" />
    <template v-else>
      <FileField v-model="draft.texture" label="Texture" />
      <FileField v-model="draft.model" label="Model" extension=".json" />
    </template>
  </PanelSection>
</template>
