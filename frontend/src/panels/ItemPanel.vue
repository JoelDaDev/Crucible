<script setup>
import FileField from '../components/FileField.vue'
import IdentityFields from '../components/IdentityFields.vue'
import NumberField from '../components/NumberField.vue'
import PanelSection from '../components/PanelSection.vue'
import SegmentedControl from '../components/SegmentedControl.vue'
import { RARITIES } from '../options.js'

defineProps({ draft: { type: Object, required: true } })

const MODEL_TYPES = [
  { value: 'generated', label: 'Generated' },
  { value: 'handheld', label: 'Handheld' },
  { value: 'custom', label: 'Custom' },
]
</script>

<template>
  <PanelSection title="Identity">
    <IdentityFields name-label="Display Name" id-label="Item ID" name-placeholder="My Item" id-placeholder="my_item" />
  </PanelSection>

  <PanelSection title="Assets">
    <div class="field">
      <span class="field-label">Model Type</span>
      <SegmentedControl v-model="draft.modelType" :options="MODEL_TYPES" label="Model Type" />
    </div>
    <FileField v-model="draft.texture" label="Texture" />
    <FileField v-if="draft.modelType === 'custom'" v-model="draft.model" label="Model" extension=".json" />
  </PanelSection>

  <PanelSection title="Properties">
    <div class="row">
      <label class="field">
        <span class="field-label">Max Stack Size</span>
        <NumberField v-model="draft.maxStackSize" :fallback="64" :min="1" :max="64" />
      </label>
      <label class="field">
        <span class="field-label">Rarity</span>
        <select v-model="draft.rarity" class="input">
          <option v-for="rarity in RARITIES" :key="rarity">{{ rarity }}</option>
        </select>
      </label>
    </div>
    <label class="field">
      <span class="field-label">Durability (0 = not damageable)</span>
      <NumberField v-model="draft.durability" :fallback="0" :min="0" />
    </label>
  </PanelSection>

  <PanelSection title="Food">
    <label class="check"><input v-model="draft.isFood" type="checkbox" /> Is edible</label>
    <template v-if="draft.isFood">
      <div class="row">
        <label class="field">
          <span class="field-label">Nutrition</span>
          <NumberField v-model="draft.nutrition" :fallback="4" :min="0" />
        </label>
        <label class="field">
          <span class="field-label">Saturation</span>
          <NumberField v-model="draft.saturation" :fallback="1.2" :min="0" :step="0.1" decimal />
        </label>
      </div>
      <label class="check"><input v-model="draft.canAlwaysEat" type="checkbox" /> Can Always Eat</label>
    </template>
  </PanelSection>
</template>
