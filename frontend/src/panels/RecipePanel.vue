<script setup>
import { computed } from 'vue'

import AppIcon from '../components/AppIcon.vue'
import IdentityFields from '../components/IdentityFields.vue'
import NumberField from '../components/NumberField.vue'
import PanelSection from '../components/PanelSection.vue'
import SearchSelect from '../components/SearchSelect.vue'
import { RECIPE_TYPES, spaced } from '../options.js'
import { ingredientOptions, itemOptions } from '../suggestions.js'

const props = defineProps({ draft: { type: Object, required: true } })

const crafting = computed(() => ['shaped', 'shapeless'].includes(props.draft.type))
const cooking = computed(() =>
  ['smelting', 'blasting', 'smoking', 'campfire_cooking'].includes(props.draft.type))
const smithing = computed(() => props.draft.type === 'smithing_transform')

const SMITHING_FIELDS = [
  { key: 'smithTemplate', label: 'Template' },
  { key: 'smithBase', label: 'Base' },
  { key: 'smithAddition', label: 'Addition' },
  { key: 'smithResult', label: 'Result' },
]
</script>

<template>
  <PanelSection title="Identity">
    <IdentityFields name-label="Label" id-label="Recipe ID" name-placeholder="Iron Pickaxe" id-placeholder="iron_pickaxe" />
    <label class="field">
      <span class="field-label">Recipe Type</span>
      <select v-model="draft.type" class="input">
        <option v-for="type in spaced(RECIPE_TYPES)" :key="type.value" :value="type.value">{{ type.label }}</option>
      </select>
    </label>
  </PanelSection>

  <PanelSection v-if="draft.type === 'shaped'" title="Pattern">
    <div class="pattern">
      <SearchSelect
        v-for="(_, i) in draft.pattern" :key="i" v-model="draft.pattern[i]" :options="ingredientOptions"
        :aria-label="`Row ${Math.floor(i / 3) + 1}, column ${(i % 3) + 1}`" :title="draft.pattern[i]"
      />
    </div>
  </PanelSection>

  <PanelSection v-else-if="draft.type === 'shapeless'" title="Ingredients">
    <div v-for="(_, i) in draft.ingredients" :key="i" class="ingredient">
      <SearchSelect v-model="draft.ingredients[i]" :options="ingredientOptions" :aria-label="`Ingredient ${i + 1}`" />
      <button
        type="button" class="icon-btn" :aria-label="`Remove ingredient ${i + 1}`"
        :disabled="draft.ingredients.length === 1" @click="draft.ingredients.splice(i, 1)"
      ><AppIcon name="close" :size="14" /></button>
    </div>
    <button type="button" class="btn small add" @click="draft.ingredients.push('')">+ Add Ingredient</button>
  </PanelSection>

  <PanelSection v-else-if="smithing" title="Smithing">
    <label v-for="field in SMITHING_FIELDS" :key="field.key" class="field">
      <span class="field-label">{{ field.label }}</span>
      <SearchSelect v-model="draft[field.key]" :options="field.key === 'smithResult' ? itemOptions : ingredientOptions" />
    </label>
  </PanelSection>

  <PanelSection v-else title="Ingredient">
    <label class="field">
      <span class="field-label">Ingredient</span>
      <SearchSelect v-model="draft.ingredient" :options="ingredientOptions" />
    </label>
  </PanelSection>

  <PanelSection v-if="!smithing" title="Result">
    <label class="field">
      <span class="field-label">Result</span>
      <SearchSelect v-model="draft.result" :options="itemOptions" />
    </label>
    <div v-if="cooking" class="row">
      <label class="field">
        <span class="field-label">Experience</span>
        <NumberField v-model="draft.experience" :fallback="0.1" :min="0" :step="0.05" decimal />
      </label>
      <label class="field">
        <span class="field-label">Cook Time (ticks)</span>
        <NumberField v-model="draft.cookingTime" :fallback="200" :min="1" />
      </label>
    </div>
    <label v-else class="field">
      <span class="field-label">Count</span>
      <NumberField
        :key="String(crafting)" v-model="draft.resultCount" :fallback="1" :min="1" :max="crafting ? 64 : undefined"
      />
    </label>
  </PanelSection>
</template>

<style scoped>
.pattern { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; }
.ingredient { display: flex; align-items: center; gap: 6px; }
.add { align-self: flex-start; }
</style>
