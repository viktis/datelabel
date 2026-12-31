# DateLabel HTTP API · v1

Same origin as the UI. Protect every route. / Тот же домен, что у интерфейса. Защищайте все маршруты.

| Method | Path | Response / Ответ |
|---|---|---|
| GET | `/api/v1/settings` | `model`, `configured`, `profile`, `defaults` |
| PUT | `/api/v1/settings` | Saved profile / Сохранённый профиль |
| POST | `/api/v1/text/preview` | PNG, no print / PNG без печати |
| POST | `/api/v1/text/print` | `{"status":"sent"}` — TCP or USB write only, not physical confirmation / Отправлено по TCP или USB, не подтверждение печати |

## Preview / Предпросмотр

```sh
curl -f http://127.0.0.1:8080/api/v1/text/preview \
  -H 'Content-Type: application/json' \
  -d '{"text":"Soup\nСуп","settings":{"label_size":"62","font_size":50,"alignment":"center"}}' \
  -o preview.png
```

Print accepts the same JSON and **uses real media**. `?debug=1` affects the web UI only. Never automatically retry a print. / Печать принимает тот же JSON и **расходует ленту**. `?debug=1` действует только в интерфейсе. Не повторяйте запрос печати автоматически.

`text`: 1–260 characters / символов, nonblank / не только пробелы. `settings` optional / необязательно. Defaults as above / выше показаны значения по умолчанию. `font_size`: 30, 50, 70, 90. `alignment`: `left`, `center`. UI limits / лимиты интерфейса: 260, 150, 95, 60 respectively / соответственно.

## Profile / Профиль

PUT the full `profile` object from GET, not the wrapper. Omitted print parameters reset to defaults. Omitted host and model are retained. Empty host disables printing. / В PUT передавайте объект `profile` из GET без обёртки. Пропущенные параметры печати сбросятся к исходным, модель и адрес сохранятся. Пустой адрес отключает печать.

```json
{"host":"","deviceModel":"QL-710W","offset":-0.5,"cut":true,"hq":true,"dither":true,"threshold":70}
```

`label_size`: `auto` (saved media or model default, not live roll detection), `62`, `29x90` etc. (QL, see `label.MEDIA`), `pt24` (PT-E550W/P700/P750W), `pt36` (PT-P900W/P950NW). Несовместимый размер / incompatible size: HTTP 422.

`deviceModel`: QL-500, QL-550, QL-560, QL-570, QL-580N, QL-600, QL-650TD, QL-700, QL-710W, QL-720NW, QL-800, QL-810W, QL-820NWB, QL-1050, QL-1060N, QL-1100, QL-1110NWB, QL-1115NWB, PT-E550W, PT-P700, PT-P750W, PT-P900W, PT-P950NW. `offset`: −1…1 mm. `threshold`: 0…100 %.

Errors / Ошибки: `422` invalid input / неверные данные; `500` profile storage / запись профиля; `502` job preparation or printer connection / подготовка задания или связь с принтером; `503` busy or unconfigured / занят или не настроен. JSON `detail` may be a string or validation array. Backend messages are not localized; the UI translates known errors. / `detail` — строка или массив ошибок валидации. Известные сообщения переводит интерфейс.


## Integration notes / Для интеграций

- `configured` means a host is set, not that the printer is online. GET exposes the private address. / `configured` означает наличие адреса, а не готовность принтера. GET раскрывает локальный адрес.
- PUT rejects unknown keys. Use JSON booleans, not strings. `cut` controls the cutter, `hq` selects high quality, `dither` enables dithering; `threshold` applies without dithering. / PUT отклоняет лишние поля. Используйте логические значения, не строки. `cut` — обрезка, `hq` — высокое качество, `dither` — дизеринг; `threshold` действует при выключенном дизеринге.
- The preview PNG is 696 pixels wide. Text containing NUL or rendering taller than 3500 pixels returns 422. / Ширина PNG — 696 точек. Символ NUL или высота макета более 3500 точек приводят к ошибке 422.
- Printing waits up to 12 seconds for the in-process lock. There is no job ID or deduplication. Check the HTTP status, media type and response body: a proxy may return a login page with HTTP 200. / Печать ждёт освобождения блокировки до 12 секунд. Нет идентификаторов заданий и защиты от дублей. Проверяйте статус, тип и тело ответа: прокси может вернуть страницу входа с HTTP 200.

## POST `/api/v1/printer/status` (experimental / экспериментально)

No body. Queries the saved printer only. No print or feed command. A snapshot, not delivery confirmation. / Без тела. Запрашивает состояние сохранённого принтера без печати и подачи ленты. Не подтверждает выполнение заданий.

`{"status":"ready"}` — `ready`, `busy`, `printing`, `unconfigured`, `cover_open`, `wrong_media`, `no_media`, `error`, `unknown`.

`transport`: `tcp` (default) / `usb`. `media`: `default` or CLI size ID. TCP QL status may include `media`, `width`, `length`, `kind`. USB status unavailable. / Для USB статус недоступен. Размер из ответа TCP нужно подтвердить и сохранить.

`preview_model` (optional, top level, preview only): simulate a supported model with its default media or an explicit `settings.label_size`, without saving the profile. Printing always uses the saved printer. / Необязательный параметр верхнего уровня `preview_model` моделирует принтер только для предпросмотра. Размер по умолчанию берётся из модели, другой можно задать через `settings.label_size`. Печать использует сохранённый профиль.
