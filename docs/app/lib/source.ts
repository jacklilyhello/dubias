import { llms, loader } from 'fumadocs-core/source'
import { defineDocs } from 'fumadocs-mdx/macro'
import { icons } from './icons'
import { i18n } from './i18n'
import { docsBase, siteOrigin } from './shared'
import { localizedUrl } from './urls'

export const docs = defineDocs({
  dir: 'content/docs',
  docs: {
    async: true,
    lastModified: true,
    postprocess: { includeProcessedMarkdown: true },
  },
})

export const source = loader({
  source: docs.toFumadocsSource(),
  baseUrl: docsBase,
  url: localizedUrl(docsBase),
  i18n,
  icon: name => (name ? icons[name] : undefined),
})

// The generated API pages render a React component. Their processed MDX only
// contains a generator comment, so use the same OpenAPI contract for plain text.
async function operationMarkdown(id: string) {
  const { default: spec } = await import('../../../worker/openapi.json')
  const path = '/api/proxy'
  for (const [method, operation] of Object.entries(spec.paths[path])) {
    if (operation.operationId !== id) continue
    const rows = Object.entries(operation.responses).map(([code, response]) => {
      const description = 'description' in response ? response.description : spec.components.responses.Forbidden.description
      return `- ${code} — ${description}`
    })
    return [`${method.toUpperCase()} ${siteOrigin}${path}`, operation.description, '## HTTP responses', rows.join('\n')].join('\n\n')
  }
  throw new Error(`Unknown API operation: ${id}`)
}

/** The copy button, per-page Markdown and combined text all use the public canonical URL. */
export const docsLlms = llms(source, {
  renderPage: async page => {
    const id = page.slugs[2]
    const text = page.slugs[0] === 'reference' && page.slugs[1] === 'proxy-api' && id
      ? await operationMarkdown(id)
      : await page.data.getText('processed')
    return `# ${page.data.title} (${siteOrigin}${page.url})\n\n${text.trim()}`
  },
})
