// New entries. These mirror crucible/models.py field for field (tests/test_models.py checks it).

export const newBlock = () => ({
  id: '',
  name: '',
  baseBlock: '',
  drop: '',
  placeSound: '',
  directional: false,
  luminance: 0,
  modelType: 'block',
  textures: { top: null, bottom: null, north: null, south: null, east: null, west: null },
  texture: null,
  model: null,
})

export const newItem = () => ({
  id: '',
  name: '',
  modelType: 'generated',
  texture: null,
  model: null,
  maxStackSize: 64,
  rarity: 'common',
  durability: 0,
  isFood: false,
  nutrition: 4,
  saturation: 1.2,
  canAlwaysEat: false,
})

export const newRecipe = () => ({
  id: '',
  name: '',
  type: 'shaped',
  result: '',
  resultCount: 1,
  pattern: Array(9).fill(''),
  ingredients: [''],
  ingredient: '',
  experience: 0.1,
  cookingTime: 200,
  smithTemplate: '',
  smithBase: '',
  smithAddition: '',
  smithResult: '',
})

export const newPainting = () => ({
  id: '',
  name: '',
  author: '',
  width: 1,
  height: 1,
  texture: null,
})

export const newStructure = () => ({
  id: '',
  name: '',
  nbt: null,
  step: 'surface_structures',
  terrainAdaptation: 'none',
  startHeight: 0,
  projectedStart: 'world_surface',
  spacing: 32,
  separation: 8,
  biomes: [],
})

export const newEquipmentSet = () => ({
  id: '',
  name: '',
  defenseHelmet: 2,
  defenseChestplate: 6,
  defenseLeggings: 5,
  defenseBoots: 2,
  toughness: 0,
  knockbackResistance: 0,
  durability: 250,
  textureHelmet: null,
  textureChestplate: null,
  textureLeggings: null,
  textureBoots: null,
  textureHumanoid: null,
  textureHumanoidLeggings: null,
  includeHorseArmor: false,
  textureHorseArmorItem: null,
  textureHorseArmorModel: null,
  horseArmorValue: 5,
})

export const newProject = () => ({
  formatVersion: 2, // see crucible/migrations.py
  name: '',
  namespace: '',
  version: '26.1',
  author: '',
  description: '',
  blocks: [],
  items: [],
  recipes: [],
  paintings: [],
  structures: [],
  equipmentSets: [],
})
