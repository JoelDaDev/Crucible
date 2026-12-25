// The fixed option values of the data contract.

export const VERSIONS = ['26.1', '26.2', '26.3', '26.4'] // oldest first
export const NEWEST_VERSION = VERSIONS.at(-1)

export const RARITIES = ['common', 'uncommon', 'rare', 'epic']

export const RECIPE_TYPES = [
  'shaped', 'shapeless', 'smelting', 'blasting', 'smoking',
  'campfire_cooking', 'stonecutting', 'smithing_transform',
]

export const STEPS = [
  'raw_generation', 'lakes', 'local_modifications', 'underground_structures',
  'surface_structures', 'strongholds', 'underground_ores', 'underground_decoration',
  'fluid_springs', 'vegetal_decoration', 'top_layer_modification',
]

export const TERRAIN_ADAPTATIONS = ['none', 'beard_thin', 'beard_box', 'bury', 'encapsulate']

export const PROJECTED_STARTS = [
  'motion_blocking', 'motion_blocking_no_leaves', 'ocean_floor',
  'ocean_floor_worldgen', 'world_surface', 'world_surface_worldgen',
]

export const POTION_TYPES = [
  { value: 'minecraft:potion', label: 'Potion' },
  { value: 'minecraft:splash_potion', label: 'Splash' },
  { value: 'minecraft:lingering_potion', label: 'Lingering' },
  { value: 'minecraft:tipped_arrow', label: 'Tipped Arrow' },
]

export const AMPLIFIERS = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']
  .map((label, value) => ({ value, label }))

export const TEXT_COMMANDS = [
  { value: 'tellraw', label: '/tellraw' },
  { value: 'title', label: '/title title' },
  { value: 'subtitle', label: '/title subtitle' },
  { value: 'actionbar', label: '/title actionbar' },
]

export const HEX = '__hex__'
export const TEXT_COLORS = {
  white: '#FFFFFF',
  yellow: '#FFFF55',
  gold: '#FFAA00',
  red: '#FF5555',
  dark_red: '#AA0000',
  light_purple: '#FF55FF',
  dark_purple: '#AA00AA',
  aqua: '#55FFFF',
  dark_aqua: '#00AAAA',
  blue: '#5555FF',
  dark_blue: '#0000AA',
  green: '#55FF55',
  dark_green: '#00AA00',
  gray: '#AAAAAA',
  dark_gray: '#555555',
  black: '#000000',
}

/** Option labels with spaces instead of underscores; the stored value stays exact. */
export const spaced = (values) => values.map((value) => ({ value, label: value.replaceAll('_', ' ') }))
