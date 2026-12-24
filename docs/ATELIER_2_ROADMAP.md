# Atelier 2.0 — производственный роадмап

**Утверждённое направление:** одиночная desktop-first social immersive RPG без боёвки; приватная браузерная версия. [Studio review — 28 findings](HIVE_STUDIO_REVIEW.md) → [Production design](ATELIER_2_DESIGN.md) → этот исполнимый план. Git: `feature/hive-production`. Последний стабильный релиз: v16 (24.12.2026 10:09 НСК), v15 сохранена для отката. План не является декларацией выполненных этапов.

## Цель качества

Дотянуть до цельной нишевой indie/AA-light RPG, в которой сильны собственная атмосфера, исследования, предметные задачи, живые персонажи и последствия. Цель субъективного оценки: 7–8/10 по цельности, не гарантия рыночного рейтинга и не AAA по фондам, размеру карт или фотореализму. Приёмку строить на фактическом интерфейсе, видео/кадрах, замерах и независимых плейтестах, а не на количестве кода. Не увеличивать обещанные длительности или оценки без замеров.

## Как исполнять

- **Статусы:** `[ ]` backlog, `[~]` в работе, `[x]` завершено с доказательством, `[!]` явно заблокировано. Процент готовности считать только по закрытым критериям; критический blocker запрещает переход к release gate.
- **Один work package = один осмысленный коммит или небольшая серия коммитов.** По схеме `R1.03: ...`. Build artifacts не класть в Git; только исходники, малые исходные оригинальные ассеты, тесты, manifest, docs. Публикация только owner-private. Не force-push и не изменять исходную ветку редактора. Перед пушем сверить remote parent, при конфликте сохранить чужие изменения.
- В начале каждого пакета зафиксировать исходный screenshot/метрику/route. После работы фиксировать tests + реальные кадры; записывать результат и невыясненные ограничения в журнал. Не делать один огромный «все изменения» коммит.
- **Порядок:** R0 → R1 → R2 → R3 → R4 → E1/R5 → R6 → R7 → R8 → R9. Можно параллелить независимые asset production/документацию и QA, но **утверждённая последовательность gates** не меняется. Во время игровых тестов сохранять точную сборку и не подменять runtime на лету. Не размножать новые карты до успешной приёмки R6.
- Оценки трудоёмкости **S/M/L** — относительный размер (малый/средний/сложный), не календарная гарантия. Выпуски после R0, R4/R5/R6, R7/R8 и R9. Основной цикл — делать, проверять, исправлять, публиковать стабильный результат. Оценка владельца по желанию после значимого gate, не требуется согласовывать каждую строку.

## Сводка релизных ворот

| Gate | Результат игроку | Обязательная проверка |
|---|---|---|
| R0 | Исправление первого впечатления и обратной связи v15 | Камера V, нормальный старт, новая модель/пыль, читаемость HUD, рабочий маршрут, rollback. |
| R1 | Новый серый playable blockout «Смена VII» | 3 маршрута, 3 предметных типа взаимодействий, первый выбор и полный проход без визуальной полировки. |
| R2 | Реактивный район | 6 NPC с состояниями; два решения дают различные действия и отношения. Сохранение и восстановление. |
| R3 | Цельность уровня | Арт, монтаж, анимация, свет, FX; реальный 1080p сравнительный capture без концепт-артов. |
| R4 | Полноценный вертикальный срез | Narrative/audio/UX, полные ветки, внимание и понятный onboarding. |
| E1/R5 | Технический выбор и browser product | Реальный ПК/GPU и профили сети, измеренная стабильность, slot/save/input, обсуждение миграции если требуется. |
| R6 | Независимая игровая приёмка | Человеческий тест, не разработчик-бот, фиксация наблюдений, исправление критических дефектов. |
| R7 | Расширение Улья | Десятина/Вокс/Совет/Эпилог не повторяют механику Прибытия; прохождение и последствия. |
| R8 | Расширение Арракиса | Два настоящих маршрута, вода/тень/наблюдение/экспедиционный выбор, настоящее событие червя. |
| R9 | Финальный релиз | Две истории, долгий сеанс, доступность, документация, rights/audience, тесты и приватное развёртывание. |

## R0 — обратная связь v15 и незамедлительные исправления

Текущая задача, параллельно планированию. Не выдавать R0 за «Atelier 2.0 готова».

| ID | Размер | Работа | Критерий выхода | Статус |
|---|---|---|---|---|
| R0.01 | S | README переориентировать на игру; старая документация редактора отдельно | Ссылка, назначение, режим, управление, архитектура, воспроизводимые команды; commit `5095772f93a0f5b6c261919b5088bcbea666ab18`. | [x] |
| R0.02 | M | Native камера V, опция в паузе, возврат и сохранение | Реальный displaced view, native collision и actor animation; нормальный вид после V, сцены не сломаны. v27 native 88,81 units, 267,47 units движения, локальная анимация, обе камеры и pause. | [x] |
| R0.03 | M | Загрузчик 4 этапа с фактическими достигнутыми фазами и transfer, ограниченный параллелизм | Не скрывать экран до готовности, понятная ошибка/retry, измерить cold/warm. Cold 10,0 с до сцены против 10,7 с baseline; warm/network/GPU профиль перенесён в обязательный R5, не измерен. | [x] |
| R0.04 | M | HUD: E ниже линии взгляда, камера подсказана, единая опция в настройках | Не заслоняет лицо/инструмент, v27 реальный capture 960×600, клавиатура V и pause; прочие размеры R4/R5. | [x] |
| R0.05 | L | Шай-Хулуд: original mesh, UV atlas, ребристая кожа, трёхлепестковая геометрия, зубы, путь, нативный песчаный FX | Не прозрачная пасть/сквозные faces, чтение масштаба, dust visible в реальном кадре; обе развязки, scene Skip. v30: 12 сегментов, 516 samples, dark maw и native dust реально видны; последующая художественная доводка R8. | [x] |
| R0.06 | M | Реальные материалы пустыни, нормали, свет/небо, катсцена без лишнего HUD | v26/v27 два фактических маршрута и v30 focused art actor/trace; новые материалы и cinematic HUD; художественное качество R8. | [x] |
| R0.07 | M | Release candidate, manifest, тест обеих веток, повторяемая сборка, приватный deploy | v16 deployed `appgdep_6b2c8cd21fa48191b5fa259aed7667b5`, source manifest verified, rollback v15 сохранён. | [x] |

## R1 — playable greybox «Смена VII»

Зависит от сохранённой baseline v15 и R0 release. Цель: дизайн, который играется даже без новых текстур. Параллельно могут делаться original asset sources, но в greybox не засчитывать визуальную отделку.

| ID | Размер | Работа | Предшественники | Acceptance |
|---|---|---|---|---|
| R1.01 | S | Формализовать gameplay pillars, карту событий, 3 подхода, реестр действия/факта/решения и IDs миграции | Design | [x] `SHIFT_VII_BEATS.md`, 6 проверок, полный baseline graph, stable IDs, два исхода. Не native gameplay. |
| R1.02 | M | EngineAdapter над существующим native trace/pose/collision, протокол подтверждения действий | 1.01 | [x] NativeInteraction: одно подтверждение, invalid/duplicate/stale fail. Unit 16/27/4; native Arrival witness и Титхе полностью пройдены. |
| R1.03 | L | Новый blockout Atrium: вход, общая площадь, боковая сервисная галерея, архивный этаж/ремзона, очередь, ворота, окно пайка | 1.01 | [x] Shift VII lab: 15 native waypoints, две разные боковые галереи, лестница 0→3→0 м, тестовая E дверь физически закрыта/открыта, склад/выход. Не финальный art/gameplay. |
| R1.03a | M | **По запросу Ярослава:** классический нативный movement GoldSrc: jump, crouch, duck-jump, air-strafe, timed bhop; Shift медленная ходьба, optional wheel jump | 1.02/1.03 | [x] Native lab: прыжок, Ctrl/C crouch, hull проходит низкий проход, duck-jump, air-strafe, 3 timed hops, wheel jump. Нативный лимит SDK, без JS физики. Полная регрессия story-карт и проверка настроек по R1.10. |
| R1.04 | M | Переосмыслить начало: видимое происшествие у регистратора, Иво и личная ставка героя; короткий onboarding | 1.01/1.03 | [x] Native: 10.4 с происшествие, Skip/reduced одинаковый hull/цель, затем физический E наряд и три доступных направления (Иво, регламент, Рем); полный onboarding в реальном браузере. Финальные решения и предметные действия R1.05–09. |
| R1.05 | L | Object interaction system: inspect, manipulate, take/return/application; reusable object verbs и authored anchors | 1.02/1.03 | [x] Native: три предметных сессии, E trace, осмотр/переворот/сверка/взять/вернуть, неверное поле не выдаёт факт, proof в save. |
| R1.06 | L | Evidence graph и дело: физический наряд, независимый журнал, визуальный осмотр штампа; сопоставление фактов | 1.05 | [x] Native journal and archive: incorrect row rejected, evidence persisted/reloaded; independent provenance and different order/replay tests, optional 3-step hints unit-tested. |
| R1.07 | L | Предметное устройство: панель узла, ручки/отметки/обратная связь, калибровка | 1.05 | [x] Native panel A/B/C + ×1–4; wrong state red model, retry B/2 matched green model, physical print proof, reload restores matched state and journal. |
| R1.08 | M | Социальная альтернатива: свидетель, разговор, передача копии, проверяемые условия, протокольный путь | 1.06 | [x] Native: witness refuses before Ivo/copy, no reward; return with inspected worker copy, independent witness copy, journal corroborates. Baseline without speciality. |
| R1.09 | L | Пересобрать progression редьюсера, четыре навыка, стоимость действий, награды и fail-forward | 1.06/1.07/1.08 | [x] Native witness and technical/legal endings: decision drives physical gate, distinct Ivo outcome; technical origin shortcut, trained skill and 8 durable events. Four origins/unique shortcuts, XP costs/duplicate reward and legacy-save preservation unit-tested. Third protocol full route R1.10. |
| R1.10 | M | Геймплейное QA и playtime инструментальный таймлайн | 1.02–1.09 | [x] Три полных native маршрута (social/witness, technical/legal, public/legal), обе развязки, wrong answer/reload, native classic jump/crouch и V/pause. Нативные gate/hull, no teleport. Legacy recheck отдельно до release. |

## R2 — world simulation, NPC и социальная реактивность

| ID | Размер | Работа | Предшественники | Acceptance |
|---|---|---|---|---|
| R2.01 | M | Авторская навигация: nodes/edges, anchors станций, safe waits, блокировки и локальный avoidance | R1.03 | [x] Native render probe: 1 519 submitted actor poses, 7 actors, no authored obstacle/closed-gate crossing, min separation 0.56m. Offline lane/avoidance tests + screenshots. Client-rendered NPC, not server hull simulation. |
| R2.02 | L | NPC brain: расписание, finite state, выбор допустимого действия, остановка, работа, разговор, возвращение | 2.01 | [x] 7 ролей / 120.38 s native observation, 217 frames, all seven moved, 9 states including work/inspect/guard/wait-safe, conversation freeze/resume. No external/JS/socket errors. |
| R2.03 | L | ActorMemory и SocialState: кто видел, доверие/подозрение, faction standing, invalid event prevention | 2.02/R1.09 | [x] Native legal vs witness: clerk remembers directly with trust vs suspicion, unwitnessed actors do not remember; stored observations/reactions replay exactly after reload. |
| R2.04 | M | Quick interaction: привет/вопрос/ответ на поступок без модального экрана, обычный NPC продолжает дело | 2.02/2.03 | [x] Six native F replies (clerk/worker/queue resident/witness/guard/engineer), pointer lock retained, zero progression on quick talk. Seven roles, witnessed choice/cooldown/retry unit tests. |
| R2.05 | L | NPC dialogue director для важных сцен: camera focus и взгляд/turn, компактные choices, история фактов | 2.03/2.04 | [x] Three native authored role conversations, eye anchor unchanged, skip focus without choosing reward, actor freeze, readable lower choices, reduced-motion/Esc support. Native captures; final art R3. |
| R2.06 | L | World consequence projections: Иво получает/не получает паёк; очередь/guard реагируют; ворота/объекты/следующая услуга | 2.03/R1.09 | [x] Native both outcomes gate + Ivo waiting/admitted, distinct actual ration indicator MDL “ИВО — УДЕРЖАН” / “ДВА ПАЙКА”, journal/player outcomes, reload retained. Two full actual routes and captures. |
| R2.07 | M | Native actor perf/regression: 6–8 активных и дальние NPC, state transition, bounded memory | 2.01–2.06 | [x] 120.09 s native final district, 7 actors / 9 states / 1,533 submitted samples, F retry no extra reward, min separation 0.566m; bounded heap coarse sample unchanged. Software headless ~39ms avg, no hardware GPU claim; actual GPU R5. |

## R3 — арт, анимация, карта и свет Улья

| ID | Размер | Работа | Предшественники | Acceptance |
|---|---|---|---|---|
| R3.01 | M | Art bible, moodboard, цвет/материал/силуэт, масштаб, три hero кадра на основе реального blockout | R1.03 | Согласованный production direction; не концепт вместо реального кадра. Список материалов, props, LOD, бюджеты по категориям. |
| R3.02 | L | Level dressing и архитектурная геометрия: опоры, арки, знаки, каналы, лестницы, очереди, реквизит и пространственные ориентиры | 3.01/R1.03 | 3 локально узнаваемые зоны, читаемая вертикаль; native movement regression, clutter не блокирует путь. |
| R3.03 | L | Material pipeline: крупное/среднее/микро; tile/trim/decal, стены/камень/металл, controlled variation, normal/lighting | 3.01 | Реальные before/after кадры рядом/вдали, непрерывные UV, не фальшивые normal/PBR claims, inventory/texture budget. |
| R3.04 | L | 3 hero props: регистрация, узел Рема и распределение; readable labels, состояние и физическая сцена | 3.02/R1.05 | Реальная модель каждого интерактивного объекта и изменение состояния, визуальная разница на E, нормальное освещение. |
| R3.05 | L | Cast pass: 6–8 различимых лиц/силуэтов, одежда под роль; player avatar и native export | 3.01/R2.02 | [rework — owner rejected] 1080p close-ups and role-specific silhouettes; use licensed production base meshes/rig and real costume layers, not generic wardrobe; native model hash/budget only functional gate. |
| R3.06 | L | Animation library: idle, walk, turn, work, listen, hand gesture, sit/rise; native blend и foot placement | 3.05/R2.02 | [rework — owner rejected] Earlier native pose submission functional only. Adopt existing professionally authored locomotion/idle/interaction clips (CC0/compatible license), retarget to anatomically correct weighted rig; native visual foot contacts, knees/elbows, transitions, no limp/slide at near eye. Verify extended Studio support in pinned WASM. |
| R3.07 | L | Lighting & FX: зоны свет/тень, локальные акценты, пар, пыль, сигнал, depth/haze, Low/High | 3.02–3.04 | [rework — owner rejected] Earlier bounded steam and four shafts prove functionality only, not quality. Actual art-directed light/shadows/contrast, volumetric or honest renderer-supported equivalent; established texture/lighting pipeline, visual reference gate. |
| R3.08a | L | Reference atmosphere pass: индустриальный собор, металл под ногами, кабели/трубы сверху, контрастные световые акценты, spatial haze и лучи | 3.01–3.07 | Владелец отклонил прежний визуал (13:05) и просит готовые решения (13:09). Warhammer/Darktide атмосфера: монументальная готика, тематические силуэты/атрибуты, фотосканированные материалы, постановочный свет; оригинальная IP/легальные ассеты. Три фактических кадра и движение, не концепт. Если не достигнуто — E1 сравнение технического потолка перед миграцией. |
| R3.08 | M | Visual/level QA в одинаковых камерах и при разных quality settings | 3.01–3.07 | Gallery before/after с реального движка, shadow/light bounds, native 3 routes, GPU budget и issues в журнале; reference gate R3.08a. |

## R4 — драматургия, звук, интерфейс вертикального среза

| ID | Размер | Работа | Предшественники | Acceptance |
|---|---|---|---|---|
| R4.01 | L | Редактура текста и character motivations, 3 темы, реальная дилемма, альтернативные реплики, no exposition dumps | R1/R2 | [x] Narrative bible, role motivations, three factual routes, actual distinct branches and consequence text verified; independent dramatic quality R6. |
| R4.02 | L | SceneDirector: ingress, blocking/shot, actions, light/subtitles; реальное событие у стойки и pay-off | 4.01/R3 | [x] Actual witness full + legal Skip + ration complete and reduced motion, exact native hull for playback/skip, no scene rewards, both endings/reload verified. Audio separate R4.03. |
| R4.03 | L | Soundscape: оригинальные ambience, footsteps, props, voicing, zone transitions, volume categories | R3/4.01 | [!] Sound недоступен, оригинальные разрешённые файлы отсутствуют. Подготовлен playback-only manifest/mute; не генерировать замену. Снять блокер только с Sound или файлами владельца и фактическим тестом микса. Субтитры не блокировать. |
| R4.04 | M | HUD/menu UX: титульный игровой экран, Continue, world switch, New, settings, быстрые диалоги, E/reticle и hint levels | R2.05/R3 | [x] Actual native title CTA 720/1080/1440, keyboard start, settings, pause, Continue/New backup and first audited new action verified. Actual auto-resume bypasses repeated intro; final UX human gate R6 remains. |
| R4.05 | M | Дневник фактов, локальный маршрут/ориентиры, понятные способы пройти без обязательного журнала | R1.06/4.04 | [x] Actual native known-area map, journal provenance, optional hint; no undiscovered rooms or rewards. Human ease remains R6. |
| R4.06 | M | Необязательные 3–5 событий в районе; короткая история, предмет, разговор, другой путь/сервис; no XP grind | R2/R3 | [x] Four authored optional stories; actual two independently discovered via Ivo/public regulation, no XP or route lock; journal/map/hints verified. Human narrative quality R6. |
| R4.07 | M | First playable cinematic slice QA | R1–R4 | [partial] Both full native consequence walkthroughs, screenshots, no errors, reduced mode, reload. Original sound R4.03 and final art/GPU/release gates still open. |

## E1 / R5 — проверка технологического потолка и продуктовый слой

Не проводить дорогостоящую миграцию без результата E1 и согласования. Если Xash проходит качество и поддерживаемость — остаёмся; иначе отдельный A/B spike, не меняющий stable route.

| ID | Размер | Работа | Предшественники | Acceptance |
|---|---|---|---|---|
| E1.01 | M | Benchmark reference scene (20×20 м, 6 NPC, 2 света, материалы, FX, E/camera) | R3/R4 | [partial] Actual paired SwiftShader 720p native High/Low p95 350/216.7 ms; isolated Babylon p95 350.1/333.3 ms; same nominal camera/source, no hardware claim. Physical GPU/transfer comparison pending. |
| E1.02 | L | Проверить GPU рендер, batching/culling, LOD, resolution scale, texture compression; 2 итерации | E1.01 | На RTX 4060/сравнимом ПК p95 целевой ≤25 ms @1080p, 1440p измерен, материалы/FX читаемы. Если доступа нет — manual gate не закрывать. |
| E1.03 | L (условно) | Если визуальный или technical gate не проходит: отдельный сравнительный spike Babylon/PlayCanvas или Godot web | E1.02 fail | [partial] Isolated Babylon same source/nominal pose, actual paired software screenshots and metrics; darker atmosphere but no software speed win. Remain native, physical GPU evidence and art review needed; migration only after owner approval. |
| R5.01 | M | Единая settings state: V/FOV/sensitivity, rebinding, key labels, subtitles/size/contrast, reduced motion, quality и звук | R4.04 | [partial] Shared source + units; actual Shift W→T, E→G, old key unbound, native trace. Cross-world and accessibility hardware QA pending. |
| R5.02 | L | Save UX: 3 slots, autosave/manual safe checkpoint, readonly preview, export/import, rollback migration | R1.09/R2.03 | [x] Actual slot2 safe native checkpoint, export/import slot3, legacy isolated; rollback from imported real completed-route save restored previous slot2 checkpoint; corruption/replay unit tests. |
| R5.03 | L | Browser loader: content hashes, network cache, lazy world payload, parallel fetch, recovery/context-loss | R0.03/E1.01 | [partial] Local software cold 15.22s / 46.98 MB; warm 14.59s / 300 B transfer, hash gate and simulated context event pass, no unrelated world request. 50/10 Mbps baseline actual cold 24.3/56.1 sec, warm 15.2 sec; V3b lossless pack actual 30.0MB cold, 50/10 Mbps 26.9/45.8s, warm 25.1/30.3s; 9.19MB pack retransferred. Split pack/cache and CPU startup still open, real GPU pending. Targets cold <15s@50Mbps, warm <5s not achieved/verified. |
| R5.04 | M | Desktop matrix 1080/1440, browser Chrome/Edge/Firefox, long session 30+ min и FPS telemetry | E1/R5.01–03 | Измерить actual GPU/CPU, p95, peak heap, reload, window resize/fullscreen/tab switch; не выдавать headless proof за ПК. |
| R5.05 | M | Release candidate vertical slice, changelog/docs, QA artifacts, private deploy | R4/R5.04 | Native test suite + manual gate results; if missing hardware/audio, label precise limitations. Stable rollback preserved. |

## R6 — независимая приёмка вертикального среза

| ID | Размер | Работа | Предшественники | Acceptance |
|---|---|---|---|---|
| R6.01 | M | Playtest script: первая сессия, без developer hints, запись времени и наблюдений, приглашение только с разрешения владельца | R5.05 | 3 testers добровольно, без чужого контента и без расширения audience по умолчанию. Сбор реакции указать явно. |
| R6.02 | M | Пройти по новому маршруту и проверить слепой тест игроков; найти friction points, не спорить с игроком | 6.01 | 2/3 понимают stakes и самостоятельно проходят первый выбор; хотя бы 1 хочет увидеть иной путь. Не статистическая гарантия. |
| R6.03 | L | Итерация на основании наблюдений: navigation, pacing, choices, VFX, UI, performance | 6.02 | Исправлены все critical/high blockers, повтор теста затронутых шагов. |
| R6.04 | S | **Gate «вертикальный срез принят»** | 6.03 | Играбельная глава, проверяемые результаты; если нет фактической human/GPU/audio приёмки, gate `[!]` с точной причиной. Только потом масштабирование общей системы. |

## R7 — остальные главы Улья

| ID | Размер | Работа | Предшественники | Acceptance |
|---|---|---|---|---|
| R7.01 | L | Десятина: склад/учёт, физические грузы, реальные ресурсы, работники, два маршрута и локальные последствия | R6 | Получить/сверить материалы реальными действиями; сравнить 2 подхода, статус Сари меняет доступ и последующее событие. |
| R7.02 | L | Вокс: нативное обследование узла, панель, сигнал, промежуточный путь/сцена, последствия | 7.01 | Не повторение архива; 2 технических способа, нормальное управление, failure/recovery, реальные изменения света/сигнала. |
| R7.03 | L | Совет: встреча актёров, неодинаковая коалиция/ресурс; предметный tabletop состояния, аргументы зависят от истории | 7.02 | Минимум 3 возможных результата, дополнительные действия зависят от прошлых фактов, видимые реакции NPC. |
| R7.04 | L | Эпилог: физически изменившийся район, состояние людей/пространства, короткие сцены и необязательные встречи | 7.03 | Два контрастных исхода визуально различимы без доски, полный reload/continue и safe return. |
| R7.05 | M | Cross-chapter save/migration, shared systems and transitions, full route QA | 7.01–04 | Две полные независимые нативные ветви. Test graph всех outcome combos, regression. Длительность только по плейтесту. |

## R8 — полноценный Арракис

| ID | Размер | Работа | Предшественники | Acceptance |
|---|---|---|---|---|
| R8.01 | L | Новый greybox: лагерь, каменная петля, короткий открытый маршрут, тень, наблюдательная терраса и выход | R6 | Физически разные маршруты, visible landmarks, native collision, contrast и безопасное возвращение. |
| R8.02 | L | Water/heat/shelter mechanics: предсказуемая стоимость, вода как ресурс, возврат/компромисс | 8.01/shared object state | 2 paths отличаются действиями и ресурсом, нет unmanageable drain, оба outcome независимы. |
| R8.03 | L | Жители экспедиции, социальное событие, распределение воды в реальном мире, дополнительные находки | 8.01/R2 | Контекстные реплики, действия NPC, видим результат решения, независимый сейв. |
| R8.04 | L | Художественный продакшн: рельеф, horizon/haze, sand/rock, shelter, детализация hero points, VFX | 8.01/R3 pipeline | 3 узнаваемых среды, natural route, real screenshot before/after. Texture draw budgets, weather не ухудшает интерфейс. |
| R8.05 | L | Шай-Хулуд cinematic final: органический motion, движение дюн, пылевой объём, звук и реакция NPC | 8.02/8.04/R4.03 | Сцена читается, предвосхищается следами и звуком; native action/camera/skip, visible VFX, no broken model. |
| R8.06 | M | Полный тест Арракиса: два маршрута, вода, два решения, Skip и обычная сцена, разные настройки | 8.01–05 | Native walk/trace, full load/continue, независимость Улья, реальные кадры, human playtime. |

## R9 — финальная приёмка и релиз

| ID | Размер | Работа | Предшественники | Acceptance |
|---|---|---|---|---|
| R9.01 | L | Game-wide polish pass: continuity, NPC animation, dialogue/quest coherence, art/FX, transitions, accessibility | R7/R8 | No critical/major art/gameplay issues; controlled UX on supported desktop layouts, own assets. |
| R9.02 | L | Technical QA: 30–60 min sessions, both paths/worlds, reload, tab switch, context/errors, low network, performance | R9.01 | Real GPU metrics / 3 browsers; release baseline vs candidate, zero blocker. Manual gate explicit. |
| R9.03 | M | Human game acceptance and final review | R9.01/02 | Полученный отзыв/наблюдения; решить, что делать с remaining minor issues; не притворяться, что тест был человеческим. |
| R9.04 | M | Release packaging/privacy: reproducible build, original assets, hash manifest, committed source, docs, private deployment and rollback | R9.03 | Verified deployment, owner-only audience, actual game link, source SHA and snapshots. Не публиковать без принятой authorisation. |
| R9.05 | S | Финальный handoff: релиз, игровой гайд, реальное сравнение v15/current, report & known limitations | 9.04 | Владелец получает ссылку, screenshots, commit history, управление и параметры загрузки. Никаких незавершённых blocker как «сделано». |

## Definition of done по направлениям

| Направление | Критерий качества, обязательный для итогового отчёта |
|---|---|
| Геймплей | У каждого мира есть основное действие и выбор, три genuinely distinct механики в первой главе, альтернативные подходы без тупиков. Игрок сам открывает часть контента. |
| NPC | Персонажи имеют различимые роли, маршруты, позы, реакции на происходящее. Нет T-позы, сквозных стен, бесконечных циклов, зависания квеста из-за расписания. |
| Арт | Real 3D captures по выбранным одинаковым ракурсам, уникальная композиция и материал, шарнирная анимация, VFX видимы и отключаемы. Не обещание «современный PBR» без реализации. |
| Звук | Слышимость пространства/предмета/героя, читаемые субтитры, Mute, отдельные уровни. Отсутствующие ассеты и инструмент отмечены. |
| UX | Человек открывает игру, стартует/продолжает, управляет/переключает камеру, понимает следующий шаг, восстанавливает сейв без инструкции разработчика. |
| Техника | Холодная/тёплая загрузка и p95 на целевом real GPU, CPU/memory, реальные проверки отказа, стабильность. Не числовая цель без доказательства. |
| Релиз | Версия и репо совпадают с manifest, private access, rollback цел, documented limitations, доказательства на каждом gate. |

## Журнал исполнения

Формат нового блока в [HIVE_PRODUCTION_PROGRESS.md](HIVE_PRODUCTION_PROGRESS.md): `Roadmap ID · UTC/НСК · commit · candidate SHA · что сделано · тест/кадр/метрика · остаток/блокер`. Действительный статус синхронизировать в рабочей Activity пользователя, не менять пункты, если их завершение не подтверждено. Новые findings фиксируются и приоритизируются перед следующим gate, но не подменяют план случайными улучшениями.
