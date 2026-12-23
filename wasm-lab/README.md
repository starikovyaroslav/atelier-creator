# Character Atelier — Xash3D WASM Lab

**Экспериментальная ветка** для `BaldDogg/atelier-creator`, исходный commit `cb66133b7081b68c83380b6670114e3bc20ea177`. Текущий редактор Three.js не изменён. Это настоящий GoldSrc-совместимый игровой рантайм, а не имитация 3D на Three.js.

## Запуск

Требования: Node.js 22.12+, npm, Python 3, Git, curl (в Windows 11 есть `curl.exe`), браузер с WebGL 2.

1. Применить patch в отдельной ветке клона репозитория Маши:
   ```bash
   git clone https://github.com/BaldDogg/atelier-creator.git
   cd atelier-creator
   git switch -c experiment/xash-wasm
   git apply --check /path/to/atelier-wasm-lab.patch
   git apply /path/to/atelier-wasm-lab.patch
   npm ci
   npm run wasm:prepare -- --demo
   npm start
   ```
2. Открыть **http://127.0.0.1:8765/wasm-lab/**, нажать «Локальная демоверсия». Альтернативно без `--demo` загрузить ZIP собственной копии Half-Life, содержащий папку `valve/` в корне (данные не отправляются на сервер).
3. После запуска сфокусировать игровую область, WASD — перемещение, мышь — обзор, пробел — прыжок. Esc — освобождение мыши/меню (зависит от браузера и порта). Для повторного запуска перезагрузить страницу.

Подготовка скачивает конкретные файлы публичной сборки WebXash из commit `c8ad29e278d18572d24f56aebd51259423180962`, проверяет SHA-256 и собирает JS через esbuild. `--demo` дополнительно скачивает опубликованный upstream архив Half-Life: Uplink для локального эксперимента. Ни бинарники SDK/движка, ни Valve game data в patch не включены. В случае недоступности демоверсии используйте свой легально полученный архив Half-Life. Запуск предполагает HTTP, не `file://`. Существующий `npm run build` по-прежнему собирает только исходный standalone-редактор, а не WASM Lab.

## Что реализовано

- JS-обёртка над Xash3D FWGS (WASM-модуль и WebGL2 renderer), отдельная страница запуска.
- `atelier_lab.bsp` — собственная замкнутая тестовая комната с оригинальными WAD3-текстурами, освещением, точкой появления и пьедесталом.
- `atelier_statue.mdl` — реальная модель Atelier: использованы `initialState`, `deformSource` и `fitAttachment` из исходного `src/state.mjs`, базовый костюм, хвост и глаза. Blender уменьшил сетку; studiomdl создал GoldSrc Studio Model v10 с 1 969 треугольниками и одним статическим root bone.
- ZIP читается локально в памяти виртуальной FS, карта и модель добавляются поверх неё; исходный ZIP и установленная игра не изменяются.
- Тест `npm run test:wasm` (при работающем `npm start`, подготовленном demo ZIP и установленном Chromium для Playwright; можно задать `CHROMIUM_PATH`). Проверяет фактическую загрузку Xash, spawn карты, signon клиента и изменение рендера при нажатии W.

Проверено в Chromium Headless Shell 140 с software WebGL: wasm32 загрузился, клиент подключился к локальному серверу, карта и модель видны в кадре, нажатие W меняет перспективу. Урезанная Uplink демоверсия вызывает предупреждения об отсутствующих необязательных ресурсах оригинальной игры и VGUI; они не заблокировали карту. Проверены исходные `npm test` (82/82), `npm run lint`, `npm run build`. Это не полная проверка всех сценариев исходного редактора.

## Воспроизводимость контента

Для пересборки карты на Linux:
- VHLT: https://github.com/FreeSlave/vhlt, commit `13b83f91d093ef146a9a78834578994d85f99d96`, `make -j4 hlcsg hlbsp hlvis hlrad`;
- Python + Pillow, затем `python tools/wasm-map.py --tools /path/to/vhlt/bin`.

Пересборка модели:
- GoldSrc studiomdlPlusPlus https://github.com/G2Pavon/studiomdlPlusPlus, commit `8929f89d6ec6fddb84aed541db00f8178a7f86c4`;
- Blender 4.3, Node, Python + Pillow;
- `python tools/wasm-rebuild-character.py --studiomdl /path/to/studiomdl --blender /path/to/blender`.

Ссылки на происхождение ассетов: `src/assets/sources.json`, `src/assets/LICENSE-CC0.txt`, README исходного проекта. Сгенерированная модель наследует исходные данные MakeHuman; сохранены ссылки и лицензии в исходном репозитории.

## Границы PoC / следующий этап

Это **не** готовая игра и не перенос всех функций редактора на GoldSrc. Персонаж статичен, одна внешность и одна сцена; нет переноса ползунков в рантайме, костей/анимаций, риггинга, сетевого режима или игровой логики. Нынешняя модель в нейтральной позе и потеряла детализацию при decimation; нужно отдельно сделать skinning, корректную анимацию и экспорт пользовательского состояния в SMD/MDL. Для production — независимый runtime/game-code, скачивание по необходимости, контроль размеров и памяти, браузерное тестирование на реальном GPU, юридическая проверка Valve SDK и лицензий Xash3D, WebXash и всех ассетов. Демо использует HLSDK, не считать его допустимым для коммерческой игры по умолчанию.

Upstream: https://github.com/x8BitRain/webXash (web build), https://github.com/x8BitRain/webxash3d-fwgs (порт), https://github.com/FWGS/xash3d-fwgs (движок), https://github.com/ValveSoftware/halflife/blob/master/LICENSE (ограничения SDK).
