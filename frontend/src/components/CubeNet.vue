<script setup>
import { ref } from 'vue'

import CubeCell from './CubeCell.vue'

defineProps({ textures: { type: Object, required: true } })
const error = ref('')

const FACES = [
  { key: 'top', label: 'Top', column: 2, row: 1 },
  { key: 'west', label: 'West', column: 1, row: 2 },
  { key: 'north', label: 'North', column: 2, row: 2 },
  { key: 'east', label: 'East', column: 3, row: 2 },
  { key: 'south', label: 'South', column: 4, row: 2 },
  { key: 'bottom', label: 'Bottom', column: 2, row: 3 },
]
</script>

<template>
  <div>
    <div class="net">
      <CubeCell
        v-for="face in FACES" :key="face.key" v-model="textures[face.key]" v-model:error="error" :label="face.label"
        :style="{ gridColumn: face.column, gridRow: face.row }"
      />
    </div>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
  </div>
</template>

<style scoped>
.net { display: grid; grid-template: repeat(3, 52px) / repeat(4, 52px); gap: 6px; justify-content: center; }
.error { margin-top: 8px; }
</style>
