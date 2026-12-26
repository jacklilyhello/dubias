<p align="center">
  <a href="https://www.lily.lat/"><img src="./web/public/branding/logo.png" width="104" height="104" alt="Dubias"></a><br>
  <a href="https://www.lily.lat/">by Lily</a>
</p>

# Dubias · Определение языковой модели по числовому отпечатку

[简体中文](./README.zh-CN.md) · [English](./README.md) · [日本語](./README.ja.md) · [Русский](./README.ru.md)

**[Проверка](https://dubias.lily.lat/)** · [Документация](https://dubias.lily.lat/docs/en) · [Репозиторий](https://github.com/jacklilyhello/dubias)

Отправьте модели три задания и вставьте ответы на странице. Dubias сравнит распределения чисел с эталонными образцами прямо в браузере. В режиме API ответы собираются автоматически.

Рейтинг отражает сходство с образцами в базе и сам по себе не подтверждает идентичность модели. Запросы к API могут быть платными. При выборе прокси через него проходит ваш ключ.

[Быстрый старт](https://dubias.lily.lat/docs/en/quick-start) · [Подключение](https://dubias.lily.lat/docs/en/web/connection) · [CLI](https://dubias.lily.lat/docs/en/cli) · [SDK](https://dubias.lily.lat/docs/en/sdk) · [Ограничения](https://dubias.lily.lat/docs/en/disclaimer)

## Локальная разработка

В корне репозитория используйте Bun 1.5.0. Команда `bun run dev:docs` запускает документацию. `bun run build` собирает сайт, базу образцов, документацию и прокси в каталоге `web/dist`.

```sh
git clone https://github.com/jacklilyhello/dubias.git
cd dubias
bun install --frozen-lockfile
bun run dev
```

[Cloudflare](https://dubias.lily.lat/docs/en/deployment) · [MIT](./LICENSE)
