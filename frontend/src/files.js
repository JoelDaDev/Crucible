import { ref } from 'vue'

/** Open the browser's file picker. Resolves to a File, or null if cancelled. */
export function chooseFile(accept) {
  return new Promise((resolve) => {
    const input = document.createElement('input')
    input.type = 'file'
    input.accept = accept
    input.hidden = true
    const finish = (file) => {
      input.remove()
      resolve(file)
    }
    input.addEventListener('change', () => finish(input.files[0] ?? null))
    input.addEventListener('cancel', () => finish(null))
    document.body.append(input)
    input.click()
  })
}

/** Read a File into the project's asset shape: { filename, data: base64 }. */
export function readAsset(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => {
      const url = reader.result
      const comma = url.indexOf(',') // an empty file may have no data part at all
      resolve({ filename: file.name, data: comma < 0 ? '' : url.slice(comma + 1) })
    }
    reader.onerror = () => reject(reader.error)
    reader.readAsDataURL(file)
  })
}

export const pngUrl = (asset) => `data:image/png;base64,${asset.data}`

export function base64ToBlob(data) {
  return new Blob([Uint8Array.from(atob(data), (c) => c.charCodeAt(0))])
}

/** Click-or-drop behaviour shared by the file field and the cube net. `error` is a ref. */
export function useAssetInput(extension, error, onAsset) {
  const dragging = ref(false)

  async function accept(file) {
    if (!file) return
    if (!file.name.toLowerCase().endsWith(extension)) {
      error.value = `${file.name} is not a ${extension} file`
      return
    }
    try {
      onAsset(await readAsset(file))
      error.value = ''
    } catch {
      error.value = `Could not read ${file.name}`
    }
  }

  return {
    dragging,
    pick: async () => accept(await chooseFile(extension)),
    onDragover: (event) => {
      event.preventDefault()
      dragging.value = true
    },
    onDragleave: () => (dragging.value = false),
    onDrop: (event) => {
      event.preventDefault()
      dragging.value = false
      accept(event.dataTransfer.files[0])
    },
  }
}
