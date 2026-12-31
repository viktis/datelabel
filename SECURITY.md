# Security · Безопасность

## Private reports

On the original GitHub repository, use **Security → Report a vulnerability** if available. If the button is missing, request a private contact from the maintainer without posting details. Do not use a public issue or pull request for sensitive information. Include the version, affected feature, impact and a minimal example with dummy data. Never attach real labels, profiles, session cookies or raw logs.

## Deployment boundary

DateLabel has no accounts or roles. Anyone who can reach the API can read and change the shared printer destination and submit jobs. The private IPv4 restriction is not authentication. Use a trusted network or require authentication on every route, including API and documentation routes. Allow the container to reach only the intended printer and necessary network services. TCP printing is not encrypted. A preview also sends text to the server; browser history and profile backups may contain private information.

## Приватные сообщения

В исходном репозитории GitHub используйте **Security → Report a vulnerability**, если кнопка доступна. Иначе попросите у сопровождающего приватный канал связи без описания проблемы. Не публикуйте чувствительные сведения в Issues и Pull Requests. Укажите версию, затронутую функцию, последствия и минимальный пример с вымышленными данными. Не прикладывайте настоящие этикетки, профили, cookie или полные журналы.

## Границы доступа

В DateLabel нет учётных записей и ролей. Любой с доступом к API может читать и менять адрес принтера и отправлять задания. Ограничение адресов частной сетью не заменяет авторизацию. Используйте доверенную сеть или требуйте вход на всех маршрутах, включая API и документацию. Ограничьте исходящие подключения контейнера принтером и необходимыми сетевыми службами. TCP-печать не шифруется. Текст предпросмотра тоже передаётся на сервер. История в браузере и копии профиля могут содержать личные данные.
