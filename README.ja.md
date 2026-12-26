<p align="center">
  <a href="https://www.lily.lat/"><img src="./web/public/branding/logo.png" width="104" height="104" alt="Dubias"></a><br>
  <a href="https://www.lily.lat/">by Lily</a>
</p>

# Dubias · 言語モデルのフィンガープリント検出

[简体中文](./README.zh-CN.md) · [English](./README.md) · [日本語](./README.ja.md) · [Русский](./README.ru.md)

**[検出](https://dubias.lily.lat/)** · [ドキュメント](https://dubias.lily.lat/docs/en) · [リポジトリ](https://github.com/jacklilyhello/dubias)

3 つの数字の課題をモデルに送り、回答を貼り付けると、ブラウザ内で数値の分布を参照データと比較します。API モードでは回答を自動で取得できます。

順位は参照データとの類似度を表します。モデルの身元を保証するものではありません。API の利用には費用がかかる場合があります。プロキシ経由ではキーもプロキシを通ります。

[クイックスタート](https://dubias.lily.lat/docs/en/quick-start) · [接続方法](https://dubias.lily.lat/docs/en/web/connection) · [CLI](https://dubias.lily.lat/docs/en/cli) · [SDK](https://dubias.lily.lat/docs/en/sdk) · [免責事項](https://dubias.lily.lat/docs/en/disclaimer)

## ローカル開発

リポジトリのルートで Bun 1.5.0 を使用してください。`bun run dev:docs` でドキュメントを起動し、`bun run build` でサイト、参照データ、ドキュメントとプロキシを `web/dist` に出力します。

```sh
git clone https://github.com/jacklilyhello/dubias.git
cd dubias
bun install --frozen-lockfile
bun run dev
```

[Cloudflare](https://dubias.lily.lat/docs/en/deployment) · [MIT](./LICENSE)
