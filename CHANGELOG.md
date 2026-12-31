# Changes / Изменения

## 1.2.0 — 2026-12-31

- Hold for custom dates, expiry, copies and a live preview. Install on your home screen. / Удерживайте карточку для выбора даты, срока и копий с предпросмотром. Доступна установка на домашний экран.
- Ten UI and label languages, independent date formats. / Десять языков интерфейса и этикеток, отдельный выбор формата даты.
- Experimental: 23 profiles, 19 QL media formats, network QL status and Linux USB output. No physical tests for this version. PT-2430PC not supported. / Экспериментально: 23 профиля, 19 форматов QL, статус сетевых QL и USB на Linux. Версия проверена без физической печати. PT-2430PC не поддерживается.

## 1.2.0-beta.2 — Preview / Предварительная версия

- Sticky panel controls, keyboard-aware layout, date shortcuts and animated previews. / Закреплённые кнопки, адаптация к клавиатуре, быстрый выбор даты и анимация предпросмотра.
- 23 experimental profiles, 19 QL media sizes, saved TCP QL printer status and Linux USB output. No USB status or PT-2430PC support. / 23 экспериментальных профиля, 19 размеров QL, статус сохранённого сетевого QL и USB на Linux. Нет статуса по USB и поддержки PT-2430PC.
- Independent label language and date format; eight additional partial translations. / Отдельный выбор языка этикетки и формата даты, восемь дополнительных частичных переводов.

## 1.2.0-beta.1 — Preview / Предварительная версия

- Date and shelf-life shortcuts, copy stepper and PNG previews. Set `PREVIEW_ONLY=1` to disable printing, status and profile writes. / Быстрый выбор даты и срока, кнопки количества копий и PNG-предпросмотр. `PREVIEW_ONLY=1` отключает печать, запрос статуса и запись профиля.

- Home screen installation, hold for label options and on-demand printer status. / Установка на домашний экран, параметры этикетки по удержанию и запрос статуса принтера.

## 1.1.0 — 2026-12-31

- PNG input to the standalone `brother_ql_create` CLI, followed by raster calibration and TCP delivery. Physical output verified on QL-710W. / PNG передаётся отдельной утилите `brother_ql_create`, затем выполняются калибровка растра и отправка по TCP. Печать проверена на QL-710W.
- New SVG logo and browser icon. / Новый логотип SVG и значок вкладки.
- English and Russian UI, localized quick labels and dates, per-browser language preference. / Русский и английский интерфейс, локализованные быстрые этикетки и даты, язык на устройстве.
- Portable loopback-only Compose defaults, health check, bilingual docs and isolated smoke test. / Переносимый Compose с доступом по умолчанию только с хоста, проверка здоровья, двуязычная документация и изолированный тест.
- Unexpected HTML responses no longer count as successful API requests. / HTML вместо ответа API больше не считается успешной отправкой.

## 1.0.0 — Baseline / Исходная версия

- Mobile quick print, custom labels, preview, settings and direct TCP printing in one container on HTTP 8080. / Быстрая печать с телефона, редактор, предпросмотр, настройки и прямая отправка по TCP в одном контейнере на HTTP 8080.
