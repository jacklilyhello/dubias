<p align="center">
  <a href="https://www.lily.lat/"><img src="./web/public/branding/logo.png" width="104" height="104" alt="Dubias"></a><br>
  <a href="https://www.lily.lat/">by Lily</a>
</p>

# Dubias · Language model fingerprinting

[简体中文](./README.zh-CN.md) · [English](./README.md) · [日本語](./README.ja.md) · [Русский](./README.ru.md)

**[Detector](https://dubias.lily.lat/)** · [Documentation](https://dubias.lily.lat/docs/en) · [Repository](https://github.com/jacklilyhello/dubias)

Send the three number prompts to a model, then paste its replies. Dubias compares the distributions with a reference bank in your browser. API mode can collect replies for you.

A rank measures similarity within the bank. It cannot establish a model’s identity. API calls can cost money, and a proxy receives the key when you use one.

[Quick start](https://dubias.lily.lat/docs/en/quick-start) · [Connections](https://dubias.lily.lat/docs/en/web/connection) · [CLI](https://dubias.lily.lat/docs/en/cli) · [SDK](https://dubias.lily.lat/docs/en/sdk) · [Disclaimer](https://dubias.lily.lat/docs/en/disclaimer)

## Local development

Use Bun 1.5.0 at the repository root. Run `bun run dev:docs` for the docs. `bun run build` packages the detector, reference library, documentation and same-origin proxy in `web/dist`.

```sh
git clone https://github.com/jacklilyhello/dubias.git
cd dubias
bun install --frozen-lockfile
bun run dev
```

[Cloudflare](https://dubias.lily.lat/docs/en/deployment) · [MIT](./LICENSE)
