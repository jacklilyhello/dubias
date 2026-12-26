import { getDomain } from 'tldts'
import { PROXY_ERROR_STATUS, SITE_ORIGIN } from '../shared/site'
import { proxyRequest } from '../worker/main.js'
import { validateCompletion } from './_detection'

interface RateLimit {
  limit(input: { key: string }): Promise<{ success: boolean }>
}

interface Env {
  ASSETS?: { fetch(request: Request): Promise<Response> }
  SITE_PROXY?: { fetch(request: Request): Promise<Response> }
  LIMIT_IP?: RateLimit
  LIMIT_DOMAIN?: RateLimit
  LIMIT_PLATFORM?: RateLimit
}

const platforms = new Set(['openrouter.ai', 'openai.com', 'anthropic.com', 'generativelanguage.googleapis.com'])

// Only the public relay has rate-limit bindings. Each Cloudflare location keeps its own counters.
function requestLimiter(request: Request, env?: Env) {
  const { LIMIT_IP, LIMIT_DOMAIN, LIMIT_PLATFORM } = env ?? {}
  if (!LIMIT_IP && !LIMIT_DOMAIN && !LIMIT_PLATFORM) return
  return async (hostname: string) => {
    if (!LIMIT_IP || !LIMIT_DOMAIN || !LIMIT_PLATFORM) throw new Error('Incomplete rate limit configuration')
    const ip = request.headers.get('CF-Connecting-IP') || 'unknown'
    if (!(await LIMIT_IP.limit({ key: ip })).success) return false
    // Private suffixes keep unrelated tenants of e.g. workers.dev in separate buckets.
    const domain = getDomain(hostname, { allowPrivateDomains: true }) ?? hostname
    const limiter = platforms.has(domain) ? LIMIT_PLATFORM : LIMIT_DOMAIN
    return (await limiter.limit({ key: domain })).success
  }
}

// The site's zone converts these status codes to a generic HTML 403, discarding
// the JSON error, Retry-After and the rate-limit flag. For opted-in same-origin
// browser POSTs only, carry them on a non-cacheable 400 and restore in the UI.
const htmlErrorCodes = new Set([401, 403, 405, 406, 409, 410, 413, 414, 415, 429])

function browserError(request: Request, response: Response): Response {
  const site = request.headers.get('Sec-Fetch-Site')
  if (!htmlErrorCodes.has(response.status) || request.method !== 'POST'
      || request.headers.get(PROXY_ERROR_STATUS) !== 'preserve'
      || request.headers.get('Origin') !== SITE_ORIGIN || new URL(request.url).origin !== SITE_ORIGIN
      || (site && site !== 'same-origin' && site !== 'none')) return response

  const headers = new Headers(response.headers)
  headers.set(PROXY_ERROR_STATUS, String(response.status))
  headers.set('Cache-Control', 'no-store, no-transform')
  return new Response(response.body, { status: 400, headers })
}

export default {
  async fetch(request: Request, env?: Env) {
    if (new URL(request.url).pathname !== '/api/proxy') {
      return env?.ASSETS?.fetch(request) ?? new Response('Not found', { status: 404 })
    }
    // The project's pages.dev aliases use the same Worker as the custom domain.
    if (env?.SITE_PROXY) return env.SITE_PROXY.fetch(request)
    const response = await proxyRequest(request, { validateCompletion, allowRequest: requestLimiter(request, env) })
    return browserError(request, response)
  },
}
