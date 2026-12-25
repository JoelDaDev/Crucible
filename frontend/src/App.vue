<script setup>
import { useRoute } from 'vue-router'

import DialogHost from './components/DialogHost.vue'
import SiteLayout from './components/SiteLayout.vue'
import ToastMessage from './components/ToastMessage.vue'

const route = useRoute()
</script>

<template>
  <RouterView v-slot="{ Component }">
    <component :is="Component" v-if="route.meta.bare" />
    <SiteLayout v-else><component :is="Component" /></SiteLayout>
  </RouterView>
  <ToastMessage />
  <DialogHost />
</template>
