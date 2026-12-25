// The project-level flows behind the Home and sidebar buttons.

import { post } from './api.js'
import { ask, toast } from './dialogs.js'
import { platform } from './platform.js'
import { createProject, dirty, markSaved, openProject, state } from './project.js'
import { router } from './router.js'

/** Resolves to true when it is fine to drop the open project. */
export async function confirmDiscard() {
  if (!dirty.value) return true
  return ask({
    title: 'Discard unsaved changes?',
    message: `"${state.project.name}" has changes that have not been saved.`,
    confirm: 'Discard',
    danger: true,
  })
}

export async function startProject(details) {
  await platform.forgetFile()
  createProject(details)
  router.push('/editor')
}

export async function loadProject() {
  if (!(await confirmDiscard())) return
  let project
  try {
    const text = await platform.openProject()
    if (text === null) return
    project = await post('/api/project/validate', text)
    await platform.acceptProject()
  } catch (error) {
    ask({
      title: 'Could not load this file',
      message: 'Nothing was changed. Fix these problems and try again:',
      list: error.errors ?? [error.message],
      cancel: null,
    })
    return
  }
  openProject(project)
  router.push('/editor')
}

/** Resolves to true if saved, false if cancelled. Throws if it failed. */
export async function saveProject(saveAs = false) {
  const { project, revision } = state
  const text = JSON.stringify(project, null, 2) + '\n'
  const saved = await platform.saveProject(text, `${project.namespace}.crucible.json`, saveAs)
  if (saved) markSaved(revision)
  return saved
}

const GENERATOR_LABELS = { equipmentSets: 'equipment sets' }

/** Resolves to the problems to show before exporting, or null if the check itself failed. */
export async function checkProject() {
  try {
    return await post('/api/check', JSON.stringify(state.project))
  } catch (error) {
    toast(`Export failed. ${error.message}`, { error: true })
    return null
  }
}

/** `idsChecked` and `recipesChecked` are false if the check before the export was missing game data. */
export async function exportPack({ idsChecked = true, recipesChecked = true } = {}) {
  try {
    const { files, skipped } = await post('/api/export', JSON.stringify(state.project))
    if (!files.length) {
      toast('Nothing to export: no generators have been written yet.')
      return
    }
    let saved = 0
    for (const file of files) {
      if (await platform.saveFile(file.filename, file.data)) saved++
    }
    if (!saved) {
      toast('Export cancelled.')
      return
    }
    const parts = [saved === files.length ? 'Exported.' : `Exported ${saved} of ${files.length} files.`]
    if (skipped.length) {
      parts.push(`Not written yet: ${skipped.map((key) => GENERATOR_LABELS[key] ?? key).join(', ')}.`)
    }
    if (!idsChecked) parts.push('Not all vanilla IDs were checked, because game data is missing or out of date.')
    if (!recipesChecked) parts.push('Clashes with vanilla recipes were not checked, because game data is missing.')
    toast(parts.join(' '))
  } catch (error) {
    toast(`Export failed. ${error.message}`, { error: true })
  }
}
