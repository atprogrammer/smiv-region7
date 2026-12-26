import { defineNuxtPlugin, useRuntimeConfig } from '#app'

export default defineNuxtPlugin((nuxtApp) => {
  const config = useRuntimeConfig()
  const base = (config.app?.baseURL || '/').replace(/\/$/, '')

  const originalFetch = globalThis.$fetch
  globalThis.$fetch = ((request: any, opts?: any) => {
    if (typeof request === 'string' && request.startsWith('/api/')) {
      if (base) {
        request = `${base}${request}`
      }
    }
    opts = opts || {}
    opts.headers = opts.headers || {}

    if (process.client) {
      const token = localStorage.getItem('svirs_token')
      const role = localStorage.getItem('svirs_user_role')
      
      if (token) {
        if (opts.headers instanceof Headers) {
          opts.headers.set('Authorization', `Bearer ${token}`)
          if (role) opts.headers.set('X-User-Role', role)
        } else {
          opts.headers['Authorization'] = `Bearer ${token}`
          if (role) opts.headers['X-User-Role'] = role
        }
      }
    }
    return originalFetch(request, opts)
  }) as any
})
