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

### P1.1 / P1.5: bootstrap audit

Текущий Uplink fixture: 30,578,171 байт передачи, 1,723 файлов,
54,516,498 байт после распаковки. Крупнейшие классы — sound 22.3 MB raw
(1,287 файлов), исходные maps 7.88 MB, models 7.62 MB, sprites 6.70 MB,
gfx 4.91 MB. Контрольный engine lab лог подтверждает 50 загрузок моделей
и 15 загрузок спрайтов стандартной SDK-инициализации, хотя собственный
уровень не использует боевую систему. Нельзя просто отказаться от ZIP и
лгать, что runtime перестал зависеть от ресурсов.

Следующий самостоятельный bootstrap: оригинальный минимальный game folder,
свой gameinfo/config/menu/HUD, исключение ненужных SDK precache путей в
изолированном небоевом game mode, авторские/разрешённые модели и звуки,
проверка движка и сборки без Uplink/сетевых запросов к нему. Проводить
отдельно от stable SDK, без публикации сторонних архивов. После проверки
происхождения/лицензии всех компонентов — release packaging. До этого
запуск остаётся приватным испытанием с закреплённым fixture или локальным
законно полученным архивом. Инвентаризация воспроизводится командой
`python3 mmo/xash/audit_bootstrap.py /path/to/uplink.zip`.

### P1.3 — расширенный native lab PASS

- Доказан настоящий native `func_plat` (подъём до Z=141.34 после посадки
  с нижнего уровня); верх лестницы Z=144.03; точка под площадкой Z=36.03.
- Native interaction line trace до двери fraction 0.1712, после E —
  1.0000; физический переход до Y=70.83. Команда T проверяет
  направление/преграду нативным collision API. Это read-only
  свет/геометрия и взаимодействие мира без боёвки.
- Добавлен native pose contract (body-center, actual view height, pitch/yaw,
  grounded), проверка валидности, stale samples и перевода в координаты Hive.
  3 unit tests PASS. Lab test прошёл на renderer candidate без ошибок страницы.
- Утверждён арт-референс Атриума VII. Независимо от открытого real-GPU gate
  начат P2 spatial blockout; концепция письменно согласована владельцем,
  но качество actual game ещё не принято.

## P2 · spatial / material blockout — в работе

- [План эталонной сцены](HIVE_ARRIVAL_SLICE.md). Арт-концепт Атриума
  утверждён владельцем (23.12.2026): монументальная индустриальная готика,
  контраст повседневной жизни и огромных сооружений. Не выдаём референс
  за native screenshot.
- Построена реальная native BSP карта 36×56×25м: нижний уровень,
  посадочный ярус +4.5м, верхний сервис +7.5м, пропускной павильон,
  лестница, мосты, пояс пилонов/стрельчатых арок, реальная коллизия.
  Первая нативная контрольная прошла от spawn к crossing и по лестнице
  на верхний мост: body center высота 198.03 → 306.03; координаты конца
  (9.95,503,306.03), без page errors или WebSocket. Это пространственный
  blockout, не сюжетный эпизод.
- Созданы два оригинальных authored base-color substrate (stone, steel)
  и производитель девяти материалов: периодические границы, независимые
  seam/bolt height masks, нормали, WAD fallback, luma светильники,
  source/provenance/manifest. 1024/512px. Нативные динамические источники
  теплого света и 120-frame engine telemetry. Asset validation PASS:
  SHA, размеры, нормализованные normal vectors и периодические границы.
- Открыты: оживить район и NPC, in-engine прибытие/кабина и передача
  управления, отдельные контракты map placement и material quality,
  полноценные UI, 2 способа получить пропуск, последствия, перевод
  native pose/trace в правила RPG, сейвы, звук, массовый арт. Утверждённое
  арт-направление не означает приёмку уровня. Цель P2: 7–15 минут
  профессионально поставленного играбельного эпизода, а не один скрин.

#### Контрольная P2 experimental preview
- Тот же приватный preview artifact (с меню, native telemetry и new art)
  прошёл полный нативный маршрут: spawn (−360, −684, 198.03) → верх
  (431.69, 135.22, 306.03) → мост (−0.26, 506.5, 306.03), zero page errors.
- Проверен UI engine performance (120 samples): в software WebGL среднее
  31.83 ms, p95 100.00 ms. Не аппаратные показатели ПК, не критерий 60 FPS.
  Целевая сборка имеет профили до 2560×1440 и 60% разрешения.
- BSP из проверенного артефакта SHA256
  `0e7a9ce0ab164ff8a98f9837e5a62370cbf31793a1dae601039b0accb599f9de`;
  добавлен совпадающий hash-manifest материалов. VHLT lighting сборка
  не объявляется побайтно детерминированной; для публикации сохраняется
  конкретный проверенный артефакт.

### P2 · Native arrival story integration

First story control B implemented on the experimental Atrium map (separate
from already published preview v1; no change to old stable campaign).
- Arrival domain with two genuine paths: existing seal puzzle / testimony
  of Ivo. Shared progression item/reputation logic; native pose+aim+trace
  token required before UI opens. World/zone save validation, no double
  award, stale/blocked/different-level targets rejected. 4 new domain
  tests pass; original campaign regression passes.
- Native server adapter only local singleplayer `hive_atrium_vii` actual
  door effect, separate SDK binary. Native client supports actor snapshots
  without overriding normal player camera; 8 visible MDL residents from
  vetted existing character assets. Worker moves to the other side after
  testimony outcome. New UI covers context E, dialog, journal/inventory,
  honest stage saves and Continue. Actual first-person native player can
  walk through the gate only after domain permit. Context controls coexist
  with native engine movement; no second JS collision.
- Two complete real WASM browser paths passed on story build before intro
  addition: legal and witness, dialog at actual native pose, native gate
  console confirmation, movement through door, end, reload Continue,
  restored gate/decision, zero errors/WebSocket.
- Subsequent in-engine arrival shot added: actual camera approaches from
  inside an authored cabin to the native player's landing, subtitle,
  original lift sound cue, Skip and Continue logic. This is a staged
  camera entrance, not yet a fully moving cinematic freight lift. Exact
  new artifact now under test. Prior private preview v1 remains the
  validated spatial blockout until new story candidate verified and
  published.
- P2 remains **open**: 7–15 minute target not met/proven yet, richer branching,
  animation, scene direction, actual gate consequence across world,
  HUD/settings, art detail, real hardware and subjective playtest.

#### Контроль B · complete verified arrival prototype
- На точном новом private candidate артефакте пройдены **оба полных сюжета**
  legal и witness в настоящем WASM: вступительный in-engine shot, обычное
  завершение/Skip, 8 native MDL актёров, реальное движение клавиатурой,
  native ray trace до NPC/терминала, два способа допуска, вменяемый
  диалог/HUD, actual native door opens after permit, walk through gate,
  видимое изменение позиции Иво при witness, эпилог, reload/Continue
  с отдельным сохранением, восстановлением выбора и gate. 0 page errors,
  0 WebSocket в обоих путях. Native story server SHA-256
  `51a90c302d2a18d9c6b0b235ee07c2e5ee4a65bfe9d39eff6e5033c38ebbd9ff`;
  Atrium BSP from exact tested artifact
  `04d682b587d349451e701e8be82c63941f386a2e23d73df284c1591e312a4646`.
- 21 FPS/native/arrival/legacy logic tests + 12 Python domain + lint PASS.
  New arrival server SDK only applies to local story mode, code released
  in source form; proprietary demo/archive not hosted.
- Это первый полноценный *короткий* сценарный срез новой architecture,
  но не принятие P2 7–15 минут и не AAA: актёры пока статичны,
  только вступительный камерный shot, без настоящей вертикально движущейся
  scene cabin, минимальная озвучка/ambience; визуальная детализация и
  sound/HUD production pass остаются, реальный desktop GPU ещё не подтверждён.

### P2 · Art / ambient / desktop console pass (control C candidate)

- Original BSP production detail: three distant cold industrial glazed
  recesses with metal tracery, practical overhead gantry luminaires, layered
  columns/arch ribs, metal guardrail collars, reinforced booth and relief
  VII sign, illuminated threshold, freight crate frames. Mixed cold upper
  and warm task lighting remains embedded/native, not a canvas overlay.
  New AT_COOL diffuse, normal and luma; 10-entry source material kit,
  eight actual BSP material references. Full VHLT CSG/BSP/VIS/RAD PASS.
- Detail brushes are merged into the world hull by VHLT `func_detail`
  rather than cutting structural visibility portals. For the same added
  geometry: 1603 → 685 portal leaves, 6311 → 2835 undirected portals in
  compiler logs (unoptimized build stopped after BSP/partial VIS).
  New exact map 1,491,200 bytes, 5821 faces. Candidate BSP SHA-256
  `a3bdf738e886abed9b58d7fde5981344604805630acfe4cd93d62df4c68b1dfd`.
- Ambient native actor choreography: two authored walking routes on
  distinct floors, queue and guard idle-turn/gesture cycles, fixed quest
  targets, actual MDL walk sequence; no synthetic collision or reward
  changes. Witness-specific relocation retained. This is authored path
  choreography, not a general NPC navigation system or physical NPC hull.
- Native position-derived locomotion audio with procedural distance and
  stereo pan from three machinery zones. WebAudio context running in
  browser; human listening review is still required.
- Escape now opens a real desktop pause console and releases controls;
  audio, sensitivity, FOV, inversion and next-entry quality controls
  persisted in existing settings; resume with recapture and save/exit.
  Tests verify actual pause, mute persistence and native progression.
- Next: actual moving freight cabin in local SDK/BSP with native travel
  telemetry and camera following the observed platform; strengthen the
  story using the upper service deck, more explicit stakes and visible
  downstream consequence. Continue art through distinctive hero props,
  silhouette and material variation; actual voice and user GPU review
  remain open. No P2 acceptance claim.
- Exact candidate: both legal and witness complete from new game through
  native checkpoint/physical gate and reload Continue; native actor walk
  sequence and changing route position, AT_COOL native normal shader,
  mute toggle persistence and pause/resume verified; zero page errors
  and WebSocket on both routes. 11 arrival/ambient/native-motion tests,
  97 editor tests, 12 Python domain and 4 map tests, lint PASS. Parallel
  initial SwiftShader tests exceeded screenshot/click limits; sequential
  retries used actual pointer lock and keyboard-look alignment to the
  entrance corridor. No synthetic teleport or progress writes.
- Exact art BSP native route also PASS: start (-360,-684,198.03),
  upper (449.84,115.52,306.03), upper bridge (24.10,502.73,306.03).
  Full-resolution 720×480 software-only sample (120 frames) averaged
  70.22 ms, p95 170 ms against prior 31.83/100 ms; the scene is heavier,
  so this is a real performance regression to address, NOT RTX 4060
  performance. Optimize detail draw calls and PVS/lighting, measure
  hardware before P2 acceptance.

### P2 · Native freight lift and cinematic handoff (control D candidate)

- Cabin is now a named **moving native BSP brush entity**
  `hive_arrival_lift` (func_door, MOVETYPE_PUSH): floor, side walls,
  roof and luma interior strip are one submodel. Structural guide rails
  remain in world geometry. Authored bounds Z=324..486 (GoldSrc units),
  travel down 162 units / 4.5 m, speed 48 units/s. The actual player
  spawns outside the motion envelope at the existing landing; no teleport.
- Pinned singleplayer-only server adapter starts the specific lift and
  supplies its actual origin, velocity and expanded brush bounds. The
  cinematic camera follows measured world height with at most 100 ms
  extrapolation using measured velocity, then an in-engine disembark
  camera handoff. Separate camera update command avoids rebuilding actor
  snapshots on every camera frame. Skip and Continue restore native
  control and the cabin still finishes its native travel behind the player.
  Missing native telemetry fails open after a timeout, not a fake lift.
- Original procedural motor/brake cue follows observed start/landing;
  atmospheric subtitle and unobtrusive WASD/E/I/Esc controls hint added.
  Freight cabin is not yet a freely rideable gameplay elevator (player
  remains outside during cinematic, art and physical interaction polish
  still open).
- Rebuilt pinned external HLSDK with Emscripten 4.0.23; exact candidate
  hashes: BSP `9b002b44035e7650af6cb64ca6079a4a0cb11f1534cde8f570e01035980cff98`,
  native client `ab425eb8ed16db6947558065ad716821b8a2bc6eff8e8ad25c7c146d50859414`,
  local server `3706ee5d7d0c7185a2c1a61412f4cd2e1f4ea40cfcf4f1328775dadd0f4ab76a`.
  VHLT CSG/BSP/VIS/RAD and all ten material manifests pass.
- Exact candidate real WASM story both routes PASS: legal intro observed
  162-unit dock (28 native samples); witness pressed Skip and independently
  observed the same native travel (16 native samples). Both reached
  actual trace/door/choice/ending, reload Continue was tested including
  native lift dock and restored gate/choice, pause and residents; no page
  errors or sockets. Pure tests cover measured motion, bounded camera
  interpolation, malformed/out-of-shaft/stale samples. 13 domain/native
  tests, 97 editor, 12 Python domain and 4 map tests, lint PASS.
- Next: use the actual upper service deck for evidence/audit, meaningful
  human stakes and distinct consequences. Preserve old saved decisions.
  More authored prop and materials polish and actual GPU/playtest remain;
  P2 gate is not accepted.
- Exploratory whole native route again PASS: lower body Z198.03 → upper
  Z306.03 → bridge (18.14,498.98,306.03); map has separate lift and gate
  BSP submodels, 5879 faces, 1,506,956 bytes. Software-only 720×480 frame
  sample average 63.18 ms / p95 155 ms (v3 70.22/170); still heavier than
  prior blockout, no claim of hardware FPS or target performance.

### P2 · Service deck investigation (candidate, verification in progress)

- Added a second independently required evidence step, actual native
  interaction with archive mechanic Rem on the +7.5m service deck. The
  player must cross the bridge/stair and interpret the node log, then
  return to registration. Registration refuses either approach without
  the audit; both original pieces of evidence are retained. The final
  dialogue explains the distinct ration/credit consequences; witness Ivo
  has native gesture at the exit.
- Version 2 save migration is validated: old completed/admitted v1 slots
  keep gate/decision/award, old unfinished slots keep items and receive
  the new audit. No duplicate award or fabricated audit. 14 focused
  domain/native/ambient/lift tests pass.
- Actual WASM verified the new upper-floor native trace and Rem's correct
  dialog/receipt (player body Z306.03); however full round-trip test is
  still IN PROGRESS. The first automated descent approached a side of
  the narrow stair and pinned its hull at a riser. Harness now centres
  the player and walks straight down using real keyboard input; no
  teleport, no synthetic quest writes. Do not publish this candidate
  until both full native paths and reload/Continue pass. Stable
  production preview v4 remains the verified freight-lift build.

#### Service deck investigation · verified and deployed

- Exact v5 candidate, same tested native BSP / SDK / renderer as control
  D (no physical geometry change); JS bundle SHA-256
  `bf23345faba2f377227f159aefaca8945ab459ff696f4aacde650ac208fc0d0f`.
- Both extended paths independently PASS in real WASM from new game:
  native lift (normal and Skip, respectively), actual lower record/Ivo,
  refusal of incomplete evidence, actual cross-bridge and stair ascent,
  native trace to Rem on +7.5m, audit item, centred real keyboard descent
  (Z306.03 to 198.03), cross back to registration, branch-specific
  reward/door, witness relocation and exit gesture, distinct closing
  dialogue, reload Continue and native lift/gate restored. 0 page errors,
  0 WebSocket in both. Legal and witness reports include upperAudit=true.
- Native source commits `107ba6b078d1a0dc3eee8e82ec62a17de43862a3` (lift)
  and `ea92fe0debf8a3d43ebed67774dda3fb22f86565` (audit/migration).
  Private production preview v4 lift and v5 audit deployed sequentially,
  v5 deployment `appgdep_6b2c015ca820819191b314ca47806592`, owner-only,
  source artifact commit `b1887034b7f1a6164880bcaeba9e9d715ab3649f`.
  Stable separate solo site untouched.
- P2 remains open. Actual screenshot from upper deck confirms the mechanic
  and architecture. The view can drift when the player clicks dialogs/
  capture while unlocked (browser QA observed native pitch/yaw changes);
  address native input gating, focus and journal map next. Add readable
  service bypass signage and a purposeful shorter opening from queue,
  original low-poly archive console/hero props with corresponding collision,
  distinct upper deck and sound; optimize renderer/detail without faking
  physical performance. Expand downstream consequence with one meaningful
  in-world task, if needed to reach the human-playtest 7–15min goal.
  Real RTX 4060 desktop review and art/UX acceptance still mandatory.

### P2 · Journal/deck schematic and native input isolation

- Original industrial journal: three selectable deck tabs (cargo 0,
  landing +4.5, service +7.5); authored zone rectangles/stairs/service
  bypass; active objectives from domain stage; actual observed native
  feet position and orientation, only on the correct level, with
  stale/unavailable pose treated as unavailable. Inventory, evidence and
  reputations alongside. Landscape schematic, clearly not a collision
  map or dynamic pathfinding. Keyboard tab navigation/focus wrapping,
  Escape close and explicit recapture.
- Initial DOM-only gate still produced a small real native drift on
  recapture. Fixed in pinned SDK FWGS mouse path: story-only
  `hive_arrival_look 0/1` closes the native relative-look accumulator
  while unlocked/cinematic/menu, clears queued relative deltas in
  IN_Move, and briefly gates the transition on capture. DOM gate installed
  before SDL as an additional guard. Legacy FPS/solo/lab unaffected.
- Exact candidate native client SHA-256
  `fbb4681ff3b3811e23fcbda0882e57c0bf4c00f24e14376a0697afcfdb345ce3`,
  JS bundle `d8ba828980b6caa27c6c3f94164fdc9d31f6ae5c95f9a026b4f791a3c1dcb007`;
  same tested BSP/server/renderer as v5.
- Actual headless WASM UI proof both routes: I opens journal, native map
  marker matches world x/z and correct deck, mouse traverses menu,
  service tab click/keyboard navigation works, actual yaw/pitch exactly
  unchanged before/after journal (0°,90° → 0°,90°), pause recapture
  assertion passes. Locked look responds in actual SDK via synthetic
  relative mouse event fallback because headless CDP movement did not
  produce usable relative movement. This is native input-path proof,
  NOT physical mouse/RTX confirmation. 17 focused domain/map/native
  tests, 97 editor, 12 Python domain, 4 map tests and lint PASS.
- Exact candidate both expanded native story paths completed including bridge,
  ascent, audit, descent, gate, distinct ending and reload Continue; both
  journalMap=true/noUnlockedLookDrift=true, 0 errors, 0 sockets. User-facing
  private preview prepared; P2 remains open for art, sound, further meaningful
  gameplay and physical desktop acceptance.

#### Native journal release
Private preview v6 was published owner-only after both full paths passed:
deployment `appgdep_6b2c053905148191a41363d6cbc5cda8`, source artifact
`3fc5978780058abb6b43308f2b82cd9f0c386af3`, repository
`be649382cb0745322a4dcee0227c9b1a11755903`. Stable solo unchanged.

### P2 · Service bypass and native archival terminal (candidate)

- Actual BSP gap (2.6 m clear through queue-side rail) at z=9 leads to the
  existing crossing without walking back to spawn. Native uprights,
  overhead lintel and threshold, matching service route in journal.
  Original console pedestal on service deck is a real solid BSP brush
  covering the native prop footprint, outside the main travel lane.
- Reproducible `npm run hive:build:atrium-hero` generates two Studio MDLs:
  service sign (218 triangles, layered metallic frame + text),
  archive console (878 triangles, body, knobs, fins, con­duits, glowing
  display with the same 06:00/06:03/06:14 evidence as Rem). Original
  geometry/procedural textures from existing authored steel substrate.
  Separate manifest with SHA-256, native model bounds, anchors and
  collision footprint; loader verifies IDs, bytes, header, hashes and
  authored layout before engine main. No DOM prop or picture overlay.
- Initial black-looking archive model in actual WASM was diagnosed as
  studio light sampled inside the solid pedestal. Rebased its local
  vertices and lifted model origin to y8.4 m, preserving world-space
  geometry and physical footprint; brighter weathered material palette.
  Actual corrected native screenshot visibly shows body, brass edge,
  indicator buttons and legible cyan log; actual sign reads «СЕРВИС VII».
- Exact BSP candidate SHA-256
  `77af2c50bf1812edf64ac091e0d2d32df3050e6870aedd459972aa6e8a1e1cdf`
  (compiler light output may vary between rebuilds).
- Final archive SHA
  `1d4e2bf3bfe98880f239e391942287155f493a19ab791a91419450f2693a2612`;
  sign SHA `097c103e688dacef05121060d2956d6bb04ca94b70dc3018e4b4c04d26de`.
  Unit validation of MDL header, hash, budget, bounds, and invalid
  placement PASS, all ten material manifests PASS.
- Actual legal path already crossed the signed gap, reached Rem, inspected
  upper-deck journal, loaded both native models, and stopped at cabinet
  physical base (X438.55 →492.97, Z306.03 at same deck, no teleport).
  Actual menu held-key stop/release/resume works, no dialog look drift,
  old story save schema preserved. Both full branch regressions and
  exploratory perf test in progress; don't publish before verified.

#### Native hero kit / bypass verification
- Final exact v7 candidate JS SHA-256
  `25051c95bc599f2f809819d74a3bca17c538df96c59030708020bd0a2097ff5a`;
  BSP 1,521,816 bytes, 5928 faces, native client/server/renderer same as
  verified v6. Archive anchor placement metadata and MDL local vertices
  were adjusted after BSP build; no world brush changed.
- Both complete native legal and witness journeys PASS on final lit
  candidate, including actual short signed opening in both directions,
  two Studio models loaded by native renderer, correct floor map marker,
  no unlocked/dialog recapture drift, held-movement menu stop/release
  and resume, Rem trace, physical solid cabinet base (both attempts stopped
  at X492.97 native units), real descent, restored gate and save after
  Continue. All reports heroProps/heroCollision/queueOpening/journalMap/
  noStuckMovement/upperAudit=true; 0 JS errors and 0 sockets. Actual
  archive screen and sign visibly rendered in native screenshot.
- 18 focused native/domain/hero tests including actual MDL manifest/Hull
  bounds, 97 editor, 12 Python domain, 4 map tests and lint pass.
- Exploratory real native WASM atrium route PASS: start (-360,-684,198.03),
  upper (427.91,96.59,306.03), bridge (8.33,499.25,306.03), zero JS errors
  and sockets. 120 software-rendered samples mean 62.46 ms / p95 110 ms
  (v5 63.18/155 ms); not a hardware GPU benchmark.
- Private preview v7 deployed successfully 2026-12-23 17:45 UTC,
  site source `858b316449209e0f77374b85f4e6f147c516f96d`,
  deployment `appgdep_6b2c08a0ce3c8191bc1bc69a361cb14b`.
  Verified v7 live, owner-only, zero external visitors; previous stable
  preview untouched. P2 remains open: sound, physical actor consequences,
  archive mini-task, visual polish and human desktop playtest.

### P2 archive interaction and consequence choreography (v8 candidate)
- The physical hero archive console now has its own native interaction
  target at (13.95, 7.5, -6.1), separate from Rem's briefing. Body pose,
  floor, aim cone and unobstructed native trace required; three sequential
  source/time/cause checks against structured log rows. Wrong answers
  explain why; closing before signing resets the review and never awards
  a receipt. Existing v2 save format, v1 migration and earned awards
  remain unchanged. The in-game journal marks both Rem and archive.
- Witness follows an authored, continuous route around the registration
  queue through the gate only after the actual local server opening ACK.
  Native Studio walk sequence, then gesture at service passage. Restored
  admitted saves position Ivo at the endpoint without replaying rewards.
  This is presentation choreography rather than autonomous NPC pathfinding.
- Original Web Audio spatial cues: existing lift/cargo/registry hum,
  archive relay oscillator and upper exhaust filtered-noise source; floor
  and distance attenuation plus stereo pan. Distinct signed/invalid archive
  and gate cues. No third-party recordings or voiced dialogue; hardware
  listening review remains outstanding.
- Build packaging now re-bundles the current loader and MDL export from
  sources without downloading/replacing native WASM candidates. Stale
  bundle reproducer caught before publication. Source commit
  `a8abef8864a4954cb40e54c1224bb6185c0a8783`.
- 16 arrival tests, 4 native motion tests, 1 hero manifest test, 97 editor
  tests, 12 Python domain and 4 map tests pass; lint passes.
- Native witness route PASS on exact candidate, including all three
  archive steps, wrong choices, physical console collision, upper journal,
  actual gate, Ivo moving from Z8.257 to -6.4 and native slot 1 walk
  sequence, distinct epilogue, Continue, five audio sources; 0 JS errors,
  0 sockets. Visual check at 720x480: final archive ledger and all options
  visible without nested scrolling.
- Exact candidate JS SHA-256
  `73f56b80300497803f79c66752693746fdf5f2d8bd5a68a2a1e71bf5caafe0cd`,
  source `38253550b504dfebe33eee67c1e80aee9c0f32b7`; same native
  binaries and BSP as v7. Private Site source
  `57833f0a9a1963841226c7f51da7246d9b31f5c3`, verified archive SHA
  matches candidate; no external game archive. Legal native regression
  in progress; publish only after PASS.
- Legal complete native route PASS on the same candidate: real lift lands
  (162 units), archive ledger and incorrect answers, solid cabinet,
  service opening, actual gate, Ivo remains in queue, different epilogue,
  reload Continue; 0 JS errors and sockets. Both routes use headless
  relative mouse fallback; actual desktop mouse/RTX performance and audio
  quality still await human review.
- v8 owner-private deployment succeeded 2026-12-23 18:01 UTC,
  deployment `appgdep_6b2c0c856bf881919cb277147e6ef1b3`; live v8 confirmed,
  owner only and zero external visitors. Stable preview unchanged.
  P2 remains open: native atmosphere/visual polish, first-person
  permit/interaction presentation and post-gate consequence, desktop
  playtest and approval.

### P2 native atmosphere (v9 candidate)
- The original Atrium BSP now has three supported exhaust assemblies on
  landing, cargo and upper service deck, outside main routes. Layout also
  defines four dust volumes and four accent lights; the SDK build emits
  the native-coordinate header from this single authored JSON. New BSP
  1,547,720 bytes, 6159 lightmapped faces; all 10 material manifests PASS.
- Original 64x64 index-alpha IDSP v2 sprite from seeded layered noise
  (4926 bytes, no external asset). Mounted via verified SHA/ID/format to
  native VFS; `CL_LoadModel`/Studio fallback and native visible entity
  submission. Maximum 18 live puffs, no missed-emission catchup, bounded
  dust and up to four nearby lights, using the actual engine view
  position (cinematic camera when active). Static actor culling uses
  that same view. Warm booth/gate and cool archive/gantry accents;
  basic lights retained when optional effects disabled. This is native
  translucent steam, not volumetric fog or postprocess.
- New persisted pause setting “Пар, пыль и декоративный свет” defaults
  on in older settings, toggles native FX without restarting; original
  reward/save schema untouched.
- Native exploration route on final candidate PASS: spawn
  (-360,-684,198.03), upper (434.73,98.83,306.03),
  bridge (-3.48,503.20,306.03), no JS errors or sockets. Frame samples
  120 software-rendered mean 56.86 ms/p95 132 ms vs v7 62.46/110;
  mean lower, p95 higher, not a real RTX benchmark. Initial uncapped
  candidate had 72.22/188; near-camera max four lights retained.
- Real renderer particle-only A/B with identical actual pose and lights:
  ON 4 submitted puffs, 6 dust allocations, 4 lights, 1 nearby vent;
  particle-OFF 0 puffs/dust, 4 lights; all effects OFF 0 puffs/dust and
  2 base lights. Camera (-360,-684,226) confirmed actual eye. Sprite loaded
  successfully. Cropped 720x300 image difference: 3,759 pixels delta >8,
  3,712 in landing vent region, 0 in unrelated right-wall sample.
  Visible native steam rises above actual exhaust grate. F7/F8 diagnostic
  only; not normal game controls. No fake screenshot or DOM overlay.
- 16 arrival, 4 native pose, 2 FX sprite/layout, 1 hero, 97 editor,
  12 Python domain and 4 map tests PASS; lint PASS.
- Exact candidate: JS SHA-256
  `a573962faac3005cebdaeb3b1ce3c62e2d6d8923d949c357cf1e04aa7b08b0a2`;
  native client `a7d669b7fe88100fbe83a1abda31d4367747c84a8e2e7b290645490852e9efdb`;
  BSP `dad3b0282b0880210205583213aadb33765201c8eed34cf5b51bb352f5aa29f1`;
  sprite `c9323102a696e6d80ccd1641f78b0adb303a2e5f50bdf44267ed76261e1992fb`.
  Source `f053b0081bce4f9cd81782d6f56a55f092de28dc`; private site
  source `9ff01cccb47c54a5f8d916332f819d7ec167fb24` packed from exact
  tested files, no external game archive. Both full story replays
  ongoing before owner-private publication.
- Art target revisited: still a retro architectural prototype, not
  finished art. Highest-value next cues are burgundy cloth banners,
  dark caged amber lanterns, cables/rail texture and hanging cargo
  machinery, then first-person permit and post-gate ration consequence.
  Preserve established native routes/collision; human desktop visual,
  sound and performance review still required.
- Both complete native story branches now PASS on exact v9 candidate.
  Legal: live intro docking, settings FX OFF/ON persists to local storage,
  archive, solid cabinet, real gate, distinct ending, reload. Witness:
  first replay's diagonal keyboard pulse pinned hull against the queue
  railing; no new world obstruction (vent outside path). Harness now
  centers approach and walks straight through actual throat; full rerun
  PASS in both directions (X -355.38→-172.88, then -202.93→-373.05,
  Y within throat). Ivo walks to Z-6.4 and gestures; both endings and
  Continue verified, nativeAtmosphere=true, 0 JS errors and sockets.
- v9 owner-private publishing succeeded 2026-12-23 18:24 UTC,
  deployment `appgdep_6b2c11ead7ec8191b666e8487b27c76e`; live v9 verified,
  owner only, zero external visitors, previous stable preview unchanged.

### P2 art kit draft (v10, not published)
- Original source-built folded burgundy standards with weathered textile
  and abstract sector crest, caged amber lanterns, suspended freight
  carriage. Three native MDL models (1032 / 648 / 724 tris, 214188 /
  84452 / 143864 bytes), ten authored placements, verified manifest/hash/
  bounds; standards and carriage above player clearance, lanterns at
  the wall/booth rather than in corridors. Two focused decor tests PASS.
- Native story launch smoke at 960x600 PASS: all three models loaded,
  10 static placements, actual spawn (-360,-684,198.03), zero JS errors.
  Entry screenshot shows three red standards, suspended freight wagon,
  steam and residents. This is a genuine renderer image but still far
  from the approved art reference. Improve front-facing banner alignment
  (left standard currently nearly edge-on) and lamp bracket visibility
  (side lamps partly occluded by pilasters), then verify full routes and
  frame samples before any v10 publication. No v10 changes in live v9.
- Draft exact JS SHA-256
  `b1ffc0353771ceddddc20594a6d66d9d8593b37da9332f102ceec0fedacfc17b`;
  local `hive-production-decor-draft-dist` is separate from v9.
  Native renderer/client/BSP unchanged from v9. Next: native art kit
  visual pass and full route regressions with HIVE_DECOR_REQUIRED=1,
  then first-person permit and post-gate consequence.

### P2 art kit visual polish (v10 candidate)
- Rotated left/right standards 60/300 degrees, moved anchors forward off
  columns; mounted three caged lanterns on visible inner faces, with
  original cable/conduit and bronze collars. Freight carriage has
  enlarged marker lights and original Cyrillic cargo plaque.
- Three native meshes now 1032 / 840 / 728 triangles and 214188 / 97556 /
  161436 bytes. 10 placements, no BSP/client/renderer changes from v9.
  Entry renderer screenshots show visibly front-facing burgundy banners,
  amber lanterns on the pilasters, suspended carriage, steam and people.
  The scene has its own recognizable design but not AAA art fidelity.
- Native exploration route PASS with decor asset assertions:
  spawn (-360,-684,198.03), upper (427.68,124.68,306.03),
  bridge (5.48,504.07,306.03); native particle A/B and actual floor intact,
  no JS errors/sockets. 120 software frames mean 58.08ms / p95 151ms
  (v9 56.86/132); small measured mean/p95 increase, not an RTX benchmark.
  Decor tests PASS, native permit/queue inputs unchanged.
- Exact v10 JS SHA-256 `e8e6ec695fa1c0830c8b901044d49bd9c526a606e479cb5a301c17723894f1dc`;
  banner `9852cc888bed5bbace670ed6c30f666ad2675c10f1574473cd7d7448dd44a3f6`,
  lantern `ccac7111289dc24edc8c36f293bdd55ff61459e1288d84fa39a60fa8415b0fe4`,
  carriage `d3ce5f3a22d79198572db82139aced81e711521ebbe93964f35d408e71e97577`.
  Source `6d436578edea2cae46b0f73b4cde22b04e2a695a`; private site
  source `4c1ff89fa6411f4ce36a140270d9bc4c0acd328e`; exact archive verified
  renderer/client/BSP and all model hashes, no external game archive.
  Legal native full story PASS, witness in progress before publication.
- Both full v10 native story branches PASS with all three ornament models
  loaded, actual forward/reverse service opening traversal, archive,
  solid cabinet, animated witness through real gate, distinct endings,
  Continue. No JS errors/sockets. Owner-private v10 deployment succeeded
  2026-12-23 18:44 UTC `appgdep_6b2c16841e3881918a0fa499eb0551e3`;
  live version 10 confirmed owner-only with zero external visitors,
  previous stable preview unchanged.

### P2 permit & ration consequence candidate (v11, not published)
- New physical ration counter behind the gate: original 350-triangle
  native cabinet with solid BSP foundation, Cyrillic label “ПАЁК VII” and
  branch-specific green “И. ГРАНТ / ВЫДАН” or red “УДЕРЖАН” native
  record model (14 triangles each), mounted flush to its screen. View
  from the actual native camera confirms both are visually distinct.
  No new credit/XP awards. The actual counter trace and two-step
  verification of player recipient and Ivo's locked status are required
  to obtain receipt and unlock the epilogue interaction. Wrong records
  are refused with hints; repeated open is read-only.
- Version 3 migrates valid v1/v2 permit saves preserving every reward
  and decision, while already completed saves remain complete without
  inventing receipt. New receipt stored once, current key unchanged.
- Original 1142-triangle gloves/sleeves and labelled paper permit MDL
  (246368 bytes). A short actual native Studio entity presentation
  follows camera orientation, visible at issue and manually on P;
  cancel on dialog/pause. No weapon, no fake DOM hands, not a game
  authority. Actual 960x600 native screenshot shows readable Cyrillic
  ПРОПУСК held between both gloved hands. Before/after image captured
  at stationary pose; model submission and expiry verified.
- Isolated fresh browser v2 admitted-save compatibility fixture
  (not a fresh full-story traversal) ran BOTH branches through actual
  gate, native permit inspection, native counter trace, incorrect
  recipient/status prompts, signed receipt, solid cabinet collision,
  exit and Continue. Legal credits exactly 50; witness exactly 40.
  Legal hull X -401.05→-435.97 and witness -407.81→-435.97 physically
  stopped by pedestal. Both reports v2→v3, nativePermit/rationTrace/
  rationCollision/complete=true, zero JS errors/sockets. Renderer
  screenshot ledger and actual red/green model proof.
- 17 arrival/domain, 4 native pose, 1 hero, 2 decor, 2 FX, 1 permit,
  97 editor, 12 Python domain and 4 map tests PASS, lint PASS, ten
  materials checked. New BSP 1,554,856 bytes / 6155 faces. SDK client
  compiled with pinned Emscripten; renderer candidate unchanged.
- Exact aligned v11 candidate local `hive-production-ration-permit-aligned-dist`:
  JS `51277d5d062d8cedb05244b627ddb37d9510a479cc64e95a5cb064bc49febb2c`,
  native client `5da077f854936f3799a0c4dc2fb15acdad8da25e39b4cb38d51c1f5e8e871039`,
  BSP `de9fba872363984622b79d6c4d8215401323ccf6da252840baaff4088d59156c`,
  permit model `8fe4826864ba8e75ec0aba2246e328f5454b681d62e164aef35030a16ccccd17`.
  Live preview remains v10. Before v11 deploy: full fresh legal/witness
  native journeys with hands/ration mandatory, upper bridge exploration
  and software perf, native collision assertion and private owner-only
  deployment. Then P2 desktop 7–15min playtest with human mouse/GPU,
  actual sound review and art/UX acceptance (not AAA claim).

### P2 v11 acceptance candidate · deployed
- Recovered from a fresh cloud workspace using pinned Git source
  `939d5aa1c45e99b6b0bb639d6b4d2ca0d5000670` and previous private
  v10 asset source. Rebuilt SDK client, JS bundle and original permit
  model reproduced the exact earlier hashes:
  `5da077f854936f3799a0c4dc2fb15acdad8da25e39b4cb38d51c1f5e8e871039`,
  `51277d5d062d8cedb05244b627ddb37d9510a479cc64e95a5cb064bc49febb2c`,
  `8fe4826864ba8e75ec0aba2246e328f5454b681d62e164aef35030a16ccccd17`.
  Recompiling the original VHLT map produced new exact BSP
  `e2a8ff46e30f6b3dd48094a739b5486c77c95e5ffbb2b3b82043c542d16e106f`
  (1,553,936 bytes, 6167 faces); both full story routes and exploration
  were rerun against THESE final bytes. Existing server and candidate
  renderer preserved; original materials, avatar and decor manifests
  reproduced/verified. No external game archive included in hosting.
- Actual native exploration PASS: spawn (-360,-684,198.03),
  upper (424.34,98.8,306.03), bridge (-9.77,497.91,306.03).
  FX-on, FX-off and particles-only A/B at actual camera preserved,
  four nearby lights, four accepted plumes/6 dust allocations. 120
  software-rendered samples 67.11ms mean / 176ms p95 vs v10 58.08/151,
  slower in this cloud run; real RTX 4060 performance not measured.
- Both **fresh** full native legal and witness journeys PASS on final
  candidate, as distinct from earlier seeded migration smoke. Actual
  lift, two-way bypass, bridge/stairs, three-step archive, real gate,
  permit in gloved hands (P) native render and expiry, visually distinct
  red/green ration panel, correct two-step ledger after wrong choices,
  solid ration footprint (legal/witness native X -403.53/-403.66 →
  -435.97), epilogue and Continue. Witness starts walking Z8.558 and
  reaches -6.4 in actual native model choreography. Both report
  rationLedger=true, nativePermit=true, zero JS errors and sockets.
  Actual legal and witness screenshots confirm readability. Automation
  uses synthetic relative mouse fallback; actual desktop mouse/RTX/audio
  quality still needs human review. Full regressions completed
  2026-12-23 19:10 UTC.
- Owner-private v11 deployed successfully 2026-12-23 19:12 UTC
  from exact verified archive and site source
  `75dc1bd8de734dba7119289e9fe7950c7d19d04d`,
  deployment `appgdep_6b2c1cfa30bc8191ba916abc4ce78a05`.
  Live version 11 confirmed owner-only with zero external visitors;
  previous stable preview untouched.
- **P2 engineering vertical slice ready for human acceptance**. The
  remaining gate is a real desktop 7–15min playthrough, mouse/FPS/sound,
  UX/art feedback against the approved target. This is a working native
  retro prototype, not an AAA release. Checklist:
  [HIVE_P2_PLAYTEST.md](HIVE_P2_PLAYTEST.md). Do not begin new maps,
  P3 expansion or Arrakis before review; follow owner feedback.

### P2 follow-up · NPC motion candidate, 2026-12-24

Owner reviewed genuine v11 screenshots and noted stiff poses/unnatural
NPCs. At 07:40 Novosibirsk the owner requested proceeding through all
P2–P10 steps without intermediate approval; personal playtest/feedback
moves to final release. Per-stage engineering QA remains required.
Do not mark unverified human/GPU/AAA-quality criteria as passed.

- Rig revision 4: more relaxed arm rest, bent knees, stable boot
  contact via sagittal two-link IK, opposite arm/leg swing and distinct
  idle, gesture, walk/run sequences. Preserved all historical sequence
  indices. This is still a single-weight Studio model, not full
  performance-captured animation or Half-Life 2 quality.
- Choreography uses distance-based phase, distinct idle phases,
  slower walking for Ivo, and a renderer-side explicit Studio frame.
  Client interpolation of optional arrival actor transforms avoids
  8 Hz position/yaw jumps. Older actor commands are compatible.
- Seven canonical NPC models rebuilt, revision and byte hashes recorded
  by the exporter. Added IK, contact and animation-clock unit tests;
  3 rig, 18 arrival and 97 editor tests pass. Native WASM client built
  with pinned SDK/emscripten. Candidate private preview NOT published
  yet; witness and legal playthroughs are running.
- Next: finish both native replays, inspect playable frames, verify
  hash manifests, publish owner-only candidate if regression passes,
  and proceed to P3 production foundation (repeatable asset pipeline,
  scenes, data/save contracts, independent bootstrap).


### P2 v12 regression and P3 checkpoints · 2026-12-24 00:54 UTC

- NPC animation implementation `4503737c0377edcd9f87821054dd6013a449abc5`,
  exact candidate JS `667d942370475f855ebe9a49f574ff52da777b337dae5409635e805652be5615`,
  native client `bc7a9b110562a86ae05c9ce755d818b7c8343e62908b079b35b2119fa81c915c`,
  exporter `9097253642ace06dadfe04925ad5469afb659b75697f2b13e9c05117f1c1023f`.
  Both fresh native routes **PASS**: witness and legal, gate, archive,
  native permit and ration ledger/physical solid, Continue, 0 JS
  errors or sockets. Native moving cargo sequence visited at least
  3 distinct quarter-cycle frame ranges (witness 22.6, 93.22,
  158.88, 217.5; legal 20.9, 97.14, 173.35, 252.11).
  Ivo now walks at 1.18 m/s with explicit native frame phase, reached
  -6.4 and gestured. The close-up in actual v12 shows relaxed arms;
  still needs final art/character polish, real PC and subjective review.
- P3 deterministic artifact manifest `d03e79ad81ce1fa92d22b79b3ac63e3111001966`:
  four unit tests PASS; v12 exact 266 assets, 39 nested declared
  hashes verified, 92,278,242 bytes. Archive contains those exact files
  and only hosting/manifest metadata; no Uplink archive.
- P3 isolated original-data boot spike
  `09326b945c0814261d93b9f12a9845dc0168b712`, server compiled,
  two schema contract tests PASS. Original config/font/model only;
  no borrowed demo, optional `standalone=1`. Native startup smoke
  running; not default until fully verified.
- P3 cinematic contract `8d70216f90956b9208df3a06500702315c330fa8`:
  native lift scene cue/timing data separated from runtime, three
  deterministic scene tests PASS (21 arrival tests total); native
  validation pending. Remain on P3, then P4–P10 as approved.
- Site candidate v12 exact SHA in source:
  `08516849f31c8c55717237a33431bfb435573f9f`;
  prepared archive SHA256 `b8e8838a85a84a59f9be77f801a5c0893ad98ca067bb4c83c173daea0b10a397`.
  Publication succeeded: deployment `appgdep_6b2c6d3bea5c8191a8765c9d49a59013`; live v12 verified owner-only, zero external visitors.
- First original-data smoke proved the authored console bitmap, renderer
  and native client initialize without fetching any external URL, but
  timed out at the engine menu: our original `valve.rc` did not run
  `stuffcmds` to execute the command-line map. Missing optional stock
  sprites/fonts were logged; no claim of map boot. Added `stuffcmds`
  and removed premature sv_footsteps command (server sets it after
  initialization). Second smoke running; inspect
  `hive-standalone-probe2/report.json` and `hive-standalone-probe2.log`
  in the cloud workspace if retained. Resume with authored bootstrap,
  not by restoring proprietary demo assets.

### P3 integrated original launch · v13, 2026-12-24 01:12 UTC

- Original data boot issue diagnosed, not bypassed: SDK required a
  numeric HUD sprite even with our web HUD. Generated small original
  numeric IDSP atlas and compatibility entries, corrected `mp_footsteps`,
  and initialize the cinematic clock on the first actual RAF timestamp.
  Probe 5 PASS: original marker, BSP, native client/server, 9 NPCs,
  delta 162 native lift, 46 camera samples, zero external requests and
  JS errors. Story default now original/no mandatory Uplink; lab/legacy
  fallback separate. Source `c29216608dd201070dc3969f368c7e4928063ba8`.
- Unified authoring: zone layout includes decks, 7 interaction anchors,
  9 actor slot definitions. Build-time and runtime validation, journal
  and actors use same geometry, no physical trace bypass.
  `fa86a08da6a88f54a0a4a8f69dd8711401dda6fc`. 23 arrival tests PASS.
- v13 exact candidate `hive-standalone-spike`, all 270 assets and 39
  nested hashes verified. Legal and witness both played to complete
  and Continue with zero external requests (legal had a final test
  harness typo passing textContent function, not string, to assert;
  previous substantive assertions passed, failed.json confirms legal
  complete, gate, ration, lift landed, saved decision, no error).
  Witness rerun with corrected harness PASS, report records external
  [], errors [], sockets 0. Ivo reached -6.4; native kiosk collision
  x=-435.97. Repeat legal on v14 with corrected test. Private deployment
  `appgdep_6b2c715552e881919860c8949711adfd`, source
  `6a4a8dd88c7bd89aaecc959d5bb15fc91ff33a87`, archive SHA
  `59e600958c3d10405cd10e0e651580ca849974ce3ca681f06799e5b3d847dbec`;
  owner-only v13 confirmed. No borrowed game archive.
- P4 implementation `93b81c16ef24ecc9857d1f64c381ea89b7034efc`:
  four origins and skills, alternative evidence checks via physical
  native trace, points from earned XP and journal training, v1/v2/v3
  → v4 migration, atomic skill history. 27 arrival/skill tests PASS.
  Exact v14 candidate is local `hive-v14-candidate` (NOT published).
  Test harness `afb1780d7d018a24d778c12cbf885264fea3e7e4` adds concise
  evidence-only native proofs. Protocol origin/registrar alternate
  already PASS actual WASM, no external requests or errors; observation
  and communication running; mechanic full route with technical audit
  and actual journal training still to run. Also rerun v2 migration in
  original standalone mode with expected v4.
- P5 partial foundation `46ef2930a6c12ba7785d0bcfa463c61aa3262d26`:
  connected campaign state (3×2×3=18 decision combinations to epilogue
  in domain tests), original Tithe warehouse layout/nave/solid crates,
  five inhabitants, actual sealed BSP v30 compiled with CSG/BSP/VIS/RAD,
  SHA `053297cb1b937e1ef0214000285c2c61a8e40f84d9cc27cdfceccf1ca44e77d9`,
  934 faces, 10 entities, no leak file. BSP at
  `mmo/xash/.build/tithe/hive_tithe.bsp` in local checkout; reproduce
  with `build_tithe.py --materials <original verified atrium folder>
  --tools <pinned v hlt bin> --output mmo/xash/.build/tithe`.
  Domain tests do not prove real map navigation. Tithe native bridge
  `hive-native-chapter.mjs` now unit-tested for physical target trace,
  invalid/blocked choice, reward idempotency and storage failure.
  Still needs actual game UI/load integration and in-engine tests,
  and later maps Vox, Verdict, Epilogue; no P5 completion claim.
- Next iteration: inspect `hive-v14-test-{protocol,observation,communication}`
  reports/logs. Run mechanic full via `HIVE_STANDALONE=1 HIVE_SKILL_ROUTE=technique
  HIVE_ARRIVAL_APPROACH=legal` on v14 candidate and native v2 migrations.
  Candidate manifest source `93b81c16...`; verify exact and publish
  owner-only if tests pass. Then wire Tithe via original bootstrap
  (separate map whitelist in server, native chapter-enable with
  telemetry/trace/look-gate but no Atrium FX, chapter-specific loader,
  actual interaction UI, continuation from completed arrival save).
  Test native traversal and outcomes; proceed to all remaining chapters
  and Arrakis after proven integration. Owner has deferred all personal
  feedback to P10, do not block on intermediate approvals.
- P4 three targeted original-data native evidence checks all PASS
  01:13 UTC: protocol (clerk, sealed evidence), observation (terminal,
  rejected wrong date then accepted current seal), communication (Ivo,
  gives real testimony and sealed evidence), zero external requests,
  JS errors or sockets. Reports in `hive-v14-test-{protocol,observation,communication}`.
  After inspecting actual launcher screenshot, hide the obsolete
  Half-Life ZIP selector in default original story and explain locked
  skill check via rank requirement; same underlying path and save logic.
  Rebuild v14 candidate JS from current source, preserve exact native
  assets and manifest. Mechanic full route and migrated save still need
  native verification before v14 promotion.

### P5 · Native chapter build candidate · 24 Dec 01:25 UTC

- Source commits `01f906e` (native Tithe runtime, trace-only interactions, durable
  transition from a validated completed Arrival) and `64c7a88` (Vox, Verdict,
  Epilogue). All four chapter BSPs built with pinned VHLT. No leak files;
  distinct warehouse nave, machine hall with relay stair, council chamber
  and residential square. Four complete chapter action graphs and native
  anchors; four original scene layouts are now in the loader. Five authored
  evidence/repair challenges reject incorrect answers before the action is
  committed. Outcome-specific epilogue dialogue reads saved decisions.
- Current v16 candidate private local only (274 files); Site remains verified
  v13. Native SDK rebuilt for marked single-player authored maps, does not
  widen external demo fallback. Initial real Tithe browser smoke proved the
  standalone game, BSP and normal-map assets loaded but discovered production
  `-dev 0` suppresses the connection marker required by the native loader.
  Keep diagnostics enabled for original story and chapters; repeat real
  default-URL smoke *without* `debug=1` to prove that fix.
- P4 full technique smoke reached registration, then software-rendered test
  path overshot into the queue railing. Added a centered approach waypoint.
  Migration smoke passed v2→v4, native gate, native visible permit and reached
  ration counter; first E trace did not open the dialogue at that frame.
  Added bounded re-aim/retry in the harness; need repeat through completion
  and Continue. Do not call these full passes or promote v14 on this basis.
  All 27 arrival unit tests + 4 chapter domain/native-adapter tests still pass.
- Next: native default Tithe route and save + all three new zones, real transitions,
  optional branch, native relay stair, ending; then P4 replay with corrected
  steps and P6 visual/cinematic pass. No claim of finished P5 or 2–4h gameplay.

### P5 real native route, P6/P7 candidate · 24 Dec 01:34 UTC

- Default-entry Tithe replay **PASS** without debug URL after the startup
  fix: six actual trace-gated actions, two wrong-answer checks, journal and
  durable bargain choice, checkpoint at Vox. Full report in
  `hive-v16-test-tithe-retry/report.json` (0 external / JS errors / sockets).
  The subsequent native test seeded only that previously verified Tithe
  history, played Vox (including both traversals on the real relay stair,
  repair sequence, signal and truth report, skipped optional filter),
  transitioned by the visible button into Verdict, completed both witnesses,
  stock check and compromise, entered Epilogue and finished. Actual WASM
  report `hive-v16-test-chain/report.json`, 0 errors/external/sockets. This
  establishes one native chain and no optional-filter soft-lock, not every
  branch or a 2–4-hour playtest. Tithe→Vox same-session button and other
  decisions still needed for final P9.
- P6 commit `47b02cf`: 12 original MDL fixture plates with readable function
  labels and solid existing foundations; walking patrols (non-quest actors)
  and four authored native camera beats with skip/return to actual player
  hull. Domain/presentation tests PASS, new client WASM compiles; v17
  candidate needs actual visual and regression replay. Screenshots of
  v16 demonstrate actual graybox environment, not AAA art.
- P4 migrated v2 witness route **PASS** with v17, real permit, ration ledger,
  collision, completion, reload, zero external requests/errors/sockets.
  Mechanic full route now passed registration and seal after explicit
  centered queue waypoint; still testing archive, training and final.
- P7 foundation `cc75348`: original sealed Arrakis basin (BSP 427376 bytes,
  SHA 097121c0e4a353bb3884aef5e0d7c01d6e518a9722548c41c1ee00e79f8f565c,
  no leak file), sand/rock normals, original sky textures, two native worm
  MDLs (body and mouth) and 9-segment arc-length path. Separate Arrakis
  save, explicit water spend, 4 combinations of route/decision pass domain
  tests; no combat. In v18 local candidate, integrated separate launcher,
  native trace adapter, water HUD, observation camera/safe skip and
  standalone data bootstrap; native SDK rebuilt. Actual browser proof
  `check_arrakis_browser.mjs` is next. No Sound generation tool available;
  no new audio created through code. Art, practical performance, all routes,
  visual consequences and real hardware QA still outstanding.
- Site remains owner-only v13. New candidates are local until real native
  validation of their exact bytes; no redistribution of original HL files.

### P4 regression closed; P6/P7 test candidate · 24 Dec 01:38 UTC

- Mechanic legal full native replay **PASS** on v17: independent technical
  archive puzzle (both wrong steps rejected), XP-earned communication
  training, actual staircase/queue gate, permit, ration ledger, exit,
  Continue; zero external requests/errors/sockets. The updated migration
  witness report is also PASS. Four skills have observed routes; P4
  mechanics complete for the approved scope.
- `eb700f2`: mounted original native sector heraldry and task lanterns in
  later chapters; three distinct epilogue notice models and resident/guard
  roster choices sourced from the saved verdict. v17 visual Tithe replay
  confirmed launch and first five actions after scene/hero integration;
  direct automated route to lift hit the intentionally solid front desk.
  Correct the browser harness to walk around the desk (not alter physical
  collision). v19 adds native-position journal schematics to all maps and
  disables the debug notify overlap/version label during gameplay.
- v19 package now includes both worlds, exact native assets and runtime.
  Real Arrakis smoke launched; next prove native sand/sky, actual visible
  head/segments, safe scene completion, separate saves, final choices,
  then second route/skip and v19 Hive regression + QA. Site still v13.

- Initial real Arrakis WASM load verified original bootstrap, native BSP,
  sand/rock textures and sky fetch, three residents, water transaction and
  guide/shelter dialogue. Actual harness attempts hit physical supports
  at water and shade shelters; route fixed with visible walk-around
  waypoints. No geometry removed to make a test pass. v20 candidate adds
  direct WASM stdout for repeated client telemetry to avoid engine HUD
  overlay and proper Arrakis header; native SDK compiles, proof in progress.
  No native worm render claim until captured. The exact v19 candidate
  remains available locally as fallback if new telemetry transport fails.

### P7 native Arrakis first complete route · 24 Dec 01:44 UTC
- v21 original-data Arrakis **PASS**: actual native walk and trace water
  grant, guide, shade route, Shai-Hulud camera sampled while native renderer
  loaded the head/segmented model, station community decision, exit, reload
  and finished state. Verified separate Hive save sentinel unchanged; no
  external requests, JS errors, sockets. Report
  `hive-v21-test-arrakis/report.json`. Screenshot `shai-hulud.png` is actual
  gameplay renderer (not concept art). The earlier direct paths hit real
  water/shelter supports and the station foundation; harness now follows
  authored corridors. A second route/skip test is running.
- v20 native telemetry via WASM stdout verified: actual screenshot has
  no debug console/version text while native pose/trace still work.
- v21 moved the exit arch to the northwest to clear the observation
  sightline and replaced block dunes by a connected triangular BSP
  heightfield. Original fixture labels for water/condensator loaded.
- v22 art pass: generated original sandstone source
  `mmo/xash/art-source/arrakis-sandstone.png` (SHA256
  6ff038229c9e33f377ce990952eb4f3d5b8b840f3f0719f2b16df8896c1f04a0);
  1024 diffuse and derived luminance-based normal proxy (not a measured
  scan). Larger connected overlapping worm segments, higher arc and bounded
  native visual dust using the original authored sprite; no new audio.
  Unified chapter settings, FOV/mouse/quality and reduced camera motion.
  SDK and BSP compiled; v22 needs exact real browser test/visual check.
- Remaining P9: v22 real Arrakis both paths/reset/Continue and Hive latest
  Tithe/chain with updated art, native maps/controls, screenshot proof and
  alternative choice; realistic desktop GPU still unavailable. Add release
  package docs/rollback, private candidate publication after verified
  native paths. Do not report 2–4h duration or AAA from these tests.
- v21 second native route **PASS**: direct route water expenditure, observed
  worm then explicit Skip, expedition reserve decision, exit and reload,
  separate Hive save unchanged. `hive-v21-test-arrakis-skip/report.json`
  confirms zero external requests/errors/sockets. Thus both route/decision
  endpoints and safe scene Skip were tested in native original-data WASM.
- P9 candidate v22 suite launched: exact upgraded art and settings Arrakis,
  full alternative Hive native chain (Tithe→Vox→Verdict→Epilogue, no Sari or
  filter, alternate decisions, native camera/skip, journal and reload),
  then second Arrakis route. The prior version v21 is a tested fallback,
  but not the requested final release.
- Release packer now includes both worlds, verified native MDLs and assets,
  production world selector, GPL/Valve SDK license texts and original
  source/build notices. No public/commercial release rights asserted.

### v22 real regression and v23 finishing candidate · 24 Dec 01:54 UTC
- v22 full Arrakis shade/community route PASS after original sandstone
  and worm art pass. Actual screenshot captured native worm clear of the
  arch, with visual dust; new HUD has no engine text. v21 both routes
  remain verified. v22 alternate Hive chain confirmed exact Tithe→Vox
  button, official Tithe report (without Sari), optional-filter omission,
  real relay stair and Vox→Verdict. The automated Verdict path then hit
  native pew collision; route corrected via the side aisle. No claim of
  full v22 alternate chain until final replay.
- v23 visual improvement: 3 authored head/hood/goggles desert ensembles
  baked with previous Studio rig, hash-verified MDLs; original Tithe/Vox/
  Verdict/Epilogue fixtures lifted native lighting anchor so their label
  faces can sample actual light; up to 4 bounded native accent lights per
  scene support existing normal shader, camera observation lens and
  closed worm gullet. Real proof of final v23 assets still underway.
- v23 adds five optional rank-gated later RPG actions with one-time
  rewards and safe training through the chapter journal. Ordinary graph
  and old v1 campaign histories remain valid. Tests pass all 18 endings
  and new optional unlock/reward test. New Game now replaces relevant
  save only after successful native startup, never before it; world
  selector remains separate.
- Full v23 suite running: Arrakis shade/community with actual settings,
  map, dust, full scene, reload and two-click independent reset; full Hive
  chain with alternate choices, later skill/XP training, scene skip and
  native lights; Arrakis direct/skip. Unit tests: 97 editor tests,
  27 Arrival tests, 3 rig tests, 11 chapter/Arrakis/scene tests PASS.
- The remaining release requirement is exact-build native QA, private
  deploy/verification with archived v13 fallback, delivery to owner.
  See HIVE_RELEASE_CANDIDATE.md for launch, reproduction and honest scope:
  no hardware RTX test or human content duration yet. No public release.

### Final v23 exact native Arrakis QA · 24 Dec 01:56 UTC
- **PASS** `hive-v23-test-arrakis/report.json`, candidate runtime source
  `e190b91e2f3e80b9111f2e07961ea38f2f9975d3`: full shade/community route,
  native scene with all 9 segments and 813 camera updates, native visual
  dust confirmed, updated original sandstone and distinct desert NPCs,
  actual settings/FOV input, journal with native hull marker, finish/
  Continue, explicit two-click new expedition reset without modifying
  Hive save, no JS errors/external requests/sockets. Software engine
  sample 17.99 ms mean / 32.00 ms p95 at 720×480; not an RTX result.
- Manifest 324 files, 111318034 bytes, 72 nested hashes verified, SHA256
  `7d2112fc851465506dfa1fe7cf9374562e2cd004e93d0c66adf10a65d632c74c`.
  New package verifier checks all 6 actual BSPs and lumps, WASM signatures,
  both launch links, 10 native avatar styles, normals, sky, worm and
  licence notices. Exact package staged locally in Site checkout without
  publishing; active owner-only Site still v13, archived rollback
  version verified. Wait for current v23 Hive chain & direct/skip replay;
  correct any reproducible issue, use current exact package only.
- v23 alternative-chain first run verified native Tithe protocol bonus,
  live Observation training, official choice without Sari, real transition
  to Vox, cinematic skip, dynamic normal-lit scenes, repaired relay, no
  optional filter, official Vox report and native transition to Verdict.
  Automated diagonal path hit real pillar/pew (collision correct); revised
  route via explicit southern gallery corridor and central aisle. Preserve
  prior native screenshots; replay exact v23, not a changed game. Current
  tests stage/record actual checkpoint receipts after each interaction.
- Desktop 1280×720 smoke and full native Arrival witness/legal (mechanic)
  queued sequentially after current v23 chain/second Arrakis, never in
  parallel. These are software-rendered checks, not a real desktop GPU
  performance claim. Candidate game bytes have not changed.
- v23 repeated alternate chain recorded native checkpoint after repair at
  Vox. Actual history: open-tithe, inspect-west/east, protocol cross-check,
  official report, Observation train, Tithe depart, Vox open, diagnose,
  module and repair. All were earned from real UI/trace; JSON captured by
  harness after each action. Direct route from power rack to relay crossed
  a real transmission tower collision at z≈3, so resumed from **that
  recorded native save**, using open central aisle (no artificial rewards,
  no altered game). The continued browser already booted Vox with native
  saved state. Exact v23 candidate unchanged. Test is now specifically
  real save/resume + remaining chapters, not an uninterrupted run. P5
  accidental owner checkbox was restored to in-progress; no approval gate.
- P10 candidate saved privately as **Site v14**, source commit
  `8a4edc5bed5afde12b4fa994b8ecd322cf791614`, exact staged source
  v23 package e190b91... with 324 manifest files. Deployment tar.gz
  44,004,624 bytes SHA256
  `bc047f74aababfed26c77d36db688d7408a66acca8547a06e989ba7cc833f21f`,
  every contained asset hash verified plus hosting metadata. Site saved
  artifact has no deployment yet; v13 remains the existing live
  publication and rollback. Audience verified one owner, zero external
  visitors. Do not deploy until exact candidate QA is satisfactory.
- **PASS** v23 alternative Hive campaign through real native checkpoint/
  resume: `hive-v23-test-chain/report.json` has all actual history, Tithe
  protocol bonus, Observation training, official ledger (no Sari),
  Vox repair/check/report (no filter), Verdict evidence and newly trained
  Observation bonus, resident ending, epilogue and reload preserving
  the history. Zero JS errors/external requests/sockets. Native light/
  normal shader verified in each scene; full intro/skip and actual
  relay level transition. Software render sample 38.28 ms mean / 99 ms
  p95 at 720×480 on epilogue; not hardware GPU performance. First
  segment of this test recorded the native Vox repair checkpoint, then
  the real saved history was resumed after the harness hit a solid
  tower. This is a complete exact-build route with verified checkpoint,
  not an uninterrupted single run. The original v16 bargain/truth/
  compromise alternative and v17 complete legal and witness migration
  are prior verified routes. Latest v23 direct/skip Arrakis and the
  final desktop/Arrival regression are still queued.
- v23 direct/expedition/Skip Arrakis route **PASS**. `sceneProof` 7 visible
  native segments, 249 camera samples, native dust true, 19.58 ms mean /
  36 ms p95 software at 720×480; separate save and reload verified, zero
  JS errors/external requests/sockets.
- **Real release blocker found** in default desktop launch (v23): physical
  lift landed (native hull z=198), intro ready, but no
  `arrivalLiftStatus` because Xash's server ALERT(at_console) discards
  messages when developer=0. Default UI had disabled console after
  connection. The 1280×720 native browser test correctly timed out waiting
  for measured landing; do not deploy saved v14. Fix the three authored
  server lift/gate diagnostics to WASM stdout, preserving native desktop
  ALERT and all real brush movements, local map restrictions and rewards.
  SDK rebuild succeeded; **v24 differs only in patched server WASM** from
  v23 (apart from the provenance manifest). Desktop direct-default,
  witness, legal/technique native replay initiated on v24. Earlier v23
  both-world content/states were proven; no claim of v24 test success
  before results. Save a new private Site version only after this fix is
  actually verified. v14 remains archived, not live.
- v24 default real desktop test proved the fix: native lift telemetry
  landed 162 units, 23 samples, 18 camera samples, original bootstrap,
  no external requests or errors. It exposed a separate UX issue:
  clicking the top header after a forced cinematic-skip click could be
  intercepted by the native captured canvas. v25 adds explicit fullscreen
  buttons within all pause menus and forces mouse release on scene return;
  desktop test now enters fullscreen from the clearly visible launcher,
  confirms actual first-person movement and exits via pause button.
  v24 full native witness/technique regressions continue; v25 follows
  with targeted default desktop and scene resume checks. No placeholder
  UI success or publishing of untested saved v14.
- v24 full native **witness PASS** after server stdout fix, actual gate
  command, worker phase and travel from 8.48 to -6.4 m, native ration
  ledger/collision, exit/Continue; zero JS errors/external/sockets.
  Move redundant legal re-run to latest v25 rather than older v24.
- v25 manifest source `797fdbff0ad300cefc8b585b7079417760bfa26e`,
  SHA256 `e779a18080c089001e00b13e4281fa975b4244efb1bad3634da703999a269311`,
  324 files, 111320294 bytes, 72 nested hashes. Compared byte-by-byte to
  verified v23: only hive.js (fullscreen/pointer release) and
  hive_arrival_server.wasm (three stdout diagnostics) changed. All maps,
  textures, normal maps, models, world content and other runtime binaries
  byte-identical. New Site source archive prepared without publishing:
  `c275242e28507db82b1a34cc3826e5db2aac1566`, SHA256 tar.gz
  `d3ae8f867b1458662a74bc1527efe9fb3632ab6afb455aa8e6e9aa861d21d436`
  verified all 324 asset hashes in archive. Final v25 desktop default,
  default v2 witness migration, Arrakis skip, and legal/technique browser
  regression run sequentially. No further scope changes; publish only
  when verified, use v13 rollback.
- v25 default migration of a real-format v2 witness save **PASS** with
  developer console disabled: native restored gate, measured landing,
  visible permit, ration decisions and collision, completion/Continue,
  zero errors/external/sockets. The v25 desktop test already entered
  real fullscreen from the launcher and reached first-person ready,
  confirmed native landing; its test harness incorrectly required a
  second capture click even when SDL had already captured the pointer.
  Corrected the harness to accept the actual lock and then test movement,
  close-up, journal and pause-menu fullscreen exit. No game byte change.
- Final exact v25 Site **v15 saved, not yet published**. Site source
  `c275242e28507db82b1a34cc3826e5db2aac1566`, archive manifest compared
  all 324 files, saved archive hash
  `sha256:3b3b69cf06502f4c9ba4ff8dbd156a673c2b2c464849523d728bc1200313fd8a`.
  Existing live v13 remains available; previous v14 deliberately not
  published. Await v25 full Arrakis skip and corrected desktop smoke.

### Private release v15 · 24 Dec 02:29 UTC — developer QA and deployment

**Published** at https://hive-production-lab.notablehawthorn128.chatgpt.site
with owner-only audience (one owner, zero external viewers). Existing
stable older game Site untouched. Deployment returned succeeded and
version 15/source commit `c275242e28507db82b1a34cc3826e5db2aac1566`
was re-read after publication. Archive saved content hash
`sha256:3b3b69cf06502f4c9ba4ff8dbd156a673c2b2c464849523d728bc1200313fd8a`.
Archive has 324 manifest assets, 72 nested hashes, 111320294 asset bytes;
manifest SHA `e779a18080c089001e00b13e4281fa975b4244efb1bad3634da703999a269311`.
Exact game build source `797fdbff0ad300cefc8b585b7079417760bfa26e`.
Prior v13 archive retained for rollback; v14 was intentionally never
published (found a real launch defect during QA).

Final verification:
- v25 **PASS** desktop world selector, actual 1280×720 fullscreen entry
  and exit, original bootstrap, measured native first-person movement
  58.56 units, resident close-up and journal; software WebGL mean 138.77ms,
  p95 250ms at this resolution (not actual GPU benchmark).
- v25 **PASS** default player-facing v2→v4 witness migration: actual
  native lift/gate, permit, ration ledger/collision, completion/Continue.
- v25 **PASS** direct Arrakis route, 6 segments/261 samples, native dust,
  explicit Skip, expedition reserve, independent save, finish/reload, no
  external/JS errors/sockets. v23 complete scene route/independent reset
  verified; all world assets unchanged in v25.
- v25 **PASS** full legal/technique Arrival: actual keyboard movement,
  independent audit puzzle, wrong-answer rejection, earned skill
  training, gate, native ration, completion and Continue. v24 full
  witness pass, plus v25 default witness migration pass.
- v23 genuine native complete alternative Hive path through captured
  checkpoint with later skills/training, visible zone transitions,
  camera/skip and resident ending, finished reload. v16 first native
  path with bargain/truth/compromise; domain tests cover 18 endings.
  All world assets byte-identical v23→v25; only JS fullscreen/pointer
  release and server authored log transport changed.
- All cited native path reports zero JS errors/external requests/sockets.
  97 editor tests, 27 arrival unit tests, 3 rig tests, 11 chapter/
  Arrakis/scene tests, 18 other core tests, lint passed. Private bundle
  manifest and tar archive verified byte-for-byte before deployment.
- First-person screenshots are real WebGL captures, not concept art.

Owner review remains: artistic acceptance of P6, texture and map refinement,
actual 2–4 h / 45–90 min content duration and three human playtests, RTX /
desktop hardware, browser compatibility beyond software Chromium, and
new sound/voice/music (audio generator not available). This is a playable
noncommercial prototype release, not AAA or a final public product.

### Atelier 2.0 · R0 owner feedback and v16 release — 24 Dec 03:09 UTC

Owner approved Studio Review → `ATELIER_2_DESIGN.md` → 67-packages
`ATELIER_2_ROADMAP.md` at 09:59 Nsk. New scope: non-combat desktop-first
social immersive RPG; no engine migration until E1 agreement, no new worlds
before the vertical-slice playtest gate. Production docs in separate commits:
README `5095772f93a0f5b6c261919b5088bcbea666ab18`, audit
`e7693ff3f2bf190f8cb2546dd77d7e78b322d423`, design
`baeea7e4a5e0904f27f8315a86428e48fea3ddbc`, roadmap
`8d0aca044d41bb8be6262db0981e552d868b53a4`.

R0 released owner-only Site **v16** at
https://hive-production-lab.notablehawthorn128.chatgpt.site. Version
`appgprj_6b2bf18d76b08191804c73ad6d0a7788~appgver_2be9f25d59508191acb13e8824743574`;
deployment `appgdep_6b2c8cd21fa48191b5fa259aed7667b5` succeeded at 03:09:20 UTC.
Site commit `df1df6b1ecc428ae98c4bcf845a8d9bc8f7d6759`, exact game source
`297fc86de3dcd20cdf92a6d835c59a480b8ede5e`, 324 files, 112302637 bytes,
72 nested hashes; manifest sha256
`203adb854420d71f912541cb4a3f591932f8a47876a7c3759c3e0d8c0327d9f8`.
All 325 candidate files checked byte-for-byte against the packaged tar
(plus hosting manifest); local archive SHA256
`ccd77d14a248322959a56df1e4b1bfe9317b64d8790bd15911a8fd6eaf3c5ece`,
stored content hash `sha256:d2b600172e33b83caf1da8147314b1004fd6808473bcaee79a83064174070f5f`.
Audience unchanged, one owner and no external visitors. v15 remains saved
for rollback. Do not alter other Site.

- User-facing improvements: original new hide and sand ripples, normal proxy,
  new organic geometry/maw, tighter 12-segment path and native expanded dust,
  remove ordinary HUD during creature scene, lower E prompt, native V / pause
  settings camera with render-side trace and native animated avatar. First
  gallery capture revealed transparent internal mouth winding, then overly
  visible end-caps and mouth obstruction. Iterated v26–v30; real v30 capture
  shows dark recessed maw and visible dust. Remaining art/level/animation
  limitations still require R3/R8; do not present this as AAA/full final art.
- v27 camera native proof: 88.81 units camera displacement, walking 267.47
  units, native actor sequence 1, toggle both ways and pause control; zero JS
  page errors. Loaded in 9853 ms, first scene 10010 ms at software Chromium
  960×600. Baseline local cold 10.734s /31.9MB. No real RTX or live-network
  conclusion; warm and constrained network metrics belong to R5.
- Actual v26 full shade/community native route + complete scene: 9 segments,
  544 camera samples, native dust, software 720×480 p95 51 ms; v27 native
  direct/expedition full route+Skip: 7 visible segments, 228 samples, native
  dust, p95 25 ms; completed save/reload with zero external requests, sockets,
  errors. v30 model/scene update (same native movement, quest, map/runtime
  camera) focused native walk and trace to lookout from previously earned
  route prefix: 12 segments, 516 samples, full scene and dust, zero JS errors,
  external requests or sockets. Native close and crest screenshots inspected.
  This is targeted art proof, not a claim of brand-new v30 full route.
- Processing tests: 97 editor unit, lint, Arrival 27, native motion 4,
  selected Arrival/Hive/Arrakis regression and worm geometry route passed.
  The R1.02 adapter is not in published v16.

R1.01 design contract additionally committed `58b24f6490723feb6a25d6984fae66b627028d53`:
`docs/SHIFT_VII_BEATS.md`, `design/shift-vii-contract.mjs`, 6 authoring tests,
no reachable baseline hardlock, three routes to choice and both endings,
stable legacy IDs. Not a native playable implementation yet.
R1.02 shared native interaction adapter in `120c3df2df031fba50bc02fc3d876d9880f05d1e`.
Unit 16 (including stale/wrong token, duplicate, invalid/blocked), 27 Arrival,
4 motion tests passed. Tithe native regression complete; Arrival native
regression run underway. Separate candidate only, not deployed.


### R1.02: native regression pass · 24.12.2026 10:17 НСК
- `120c3df2df031fba50bc02fc3d876d9880f05d1e`: shared NativeInteraction; Tithe route pass (6 signed actions), Arrival witness standalone pass through native floor/upper archive, lift 162, gate, witness walk, ration, exit and reload. Zero external requests, JS errors and sockets. Retry with bounded real key presses required; no teleport or direct state mutation. Reports `hive-r1-adapter-tithe/report.json`, `hive-r1-adapter-arrival-retry2/report.json`.
- R1.03 candidate BSP separately built and validator passed 2 decks/10 interactions/7 actors; walking test running. R1.04 incident timeline authored with 2 unit tests, still needs visual native acceptance. Production v16 unchanged.


### R1.03: real Shift VII greybox traversal passed · 24.12.2026 10:20 НСК
- `008ff9fca8438b45b41524e5901a765ab43c0520` exact candidate: passed native plaza/clerk/witness/regulation, staircase 0→3→0 m and public archive, public return, engineer/service panel/return, lab closed door blocked hull (y=267.97) then actual E button, ration passage and exit. Zero errors/externals/sockets. Report `hive-r1-greybox-test/report.json`. This is internal geometry proof, no rewards/production release.
- New explicit owner requirement (10:18 НСК): native classic GoldSrc movement, jumps, crouch, known tricks. Added R1.03a scope, independent movement course and native profile (actual input commands, stock SDK physics + cap); browser proof pending. No weapon systems, no synthetic impulses or auto-bhop.

### R1.03a: классическая физика GoldSrc · 24.12.2026 10:23 НСК
- Source `f5cf1f7286d4f2aab957ad92befaba8e91bcdb93`: отдельный native BSP `hive_movement_lab`, bindings и выбор режима движения в паузе (вступает при следующем входе), wheel jump opt-in; release всех native keys на меню/blur. Старые story-маршруты по умолчанию measured (120), classic (400 wishspeed, capped by SDK); Shift slow walk. Не меняются серверные physics cvars.
- Native QA PASS (`hive-r1-movement-test3/report.json`): jump 37.03→80.03 native Z, crouch hull 36→18 и восстановление, standing stops y=-304.03 at low aperture; Ctrl passes to y=-79.88; simultaneous air/crouch samples, lateral airborne displacement, three manually timed hops, alternate C, wheel jump 36.03→79.25; no browser errors, external requests or sockets. Actual input, no JS physics/teleport/auto-bhop. Browser settings and both existing story route regression still part of R1.10; no production release.
- Candidate bundle SHA256 `e897742d9eede4baed78f5849fd90b0dadfd965dcf69f93310b682231dbde364`. Use movement as optional explorative skill in level design; no mandatory speedrun jumps in the main narrative.

### R1.04: native intro visual witness verified · 24.12.2026 10:36 НСК
- Source `f8da9bfbb70be734ff34e557ff2d1f0f55d5823a`. Seven native actors, authored 10.4s scene with actual walking sequence. Full, button Skip, reduced motion all passed real Chromium/Xash with identical final hull (0, -864, 36.03), same initial objective; actual pointer hit on modal skip button, no JS errors, external requests or sockets. Report SHA-256 `8e2b216dfde49d10ecc597b96eda38aae620e2f193e8873bb95e02e443eaa9a6`. First choice native interaction still in QA; R1.04 remains open.
- Recovered the exact stable v16 distribution and verified its manifest, rebuilt the tested pinned VHLT tools and JS glue from source. Added repeatable isolated QA build with previous release verification, separate lab manifest and no modification to Site. The published game remains v16.
- R1.05 preliminary action ledger source `492f441f184d900186d545799adc2c922a968178` (4 replay tests pass), not final native gameplay. Next acceptance: real clerk, then social/technical/public onboarding and reusable object verbs. Final gate must be driven by verified narrative, not lab button.
- R1.04 onboarding source `6e43d5924f822a76db246f25b3cd90a3593cf01b` native test passed: E at spawn rejected; actual walk to registrar then E trace, click temporary order, real walk and separate action for Ivo, public regulation and Rem, each committed to isolated save exactly once. All four in <3 minutes (entire automated test under 2 minutes); no JS errors, externals or sockets. Report SHA-256 `23d933a79da6dc5e257ea276526681aaddba8f46f7cb6416be4c6aa32bba2174`. R1.04 accepted. R1.05 remains underway: add actual item handling and manipulation, don't expose placeholder verbs. The tested onboarding remains greybox QA, not published.

### R1.05/R1.06 — предметный цикл и дело · 24.12.2026 10:44 НСК
- Source R1.05 `e2fc274ffd87b4c63379a01bafdc643f9d8a5180`, R1.06 `d6802aea6ee0c38112f88bac31897c0c55e810a4`, final camera/hull test harness correction `d715cc57fbfbcad8cfab847b640c8a8353ce2f82`. Native browser full three-object test PASS: worker copy (inspect front → flip → stamp → take), registry (inspect → flip → stamp → correction → return), public archive (wrong row rejected then apply matching row → take), actual E native trace and physical upper deck hull Z=144.03. Separate journal opened in game, provenance shown, no direct answer hint; six serialized actions with ordered object proof, zero errors/externals/sockets. Report SHA256 `81f0f14692ea583b3801b6cce542c31fa561587e8027f45ccbf6de4c9dfa83c2`. The first two failures were test steering overshooting staircase lateral bounds; real player moved under deck. Corrected by centering and forward-only actual key input, no teleport, no geometry cheats. R1.05 accepted, R1.06 replay/extra hint acceptance is in progress.
- R1.07 initial pure panel and native authored MDLs generated (3 mode variants, no imported game assets). 3 panel domain tests passed, real in-world visual change and calibrated receipt pending. Owner-private v16 stays live.
- R1.06 accepted: journal contains independent source records, missing facts and evidence reconstruction from accepted replay history; actual native archive wrong row rejected, correct matching proof recorded. Different orders, source independence and optional three-stage hints unit-tested, no answer revealed by default. R1.07 reload test restored four real events and journal (including independent printed counter) from persisted local storage. Hint controls will also run in the full R1.10 regression.
- R1.07 source `80146b50513218ed60dd6f4f105dc68556074a8d`; actual native browser test PASS: walk to Rem, get access, reach panel, wrong config shows native red MDL (engine HIVE_ACTOR_LOADED), corrected B/2 gives green native matched MDL, then separate native E and inspect/take printed receipt. No reward on wrong input. Actual reload restored 4 events, green indicator and journal. Report SHA-256 `559857b8a27ea67cf8afc6ace11ca8927f461a957446396f0b044d80fb86737b`. Screenshot confirmed green display on physical foundation. R1.07 accepted. R1.08 social corroboration, R1.09 decision-driven gate/progression/save migration, and R1.10 full route QA remain. Stable v16 unaffected.
- R1.08 source `2edfbeb0a24c841358fde02a882a8cfc79dc3275`. Native social test PASS: witness refusal before testimony and copy, no event; physically return to Ivo, inspect and take his copy, go back to witness and inspect independent copy, journal corroborates. Four authoritative events, no JS errors/externals/sockets. Report SHA-256 `7eae1aa0540642e1f560f7d13d7f89a42efed58906871debee472889d902bd42`. R1.08 accepted.
- R1.09 source `d19e3071d716540b05d5e1cf3d692aafe99562ce`: distinct story BSP without development button, named native local gate, actual pinned HLSDK 371cdf3 / Emscripten 4.0.23 client and server built successfully, runtime commits decision before requesting gate. Witness full native route PASS: gate physically blocked at y=267.97 before choice; actual native gate acknowledgment and walk through to ration/exit, seven recorded events, Ivo walk reaches admitted state, zero JS errors/externals/sockets. Report SHA-256 `3c55d089670a72227faabfa714a50042fd6c629486de049b0999f979b59f6293`.
- R1.09 progression source `87295ce19e102b61ffd596536d049cf492993d94`: four origins/skills, optional skill-specific object and panel shortcuts, trained skills spend earned XP points, duplicate alternative reward rejected, decision credits and faction outcomes differ, old saves safely retained. 4 progression unit tests pass. Technical legal route + training native test in progress; R1.09 remains open until verified. R1.10 third protocol route and final combined regressions follow.
- R1.09 accepted with technical/legal native ending on source `a000a3643b498094decfb4266f554f512e042669`: chosen mechanic origin, actual diagnostic shortcut and validated independent receipt, legal choice opens native gate, credits 20 and skill point spent in journal; then physical ration and exit, eight durable records including training. Ivo remains waiting versus physically walking/admitted on witness route. Report SHA-256 `0d634ea395e5481a574342785877b4ef252c3445003b560c9ec7bff48a05f9fc`; no errors/externals/sockets. Explicit actual BSP inspection confirms no development button or target bypass. Reproducible internal candidate built including two map variants, movement course, authored panel MDLs and new local client/server.
- R1.10 final unit suite: 33 tests passed (native trace/motion, movement controls, intro, item/evidence, panel, persona, progression, legacy native chapter). Third protocol route, classic movement in story, native camera/pause, final combined regressions running. No production publication.
- R1.10 complete core Shift VII gate: full protocol/legal native route on same final runtime as technical/legal, actual classic mode Space/Ctrl and native V third/first camera, pause, real public archive up/down stairs, physical E, evidence inspected/compared, decision gate/ration/exit. Seven durable actions, no external requests, JS errors or sockets; report SHA256 `e8f420fe4463a59a9e5b494c63aaf44d50f9d05a150ec81519d7c7c597fbb85a`. Previously verified witness and technical ending reports above; wrong attempts and replay/reload covered. Greybox, not final art. R1 core completed. Additional old Arrival/Tithe regression with rebuilt new native SDK sequentially underway, mandatory before production release. Owner-private v16 remains the live rollback-safe build.

### R1 release-regression follow-up / R2.01 start · 24.12.2026 10:59 НСК
- R1.10 verified protocol complete, R1 core gate accepted; legacy Tithe retest exposed missing original-data initialization adapter in the recovered local SDK recipe (the scene rendered but native bootstrap marker was absent). Not a production outage: v16 unchanged. Fixed the reproducible build by requiring `prepare_standalone_server.py`, allowing only the three authored Shift map IDs in addition to previously authorized maps, native stdout marker. SDK rebuilt successfully and marker exact; retest of old Tithe and Arrival in progress. Do not publish until passing regressions.
- R2.01 source `cd02449f1d93618debc7c460766c12b4d00adcec`: 27 physical anchors / 28 authored lanes, public stair/side-gallery and gated path, obstacle sampler and safe blocked-node reroute. 3 offline tests passed. NPC dynamic traversal, local avoidance, reservation/scheduling and actual in-engine route captures remain open. Do not mark R2.01 complete based only on graph unit tests.
- Corrected original-data server legacy Tithe retest PASS with all six actual interactions, same report SHA-256 b477f1381dc7c0e050ed14bf3dc17e4491c64cbbe7bdf121cb142592f8288f9d. Arrival witness retest is active. Fix source 958a6bd4a2c603487bb8aedb2995b80c355e5320. A release still requires final corrected-native regression.
- R2.02 preparatory source 51d5a8c79b84e68fcafa7b14b552bed7c3e7b564: seven finite-state role schedules, real authored navigation lanes, endpoint/edge reservation and local player/actor avoidance, dt cap and conversation freeze. Offline two-minute deterministic simulation moves at least six actors without teleport or closed-gate crossing; five navigation/brain tests passed. Actual native actor presenter integration and in-engine route capture still required; neither R2.01 nor R2.02 has been marked complete.

### R2.01–02 — native NPC observation accepted · 24.12.2026 11:09 НСК
- Legacy Arrival retest on corrected original-data gate adapter PASS, same report SHA-256 1a44db3fc061a54f64bcbafdb6fec51d18be5b099ebecddc8f5783d8c0839a77, real clerk, worker, archive/mechanic, native witness walk, ration/exit, no errors/sockets. Tithe already passed. Stable v16 stays unchanged.
- NPC integration 43403ae2a675b60c5dec7ee511f4e9c0e11dd9a8; memory core 715c9750a4a1adfe3c1f362d0dd7f96d141b5011. Native Opt-in NPC candidate real 120.38 seconds, 217 frames: all seven changed actual engine-submitted pose; 9 states; actor frozen during accepted trace and conversation, direct clerk observation persisted (unseen engineer excluded). Engine probe 1,519 submitted samples; authored obstacle validator found no intersections, no closed-gate crossing, minimum same-deck visual spacing 0.5639m. Actual native screenshot/captures and actual trace, not server NPC hull simulation. Report SHA-256 50d63871a9304292436816b621677773a9399fc8689b694872defcd3f1257115. R2.01/02 accepted. R2.03 native decision/reload and R2.04/05 quick/important dialogue still in QA.
- R2.04 native source e974523ee00cd5fe288afe0de264bfc32e19e72f; R2.05 authored director 402b13823b8d8f3301be3028e18d00a531170ee4. Actual six native quick replies (clerk, worker, queue resident, witness, guard, engineer) in same living district, F/trace, retained pointer lock and no added quest event; worker replies from witnessed conversation. Three authored important actor dialogues (clerk, worker, engineer), engine camera focus at unchanged native player eye, lower-third readable choices; skip focus verified without reward, native movement resumes. No JS errors/external/socket. Report SHA256 135aa02856fd0fa493ea5478ae9ab36948a4da035583441080b8c7e336d2d08c. R2.04/05 accepted. R2.03 full decision observations/reload and R2.06 distinct ration/native world consequence candidates in active QA.
- R2.03/06 native both complete living-district outcomes accepted: witness source runtime 3b4e5888f8a4a2eb4fca63262acb11aa2bba457c; report SHA 264bc496c623885e62b5532fa2597e60d38074b65ec453b4ca00e6c6f2d1df88; legal SHA 55c2a44775a4e88833442b220b351b29473e93f392358727ce1967d21047d55c. Real native E/trace and F response: clerk remembers witness with suspicion +1 and legal with trust +2, distinct residents' witnessed memories, absent engineer/guard never invent decision memory. Actual gate, Ivo admitted versus waiting, native ration indicator MDLs differ, physical receipt and exit, then reload preserves decision projection, exact NPC memories and indicator state. Both no JS errors/external/sockets. R2.03/06 accepted; R2.07 final combined actor perf/regression still underway.
- R2.07 final combined living-district actual browser PASS on R2 consequence candidate: 120.09 seconds, 219 samples, 1,533 engine-submitted NPC poses, all seven moving, nine states. Native focus, F cooldown rejected/retry accepted, quest count unchanged, minimum visual spacing 0.566m, no authored obstacle or closed gate intersections. Software Chromium RAF 3,110 frames / 121.37 s, mean 39.03ms (about 25.6 fps, software renderer only, not desktop GPU benchmark); coarse JS heap 588MB at start/end. No JS errors, external requests or sockets. Report SHA256 7d25c86d2bf73d829b13483694bf4aac0bafdf07aa6c3760e57542ba7feb6329. R2 core accepted.
- R3 art preparation: original generated basalt/steel inputs and art direction 839b100fb789d40f0392055d2ac30b6d31b0d7fe, art BSP/material pipeline 84923efca1b63096a9e3a7e9c26d2cd38769f23b, native hero panel cladding 0ed152d39a9162a3197643d5374b5871a9cede7a. Budget test 14 materials / 27,297,289 bytes incl height inputs; tile seam and normal encoding pass. Art BSP uses 591 VIS portals (detail group; earlier unoptimized structural pass was 5,500 portals), 2,520 faces, 833K BSP, physical story gate no button. Six authored hero models 398–482 tris each, hash/header valid. Native before/after actual 3 shots and routes pending: do not mark R3.01–04 visually accepted until actual captures.

### R3 visual iteration · 24.12.2026 11:33 НСК
- First comparison, native browser: greybox vs art, three matched cameras; plaza native positions [0,-547.47,36.03] vs [0,-547.25,36.03], archive [-438.28,-8.53,144.03] vs [-425.09,-7.78,144.03], service [501.78,105.19,36.03] vs [502.25,113.84,36.03]. Movement/stairs/door traversal pass; no external requests, JS errors or sockets. SHA256 e2a9160f3ba5e21b7bce19f43c5ec3209a57f3ee32ecebb9a59a83bbe78d450f. First art pass did not meet prop readability: some hero cladding was black because the native model lighting anchor was inside shadowed ground-level geometry. Corrected anchor, new physical supports and larger upper signs, baked local lighting, built fresh BSP. Final visual acceptance still pending.
- Source 56d2a83e2439c26c9cee55a4ccbb4c8eaebbab36: seven distinctive author-created avatar presets, 17 bones and 17 sequences (legacy 0–10 retained), additional work/listen/turn/sit/rise/sit-down sequences; original native MDL bake from authorized Atelier editor assets. Seven real IDST v10 models baked, 6.3 MiB total, each below 1 MiB, per-role hashes, triangle/texture stats in art-source/shift-cast-qa-manifest.json. Four rig tests (planted gait/IK/legacy ABI and extended transition endpoints) passed. Native cast visibility, foot contact and actual animation transitions still need inspection.
- Bounded native Shift effects (18 maximum steam/dust sprites, four dynamic lights maximum at any time), opt-in art mode and settings toggle; fresh native client WASM built. Actual FX rendering/toggle test underway. Do not publish internal candidate or claim final visuals.
- First actual R3 cast/FX test PASS, 960×540 native browser: seven hashed art cast MDLs and all six hero props actually loaded natively; work animation sequence submitted (not just a static render), positive native particle draw with ≤18 active, pause checkbox disable/re-enable accepted. Zero browser JS errors, external calls or sockets. SHA256 cd611149d462f18580d5702bf1a53051fed23608eea354799d01871f7842135e. Actual screenshots show registration and plaza; previously black cladding fixed, banners/lighting contrast and stationary gaze further refined in next candidate. Visual polish remains open.
- Added high-detail native default player as eighth original cast model (8 total 7,404,600 bytes, 17 sequences, each <1MiB); native art-only player load and selected editor model preservation. Station headings and bounded art-only rotation, bench sit/rest/rise verified offline; 11 rig/navigation/brain tests pass. Added visible overhead luminaires, wall cloth and restrained physical wall lamps (all above hull or flush) and compiled art BSP 934,348 bytes. Full-resolution native retest (player first/third, cast, FX) in progress; all three route regression still required before closure.
- The 1920×1080 actual native art cast/FX test PASS: seven art NPCs, six hero props and freshly baked default third-person player model loaded; first/third V switch and native render, particles submitted and off/on setting verified, no JS errors, external URLs or sockets. SHA256 9eda5fb3f7e0908dde8e5f9d458d14979d001c400646e82a94887c703be7bf31. Two actual 1080p captures shared with owner 11:37 (registration/plaza), not generated artwork. Native steady station gaze works visually; not AAA visual claim. A remaining third-person movement rendering issue (crouch hull model sinking / idle pose during jump) fixed in source 34db0aa5dd238399bb8bdac69fb2c38ee7b05833 with actual viewheight/onground/vertical-speed-derived pose only in Shift art, SDK built. Native movement visual proof and final three routes running on the final corrected art candidate. No production change.
- R3 native third-person movement follow-up PASS on last client 34db0aa...: actual Control lowered hull, engine submitted crouch sequence 5; Space produced airborne sequence 6/7/8, returned to ground, first/third V and FX on/off still worked, no page errors/network/sockets. SHA256 3c4c90fdc05c7443c08472d55dde21cf06111db69c0979ec617e01828d995cd7. Visual inspection found legacy kneel shape too low; art-only rig revision 6 replaces crouch/seat/rise with planted-ankle sagittal IK, maintains stable legacy sequence ABI and default rig output, test verifies ankles and boot pitch for all 25 frames. Five rig tests PASS. Actual new cast bake/native visual regression required.
- Cloud workspace restarted between cycles; exact base Site revision df1df6b1ecc428ae98c4bcf845a8d9bc8f7d6759 and manifest SHA 203adb854420d71f912541cb4a3f591932f8a47876a7c3759c3e0d8c0327d9f8 recovered and verified (324 files, 72 declared hashes). No production deploy. Earlier final story route sessions were lost before confirmed acceptance; rerun rather than claim success.
- Rebuilt pinned native SDK and original-data lab from exact v16; Studio v6 bake 8 authenticated models, 7,407,928 bytes, 17 sequences each. Native art cast/player movement/FX PASS on recovered build (SHA 995e40da215535c086f7a9317f99c9f446d32fdac21b51fbf6f141de85834f2f). Actual crouch screenshot now shows both planted boots and no body sinking. Remaining visual issue: trouser geometry still assigned too broadly to pelvis; art rig v7 follows leg bones below waistband while legacy unchanged. Six rig tests passed; v7 rebake/native inspection pending. Full restored v6 story routes and living NPC observation in progress; capture and verified proof still needed.
- Recovered v6 art witness route PASS (SHA a8a9ca33f97c0c0a42cffb11f521fadfcdb7ddf09334f5256e754b4bfc19c75e), technical/legal PASS (SHA 0d634ea395e5481a574342785877b4ef252c3445003b560c9ec7bff48a05f9fc), verified native gates and item ledgers; final protocol/living district still running.
- Owner supplied explicit Darktide-like atmosphere references at 11:52. R3.08a added (before final R3 gate) in roadmap/art bible, no franchise asset copying. Reference v1 source: real metal floor plates with authored height, 16 materials 29,433,046 bytes including height inputs (budget <30 MiB), physical pipe collars, sagging cable geometry above hull, wall machine panels and warning bands; baked contrasting spotlights and fill, wider local steam, capped four depth-tested native crossed light shafts via TriangleAPI. BSP compiled 1,405,768 bytes, native client built. Actual reference screenshot/shaft proof and route regression pending. This is not AAA physically correct volumetric rendering, and the older R3 visual screenshot is not a reference gate pass.
- Recovered v6 protocol route PASS (SHA e8f420fe4463a59a9e5b494c63aaf44d50f9d05a150ec81519d7c7c597fbb85a), native classic jump/crouch, V and pause, real stairs and third route through archive. All three full v6 art routes passed. Living district recording launch initially failed because PLAYWRIGHT_BROWSERS_PATH wasn't forwarded to its ffmpeg binary; retry with absolute installed browser cache path, no gameplay failure inferred.
- R4.04 preliminary opt-in presentation=1: title screen, explicit continue/new with local backup before first new durable action, world link, settings, semantic objective and compact immersive HUD; loader measures actual ready time, starts at chosen resolution. One pure objective unit test passed; actual 720/1080/1440 and native startup/new/continue QA pending. Do not publish as final.
- Reference v1 actual 1280×720 native PASS: 16 materials, new industrial floor, pipe/cable silhouettes, contrast and spatial steam visibly rendered, positive HIVE_SHIFT_SHAFTS native submission (bounded four), effects off/on, player V, seven distinct art NPCs and six hero models loaded; zero page errors, external URLs or sockets. SHA256 4e7b0914e387c76fb102b43b182f10ae71d300c158bc8c8da4e58bd6ad2005cb. Screenshot inspection: clearly improved industrial palette, still too symmetrical and sparse versus owner references. Added v2 monumental fan/arch behind registry, service transformer and barred archive fixture, all overhead or wall-integrated, BSP compiled 1,476,356 bytes. Reference visual gate remains open; compare new actual cameras and native routes, do not label AAA.
- Reference v2 actual 1280×720 native PASS with art Rig v7 (8 verified Studio models, 7,407,928 bytes), industrial fan, grates, cable banks and actual cold/warm light, visible steam, positive depth-tested shaft rendering, pause toggle, V and actual crouch/airborne sequences; no external requests/page errors/sockets. Report SHA256 3651475049b82822c39915f7d78cb892c286a5e72112e5a4f0160abfef717d69. V2 is still an early real-engine retro treatment, not the Darktide fidelity target. Full reference 3-area route and living NPC seated animation proof remain open; R4.04/06 onward in preparation.
- R4.04 first title screen QA displayed 720p, 1080p, 1440p primary CTA. Native launch blocked by caught page error "Cannot set properties of null (setting 'textContent')" because legacy controls were outside the panel; corrected mounting explicit new legend in source 2fae62b..., full browser retest pending. UI is not accepted by screenshots alone.
- R4.05 preparatory discovered-area schematic and opt-in evidence hints: only actual visited / accepted-source rooms, own native player position, stairs and upper deck if known, no undiscovered gate/quest markers; map unit pass. R4.06 preparatory four optional contextual scenes (Ivo home, Rem blackout, witness risk, withheld ration policy), available only production presentation, native audited target and separate confirmation; no reward or mandatory evidence/gates, no duplicate; 9 domain/progression/optional tests pass. Native QA pending.
- R3.06 accepted native living district animations on reference v2/art rig v7: 120.64s, 1,456 submitted native poses, all 7 move, 8 submitted sequences [1,12,11,0,13,16,14,15] (walk/listen/work/idle/turn/sit-down/sit/rise), seat screenshot and actual video; authored collision validation no intersections with obstacles or closed gate; min same-deck separation 0.5537m. SHA256 ca7eece3b7257a98f1928bf9c734d8ee14375e18dea953203efae995b989cf57. Raw actual recording 181.76s, 46s silent excerpt SHA256 d4c07ed23ad4de0d3b5b238dfeefbccb0f5151c6d45e397ce528fa4328648e80 delivered to owner 12:08, clip shows seated then leaving bench; no synthesized audio. Actual software renderer while recording mean 88.8 ms, 1,380 RAF frames / 122.54s, coarse heap 624MB unchanged; not desktop GPU performance claim. R3.07 functional native particle/light/shaft and toggle accepted; R3.08a fidelity and final ref route/gallery remain open.
- R4.03 precisely blocked: no Sound tool exposed nor original authorized audio clips in verified release. Playback-only verified local manifest with empty assets means silence (no procedural generation, no network request), mute/categories and captions scaffolding, two contract tests pass. Actual audio generation/mix/voice/footstep test requires Sound plugin or owner-provided assets; no fake success.
- R4.04 corrected actual browser title/start PASS: CTA visible within 1280×720, 1920×1080 and 2560×1440; settings toggle and mechanic selection, keyboard Enter, native startup/skip, HUD and native pause. No JS errors/externals/sockets. Report SHA256 1ef4d514910eb36aebe18fa9a292c1ea49aa7bea77d9d286195d4d16360c6486. Measured 20.184s local software headless ready incl intro skip, not hardware/network result; canvas reported 1280×720 despite selected .6 so dynamic resolution requires E1/R5 verification (no false claim). Existing save continuation/new backup and title final artwork retest pending.
- Original generated title menu illustration shift-title-v1.webp (not gameplay) added to build and scoped title CSS, user told explicitly 12:10. Original material and gameplay screenshots stay separate. E1 comparable native renderer benchmark harness prepared with actual renderer/vendor, FPS/p95 and identical camera FX on/off; actual GPU gate pending.
- Actual 1920×1080 title screen rendered with original menu illustration/background asset, clear native CTA/settings/world link; no page error. This is menu art only (not gameplay). A separate browser QA harness checks continue from prior actual native fixture, cancel/new backup, first new native action, optional story no reward and journal discovered map / opt-in hint. R4.02 witness route initial test found steering around bench/wall needed explicit opening waypoint (previous path directly attempted through existing obstruction), harness corrected for retry. No change to physical collisions or reward graph to make test pass.
- Recovered exact v16 private source and rebuilt latest reference v2 candidate from pinned native SDK, VHLT and eight verified art cast models. Native final reference witness static route PASS (SHA 0db9854e2ebee5be7cd4060328b795df38b9ff6eb18e17073259d86f0e18f1ee), no physical bypass. Legal/protocol and cinematic/presentation tests sequential in progress. Durable private QA snapshot archived separately for recovery, not a release (tar.gz SHA256 4697a3555b8a2d1e400779217af0b5e908c6cf778d1a5f2d336faa9ce5ec23e5).
- R5.01/02 prep: 3 isolated save slots with legacy slot 1 preserved, strict replay import/export, no overwrite/rollback without confirmation, manual checkpoint; 3 slot unit tests. Shared validated action/native movement bindings across native worlds, no synthetic movement, conflicts rejected, standard keys unchanged, subtitle size/contrast settings; 4 binding/native movement unit tests. Actual rebind, slot menu and continuation QA pending.
- R5.03 prep: full build inventory, opt-in same-origin SHA-256 explicit loader bytes with versioned cache key and one bounded reload, no unverified external fetches; native Emscripten dynamic linker remains separate. Context-loss recovery UI preserves stored save; two gate tests pass. Browser cold/warm/network shaping and native context tests remain pending; simulated event not hardware GPU reset.
- Final ref v2 static technical/legal and protocol routes PASS on restored latest authored world: SHA256 0d634ea395e5481a574342785877b4ef252c3445003b560c9ec7bff48a05f9fc and e8f420fe4463a59a9e5b494c63aaf44d50f9d05a150ec81519d7c7c597fbb85a, plus witness 0db9854e2ebee5be7cd4060328b795df38b9ff6eb18e17073259d86f0e18f1ee. All three actual native routes, doors, items, archive stairs, classic movement/third-person pause and exits; no network/errors. Final matched camera gallery and atmospheric fidelity E1 open.
- E1.03 isolated comparison source initiated because measured reference v2 visuals still far from owner Darktide atmosphere goal. Pinned Babylon.js 8.34.0 local, exporter consumed identical verified authored BSP 16,757 triangles and seven actual Studio models 56,919 actor triangles plus six native props, same texture pixels/normal maps, authored lamps and brain. Actual comparator uses CPU single-bone Studio pose reconstruction, PBR/dynamic shadows/SSAO/haze at fixed native camera, E only inspection and no campaign reward/migration. Export verified successfully; actual browser capture/benchmark pending. Declare implementation differences (CPU skinning etc.) and software renderer limits. No new external protected assets.
- R4.02 witness cinematic route PASS 7143d39746879f98a9e15fe8ea6c06924482efc21158f68c5b6b551fa941778d: real actor dialogue and committed witness outcome, full decision and ration scenes, native player hull exactly unchanged before/after both, 5/6 events respective scenes (no extra reward), reload with same ledger; zero JS errors/external requests/sockets. Legal branch skip still in progress. Inspected actual screenshots, refined subtitle box/hide non-cinematic HUD in separate source for retest.
- Added independent R6 playtest/technical acceptance protocol; actual tester access/consent and real desktop GPU/audio are required, not achieved by automated runs.
- R4.04/05 native presentation acceptance PASS (SHA 4084f84e5952935a60bbf2a74c041763e35e3dc885ca977a38d2063b53040f4e): continued exact prior actual native completed save, New cancel preserved ledger, backup before new game, first native audited action replaced active save, optional Ivo story committed without XP/credits/facts, discovered-area map and opt-in hint visible, zero JS errors/external calls/sockets. Auto-resume skip and four parallel verified cast downloads added after proof; new candidate retest required. Second distinct optional story harness prepared (public policy after actual regulation read); prior single optional test remains genuine, don't overclaim two.
- R4.02 legal cinema first retry failed on straight-line steering into right bench hull, corrected test approach explicit z=9.4 opening before moving across; no content/physical collision bypass. Legal retry and R5 native slots/rebind/resource gate now queued. E1 actual same-source alternative/native benchmark also queued.
- E1 alternative first browser launch on explicit SwiftShader loaded all seven actors at identical native eye but both actual screenshots were black after SSAO/glow pipeline. It is an INVALID visual comparison, not an accepted benchmark; measured FPS cannot establish a graphics result. Made postprocess experimental opt-in and added actual framebuffer luminance/variation guard, console capture, active-mesh diagnostics, rerun required. Native comparator runs separately on the same viewport.
- E1 native high-effects sample actually rendered at 1280×720 same near-reference native eye [0,-534.97,36.03] (software, 20.14s, mean 201.5ms, p95 366.7ms, 624MB coarse heap). Pair incomplete: low-effects harness selected the newly added Reset keys button instead of actual Close; corrected exact accessible control selection. No hardware GPU or accepted A/B ratio claim. Alternative black-frame comparison separately invalid; retry without default SSAO/glow, then inspect actual capture.
- R5.04 native long-session harness prepared for 1800s (Chrome/Edge/Firefox and physical desktop access still required), optional 720/1440 resize, tab and fullscreen actual states, pause/reload durable save, renderer label; no long-session result yet. R4 reduced-motion native scenario harness prepared; legal decision Skip pending actual pass.
- R5.01/02 actual native browser QA PASS 05ca001d841755db9fc06f6d4bdc801143f5b793d950d7b7a4c01957b0155608: changed forward W→T (old physical input no movement), interact E→G (actual native trace), first native audited action written only to slot 2, manual checkpoint, exported exact saved JSON, imported slot 3 after explicit confirmation. Integrated integrity gate verified 49 explicit resource requests/37,296,891 bytes, zero retries/page errors/external requests. Actual rollback using previous completed native fixture added to next test; unit rollback already verified. 
- Legal living cinema second run progressed through correct right opening and panel but exposed actual registrar/customer schedule accessibility: clerk waiting closely beside worker in plaza, target selection ambiguous. Added evidence-ready return-to-desk priority, safe same-floor reserved-edge reversal preserving physical position and separation, deterministic test (5 NPC unit tests pass). Actual legal branch retry required, no actor teleport or bypass. Witness full cinematic remains verified.
- R5.03 actual local software cold/warm PASS on opt-in full resource inventory: SHA256 9b872e7a4f4ee58c9eaf672a6ec9527de50ba0c80fa05cd583930dd948a18acb. Cold load 15.220s / 46,979,201 B resource transfer; warm 14.587s / 300 B transferred, 49 explicit SHA-verified loads / 37,296,891 decoded bytes / zero retries each, no unrelated Arrakis requests, no JS/external errors. Simulated webglcontextlost event showed retry UI, previous stored save unchanged. Warm network cache works but native startup CPU/render remains dominant; <5s warm target not met, 50/10 Mbps and physical GPU pending.

- E1.01/E1.03 paired actual 1280×720 SwiftShader runs, isolated sequential tests, identical nominal near-eye reference coordinates, same authored geometry/materials and seven actual animated Studio models. Native High mean 188.15 ms / p95 350 ms, Low 136.59 / 216.70 ms, browser process heap reading 624 MB; Babylon experimental High 297.00 / 350.10 ms, Low 249.37 / 333.30 ms, JS heap reading 47.4 MB (not a comparable total memory figure), warm in-memory export load 1.375s (not comparable to full native startup). Both screenshots verified nonblack, zero external/errors. Native report SHA256 42372a3dc3839989790486a99d3957ed1cfee8bb637f3075b55c3aac71b40d7e; alternative c6eee41e73f83b969e18662a5a8bed37f1f1db29df368761a8f90af21d88899d. Alternative authored fog/spotlights read more moody but image too dark, with simplified light baking and CPU skinning; native is brighter/readable, still flat and insufficiently layered relative to owner Darktide reference. No alternative performance win here; do not infer physical GPU performance or migration ROI from software rendering. Preserve native path; E1.02 physical RTX-class hardware, final 3-zone matched visual review and owner acceptance remain outstanding.

- R4.02 final legal branch actual native pass after evidence-ready desk priority fix: chosen legal ending, cinematic Skip, completed ration transition, exact before/after native poses identical for both, 5/6 events before scene playback and no synthesized actions/rewards, 7 audited final actions including exit and restored consequence. Report SHA256 bcab8ebf52144ad7a9e6945f113898acd63fe4ff7fe0a5555dca7213feb7a9d0. No JS errors/external/sockets. Together with previous full witness/cinematic proof, both authored branches and skip now verified; reduced-motion actual scene test pending before closure. Audio still unavailable.

- R4.04–06 final presentation actual native pass, report SHA256 351e4402f718cf072d1d4286988337ebd3cfdef951ac75d3e9845ba63e818010: Continue from an actual prior completed save with no repeated intro, New backup and first audited new character action, two independently discovered optional stories (Ivo and public regulation) without XP/reward or mandatory route locking, journal discovered map and hints. Zero errors/external/sockets. R4.04–06 functional gates met; independent human UX and narrative acceptance still R6.

- R4.02 native reduced-motion final PASS b590fc9cd50bd562b55a6bbb6fcfa346bf2951637ea0dbe7f10203fff83f1fca: legal and ration reduced mode, no cinematic overlay, exact story ledger during reduced transition, post-reload consequence retained, no errors/external/sockets. R4.01 narrative scene table and live dialogue/three native factual routes verified functionally; R4.02 complete for implemented silent scene director. R4.07 two actual full native endings and transition QA done, sound and full release gates remain open. 

- R5.03 bounded lossless material pack candidate: 34 verified original runtime TGA files 26,740,184 B -> deterministic compressed ZIP 9,191,046 B (65.6% transport reduction for these files, not total startup), SHA256 695b5d83876f4f33fab42fb22d398b3b23de6b5c5fa1840534b5ee9c11a0c80d. Full inventory transport SHA + exact per-entry SHA/size, 34 allowlisted original names, bounded decode, no visual degradation. Five unit tests pass; parallel bootstrap/hero loads, phase timings and opt-in pack=1 browser test. Actual 50/10/local performance acceptance pending.

- R3.08a reference v3 isolated BSP candidate compiled from unchanged verified 16 materials (VHLT 8,656 faces, no leak/compiler error; BSP SHA256 13fe1c3eebb53f89cf0610c0fbfc022aa0f93f54ff46c3854ab346ff2584cf2c). Real overhead gantry, asymmetric wall reveals, nested arch and lower fill/two practical light pools; preserved geometry lanes planned, not yet actual pass. New gallery harness optionally compares previous native art vs current using separate same-origin local QA servers and matched native camera positions at all three zones. Native revalidation required; no release or reference acceptance claim.

- R5.02 actual native final save rollback PASS SHA256 5e4f37c5cfb10052891ade636deb9a4b68cb31c5b625cff95266369ad88dc133: repeated native rebind/old key disabled, slot2 isolation/manual checkpoint/export/import; import actual previously completed-route witness fixture, rollback restores prior slot2 history and native UI. 49 verified assets/37,296,891 bytes, zero retries/errors/external. R5.02 functional accepted, R5.01 cross-world hardware/accessibility pending.

- R5.03 unpacked native baseline CDP-shaped actual browser runs: 50Mbps/35ms cold 24.316s / 46,980,431 B transfer, warm 15.229s / 300 B; 10Mbps/60ms cold 56.054s / 46,980,431 B, warm 15.190s / 300 B. Both 49 verified assets / 37,296,891 B each, no retries, no unrelated Arrakis fetch, simulated recovery UI and prior save preserved. Report SHA256 9d5a0c6c71f91122b8ef3b26001f56f1881919239323993c4722c42f63f06c19 and e6b480c13b31b60013ba0a3ba8b92c8d3f135b28f54721543a4aee42996fc994. Targets not met; compare identical texture pack and phase timings next. Software renderer, not hardware.

- R3.08a V3b prior to final native tests: observed v2 archive actual camera was mostly blank behind illuminated desk; replaced backdrop with physical record bays beyond protective rail, individual varied case relief, warm/green practical cues, service bulkhead manifold and three actual geometric valve bodies. Compiled VHLT 10,379 faces, final BSP 2,051,460 B SHA256 1da296f475d7083902af5025832523872bd1b1b4c79ebe50fce22334aa03ff86. V3 candidate remains internal, awaiting actual matched gallery and route checks. No new asset or shader claims.

- Earlier greybox→ref-v2 matched gallery attempt captured three baseline, ref-v2 plaza/archive at 1920×1080 viewport, .85 scale. Operator deliberately stopped prolonged upper-deck backtracking in software renderer before third art frame, so no gallery pass claimed. Final V3b vs V2 harness now captures service first/upper archive last with matched actual native poses and yaw; route regressions remain independent.

- R5.03 V3b packed actual 50/10Mbps report SHA256 e5f015809c51865348e2fe85b211082a4350610f2394ee2db48653933fb671d4 / 6439ffbe1b384d74a17f04386f23d8d8d6ce4a3f7c852a58fe15e6f5a24736bb. Cold transfer 29,999,819B vs unpacked V2 46.98MB; 16 SHA-verified fetches, all 34 decoded originals reverified, 0 retries, no errors. Cold 26.902/45.845s, warm 25.131/30.271s and 9,191,946B retransfer (large ZIP not warm cached); phase timings show native main→map 6–8s, cast/intro 6–10s, runtime another 9s in this software environment. V3b geometry differs from V2, so not direct CPU benchmark. Keep opt-in, split pack and improve startup; target not met.
- Owner 13:05 rejected cast, walking, light, FX, atmosphere; 13:09 explicitly asks to use existing mature Internet solutions. R3.05–08 artistic gate REOPENED; native functional proofs survive only as QA. Native V3b art candidate from before feedback is not accepted. Prioritize licensed ready rig/animation/asset tools, verified weighted Studio support in WASM, and original industrial-gothic art direction. No scaled R7 production until accepted slice.

- R3 asset pipeline concrete progress after owner feedback: pulled verified historical CC0 UAL Standard glTF (mirror commit e24c23cf2a1323488a3faa226ea7ea21f644b73e; official pack license confirmed), imported via existing Blender 4.3.2 glTF importer. 53 actual bones, twelve noncombat professional library clips read/evaluated, 9 joint samples each, source report SHA256 de36878e18a251bc0962664ed03fa2a9b371c2671112b44f7d72441c6e281da2. New source snapshot exports anatomically correct MakeHuman marker metadata from original pinned CC0 rig instead of guessing from costume bounds for the future standard retarget tool. Current v7 MDL encoder/animation unchanged; no gameplay or weighted WASM success claimed. Pure importer proof and asset provenance documented.

- R3 follow-up: exact pinned package 1.2.2+commit.7c58854 source engine/studio.h and ref/gl/gl_studio.c confirmed weighted Studio support code, four weights, pose-to-bone and weighted normals. Created small isolated worker format probe from original test cast, 172 two-bone vertices, SHA 6e82e3179b4fe5bfc2da1cd5b17dcc26044f6ccdf14b37ecb663a9b5c0d26e45; native browser proof pending. Not new rig or shipped art. V3b matched gallery stopped by operator after baseline three + V3b plaza capture to prioritize owner-requested standard assets/weighted investigation. V3b visually somewhat denser but still clearly far below owner reference; no acceptance claim. No v7 art further scale.

- R3 exact pinned weighted format actual native compatibility PASS SHA256 8c68e44e2040625f43e9e13ffd5444a515d4c94a5bba1c1dc7db92974b39c12e (49 worker submissions, visible native screenshot, no JS/external errors). Still original v7 animation and test-only weights, not quality improvement acceptance. Official Poly Haven metal_plate CC0 1K diffuse/normal GL/roughness/metal/AO retrieved and API MD5 + bytes verified; SHA manifest committed, integration pending. User informed at 13:15. R3 remains rework.

### R3.08a — inhabited reconstruction and distinct weighted residents (24 Dec 14:35)
- Seven actual original appearances were re-captured after author-palette fallback repair. Every resident has its own 53-bone weighted Studio model, 17 engine sequences, actual UAL noncombat motion and the recorded CMU 69_17 stationary turn. Measured grounded walking strides differ by role (1.298–1.496 m/cycle). Exact compiled counts and hashes: `mmo/xash/art-pipeline/weighted-cast.proof.json`. All seven files were fetched and verified by the runtime; native materials and reconstruction smoke test passed; individual close-up and final visual gate remain open.
- Real native geometry added to the isolated reconstruction map: asymmetrical intake booths, duty/queue dividers, cargo inspection alcove, lockers, distribution cages, physically mounted oath and heraldry. Retained validated central circulation. Proper thin plinths and native CLIP hulls now expose actual existing cargo/generator geometry rather than drawing a fake opaque foundation through it. Rebuild completed without leak. No stable release change.
- Real Studio sequence timing now comes from validated binary headers for weighted actors, rather than one generic 2-second cadence. Native turn remains recorded and foot-contact stride-driven. Sit/rise uses the actual source durations; engineer inspection uses the actual kneeling source clip.
- Two CC0 UAL2 role variants baked with the pinned retargeter (guard idle and resident listening folds). Worker and resident original cloth atlas receives original project insignia and role-specific serial front/back; actual native proof and clipping check pending. The base seven-role artifact is separately retained.
- Actual 1280x720 screenshots sent to the owner at 14:28 (registration and plaza, native build at 14:26), not concept art. New environment quality still below the supplied visual targets: scale and density, cinematic lighting contrast, believable garment detail and polished UI remain acceptance issues. This is not R3 closure, an AAA claim or a deploy.
- 14:42: original source-verified CC0 Gothic statue, weathered steel cart and drum (three actual models, nine physical placements) now enrich the reconstruction variant, source receipts in `polyhaven-industrial-props.provenance.json`. Thin plinths and exact clip hulls replace decorative intersections; original cargo remains in the base reconstruction. Native material/prop/FX test PASS (real BSP and actual WASM framebuffer). See `industrial-native.proof.json`; scene remains too uniform and boxy relative to owner target, art gate still open.
- 14:39: guard 22 source-connected parts: articulated boots retain weights, rigid plates follow actual anatomical anchors; 263 occluded undersuit faces removed, 8mm armor shell clearance. Native real fixture screenshots prove the guard load and actual folded-arms pose. Visual clipping remains visible around knees, polish and motion witness not accepted. All-seven actual renderer evidence (slots 0..6, 0/1/11/13 sequences) came from an interrupted ending test which failed on intro-skip DOM race, NOT from passing the full route. Intro interaction now races natural completion with the exact intro button; full current reconstructed witness/legal routes must still pass.
