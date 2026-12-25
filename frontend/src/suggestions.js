// Dropdown lists: the project's own entries first, then the vanilla IDs, then tags where they work.

import { computed } from 'vue'

import { gamedata } from './gamedata.js'
import { state } from './project.js'
import { ownItems } from './references.js'

const ownIds = computed(() =>
  state.project ? ownItems(state.project).map(({ id }) => `${state.project.namespace}:${id}`) : [])

const unique = (...lists) => [...new Set(lists.flat())]

export const itemOptions = computed(() => unique(ownIds.value, gamedata.lists.items))
const tags = (key) => gamedata.lists[key].map((id) => `#${id}`)

export const ingredientOptions = computed(() => [...itemOptions.value, ...tags('item_tags')])
export const biomeOptions = computed(() => [...gamedata.lists.biomes, ...tags('biome_tags')])
export const dropOptions = computed(() => unique(ownIds.value, gamedata.lists.blocks, gamedata.lists.items))
