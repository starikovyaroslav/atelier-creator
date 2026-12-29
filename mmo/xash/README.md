# Hive Xash3D — история технической сборки и проверок

> Эта документация начинается с ранней проверки переноса карты и прежнего MMO-клиента.
> Это не инструкция входа в актуальную одиночную историю: описание игры, управление
> и структура кампаний находятся в [корневом README](../../README.md). Команды ниже
> сохранены как технические инструкции соответствующих этапов разработки.

Исходный онлайн-клиент использовал неизменённый серверный протокол.

## Локальный запуск
1. Установить Python Pillow и зависимости из mmo/requirements.txt.
2. Собрать [VHLT](https://github.com/FreeSlave/vhlt), commit 13b83f91d093ef146a9a78834578994d85f99d96: make -j4 hlcsg hlbsp hlvis hlrad.
3. `python mmo/xash/build_map.py --tools /path/to/vhlt/bin`
4. `npm ci`; `npm run hive:xash:prepare -- --demo` или без демо, затем предоставьте собственный легальный ZIP.
5. `python mmo/server.py`, открыть http://127.0.0.1:8766/xash/; нажать «Запустить карту».
6. При необходимости «На весь экран».

Движок и SDK загружаются локально из закреплённого WebXash, сверяются SHA-256. Runtime, демо и BSP-intermediates не коммитятся. В текущем варианте WASM-превью не предназначено для публичного деплоя: сервер исходного MMO продолжает работать по своему Render-конфигу.

## Проверка
`npm run hive:test:map` проверяет перенос 32 исходных прямоугольников, достижимость целей, формат BSP. `npm run hive:test:xash` требует запущенный сервер, подготовленный runtime с локальной demo и Chromium; CHROMIUM_PATH задаёт путь. Браузер проверяет карту hive_sector_07, signon, всю область экрана и изменение изображения при движении. Это отделяет реальную карту WASM от исходной Three.js-игры; NPC, квесты и multiplayer всё ещё действуют только в оригинальном клиенте.

Для управляемого аватара откройте /atelier/v10/?game=1&xash=1 (с запущенным сервером и подготовленной runtime), настройте образ и нажмите «Проверить образ в WASM». Визуально проверен мужской фелинид в комплекте стражника, с хвостом и ушами в третьем лице. `npm run hive:test:avatar` проверяет этот реальный пользовательский путь. Текстуры PBR и vertex colors приблизительно запекаются в MDL, процедурный риг не равен полноценной игровой анимации.

## Экспериментальный онлайн-режим

Собрать локальный HLSDK-клиент из `x8BitRain/hlsdk-portable` commit `371cdf3b28998f4f3278d1eacd1b1250096324cc` (обычный Git-клон). Emscripten SDK 4.0.23. Из корня Atelier выполнить `python mmo/xash/sdk/prepare_client.py /path/to/hlsdk-portable`, затем из SDK checkout `emconfigure ./waf configure --emscripten -T release` и `emmake ./waf build --targets client -j4`. Скопировать полученный `build/cl_dll/client_emscripten_wasm32.wasm` в **локальный** `mmo/xash/view/runtime/hive_client.wasm`. Ничего из SDK или бинарных библиотек не добавлять в Git. После `npm run hive:xash:prepare -- --demo` и `python mmo/server.py` откройте /xash/?online=1, введите позывной, войдите в сектор. Вторая вкладка использует тот же оригинальный WebSocket-сервер.

Встроены оригинальные квестовый HUD и диалоги, отдельный чат, мышь-орбита, серверное управление и нативные Studio-модели актёров. Для автоматической проверки: `npm run hive:test:session` (два транспортных клиента), `npm run hive:test:online` (два настоящих Chromium/Xash, разные динамически конвертированные MDL, движение, первое поручение, NPC, чат, disconnect). Это функционирующий вертикальный срез, не финальный визуальный порт; все 12 шагов и полный художественный перенос проверяются отдельно.

## Авторские модели и полное прохождение

`npm run hive:build:art` конвертирует 30 точных размещений исходных Blender-моделей, включая checkpoint kit и аквиллы, и семь исходных вывесок в локальный MDL pack. Собрать карту повторно с `--authored-art`. Декоративные объекты не меняют серверную коллизию; Xash показывает исходные модели и карты на весь viewport, PBR/normal/roughness и сложные эффекты Three.js приближены. `npm run hive:test:quests` проходит все 12 шагов через настоящий WASM-клиент с клавиатуры, проверяет 295 кр. / 145 опыта.

## Деплой с сервером

В `Dockerfile.hive` и `render.yaml` описана последующая сборка VHLT, art, карты, закреплённого HLSDK-клиента, WASM runtime и aiohttp-сервера на Render Free. `GAME_ACCESS_CODE` устанавливается владельцем как secret; `HIVE_XASH_DEFAULT=1` запускает Xash-клиент с корня URL, исходная игра /original/. Публичный портал требует код перед загрузкой игровых ресурсов, Valve demo с сервера не отдаётся: браузер получает исходный Uplink непосредственно с закреплённого upstream (или пользователь выбирает свой легальный ZIP). Деплой предназначен для закрытого некоммерческого тестирования, не для коммерческого распространения. Docker CLI в локальной среде отсутствует, отдельные стадии сборки проверены, удалённый Docker build не подтверждён.

Локальная симуляция защищённого хостинга: `HIVE_XASH_DEFAULT=1 HIVE_REQUIRE_ACCESS=1 GAME_ACCESS_CODE=local-e2e-only python mmo/server.py --port 8775`, затем `npm run hive:test:hosted` с проверенной локальной demo в качестве внешней fixture. Реальные HTTP-ответы проверяют неверный/верный код, режим корневой страницы, карту, авторские модели и Xash MMO. Live Render HTTPS/WSS отдельно проверяется только после публикации.

### Альтернативный хостинг: Koyeb

[Подготовленная форма Deploy to Koyeb (Free)](https://app.koyeb.com/deploy?type=git&builder=dockerfile&repository=github.com%2Fstarikovyaroslav%2Fatelier-creator&branch=feature%2Fhive-xash3d-wasm&name=hive-atelier-wasm&dockerfile=Dockerfile.hive&instance_type=free&ports=10000%3Bhttp%3B%2F&region=fra&env%5BPORT%5D=10000).
Выбрать Starter / Free, один Web Service, регион Frankfurt, публичный HTTP route `/` на порт 10000 (Koyeb завершает HTTPS/WSS на edge). Используется тот же Dockerfile и оригинальный aiohttp backend, без изменения игрового протокола. Код `GAME_ACCESS_CODE` задать отдельным secret в интерфейсе до запуска; в Git, в URL и в логах его быть не должно. Health check HTTP: `/health`. Порт в контейнере 10000, флаг `HIVE_COOKIE_SECURE=1` защищает cookie даже за HTTPS-терминатором.
Использовать только HTTPS-ссылку на закрытый некоммерческий тест; пользовательские игровые данные Valve по-прежнему не размещаются. Не выбирать платные instance или план без согласия владельца. После сборки проверить health, открытие игры с кодом и два независимых Xash-клиента по WSS. До подтверждения этих проверок внешний деплой не считается завершённым.

## Одиночный режим без хостинга Python
`/xash/?solo=1` использует тот же WASM-клиент, авторские MDL, HUD, карту, исходных жителей и задания. Локальный транспорт SoloSocket не открывает WebSocket; он проверяет движение, коллизии, диалоги и шаги поручений. Текст заданий и диалогов экспортируется из исходных Python-модулей: `python3 mmo/xash/build_solo_data.py`. Тесты: `python3 mmo/xash/build_solo_data.py --check && node --test mmo/xash/check_solo.mjs`. Все 12 этапов дают исходные 295 кредитов / 145 опыта. Как и исходная демоверсия, прогресс живёт в сессии до перезагрузки. Сетевой режим не удалён.
После сборки обеих карт, art pack и custom SDK/WASM (см. выше) обновить JS через `npm run hive:xash:prepare`, затем `python3 mmo/xash/build_solo_site.py --output /path/to/empty/dist`. Статический build предназначен для приватного некоммерческого тестирования. Он не содержит Valve ZIP: при входе браузер загружает закреплённую Uplink напрямую с upstream с проверкой хэша; предусмотрен выбор собственного легального ZIP. Бинарные SDK/WASM и игровые данные не коммитить в публичный Git.

## «Голоса в статике» — полноценная RPG-кампания
Режим `/xash/?solo=1&campaign=1` — отдельная расширенная кампания. Legacy `?solo=1` и сетевой `?online=1` не удалены. Основная страница статического RPG build переводит в кампанию. Состояние и правила находятся в CampaignWorld; `campaign-content.mjs` содержит декларативный контент. Сохранение локальное, версионированное, перенос в будущий сетевой аккаунт не обещан.

Проверки:
- `npm run hive:test:campaign` — все варианты десятины/финала, расстояния, повторы, сейвы, побочные события и транспорт.
- `python3 mmo/xash/test_map.py` — базовая коллизия и дополнительная кампания.
- `HIVE_UPLINK_FIXTURE=/path/uplink.zip CHROMIUM_PATH=/path/chromium HIVE_SOLO_URL=http://127.0.0.1:18766/ npm run hive:test:campaign-browser` — настоящие клавиатурные действия от меню через каждую мини-игру до эпилога; SHA-256 fixture проверяется. Можно задать `HIVE_TITHE_CHOICE=report|bargain|mercy`, `HIVE_REPORT_CHOICE=official|truth`. Не включайте fixture в публикуемый каталог.
- `HIVE_BASELINE_URL=... HIVE_SOLO_URL=... HIVE_UPLINK_FIXTURE=... CHROMIUM_PATH=... npm run hive:test:campaign-release` — сравнение software-renderer при одинаковом физическом разрешении, UI, предсобранные модели, WebAudio и тач-viewport. Эмулированный мобильный viewport не равен проверке реального iPhone.

Сборка (после установки зависимостей, закреплённого VHLT и Emscripten/HLSDK как выше):
1. Соберите base и authored BSP, затем `python3 mmo/xash/build_map.py --tools /path/vhlt/bin --rpg`: отдельная карта с районной палитрой и тремя служебными помещениями; коллизии совпадают с `rpg-layout.json`. Не публикуйте частично собранный BSP.
2. Соберите обновлённый native client через `prepare_client.py` и emmake/waf, копируйте его в игнорируемый `view/runtime/hive_client.wasm`. `npm run hive:xash:prepare` обновляет проверенные upstream и JS.
3. `python3 mmo/xash/build_solo_site.py --output /path/to/empty/staging`. Запустите локальный статический сервер для staging. `HIVE_ASSET_URL=http://127.0.0.1:18766/xash/?solo=1&campaign=1 CHROMIUM_PATH=/path/chromium npm run hive:build:campaign-avatars` создаёт семь проверенных MDL из исходного Atelier. Выход — только игнорируемая `.build/avatars`. Игра использует SHA-256 манифест; произвольная внешность продолжает генерироваться локально и кэшируется.
4. Повторите упаковку в **новую** пустую папку dist. Убедитесь, что Valve ZIP, исходный SDK и непроверенные бинарники не размещаются публично; публикация — owner-private тест. Static site включает исходные авторские ассеты, собственный WASM/MDL и предсобранные модели; демо скачивает пользовательский браузер или выбирает легальный архив.

Звук procedural WebAudio, нативные динамические лампы и лёгкие частицы вместо неподдерживаемых обещаний PBR/volumetrics. Мобильный UX и настройки качества работают независимо от WebSocket. Список ограничений и фактические результаты регрессии — в `docs/HIVE_GAMEPLAY_PROGRESS.md`.

## D0.1 / P1 — isolated production experiments

Development branch: `feature/hive-production`. The approved plan lives in
[HIVE_PRODUCTION_ROADMAP.md](../../docs/HIVE_PRODUCTION_ROADMAP.md), current
gates/results in [HIVE_PRODUCTION_PROGRESS.md](../../docs/HIVE_PRODUCTION_PROGRESS.md).

- `/xash/?solo=1&campaign=1&fps=1`: opt-in desktop first-person camera on the
  existing RPG (not the default stable episode). Mouse capture, camera-relative
  WASD, E context action, FOV/inversion in settings, release for UI/blur. Touch
  retains its previous orbit controls. Original F/R controls remain available
  during this prototype; the next UI pass will unify them.
- `npm run hive:build:material-lab -- --tools /path/to/vhlt/bin`: generate a real
  BSP with native stairs + deck, lower route, use-only door, six 512px authored
  texture/normal probes and one emissive companion. No game data included.
- After the standard WASM build, use `python3 mmo/xash/build_solo_site.py --include-lab --output /new/dist`.
  `/xash/?lab=1&materials=1` opens the native engine lab. E uses the door,
  L changes the dynamic light. `materials=0` tests embedded WAD fallback.
  `materialview=1` is exclusively a fixed camera for reproducible A/B screenshots.
  This is a technical lab, not a campaign.
- [Isolated WebGL2 normals candidate](renderer/README.md): patch the pinned
  source candidate and build it using Emscripten. The stock binary is still used
  by default; only explicitly packed experiment uses the candidate.
- `npm run hive:test:fps-view`: coordinate math, yaw/pitch, movement and interaction
  direction/range/occlusion. `HIVE_UPLINK_FIXTURE=/path/uplink.zip CHROMIUM_PATH=/path/chromium HIVE_SOLO_URL=http://127.0.0.1:18766/ npm run hive:test:production-browser`
  checks actual WASM input and native stairs/door/materials; modes `fps`, `lab`,
  `renderer`, `normals` select individual tests via HIVE_P1_MODE. The last mode
  needs the experimental renderer. No fixture archive is ever published.

## P2 · Atrium VII native spatial/art blockout

`npm run hive:build:atrium -- --tools /path/to/vhlt/bin` builds the
original 3-level BSP with modular arches, stairs, crossing/bridge, first
authored tileable stone/steel/material kit. Check generated assets using
`python3 mmo/xash/check_atrium_materials.py mmo/xash/.build/atrium/atrium-materials`.
The approved scene plan is in [HIVE_ARRIVAL_SLICE.md](../../docs/HIVE_ARRIVAL_SLICE.md).

Optionally package isolated experiments as a separate PRIVATE preview:
`python3 mmo/xash/build_solo_site.py --include-lab --include-atrium --production-preview --renderer-candidate /path/to/local/libref_webgl2.wasm --output /new/dist`.
Omit experimental flags for the stable default build. No Valve game archive
is ever embedded. `?atrium=1&perf=1` opens the native 3D blockout with a
120-sample engine frame summary. `quality=0.6` reduces render resolution;
the desktop canvas supports up to 2560×1440. Native performance reported in
software/headless mode is NOT the target PC's hardware performance.

Trace, lift, and coordinate adapter are proven separately in P1 lab.
`npm run hive:test:native-motion` validates shared coordinate contract and
rejection of stale, out-of-bounds and malformed native samples.
`HIVE_P1_MODE=atrium npm run hive:test:production-browser` checks native
route from landing to crossing, up stairs and along the upper bridge,
plus engine frame telemetry. This is deliberately not a complete P2
story scene yet: narrative, NPC, cinematic, HUD, save integration and art
polish remain in progress.

### P2 experimental «Прибытие» story mode

With the pinned HLSDK checkout, run
`python3 mmo/xash/sdk/prepare_arrival_server.py /path/to/hlsdk-portable`,
`python3 mmo/xash/sdk/prepare_client.py /path/to/hlsdk-portable`,
then `emmake ./waf build --targets client,server -j4` in the configured
Emscripten SDK checkout. Copy the client binary as previously documented;
copy `build/dlls/hl_emscripten_wasm32.wasm` to the local runtime path
`mmo/xash/view/runtime/hive_arrival_server.wasm`. The isolated server
accepts only the specifically named local singleplayer Atrium story door
effect; normal legacy engine server remains unchanged. Pack using all
three include flags: `--include-lab --include-atrium --include-story`.
`?atrium=1&story=1` is the playable arrival prototype. E looks at and
interacts with nearby characters/terminal; I/J open the journal and
inventory, Esc closes a panel or releases mouse. Stage/choice saves
are separate from the old campaign; Continue restores gate state.
`npm run hive:test:arrival` runs the domain tests; the desktop real WASM
test `npm run hive:test:arrival-browser` takes `HIVE_ARRIVAL_APPROACH=legal|witness`
and the usual test fixture, browser path, and base URL. Both routes must
be exercised; no state teleport or fake rendering.
