import { useRuntimeConfig } from '#app'

export const useApi = () => {
  const config = useRuntimeConfig()
  const base = (config.app?.baseURL || '/').replace(/\/$/, '')

  const apiUrl = (path: string): string => {
    const clean = path.startsWith('/') ? path : '/' + path
    return `${base}${clean}`
  }

  const downloadAuthorizedFile = async (path: string, fallbackFilename: string, token?: string | null) => {
    const headers: Record<string, string> = {}
    if (token) {
      headers['Authorization'] = `Bearer ${token}`
    }
    const res = await fetch(apiUrl(path), { headers })
    if (!res.ok) {
      let msg = `ดาวน์โหลดไม่สำเร็จ (HTTP ${res.status})`
      try {
        const err = await res.json()
        if (err?.detail) msg = err.detail
      } catch {
        // ignore JSON parse errors
      }
      throw new Error(msg)
    }
    const blob = await res.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = fallbackFilename
    document.body.appendChild(a)
    a.click()
    a.remove()
    window.URL.revokeObjectURL(url)
  }

  return {
    apiUrl,
    downloadAuthorizedFile,
    base
  }
}
