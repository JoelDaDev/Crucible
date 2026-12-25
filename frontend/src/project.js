import { computed, reactive } from 'vue'

import { newProject } from './defaults.js'
import { entryRename, namespaceRename, renameInProject } from './references.js'

export const DETAILS = ['name', 'namespace', 'version', 'author', 'description']

export const state = reactive({
  project: null, // exactly the backend's Project model
  revision: 0,
  savedRevision: 0,
})

export const dirty = computed(() => state.project !== null && state.revision !== state.savedRevision)

export const clone = (value) => JSON.parse(JSON.stringify(value))
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b)

export function openProject(project) {
  state.project = project
  state.savedRevision = ++state.revision
}

/** A new project has never been saved, so it starts out with unsaved changes. */
export function createProject(details) {
  openProject({ ...newProject(), ...details })
  state.revision++
}

export function closeProject() {
  state.project = null
}

export function markSaved(revision) {
  state.savedRevision = revision
}

export function updateDetails(details) {
  if (DETAILS.every((key) => state.project[key] === details[key])) return
  const { namespace } = state.project
  if (details.namespace !== namespace) {
    renameInProject(state.project, namespaceRename(state.project, namespace, details.namespace))
  }
  Object.assign(state.project, details)
  state.revision++
}

/** A copy of an entry with a name and ID that are still free. It is not in the project yet. */
export function duplicateEntry(key, entry) {
  const copy = clone(entry)
  do {
    copy.name += ' Copy'
    copy.id += '_copy' // no number: block IDs may not contain digits
  } while (state.project[key].some((other) => other.id === copy.id))
  return copy
}

/** `source` is the entry being edited, or null for a new one. A new ID is also changed wherever it
 * is used; returns how many other entries that affected. */
export function saveEntry(key, source, entry) {
  const list = state.project[key]
  let updated = 0
  if (source === null) {
    list.push(entry)
  } else {
    if (same(source, entry)) return 0
    const index = list.indexOf(source)
    const rename = source.id === entry.id ? null : entryRename(state.project, source, entry.id)
    list[index] = entry
    if (rename) updated = renameInProject(state.project, rename).filter((other) => other !== list[index]).length
  }
  state.revision++
  return updated
}

export function deleteEntry(key, entry) {
  const list = state.project[key]
  list.splice(list.indexOf(entry), 1)
  state.revision++
}
