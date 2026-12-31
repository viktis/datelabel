# Changes / Изменения

## 1.2.0 — Unreleased / В разработке

- Home screen installation, hold for label options and on-demand printer status. / Установка на домашний экран, параметры этикетки по удержанию и запрос статуса принтера.

## 1.1.0 — 2026-12-31

- PNG input to the standalone `brother_ql_create` CLI, followed by raster calibration and TCP delivery. Physical output verified on QL-710W. / PNG передаётся отдельной утилите `brother_ql_create`, затем выполняются калибровка растра и отправка по TCP. Печать проверена на QL-710W.
- New SVG logo and browser icon. / Новый логотип SVG и значок вкладки.
- English and Russian UI, localized quick labels and dates, per-browser language preference. / Русский и английский интерфейс, локализованные быстрые этикетки и даты, язык на устройстве.
- Portable loopback-only Compose defaults, health check, bilingual docs and isolated smoke test. / Переносимый Compose с доступом по умолчанию только с хоста, проверка здоровья, двуязычная документация и изолированный тест.
- Unexpected HTML responses no longer count as successful API requests. / HTML вместо ответа API больше не считается успешной отправкой.

## 1.0.0 — Baseline / Исходная версия

- Mobile quick print, custom labels, preview, settings and direct TCP printing in one container on HTTP 8080. / Быстрая печать с телефона, редактор, предпросмотр, настройки и прямая отправка по TCP в одном контейнере на HTTP 8080.
