# Порт MargyT 2.2.1–2.4.1 у TikTok Mi — план

Живий документ. Оновлюй його разом із кожним перенесеним шматком.

## Прогрес

- [x] Хвиля 0: remote `upstream-margyt` додано, план перенесено (коміт `8d6b892`).
- [x] Хвиля 1: **чисті посилання** (2.3.0) — `ShareLinks.java`, перемикач у розділі «Ссылки», хук `setPrimaryClip` у `tiktokmi/dexpatch.py`, тест `tests/test_clean_links_runtime.py`.
- [x] Хвиля 0: база TikTok оновлена до **47.9.3**; APK завантажено workflow `official-apk.yml` і опубліковано в пре-релізі `official-47.9.3`; `build.yml` вказує на нього; `VERSION`/`version.json` → 2.3.0.
- [x] Усі dex-якорі переведено на 47.9.3 згідно з MargyT 2.4.1 (коміти `50e4476`, `2d724f1`, `1efbb32`); додано `MARGYT_PORT_SCAN` та однойменний вхід у `build.yml`, щоб один запуск показував усі PORTMISS одразу.
- [x] Реліз **2.3.0** опубліковано: `tiktokmi.apk` (534 012 133 байт), збірка на TikTok 47.9.3, білд `46378102123` успішний. Усі обов'язкові хуки знайдено (log `Feature hooks:`).
- [ ] Решта хвилі 1 — див. нижче.

## 0. Де ми зараз

| | TikTok Mi ( цей репозиторій) | MargyT (upstream) |
| --- | --- | --- |
| Версія | `2.2.2` (`VERSION`, `version.json`) | `2.4.1` «Fluent Update», 27.11.2026 |
| База TikTok | `47.2.41` (`inject/java/mi/tiktokmi/Version.java`) | `47.9.3` |
| Точка розгалуження | `1f8e0b8` (MargyT 2.2.0, 01.11.2026) | — |
| Пакет Java | `mi.tiktokmi.*` | `cat.narezany.margyt.*` |
| Пакет збірки | `tiktokmi/` → `python3 -m tiktokmi` | `margyt/` → `python3 -m margyt` |
| Репозиторій | `github.com/fuckramochka/tiktokmi` | `git.narez.xyz/narezany/MargyT` |

Remote для зчитування вже доданий:

```bash
git remote add upstream-margyt https://git.narez.xyz/narezany/MargyT.git
git fetch upstream-margyt --tags
#.commit з релізів: 77b9614, dbebb1a, 9d39f3a, e2b99c3, 485913c, a0ca402
# мітки: v2.2.1, v2.2.2, v2.2.3, v2.3.0, v2.4.0, v2.4.1
```

Remote — **reference-only**. mergити `upstream-margyt/main` у `main` заборонено: він перезапише ребрендинг, авторську картку, `badges.json`, patcher, `version.json` і власні функції (`PhotoVideo`, `VolumeBooster`, `DepCalc`, `TikTokMiPlugin`).

Масштаб: ~100 нових Java-класів, ~20 нових модулів збірки/сервера, нові шрифти, рамки, активи міні-гри. Переносити треба вибірково, хвилями.

---

## 1. Непорушні правила

1. **Автор і бренд.** Не змінювати жодного з цих місць при порті:
   - `inject/java/mi/tiktokmi/Text.java` → `MADE_BY` (`@dkramochka`), `THANKS_*`, `DONATE`;
   - `inject/java/mi/tiktokmi/SettingsActivity.java:90–104` → `MAIN_CHANNEL`, `OWNER_TELEGRAM`, `OWNER_TIKTOK`, `GIT`, `SITE`, `PERSONAL_SITE`, `DOCS_*`, `CRYPTO_BOT`;
   - `badges.json` (тільки UID TikTok Mi), `version.json`, `patcher/catalog.json`, `site/`, `server/bot.py` (`SITE`), `server/mc.py` (`CHANNEL`), `README.md`, `ADDITIONAL-TERMS.md`.
2. **Атрибуція.** Ліцензія лишається GPL-3.0 + додаткові умови §7. Умови MargyT вимагають лишати в застосунку секцію з ім'ям оригінального автора й повідомленням, що збірка модифікована. Додати в ту саму картку рядок:
   `Based on MargyT by @narezany · modified by @dkramochka`.
   Copyright-нотатки й коментарі типу `// Ported from TT Extras ... with its author's permission` не вилучати; для коду, що прийшов через MargyT, додавати `via MargyT`. Дозвіл ttcuz / LotusTok / SkyTok був наданий MargyT — не стверджувати, що він наданий напряму TikTok Mi.
3. **Простір імен.** Кожен перенесений клас: `cat.narezany.margyt` → `mi.tiktokmi`; `plugin.TikTokMiPlugin` лишається як є. Python: `margyt.*` → `tiktokmi.*`. `build.sh` лишається `python3 -m tiktokmi`.
4. **Рядки.** Усі нові рядки — у `Local.java` у трьох мовах (ru / uk / en). Заборонені слова «Нарезанний», «Нарезанного», `margytiktok`, `margy.narez.xyz`, `git.narez.xyz` у користувацькому інтерфейсі.
5. **Dex-якорі.** `tiktokmi/dexpatch.py` оновлювати вручну під конкретний apk. Не копіювати `margyt/dexpatch.py` цілком: у нього інші імена класів і набір хуків, у тому числі нові для 47.9.3. Збірка має падати, якщо якір не знайдено.
6. **Версія й метадані.** `VERSION`, `version.json` (notes/notes_ru/notes_uk), `patcher/catalog.json`, `site/` — тільки свої URL і підписи. Версію TikTok Mi призначати свою (не 2.4.1, щоб не видавати себе за upstream).
7. **Власні функції не чіпати.** `PhotoVideo`, `VolumeBooster`, `DepCalc`, `DepFloat`, `DepGame`, `DepSums`, `TikTokMiPlugin`, `CryptoBot`, кастомні іконки — не видаляти навіть там, де upstream їх прибрав.

---

## 2. Класифікація

- **A — адаптувати**: чиста функціональність, залежить тільки від коду/UI.
- **B — адаптувати з адаптацією сервера/автора**: логіка ок, але серверна частина або ідентичність вимагає своєї реалізації.
- **C — не переносити**: персональний контент іншого автора або підміна ідентичності TikTok Mi; тільки переробка з нуля під @dkramochka.

| Фіча | Реліз | Клас |
| --- | --- | --- |
| Рамки «ангельське світіння», обертання форми аватарки, тилкайо-скіни | 2.2.1 | A/B — свої зображення й бейджі |
| Видалені чужі повідомлення, прапорець біля дати, розділ бейджів «Мої/Отримати», спрощена стрічка | 2.2.1 | A |
| Margy Chat, AI-помічник, `@dev` посилання | 2.2.1 | C |
| Профіль / вхідні Material 3, «літаюче» сердечко, шрифти Nunito/Caveat, пошук у налаштуваннях, жарт «Лаги» | 2.2.2 | A |
| MD3-оформлення самих переписок | 2.2.2 | C — у 2.2.3 скасоване апстрімом, не додавати |
| Виправлення 2.2.3 (сердечки, службові чати, аватарки в історіях, переклади) | 2.2.3 | A |
| Тема Вайс-Сіті, акцент усередині тем, анімація тексту, розмиття в русі, чисті посилання, статистика відео, готові кольори Material | 2.3.0 | A/B — іконку й градієнт зробити своїми |
| Видалення деп-калькулятора й плиток вхідних | 2.3.0 | C — це власна фіча TikTok Mi |
| Ambient, фільтр прихованої реклами, блокування відбитком/PIN, ефекти скролу, ghost без переглядів, MD3-чат, анімації UI, дрібні твічти (2.4.0) | 2.4.0 | A (MD3-чат — на розсуд) |
| Міні-гра «Нарезанний проти Селфкодинга», торт на лайці, свято 24.11 | 2.4.0 | C — тільки нова гра під іншого автора |
| Fluent + швидкі налаштування, режим продуктивності, дата реєстрації, скачування стікерів, нове навчання, виправлення стабільності | 2.4.1 | A |
| Подарункові коди, підтвердження через коментар, лист сапортерам, «позначає тільки Нарезанний» | 2.4.1 | B — тільки зі своїм сервером/ботом |

---

## 3. Матриця переносу

Скорочення: **новий** — класу немає в TikTok Mi, додати; **patch** — клас уже є, перенести тільки diff; **своє** — потрібна своя реалізація/активи.

| Фіча | Upstream-файли | Куди в TikTok Mi | Дії / ризики |
| --- | --- | --- | --- |
| Обертання форми аватарки (2.2.1) | `AvatarShape.java`, `SettingsActivity.java`, `dexpatch.py` | `AvatarShape.java` (patch), `SettingsActivity.java`, `tiktokmi/dexpatch.py` | Перейменувати пакет, свої рядки в `Local.java`; якорі під 47.9.3 |
| Ангельські рамки (2.2.1) | `Frames.java`, `assets/frames/*`, `server/badges.py`, `server/icons/frame_*.png` | **новий** `Frames.java`, `assets/`, `server/badges.py`, `badges.json` | свої зображення; бейдж видачі — свій UID; не тягнути `frame_owner` з апстріму |
| Видалені чужі повідомлення (2.2.1) | `Recalled.java`, `Comments.java`, `dexpatch.py` | **новий** `Recalled.java`, `Comments.java` (patch), dexpatch | Може конфліктувати з `LongComments`/`CommentSelection` |
| Прапорець біля дати (2.2.1) | `DateInfo.java`, `Dates.java`, `Local.java` | `DateInfo.java`, `Dates.java`, `Local.java` (patch) | Низький ризик |
| Розділ бейджів (2.2.1) | `Badges.java`, `SettingsActivity.java`, `Text.java` | `Badges.java`, `SettingsActivity.java`, `badges.json` | Залишити свої UID; не копіювати список «Отримати» апстріму |
| Профіль MD3 (2.2.2) | `ProfileMd3.java`, `ProfileHead.java`, `ProfileParts.java`, `ProfileChips.java`, `dexpatch.py` | **новий** клас + `ProfileLayout.java` / `ProfilePage.java` (patch) | Високий ризик: у тебе свої `ProfileLayout`, `ChannelBanner`, `PhotoGrid`. Робити окремою фічею, не ламати старий профіль |
| Вхідні MD3 (2.2.2) | `InboxMd3.java`, `ChatFolders.java`, `dexpatch.py` | **новий** `InboxMd3.java`, `ChatFolders.java` (patch) | Портити ** фінальний** стан 2.2.3/, Md3; не додавати `ChatMd3`/`ChatBubbles` (видалені в 2.2.3) |
| Літаюче сердечко (2.2.2) | `Heart.java`, `UiMotion` у пізніх релізах | `Heart.java` (patch) | Низький ризик |
| Жарт «Лаги» (2.2.2) | `FakeLag.java`, `SettingsActivity.java`, `Text.java` | **новий** `FakeLag.java` | Перевірити, чи не дублює `Screamer` / `Avariyka` |
| Шрифти Nunito/Caveat (2.2.2) | `Fonts.java`, `assets/fonts/*`, `margyt/build.py` | `Fonts.java` (patch), `assets/fonts/`, `tiktokmi/build.py` | Ліцензії OFL додати; не замінювати свої `noto.ttf`/`blobmoji.ttf` |
| Пошук у налаштуваннях (2.2.2) | `SettingsActivity.java`, `Text.java`, `Local.java` | ті самі (patch) | Середній ризик: у тебе багато кастомних рядків |
| Виправлення 2.2.3 | `Heart.java`, `Frames.java`, `InboxMd3.java`, `Local.java`, `Text.java`, `dexpatch.py`, `tests/*` | відповідні файли | Не відтворювати `D ChatMd3.java` |
| Тема Вайс-Сіті (2.3.0) | `ViceGradient.java`, `Themes.java`, `Design.java`, `Skin.java`, `icon.py`, `artwork.py`, `assets/make_vicecity_icon.py` | **новий** `ViceGradient.java`, `Themes.java`/`Design.java`/`Skin.java` (patch), `tiktokmi/icon.py`/`artwork.py` | свої іконка/градієнт або з кредитом; не міняти `Emblem`/`Icons` TikTok Mi |
| Акцент усередині тем (2.3.0) | `Accent.java`, `AppearanceColors.java`, `Themes.java`, `SettingsActivity.java`, `Local.java` | ті самі (patch) | Перевірити, чи не зламає `MaterialAccents` і `--accent` у `build.sh` |
| Анімація тексту (2.3.0) | `TextAnim.java`, `textanim/*` (23 файли), `dexpatch.py` | **новий** `TextAnim.java` + `mi/tiktokmi/textanim/` | Замінити/співіснувати зі своїм `TypingAnim.java`; великий обсяг |
| Розмиття в русі (2.3.0) | `MotionBlur.java`, `GlassBackdrop.java`, `GlassOptics.java`, `dexpatch.py` | **новий** `MotionBlur.java`, скляні класи (patch) | У тебе свої `Glass*`/`FluentShader` — перевірити продуктивність |
| Чисті посилання, статистика відео (2.3.0) | `ShareLinks.java`, `VideoStats.java` | **нові**, `ShareProbe.java`/`VideoActions.java` (patch) | Низький ризик |
| Готові кольори Material (2.3.0) | `MaterialSeeds.java`, `Md3.java` | **новий** `MaterialSeeds.java`, `Md3.java` (patch) | Порівняти зі своїм `MaterialAccents.java` |
| Ambient (2.4.0) | `Ambient.java`, `LiveGlass.java`, `dexpatch.py` | **нові** | Середній ризик, багато хуків |
| Фільтр прихованої реклами (2.4.0) | `AdWords.java`, `AdText.java`, `SponsorBlock.java`, `dexpatch.py`, `Local.java` | **нові**, `SponsorBlock.java` (patch) | Свої слова-маркери; не «позначає тільки Нарезанний» |
| Блокування за PIN/відбитком (2.4.0) | `AppLock.java`, `PinPad.java`, `dexpatch.py` | **нові** | Низький ризик |
| Режим продуктивності / пам'ять (2.4.0–2.4.1) | `DevicePerformance.java`, `CacheGuard.java`, `MemoryGuard.java`, `LeakWatch.java`, `Launcher.java`, `dexpatch.py` | **нові**, `Lag.java`/`HeapShot.java` (patch) | Не конфліктувати зі своїм `LagTally` |
| Ефекти скролу (2.4.0) | `FeedScroll.java`, `FeedRail.java`, `dexpatch.py` | **новий**, `FeedRail.java` (patch) | Середній ризик |
| MD3-чат (2.4.0) | `ChatM3.java`, `dexpatch.py` | **новий** | Рішення: лишити рідний чат (після 2.2.3) або portaти свідомо |
| Дрібні твічти (2.4.0) | `CommentLike`, `PollPeek`, `StoryLikes`, `NumberStyle`, `InboxReadAll`, `VideoResume`, `BeatHaptics`, `Ids`, `Symbols`, `SystemTheme`, `UiMotion`, `UiSound` | **нові** + `Comments.java`, `Shots.java`, `Streaks.java`, `Themes.java` (patch) | Невеликі окремі шматки — добре для хвилі 1 |
| Профільні новинки (2.4.0–2.4.1) | `ProfileBanners`, `ProfileGrid`, `ProfileM3`, `VideoOpenTransition`, `ProfileJoined` | **нові** + `ChannelBanner`, `ProfileLayout`, `PhotoGrid`, `ProfileVerdict` (patch) | Перевірити дублі з `PhotoGrid`/`ChannelBanner` |
| Міні-гра й свято (2.4.0) | `Party*.java` (~18), `assets/party/*` (~90), `assets/make_confetti_icon.py`, `LikeCake.java`, `server/mail.py` | — | **C**: не портувати; за бажанням нова гра під @dkramochka зі своїми активами |
| Fluent + швидкі налаштування (2.4.1) | `QuickPanel.java`, `TouchHook.java`, `SheetDialog.java`, `Md3.java`, `NavBar.java`, `SettingsActivity.java`, dexpatch | **нові** + `FluentShader.java`, `SheetDialog.java` (patch) | Конфлікт із наявними довгими натисканнями на панель — перевірити `NavBar`/`TabChange` |
| Підтвердження коментарем (2.4.1) | `CommentProof.java`, `Proof.java`, `server/*` | — | **B**: тільки зі своїм endpoint; не вказувати `margy.narez.xyz` |
| Подарункові коди (2.4.1) | `GiftCode.java`, `server/gifts.py`, `server/badges.py` | — | **B**: свої коди/ключі/бейдж у `badges.json` |
| Лист сапортерам (2.4.1) | `server/mail.py`, `server/panel.py`, `Mailbox.java` | — | **B**: свій поштовий канал і `@dktiktokmi` |
| Дата реєстрації, стікери, навчання (2.4.1) | `ProfileJoined.java`, `FavouriteStickers.java`, `Tutorial.java`, `Local.java` | **новий** + patch | Замінити всі авторські рядки в `Tutorial`/`Text` |
| Виправлення стабільності (2.4.1) | `OfflineChoices`, `OfflineComments`, `Streaks`, `NativeStreaks`, `Repost`, `TabBadges`, `CrashReports`, `Diag`, `Md3`, `Comments`,dexpatch | ті самі (patch) | Низький ризик; перевірити `tests/test_offline*`, `test_streak*` |
| Регіон за замовчуванням (2.4.1) | `Region.java`, `Local.java` | `Region.java` (patch) | Рішення: лишити Нідерланди (як у README TikTok Mi) чи ставити США |
| Коментарі без розмиття (2.4.1) | `Dim.java`, `CommentStyle.java`, `Comments.java` | ті самі (patch) | Низький ризик |

### Серверні модулі

| Upstream | Призначення | Рішення для TikTok Mi |
| --- | --- | --- |
| `server/mail.py`, `server/gifts.py` | листи й подарункові коди | Тільки зі своїм ботом/ключами; інакше не додавати |
| `server/bench.py` | бенчмарк | Не потрібен |
| `server/margyai.py`, `server/margychat.py` | AI / чат автора | **C** |
| `server/admin_mod.py`, `server/badges.py`, `server/panel.py`, `server/sponsor.py`, `server/tiktok.py`, `server/seed.py` | загальні сервіси | Переносити тільки конкретні diff-и, зберігши свої URL/ключі |

---

## 4. Хвилі

**Хвиля 0 — база (обов'язково першою).**
1. Отримати універсальний apk TikTok **47.9.3** (APK, arm64-v8a, nodpi).
2. Перевірити збірку поточного TikTok Mi на 47.9.3; оновити якорі в `tiktokmi/dexpatch.py`; прогнати `python3 -m unittest discover tests` і `./build.sh`.
3. Додати в авторську картку рядок про MargyT/@narezany (§1.2). Зафіксувати, що `upstream-margyt` — reference-only.

**Хвиля 1 — безпечні дрібні фічи.**
Виправлення 2.2.3 і 2.4.1, прапорець біля дати, видалені повідомлення, чисті посилання, статистика відео, скачування стікерів, дата реєстрації, дрібні твічти (комент-лайк, повні числа, «прочитати все», відновлення відео), виправлення офлайну/серій. Кожна фіча — окремий коміт і окремий тест.

**Хвиля 2 — візуальні великі фічи.**
Fluent + швидкі налаштування, режим продуктивності, Ambient, MD3-профіль/вхідні, оновлений шрифт, анімація тексту, тема в стилі Вайс-Сіті (зі своїми активами), фільтр реклами по словах, ефекти скролу. Кожна — на окремій гілці, з rollback-ом.

**Хвиля 3 — сервер/авторське.**
Подарункові коди, комент-підтвердження, листи, міні-гра. Тільки після того, як є свої ключі, бот, пошта й юридичне підтвердження авторства. За замовчуванням — пропустити.

---

## 5. Чеклист перед кожним релізом

- [ ] У застосунку лишається картка автора `@dkramochka` + рядок про `@narezany` / «modified».
- [ ] У UI немає «Нарезанний», `margytiktok`, `git.narez.xyz`, `margy.narez.xyz`.
- [ ] Усі нові рядки мають ru / uk / en форми в `Local.java`.
- [ ] Copyright-нотатки, GPL і кредети ttcuz / LotusTok / SkyTok / TT Extras збережені.
- [ ] `VERSION`, `version.json`, `patcher/catalog.json`, `site/`, `server/*` вказують тільки на TikTok Mi.
- [ ] `badges.json` містить тільки свої UID; нові бейджі — свої або з кредитом.
- [ ] `tiktokmi/dexpatch.py` перевірено на TikTok 47.9.3; збірка падає на зламаному якорі.
- [ ] `python3 -m unittest discover tests` — зелене; додані тести на нові фічи.
- [ ] Власні фічи (`PhotoVideo`, `VolumeBooster`, `DepCalc`, плагін) працюють після порту.
- [ ] Зміни не заливають ребрендинг: `Text.MADE_BY`, іконка, канал, CryptoBot.
