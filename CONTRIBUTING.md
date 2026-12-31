# Contributing to DateLabel · Как помочь проекту

[English](README.md) · [Русский](README.ru.md) · [API](API.md) · [Security / Безопасность](SECURITY.md)

## English

Small changes are welcome, especially reports from real printers. Include the model, roll type, app version and whether you tested a preview, simulated transport or physical output. Use fictional label text. For security concerns follow the private reporting instructions above.

Keep quick printing one tap away. Design for a phone first, then check desktop keyboard navigation. A change to printed output should explain what changed on the tape. Keep the CLI separate: pass a PNG to `brother_ql_create`, not Python objects to driver internals.

From the source root with Python 3.11+, Node.js, Docker and Compose v2:

```sh
python3 tests/release.py
sh tests/check.sh
```

The first command checks the source package without writing a ZIP. The second builds `datelabel:smoke` and runs an isolated test with a mocked printer. Builds download dependencies; the smoke test itself has no network. The x64 CI job also captures both screens in Chromium. Look for the `mobile-screens` artifact in the workflow run.

For UI changes open `/?debug=1` on a test instance. Check both languages, light and dark themes, screen snapping, custom preview and repeated taps. Debug mode still sends preview text. Never run automated print tests against a live printer.

Update both READMEs, API examples and the changelog as applicable. New public files must be listed in `tests/release.py`. Submit only work you can share under the [project terms](LICENSE); document third-party sources and changes in [NOTICES](NOTICES.md).

## Русский

Особенно полезны отзывы с настоящих принтеров. Укажите модель, тип ленты, версию приложения и что именно проверили: макет, имитацию отправки или физическую печать. Используйте вымышленный текст. О проблемах безопасности сообщайте приватно по инструкции выше.

Сохраните быструю печать в одно нажатие. Сначала проверьте интерфейс на телефоне, затем навигацию с клавиатуры. Если меняется печать, опишите разницу на ленте. Передавайте PNG утилите `brother_ql_create` без импорта внутренних модулей драйвера.

Выполните две команды выше из корня исходников с Python 3.11+, Node.js, Docker и Compose v2. Первая проверяет комплект без записи ZIP. Вторая собирает `datelabel:smoke` и запускает тест с имитатором принтера без сети. Для сборки нужен интернет. В CI на x64 снимки обоих экранов в Chromium доступны в артефакте `mobile-screens`.

Для изменений интерфейса откройте `/?debug=1` на тестовом экземпляре. Проверьте оба языка, светлую и тёмную темы, переключение экранов, предпросмотр и серию нажатий. Текст предпросмотра передаётся на сервер и в тестовом режиме. Не запускайте автоматические тесты печати на рабочем принтере.

При необходимости обновите оба README, примеры API и историю изменений. Новые публичные файлы добавляйте в `tests/release.py`. Присылайте только материалы, которые вправе распространять на [условиях проекта](LICENSE). Источники заимствований и изменения указывайте в [NOTICES](NOTICES.md).
