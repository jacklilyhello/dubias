<p align="center">
  <a href="https://www.lily.lat/"><img src="./web/public/branding/logo.png" width="104" height="104" alt="Dubias"></a><br>
  <a href="https://www.lily.lat/">by Lily</a>
</p>

# Dubias · 语言模型指纹检测

[简体中文](./README.zh-CN.md) · [English](./README.md) · [日本語](./README.ja.md) · [Русский](./README.ru.md)

**[开始检测](https://dubias.lily.lat/)** · [文档](https://dubias.lily.lat/docs) · [项目仓库](https://github.com/jacklilyhello/dubias)

把三道数字挑战发给待测模型，粘贴回答后，Dubias 会在你的浏览器里把数字分布与参考库比对。也可以在 API 模式中配置接口，让网页自动取样。

排名只表示与库中样本的相似程度，无法单独证明模型身份。API 模式可能产生费用，使用代理时密钥会经过代理服务器。

[快速开始](https://dubias.lily.lat/docs/quick-start) · [连接方式](https://dubias.lily.lat/docs/web/connection) · [CLI](https://dubias.lily.lat/docs/cli) · [SDK](https://dubias.lily.lat/docs/sdk) · [免责声明](https://dubias.lily.lat/docs/disclaimer)

## 本地开发

在仓库根目录使用 Bun 1.5.0。`bun run dev:docs` 启动文档，`bun run build` 将检测页、参考库、文档和同源代理打包到 `web/dist`。

```sh
git clone https://github.com/jacklilyhello/dubias.git
cd dubias
bun install --frozen-lockfile
bun run dev
```

[Cloudflare](https://dubias.lily.lat/docs/deployment) · [MIT](./LICENSE)
