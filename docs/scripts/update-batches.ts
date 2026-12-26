import { readFile, writeFile } from 'node:fs/promises'
import { join, resolve } from 'node:path'

/**
 * Add signed sample archives published in this repository to the historical checksum index.
 * Keep the index complete if a release is removed or a new fork has no release assets yet.
 */
const releasesUrl = 'https://api.github.com/repos/jacklilyhello/dubias/releases?per_page=100'

type Release = {
  published_at: string
  assets: { name: string; size: number; digest: string | null }[]
}

const releases: Release[] = []
for (let page = 1; ; page++) {
  const response = await fetch(`${releasesUrl}&page=${page}`, { headers: { Accept: 'application/vnd.github+json' } })
  if (!response.ok) throw new Error(`GitHub answered ${response.status} for ${response.url}`)
  const batch = await response.json() as Release[]
  releases.push(...batch)
  if (batch.length < 100) break
}

const archives = releases
  .sort((a, b) => b.published_at.localeCompare(a.published_at))
  .flatMap(release => release.assets
    .filter(asset => asset.name.endsWith('.tar.zst'))
    .map(asset => {
      if (!asset.digest || !/^sha256:[0-9a-f]{64}$/.test(asset.digest)) throw new Error(`GitHub reports no SHA-256 for ${asset.name}`)
      return {
        name: asset.name.replace(/\.tar\.zst$/, ''),
        date: release.published_at.slice(0, 10),
        bytes: asset.size,
        sha256: asset.digest.slice('sha256:'.length),
      }
    }))

const target = join(resolve(import.meta.dirname, '..'), 'content/batches.json')
const history: typeof archives = JSON.parse(await readFile(target, 'utf8'))
const byDigest = new Map(history.map(item => [item.sha256, item]))
for (const item of archives) {
  if (!/^[a-zA-Z0-9_.+-]+$/.test(item.name)) throw new Error('Unexpected archive name')
  byDigest.set(item.sha256, item)
}
const merged = [...byDigest.values()].sort((a, b) => b.date.localeCompare(a.date))
await writeFile(target, `${JSON.stringify(merged, null, 2)}\n`)
console.log(`${merged.length} checksums written to ${target}`)
