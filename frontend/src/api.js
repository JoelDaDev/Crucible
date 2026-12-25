export class ApiError extends Error {
  constructor(message, status, errors) {
    super(message)
    this.status = status
    this.errors = errors ?? [message]
  }
}

async function request(path, options) {
  let response
  try {
    response = await fetch(path, options)
  } catch {
    throw new ApiError('Could not reach the Crucible server.', 0)
  }
  const body = await response.json().catch(() => null)
  if (!response.ok || body === null) {
    throw new ApiError(body?.detail ?? `The server returned an error (${response.status}).`, response.status, body?.errors)
  }
  return body
}

export const get = (path) => request(path)

/** `json` is already a JSON string. */
export const post = (path, json) =>
  request(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: json })
