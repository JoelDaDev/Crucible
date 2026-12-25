import {
  newBlock, newEquipmentSet, newItem, newPainting, newRecipe, newStructure,
} from './defaults.js'
import BlockPanel from './panels/BlockPanel.vue'
import EquipmentPanel from './panels/EquipmentPanel.vue'
import ItemPanel from './panels/ItemPanel.vue'
import PaintingPanel from './panels/PaintingPanel.vue'
import RecipePanel from './panels/RecipePanel.vue'
import StructurePanel from './panels/StructurePanel.vue'

const EQUIPMENT_TEXTURES = Object.keys(newEquipmentSet()).filter((key) => key.startsWith('texture'))

const first = (object, keys) => object[keys.find((key) => object[key])]

/** `key` is the Project list. `thumbnail` is the texture to show on the card, if there is one. `finish` adjusts an entry just before it is saved. */
export const CATEGORIES = [
  {
    key: 'blocks',
    label: 'Blocks',
    singular: 'Block',
    icon: 'cube',
    panel: BlockPanel,
    create: newBlock,
    textures: (e) => [...Object.values(e.textures), e.texture],
    thumbnail: (e) => (e.modelType === 'custom' ? e.texture : first(e.textures, ['north', 'south', 'east', 'west', 'top', 'bottom'])),
    summary: (e) => [e.baseBlock, e.luminance > 0 && `Lum ${e.luminance}`].filter(Boolean).join(' · '),
  },
  {
    key: 'items',
    label: 'Items',
    singular: 'Item',
    icon: 'gem',
    panel: ItemPanel,
    create: newItem,
    textures: (e) => [e.texture],
    thumbnail: (e) => e.texture,
    summary: (e) => `Stack ${e.maxStackSize} · ${e.rarity}`,
  },
  {
    key: 'recipes',
    label: 'Recipes',
    singular: 'Recipe',
    icon: 'grid',
    panel: RecipePanel,
    create: newRecipe,
    textures: () => [],
    summary: (e) => e.type,
    // Stonecutting has no upper limit, crafting does.
    finish: (e) => {
      if (['shaped', 'shapeless'].includes(e.type)) e.resultCount = Math.min(e.resultCount, 64)
    },
  },
  {
    key: 'paintings',
    label: 'Paintings',
    singular: 'Painting',
    icon: 'image',
    panel: PaintingPanel,
    create: newPainting,
    textures: (e) => [e.texture],
    thumbnail: (e) => e.texture,
    summary: (e) => `${e.width} × ${e.height} blocks`,
  },
  {
    key: 'structures',
    label: 'Structures',
    singular: 'Structure',
    icon: 'tower',
    panel: StructurePanel,
    create: newStructure,
    textures: () => [],
    summary: (e) => e.nbt?.filename ?? 'No NBT attached',
  },
  {
    key: 'equipmentSets',
    label: 'Equipment Sets',
    singular: 'Equipment Set',
    icon: 'shield',
    panel: EquipmentPanel,
    create: newEquipmentSet,
    textures: (e) => EQUIPMENT_TEXTURES.map((key) => e[key]),
    // Only the textures of the items. The worn ones are sheets with all parts next to each other.
    thumbnail: (e) => first(e, [
      'textureChestplate', 'textureHelmet', 'textureLeggings', 'textureBoots', 'textureHorseArmorItem',
    ]),
    summary: (e) => `Durability ${e.durability}${e.includeHorseArmor ? ' · Horse armor' : ''}`,
  },
]

export function badges(category, entry) {
  return [
    category.textures(entry).some(Boolean) && 'TEX',
    entry.model && 'MDL',
    entry.nbt && 'NBT',
  ].filter(Boolean)
}

/** Block IDs may not contain digits; all other IDs may. */
const idCharacters = (category) => (category.key === 'blocks' ? 'a-z_' : 'a-z0-9_')

export function slug(category, name) {
  return name.trim().toLowerCase().replace(/\s/g, '_')
    .replace(new RegExp(`[^${idCharacters(category)}]`, 'g'), '')
}

/** Problems with an entry's name and ID. `others` are the category's other entries. */
export function entryErrors(category, entry, others) {
  const errors = {}
  if (!entry.name.trim()) errors.name = { required: true, text: 'A name is required' }
  if (!entry.id) {
    errors.id = { required: true, text: 'An ID is required' }
  } else if (!new RegExp(`^[${idCharacters(category)}]+$`).test(entry.id)) {
    const digits = category.key === 'blocks' ? '' : ', digits'
    errors.id = { text: `Only lowercase letters${digits} and underscores` }
  } else if (others.some((other) => other.id === entry.id)) {
    errors.id = { text: `Another ${category.singular.toLowerCase()} already uses this ID` }
  }
  return errors
}
