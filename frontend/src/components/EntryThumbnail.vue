<script setup>
import { ref, watch } from 'vue'

import { pngUrl } from '../files.js'

const props = defineProps({ asset: { type: Object, required: true } })

const broken = ref(false) // not an image: show nothing, the export check reports it
watch(() => props.asset.data, () => (broken.value = false))
</script>

<template>
  <img v-if="!broken" :src="pngUrl(asset)" :title="asset.filename" alt="" @error="broken = true" />
</template>

<style scoped>
img { flex: none; width: 40px; height: 40px; object-fit: contain; image-rendering: pixelated; }
</style>
