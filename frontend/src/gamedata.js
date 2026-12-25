import { reactive } from 'vue'

import { get } from './api.js'

const NO_DATA = {
  blocks: [], items: [], biomes: [], enchantments: [], effects: [],
  damage_types: [], sound_events: [], entities: [], game_events: [], attributes: [],
  block_tags: [], item_tags: [], biome_tags: [],
}

export const gamedata = reactive({
  version: null,
  status: 'loading', // loading | ready | unavailable
  lists: NO_DATA,
})

export async function loadGameData(version) {
  if (gamedata.version !== version) gamedata.lists = NO_DATA
  gamedata.version = version
  gamedata.status = 'loading'
  try {
    const lists = await get(`/api/gamedata/${version}`)
    if (gamedata.version !== version) return // a newer request took over
    gamedata.lists = lists
    gamedata.status = 'ready'
  } catch {
    if (gamedata.version === version) gamedata.status = 'unavailable'
  }
}
