# DateLabel — источники и лицензии

DateLabel author / Автор DateLabel: [viktis](https://github.com/viktis)

## Scope / Область действия

DateLabel code and documentation, including the `label.py` adaptation, use [CC BY-NC-SA 4.0](LICENSE). Noncommercial use only. When sharing, credit the authors, link to the license, indicate changes and share adaptations under the same terms. Third-party dependencies retain their own licenses. Compatibility with the GPL driver for distribution of the combined application or image remains unresolved.

Код и документация DateLabel, включая адаптацию `label.py`, распространяются на условиях [CC BY-NC-SA 4.0](LICENSE). Только некоммерческое использование. При распространении указывайте авторов, ссылку на лицензию и внесённые изменения, а адаптации распространяйте на тех же условиях. У зависимостей свои лицензии. Вопрос совместимости с GPL-драйвером при распространении приложения в сборе или образа пока не решён.

## Renderer / Рендерер

`label.py` — адаптация части [printer_service.py](https://github.com/Dodoooh/brother_ql_app/blob/bf5063e8618a4cdbdb1f41607f15f9811b1fc80b/src/services/printer_service.py) из brother_ql_app, Dodoooh и участники проекта. Исходник и адаптация: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode), [лицензия проекта](https://github.com/Dodoooh/brother_ql_app/blob/bf5063e8618a4cdbdb1f41607f15f9811b1fc80b/LICENSE). Без гарантий. Только некоммерческое использование; при распространении сохраняйте атрибуцию, указывайте изменения и соблюдайте ShareAlike.

Изменения: переносы, подбор кегля, отрисовка и поправка поля растра сокращены до обычного текста поперёк непрерывной ленты 62 мм. DateLabel передаёт временный PNG штатной утилите brother_ql_create, калибрует полученный поток команд Brother и отправляет его по TCP. Драйвер не импортируется приложением; ограничение NC на него не распространяется. Параметры печати и калибровка по умолчанию соответствуют кухонному профилю; сдвиг X, обрезка, качество, дизеринг и порог передаются из настроек DateLabel. HTTP-обработчики и TCP-отправка реализованы отдельно.

## Прямые зависимости образа

- [brother-ql-inventree 1.3](https://pypi.org/project/brother-ql-inventree/1.3/) — GPL-3.0-or-later (brother_ql_inventree-1.3.dist-info/LICENSE), драйвер Brother QL, форк brother_ql (Philipp Klaus и участники).
- [Pillow](https://python-pillow.org/) — HPND (PIL/Pillow).
- [FastAPI](https://fastapi.tiangolo.com/) и [Pydantic](https://docs.pydantic.dev/) — MIT; [Uvicorn](https://www.uvicorn.org/) — BSD-3-Clause.
- DejaVu Sans Bold — DejaVu Fonts, Bitstream Vera; условия и уведомления в /usr/share/doc/fonts-dejavu-core/copyright.

Оригинальные уведомления пакетов Python сохраняются внутри образа в /usr/local/lib/python3.11/site-packages/*dist-info/. Для Debian см. /usr/share/doc/*/copyright, для Python — /usr/local/lib/python3.11/LICENSE.txt.

## English — attribution and scope

`label.py` adapts [printer_service.py](https://github.com/Dodoooh/brother_ql_app/blob/bf5063e8618a4cdbdb1f41607f15f9811b1fc80b/src/services/printer_service.py) by Dodoooh and contributors, under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode). The adaptation uses the same terms, without warranty. Changes: text-only wrapping, font sizing and in-memory rendering for 62 mm continuous media, configurable raster offset and driver settings. DateLabel passes a temporary PNG to the unmodified brother_ql_create executable, calibrates the resulting Brother print stream and handles TCP itself. The NC restriction does not apply to the driver. Retain attribution, indicate changes, observe NonCommercial and ShareAlike. The dependency list and license locations above apply to both languages. These notices do not grant a blanket license for the rest of the project or a combined image.
