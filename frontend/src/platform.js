// Everything that differs between the website and the desktop app lives here.

import { watch } from 'vue'

import { base64ToBlob, chooseFile } from './files.js'

// The desktop app opens the page as `/?desktop`. Kept for the session because the query
// is gone after the first navigation.
if (new URLSearchParams(location.search).has('desktop')) sessionStorage.setItem('desktop', '1')

export const isDesktop = sessionStorage.getItem('desktop') === '1'

const bridge = isDesktop
  ? new Promise((resolve) => {
      if (window.pywebview?.api) resolve(window.pywebview.api)
      else window.addEventListener('pywebviewready', () => resolve(window.pywebview.api), { once: true })
    })
  : null

function download(blob, filename) {
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.append(link)
  link.click()
  link.remove()
  setTimeout(() => URL.revokeObjectURL(url), 60_000)
}

function copyWithCommand(text) {
  const area = document.createElement('textarea')
  area.value = text
  area.style.position = 'fixed'
  document.body.append(area)
  area.select()
  const copied = document.execCommand('copy')
  area.remove()
  if (!copied) throw new Error('Copying was blocked')
}

const web = {
  async openProject() {
    const file = await chooseFile('.json')
    return file && file.text()
  },
  async acceptProject() {},
  async forgetFile() {},
  async saveProject(text, filename) {
    download(new Blob([text], { type: 'application/json' }), filename)
    return true
  },
  async saveFile(filename, data) {
    download(base64ToBlob(data), filename)
    return true
  },
  async copyText(text) {
    // The clipboard API only exists on https and localhost.
    if (navigator.clipboard) await navigator.clipboard.writeText(text)
    else copyWithCommand(text)
  },
  guardClose(dirty) {
    window.addEventListener('beforeunload', (event) => {
      if (dirty.value) event.preventDefault()
    })
  },
}

const desktop = {
  openProject: async () => (await bridge).open_project(),
  acceptProject: async () => (await bridge).accept_project(),
  forgetFile: async () => (await bridge).forget_file(),
  saveProject: async (text, filename, ask) => (await bridge).save_project(text, filename, ask),
  saveFile: async (filename, data) => (await bridge).save_file(filename, data),
  // Not the clipboard API: see allow_copying() in desktop.py.
  copyText: async (text) => copyWithCommand(text),
  guardClose(dirty, confirmDiscard) {
    watch(dirty, async (value) => (await bridge).set_dirty(value))
    // Called by desktop.py when the window's close button is pressed with unsaved changes.
    window.crucibleConfirmClose = async () => {
      if (await confirmDiscard()) (await bridge).quit()
    }
  },
}

/**
 * openProject()                        -> file text, or null if cancelled
 * acceptProject()                      -> the opened file was valid; Save writes back to it
 * forgetFile()                         -> the next Save asks for a location
 * saveProject(text, filename, saveAs)  -> false if cancelled
 * saveFile(filename, base64)           -> false if cancelled
 * copyText(text)                       -> throws if blocked
 * guardClose(dirtyRef, confirmDiscard) -> warn before closing with unsaved changes
 */
export const platform = isDesktop ? desktop : web
