import { useRuntimeConfig } from '#app'

export const useApi = () => {
  const config = useRuntimeConfig()
  const base = (config.app?.baseURL || '/').replace(/\/$/, '')

  const apiUrl = (path: string): string => {
    const clean = path.startsWith('/') ? path : '/' + path
    return `${base}${clean}`
  }

  return {
    apiUrl,
    base
  }
}
