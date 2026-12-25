import { createRouter, createWebHistory } from 'vue-router'

import { confirmDiscard } from './actions.js'
import { closeProject, state } from './project.js'
import AboutView from './views/AboutView.vue'
import EditorView from './views/EditorView.vue'
import HomeView from './views/HomeView.vue'
import PotionView from './views/PotionView.vue'
import TextView from './views/TextView.vue'
import ToolsView from './views/ToolsView.vue'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: HomeView },
    { path: '/tools', component: ToolsView },
    { path: '/tools/potion', component: PotionView },
    { path: '/tools/text', component: TextView },
    { path: '/about', component: AboutView },
    { path: '/editor', component: EditorView, meta: { bare: true } },
    { path: '/:rest(.*)*', redirect: '/' },
  ],
  scrollBehavior: () => ({ top: 0 }),
})

// Leaving the editor closes the project, whether by the Home button or the back button.
router.beforeEach(async (to, from) => {
  if (to.path === '/editor' && !state.project) return '/'
  if (from.path === '/editor' && to.path !== '/editor' && !(await confirmDiscard())) return false
})

router.afterEach((to, from, failure) => {
  if (!failure && from.path === '/editor' && to.path !== '/editor') closeProject()
})
