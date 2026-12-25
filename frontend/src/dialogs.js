import { reactive } from 'vue'

export const ui = reactive({
  dialog: null, // { title, message, list, confirm, cancel, danger, resolve }
  toast: null, // { text, error }
})

/** Show a dialog; resolves to true if confirmed. Only one can be open at a time. */
export function ask(options) {
  if (ui.dialog) return Promise.resolve(false)
  return new Promise((resolve) => {
    ui.dialog = { confirm: 'OK', cancel: 'Cancel', ...options, resolve }
  })
}

export function answer(value) {
  const { resolve } = ui.dialog
  ui.dialog = null
  resolve(value)
}

let timer
export function toast(text, { error = false } = {}) {
  clearTimeout(timer)
  ui.toast = { text, error }
  if (!error) timer = setTimeout(() => (ui.toast = null), 8000)
}
