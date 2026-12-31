# DateLabel · Operations / Обслуживание

[English](#en) · [Русский](#ru) · [API](API.md) · [Security](SECURITY.md)

<a id="en"></a>
## English

Run the commands below from the directory containing `compose.public.yaml` on the Docker host. They assume the default loopback binding. If you changed `BIND_ADDRESS`, use that IP instead of `127.0.0.1`. Do not send profiles to an external host.

**Backup.** After saving Settings at least once, run the backup command below. Keep the JSON private and move it outside the source tree before updating. It contains the shared printer address, model and calibration, not browser preferences or history. Back up `.env` separately if used. Use a new filename for each backup.

**Update.** Keep the same Compose project name and volume. Replace the source files, preserve `.env`, then rebuild. Never use `down -v` unless deleting the profile is intentional. Run one worker and one replica: jobs are serialized inside the process.

**Restore.** Keep users off the service while restoring. Verify the target address and backup first. The PUT below replaces the active profile for all devices without printing. Use a trusted local connection. Check Settings, then open `/?debug=1` before testing a real label.

| Symptom | First check |
|---|---|
| Phone cannot open the page | Default access is host-only. See [phone setup](README.md#using-a-phone). |
| Settings disappear after an update | Check the Compose project name and volume before saving new settings. |
| Healthy container, no label | Health checks only read settings. Check model, roll, lid, printer power, DNS inside Docker and network access to TCP 9100. |
| Login page instead of preview | Renew the proxy session. Route the entire hostname to HTTP 8080. |
| Timeout or busy printer | Look for an existing label before retrying. Do not automate retries. |

<a id="ru"></a>
## Русский

Выполняйте команды ниже в каталоге с `compose.public.yaml` на машине с Docker. Команды рассчитаны на стандартный локальный адрес. Если меняли `BIND_ADDRESS`, замените `127.0.0.1` на этот IP. Не отправляйте профиль на внешний сервер.

**Резервная копия.** Хотя бы один раз сохраните настройки в интерфейсе, затем выполните команду копирования. Перед обновлением перенесите JSON за пределы каталога проекта. В файле есть адрес принтера, модель и калибровка, но нет истории и настроек браузера. Не публикуйте его. Если есть `.env`, сохраните отдельно. Для каждой копии выбирайте новое имя файла.

**Обновление.** Сохраните имя проекта Compose и том. Замените исходники, оставьте `.env` и пересоберите контейнер. `down -v` удалит профиль. Используйте одну реплику и один процесс Uvicorn: задания выполняются последовательно внутри процесса.

**Восстановление.** Попросите пользователей не работать с приложением. Проверьте адрес сервера и содержимое копии. Команда PUT заменит активный профиль для всех устройств без печати. Используйте доверенное локальное подключение. Сверьте настройки в интерфейсе и откройте `/?debug=1` перед физической печатью.

| Симптом | Что проверить |
|---|---|
| Телефон не открывает страницу | По умолчанию доступ только с сервера. См. [доступ с телефона](README.ru.md#доступ-с-телефона). |
| После обновления пропали настройки | Проверьте имя проекта Compose и том, прежде чем сохранять новый профиль. |
| Контейнер healthy, этикетки нет | Проверка читает только настройки. Проверьте модель, ленту, крышку, питание, DNS внутри Docker и доступ к TCP 9100. |
| Вместо макета страница входа | Войдите заново. Все маршруты домена должны вести на HTTP 8080. |
| Тайм-аут или принтер занят | До повтора убедитесь, что этикетка не вышла. Не настраивайте автоматический повтор. |

## Commands / Команды

Status and logs / Состояние и журналы:

```sh
docker compose -f compose.public.yaml ps
docker compose -f compose.public.yaml logs --tail=80 datelabel
```

Backup / Создание копии:

```sh
docker compose -f compose.public.yaml cp datelabel:/app/data/profile.json ./profile-backup.json
```

Update / Обновление:

```sh
docker compose -f compose.public.yaml up -d --build
```

Restore only if needed / Только для восстановления:

```sh
curl -fsS -X PUT http://127.0.0.1:8080/api/v1/settings \
  -H 'Content-Type: application/json' \
  --data-binary @profile-backup.json -o /dev/null
```

## USB (experimental Linux usblp / экспериментально)

Map one dedicated printer only. Verify model and device after reconnecting; do not share with CUPS. Set LP_GID to the numeric group from `stat -c %g /dev/usb/lp0`. Merge under the service and recreate. Select USB and the exact model. No status or network fallback. Check output before retrying a failed transfer. PT-2430PC is not a supported profile.

Пробросьте один выделенный принтер без CUPS. После переподключения сверяйте модель и устройство. В LP_GID укажите номер группы из `stat -c %g /dev/usb/lp0`. Добавьте в сервис Compose, пересоздайте контейнер, выберите USB и точную модель. Нет статуса и переключения на TCP. После ошибки проверьте результат перед повтором. Профиля PT-2430PC нет.

```yaml
devices:
  - /dev/usb/lp0:/dev/usb/lp0:w
group_add:
  - "${LP_GID:?Set LP_GID}"
```
