const BASE_URL = import.meta.env.VITE_API_BASE_URL

export class ApiError extends Error {
  status: number
  body: unknown

  constructor(status: number, body: unknown) {
    super(`API request failed with status ${status}`)
    this.status = status
    this.body = body
  }
}

async function parseJsonBody(res: Response): Promise<unknown> {
  try {
    return await res.json()
  } catch {
    return null
  }
}

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    throw new ApiError(res.status, await parseJsonBody(res))
  }
  return (await parseJsonBody(res)) as T
}

export async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`)
  return handleResponse<T>(res)
}

export async function post<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  return handleResponse<T>(res)
}

// FastAPI's `detail` field on a 422 comes in two shapes depending on where the
// error originated: Pydantic body validation gives an array of {loc, msg}, but
// a plain `HTTPException(422, "some string")` (used for business-rule checks
// like duplicate/missing product ids) gives a bare string. Both need a fallback
// so an unhandled shape doesn't render as a blank error box.
export function formatErrorDetail(body: unknown): string[] {
  const detail = (body as { detail?: unknown } | null)?.detail
  if (typeof detail === 'string') return [detail]
  if (Array.isArray(detail)) {
    return detail.map((entry) => {
      const loc = (entry as { loc?: unknown[] })?.loc
      const msg = (entry as { msg?: unknown })?.msg
      const field = Array.isArray(loc) && loc.length > 0 ? String(loc[loc.length - 1]) : null
      return field ? `${field}: ${String(msg)}` : String(msg)
    })
  }
  return []
}
