# Смена VII · Монументальный зал (V24 exact map art candidate)

## Почему эта веха

Фактические кадры R3 (точный BSP V24 `1be0b183...`) показали, что стойка, складские клетки, теплообменник и выход теперь читаемы, но окружающее пространство осталось пустым: широкая бетонная стена за стойкой, тёмный угол у выдачи, плоские высокие поверхности рядом с рабочими станциями. Новый проход — не россыпь мелких объектов, а две связанные архитектурные и световые композиции.

## Художественное направление

- **Монументальная торцевая стена.** В районе реального выхода (сам выход сохранён) слева — индустриальный гражданский мотив долга и пайка: оригинальный знак зерна внутри шестерни, крупная типографика, каменная стрельчатая рама, бронзовый рельеф, тёплый акцент. Справа — функциональный распределительный блок с глубокими стальными жалюзи, обозначением контура A/B/C, холодным светом. Это две разные функции в одном архитектурном масштабе, а не новые ложные двери.
- **Тепловая магистраль.** Уже проверенный теплообменник получил реальное продолжение: вертикальные трубопроводы, соединительный коллектор, высокий магистральный короб, индексная табличка, локальный холодный свет. Реальный C++ emitter и 64px native sprite не менялись (их общая для нескольких карт фильтрация/масштабирование требует отдельной проверки).
- Все новые декоративные элементы — в уже существующей native noclip detail группе. Геометрия настенная и привязана к существующей архитектуре; никакие двери, позиции NPC, высоты, физические hull или квестовые факты не менялись.
- Новые четыре печати полностью авторские, сформированы собственной геометрией/типографикой и существующими проверенными проектными материалами; не используются чужие защищённые игровые логотипы или ассеты.

Визуальный принцип индустриальной монументальности и человеческого масштаба: [Fatshark, Dev Blog: Level Design](https://www.playdarktide.com/news/dev-blog-level-design), как референс подхода, не источник графики.

## Статические доказательства

Pinned FreeSlave VHLT commit 13b83f91d093ef146a9a78834578994d85f99d96; четыре стадии сборки успешно завершены.

Exact BSP SHA256 `5be9382abb226fa371c1b93e5c90207543e2f2390f3d5b2e87bb38cf524f579b`, 4,999,784 bytes, 18,078 faces, 825,594 lightmap bytes, 64 point/39 spot lights.

[Source proof](source.proof.json): worldspawn, physical detail, gate, spawn точны; прежняя noclip detail группа сохранилась целиком, новые brushes добавлены; прежние источники света и targets точны. [Static proof](static.proof.json): 428 exact files V24 QA проверены по path/bytes/sha256; изменяется только BSP. Все 24 прежние встроенные VII печати побайтно неизменны, 4 новые встроены; пять динамических ration MDL и cast неизменны. 562,799 проб native hull 1/2/3 относительно V24 — 0 изменений. Дополнительно 8,235 проб на standing hull по пути к новым камерам при боковом отклонении ±3/±6 units — 0 solid, 0 изменений.

## Native gate: PASS, exact map-only integration on V26

Visual review: thirteen real eye-level frames on the same BSP using an authentic previously completed V25 witness checkpoint, walked with physical keyboard input. Six frames retained from the first bounded diagnostic and seven from the second successful diagnostic (no teleporting, fabricated events or direct engine pose changes). This was a targeted art review, not a fresh story path. [Combined review](combined-restored-art-review.proof.json); [dense camera route](camera-route-dense.proof.json) covers 22,260 native samples with no blocked or changed hull samples.

Fresh V26 exact package overlay validated 442 production inventory entries and 441 QA inventory entries; only the Hall BSP differs, with all 17 named Tithe paths and all other assets unchanged. The two independent fresh actual Xash routes then finished, each with seven action ledger entries, their natural consequence scenes, paid ration, exit, and a real reload restoring their distinct outcome and native open gate. [Legal](legal-route.proof.json), [Witness](witness-route.proof.json), [stage integrity](v26-stage.proof.json). No page errors, external requests or sockets; native map requested twice per run at exact 4,999,784 bytes. The harness deliberately verifies the natural cinematic completion, unchanged hull and unchanged ledger; it does not claim an independent retest of skip/input lock or mixed-origin route. V26 prior exact runtime receipts remain separately scoped to their tested baseline. This does not claim AAA polish, whole-map art acceptance, or performance on user hardware. The common steam sprite remains unchanged; no audio assets were created or modified.

The original brush source, generated WAD textures and lightmap build are reproducible through `build_shift_vii.py --hall-atmosphere` after all previous atmosphere prerequisites. The exact verified BSP is committed here; it is not a new untested recompilation.
