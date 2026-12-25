import './style.css'

import { createApp } from 'vue'

import { confirmDiscard } from './actions.js'
import App from './App.vue'
import { platform } from './platform.js'
import { dirty } from './project.js'
import { router } from './router.js'

// Dropping a file outside a drop target would otherwise navigate away from the app.
for (const type of ['dragover', 'drop']) {
  window.addEventListener(type, (event) => event.preventDefault())
}

platform.guardClose(dirty, confirmDiscard)

createApp(App).use(router).mount('#app')
