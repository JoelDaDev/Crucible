// The project's own entries that exist as items, and the fields that refer to them by ID.

const ARMOR_PIECES = ['helmet', 'chestplate', 'leggings', 'boots']
const FIELDS = ['drop', 'ingredient', 'result', 'smithTemplate', 'smithBase', 'smithAddition', 'smithResult']
const LISTS = ['pattern', 'ingredients']

/** `{ id, entry, piece }`, without namespace. If two share an ID, the first is used, as in the
 * backend's `resolve`. Armor pieces are `{set id}_{piece}`. */
export function ownItems({ items, blocks, equipmentSets }) {
  const pieces = equipmentSets.flatMap((entry) =>
    [...ARMOR_PIECES, ...(entry.includeHorseArmor ? ['horse_armor'] : [])]
      .map((piece) => ({ id: `${entry.id}_${piece}`, entry, piece })))
  return [...[...items, ...blocks].map((entry) => ({ id: entry.id, entry })), ...pieces]
}

/** What `renameIn` needs when `entry` gets a new ID. Call it before the entry is replaced. */
export function entryRename(project, entry, newId) {
  const used = new Map() // ID -> the one it refers to
  for (const own of ownItems(project)) if (!used.has(own.id)) used.set(own.id, own)
  const renames = new Map([...used.values()].filter((own) => own.entry === entry).map(({ id, piece }) =>
    [`${project.namespace}:${id}`, `${project.namespace}:${newId}${piece ? `_${piece}` : ''}`]))
  return (id) => renames.get(id)
}

/** What `renameIn` needs when the project's namespace changes. */
export function namespaceRename(project, before, after) {
  const own = new Set(ownItems(project).map(({ id }) => id))
  return (id) => {
    if (!id.startsWith(`${before}:`)) return undefined
    const name = id.slice(before.length + 1)
    // `minecraft` also has everything that is not from this project.
    return before !== 'minecraft' || own.has(name) ? `${after}:${name}` : undefined
  }
}

/** Update the IDs in a block or recipe. Returns whether there were any. */
export function renameIn(entry, rename) {
  let changed = false
  const update = (target, key) => {
    const ref = target[key].trim()
    const renamed = ref && rename(ref.includes(':') ? ref : `minecraft:${ref}`)
    if (!renamed) return
    target[key] = renamed
    changed = true
  }
  for (const key of FIELDS) if (key in entry) update(entry, key)
  for (const key of LISTS) entry[key]?.forEach((_, i) => update(entry[key], i))
  return changed
}

/** Update the whole project. Returns the entries that changed. */
export const renameInProject = (project, rename) =>
  [...project.blocks, ...project.recipes].filter((entry) => renameIn(entry, rename))
