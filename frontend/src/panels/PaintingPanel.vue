<script setup>
import FileField from '../components/FileField.vue'
import IdentityFields from '../components/IdentityFields.vue'
import NumberField from '../components/NumberField.vue'
import PanelSection from '../components/PanelSection.vue'

defineProps({ draft: { type: Object, required: true } })
</script>

<template>
  <PanelSection title="Identity">
    <IdentityFields name-label="Title" id-label="Painting ID" name-placeholder="Kebab" id-placeholder="kebab" />
    <label class="field">
      <span class="field-label">Author (optional)</span>
      <input v-model="draft.author" class="input" placeholder="Kristoffer Zetterstrand" />
    </label>
  </PanelSection>

  <PanelSection title="Dimensions (in blocks)">
    <div class="row">
      <label class="field">
        <span class="field-label">Width</span>
        <NumberField v-model="draft.width" :fallback="1" :min="1" :max="4" />
      </label>
      <label class="field">
        <span class="field-label">Height</span>
        <NumberField v-model="draft.height" :fallback="1" :min="1" :max="4" />
      </label>
    </div>
    <div
      class="preview" role="img" :aria-label="`${draft.width} by ${draft.height} blocks`"
      :style="{ gridTemplateColumns: `repeat(${draft.width}, 20px)` }"
    >
      <span v-for="i in draft.width * draft.height" :key="i" />
    </div>
  </PanelSection>

  <PanelSection title="Assets">
    <FileField v-model="draft.texture" label="Texture" />
  </PanelSection>
</template>

<style scoped>
.preview { display: grid; gap: 3px; }
.preview span { height: 20px; border: 1px solid var(--accent-border); border-radius: 2px; background: var(--accent-bg); }
</style>
