# Hive Xash3D — проверка карты (не готовая игра)
Исходный онлайн-клиент остаётся на / и использует неизменённый серверный протокол.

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
