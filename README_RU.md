<p align="center"><a href="README.md">English</a> · <a href="README_RU.md">Русский</a></p>

# CustomGram

**CustomGram — персональная сборка для iOS, устанавливаемая вручную (sideload).**
Это Jerkgram 1.2.0 (Telegram-iOS 13.2) с перенесённой поверх системой функций Wraithgram.

Приложение не является официальным клиентом Telegram, не связано с Telegram, Jerkgram или
Wraithgram и не распространяется через магазины приложений.

## Что внутри

**Основа — Jerkgram 1.2.0:**

- локально сохранённый контекст сообщений: история правок, восстановленные ответы и медиа,
  единый экран «Time Machine»;
- дополнительные настройки приватности для read / typing / presence;
- остальные power-user возможности Jerkgram.

**Перенесено из Wraithgram:**

- Ghost Mode: управление отчётами о прочтении, индикатором набора и статусом «в сети»;
- анти-удаление входящих сообщений;
- работа с сообщениями: пересылка/копирование, перевод, переход к следующему сообщению;
- интерфейс: своя нижняя панель, подписи, шрифты, оформление чатов, насыщенность цветов имён;
- маски для камеры и поддержка круглых видео;
- голосовые эффекты, эквалайзер и настройки воспроизведения;
- сетевые инструменты и прокси, включая VLESS;
- экспорт профиля, локальные подарки, резервная копия сессий, оценка даты регистрации аккаунта;
- безопасность: блокировка чатов, секретная папка, дополнения к паролю, защита от скриншотов;
- меню настроек Wraithgram и локализации (en, ru, uk, ar).

Точный набор зависит от сборки. Эта ветка — development-ветка, а не релиз.

## Сборка

- **GitHub Actions:** **Actions → «Build IPA for re-signing»**, укажи свой bundle ID, номер
  сборки и runner с версией Xcode из `versions.json`. В секретах репозитория задай
  `TELEGRAM_API_ID` и `TELEGRAM_API_HASH`. В артефактах появится IPA для переподписи.
- **Локально:** macOS с Xcode из `versions.json`; запусти `build-system/WGBuildResign.sh`
  со своими `api_id`/`api_hash`, bundle ID и сертификатом подписи.

В репозитории нет сертификатов, provisioning-профилей, ключей, сессий и `api_hash` — всё это
сборщик предоставляет сам. Подробности: [`docs/BUILDING.md`](docs/BUILDING.md) и
[`docs/customgram-merge.md`](docs/customgram-merge.md).

## Происхождение

```text
База        исходники Jerkgram 1.2.0
Telegram    TelegramMessenger/Telegram-iOS, тег release-13.2
            коммит 24638bc69bd083981b178dd1e7f921eebbf7fc46
Функции     Wraithgram (github.com/Wraithgram/ios), коммит 7ffb0fc4
Слияние     docs/customgram-merge.md
```

`JERKGRAM_RELEASE.json` и `public-source-manifest.json` описывают снимок исходников Jerkgram
`v1.2.0`, а не эту ветку. Подробнее: [`UPSTREAM.md`](UPSTREAM.md).

## Лицензия

CustomGram распространяется по **GNU General Public License, version 2 or later** — так же,
как проекты, из которых он собран. Файл [`LICENSE`](LICENSE) и все copyright-уведомления в
исходниках сохранены; проект не перелицензируется.

Сторонние компоненты сохраняют собственные лицензии и уведомления — они остаются рядом с
компонентами и перечислены в [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

CustomGram — независимый проект. Он не связан с Telegram Messenger LLP, проектом Jerkgram или
проектом Wraithgram, не одобрен и не выпускается ими. «Telegram» — товарный знак его
правообладателя; здесь он используется только для описания совместимости с Telegram API.

Ответственность за соблюдение Telegram API Terms of Service и законодательства своей страны
при сборке и использовании приложения лежит на пользователе.
