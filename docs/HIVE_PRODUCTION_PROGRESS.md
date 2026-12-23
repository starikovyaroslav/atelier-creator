# УЛЕЙ / АРРАКИС — прогресс production D0.1

**23.12.2026.** D0.1 утверждён владельцем. Ветка `feature/hive-production`;
предыдущая `feature/hive-xash3d-wasm` и опубликованная solo Site v4 не менялись.
Baseline `288050586eb0a07da85da4311aa69796fd8866f8`.
Исторический отчёт: [HIVE_GAMEPLAY_PROGRESS.md](HIVE_GAMEPLAY_PROGRESS.md).

## P0 — завершён

- Дизайн-документ и этапы P0–P10 зафиксированы отдельным коммитом
  `581662bae3e8c2fa34e9951710e284836bc0b178`.
- Визуальный стандарт, desktop-first, два изолированных мира и границы
  нового производственного цикла согласованы. Новая разработка идёт в
  отдельной ветке, базовые данные, runtime и выпуск сохранены.
- Воспроизводимость: восстановлен точный стабильно опубликованный артефакт
  (pinned runtime, BSP, MDL и baked avatars), проверены хеши скачиваемого runtime;
  BSp tools VHLT 13b83f91d093ef146a9a78834578994d85f99d96, SDK
  371cdf3b28998f4f3278d1eacd1b1250096324cc, Emscripten 4.0.23.
- Базовая регрессия: 97 Node editor, 12 Python domain, 10 solo/campaign, lint
  PASS. Реальный GPU владельца остаётся непроверенным.

## P1 — в работе: реальные прототипы

### P1.2 FPS / controls
- Отдельный `?fps=1` в RPG, не меняет релиз по умолчанию.
  Камера на высоте глаз, скрыт собственный MDL, yaw/pitch и FOV,
  нормализованное WASD, инверсия, захват/освобождение мыши,
  E выбирает цель в направлении взгляда с локальной проверкой дальности
  и текущих плоских коллайдеров. Открытие диалога использует существующую
  NPC-UI машину состояний. Старые controls и touch сохранены.
- 4 unit tests FPS PASS; настоящий WASM browser test: захват мыши,
  E открыл диалог префекта, освобождение мыши и повторный захват,
  относительная мышь и клавиатурное движение, инвентарь блокирует движение
  и освобождает захват, повторный вход, 0 WebSocket и page errors.
  В последнем прогоне trusted CDP relative mouse изменил углы.
  Headless Chromium иногда возвращает zero deltas и тест отдельно маркирует
  synthetic fallback. Реальная мышь и GPU владельца ещё не проверены.
- Hands/viewmodel, полноценный единый HUD, окончательные bindings и
  collision traces для новой 3D геометрии — оставшиеся задачи.

### P1.3 Material & Space Lab
- Отдельный тестовый BSP, из одного layout: лестница 10 ступеней с подъёмом
  3м, верхняя площадка и нижний путь под ней, физическая use-only дверь,
  свет, шесть swatches. Компиляция CSG/BSP/VIS/RAD успешна.
- Native movement proof: фактический engine simorg Z=36.03 в начале,
  144.03 наверху (+108 GoldSrc units = +3m), возврат на нижний уровень;
  проход под площадкой и дверь: закрытая остановила персонажа на
  y=-26.01, после E персонаж прошёл до y=62.12. Реальные keyboard действия
  в WASM, без teleport и синтетической JS-коллизии.
- Технологическое решение для будущего 3D режима: native position/collision
  авторитетны для одиночного production movement, локальный CampaignWorld
  авторитетен для задания, наград и состояния. Следующий интеграционный spike:
  шаги и лестницы, движущаяся платформа/лифт, контролируемые trace,
  sync на уровне миров/зон и сохранение. Не распространять плоский legacy
  X/Z collision на новые многоэтажные карты и не дублировать BSP в JS.
  Нативный lab пока не связан с каноническим сюжетным сейвом.
- 6 из 6 оригинальных 512px внешних TGA загрузились реально по пути
  `materials/maps/hive_material_lab.bsp/` (логи engine OK), плюс
  LAB_SIGNAL_luma — OK. `materials=0` запустился с embedded WAD fallback.
  Native light переключается L между двумя сторонами.

### P1.4 Renderer engineering
- Стандартный WebGL2 renderer по исходникам не выполняет normal mapping
  для brush материалов: map loader читает diffuse и _luma, GL2 шейдер
  умножает base/lightmap. Наличие загруженной normal texture не означает
  normal-mapped освещения.
- Найден и собран совместимый исходный candidate Xash3D от x8BitRain,
  точный commit 592e3e60d0b6ade50b2b71beb1aa93b2eddb00f4. Не утверждается,
  что он побайтно равен исходному webXash бинарнику. Изолированный
  libref_webgl2.wasm успешно открыл карту в pinned WASM runtime.
- Реализован отдельный исходный патч tangent normal mapping world BSP:
  дифференциальное освещение для до четырёх реальных динамических источников
  с fallback без normal, не полноценный PBR. Не меняет исходный engine
  ABI, stock бинарник или оригинальный сайт. Сборка, A/B proof, ограничения
  в [renderer README](../mmo/xash/renderer/README.md).
- Открыто: выбор существенных lights/LOD, карты roughness/specular,
  MDL normal mapping и normals brush entities, световые карты с directional
  нормалями, художественные production textures, бюджет GPU, multi-zone
  memory lifecycle и отдельный нативный Windows spike.

**P1 gate остаётся открытым:** настоящая GPU performance проверка, lift и
интеграция 3D movement/trace в production rules, худож. Material Lab-эталоны,
autonomous bootstrap audit. P2 не считать завершённым, пока его не играют.

#### Проверка normal mapping — PASS для lab candidate
- Candidate renderer build SHA256:
  `09a9accf56f32a801fc1ed49bb570f826ac71f0fcf61844a9875f70fd4365f6c`.
- Два запуска настоящего WASM на идентичной фиксированной камере:
  без normal maps 0 loaded, с normal maps 6/6 loaded, нативный
  `HIVE_NORMAL_SHADER_ACTIVE`. Для каждого запуск переключает фактический
  источник света слева/справа. Zero page errors and WebSocket.
- Цвет и геометрия совпадают, меняется только нормаль. По crop контрольной
  панели LAB_PAINT (720×480, software GPU) средняя абсолютная разница
  интенсивности 12.94 слева / 3.03 справа; изменение разности при движении
  света 15.60; 47.7% пикселей меняют знак контраста. Сильная диагностическая
  волнистость намеренная; это доказательство реального светового расчёта,
  а не финальная художественная текстура. Проверка воспроизводится
  `python3 mmo/xash/renderer/check_normal_images.py /p1-normals`.
- Физические результаты P1.2/P1.3 и shader A/B являются инженерными
  срезами, не заменяют приёмку целевого атриума на реальном GPU.
