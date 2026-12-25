<script setup>
import FileField from '../components/FileField.vue'
import IdentityFields from '../components/IdentityFields.vue'
import NumberField from '../components/NumberField.vue'
import PanelSection from '../components/PanelSection.vue'

defineProps({ draft: { type: Object, required: true } })
</script>

<template>
  <PanelSection title="Identity">
    <IdentityFields name-label="Set Name" id-label="Set ID" name-placeholder="Ruby" id-placeholder="ruby" />
  </PanelSection>

  <PanelSection title="Armor Values">
    <div class="row">
      <label class="field">
        <span class="field-label">Helmet</span>
        <NumberField v-model="draft.defenseHelmet" :fallback="2" :min="0" :max="20" />
      </label>
      <label class="field">
        <span class="field-label">Chestplate</span>
        <NumberField v-model="draft.defenseChestplate" :fallback="6" :min="0" :max="20" />
      </label>
      <label class="field">
        <span class="field-label">Leggings</span>
        <NumberField v-model="draft.defenseLeggings" :fallback="5" :min="0" :max="20" />
      </label>
      <label class="field">
        <span class="field-label">Boots</span>
        <NumberField v-model="draft.defenseBoots" :fallback="2" :min="0" :max="20" />
      </label>
    </div>
  </PanelSection>

  <PanelSection title="Stats">
    <div class="row">
      <label class="field">
        <span class="field-label">Toughness</span>
        <NumberField v-model="draft.toughness" :fallback="0" :min="0" :step="0.5" decimal />
      </label>
      <label class="field">
        <span class="field-label">KB Resistance</span>
        <NumberField v-model="draft.knockbackResistance" :fallback="0" :min="0" :max="1" :step="0.05" decimal />
      </label>
      <label class="field">
        <span class="field-label">Durability</span>
        <NumberField v-model="draft.durability" :fallback="250" :min="1" />
      </label>
    </div>
  </PanelSection>

  <PanelSection title="Item Textures">
    <div class="row">
      <FileField v-model="draft.textureHelmet" label="Helmet" />
      <FileField v-model="draft.textureChestplate" label="Chestplate" />
      <FileField v-model="draft.textureLeggings" label="Leggings" />
      <FileField v-model="draft.textureBoots" label="Boots" />
    </div>
  </PanelSection>

  <PanelSection title="Model Textures">
    <FileField v-model="draft.textureHumanoid" label="Humanoid" />
    <FileField v-model="draft.textureHumanoidLeggings" label="Humanoid Leggings" />
  </PanelSection>

  <PanelSection title="Horse Armor">
    <label class="check"><input v-model="draft.includeHorseArmor" type="checkbox" /> Include Horse Armor?</label>
    <template v-if="draft.includeHorseArmor">
      <FileField v-model="draft.textureHorseArmorItem" label="Item Texture" />
      <FileField v-model="draft.textureHorseArmorModel" label="Model Texture" />
      <label class="field">
        <span class="field-label">Horse Armor Value</span>
        <NumberField v-model="draft.horseArmorValue" :fallback="5" :min="0" :max="20" />
      </label>
    </template>
  </PanelSection>
</template>
