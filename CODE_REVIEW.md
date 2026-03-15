# Code Review: Dating Copilot

Полный аудит кодовой базы проекта Dating Copilot — FastAPI backend + React/TypeScript frontend.
Проект: AI-ассистент для dating-платформ (Pure, Tinder) с автоматическим сканированием чатов, генерацией черновиков ответов через LLM (Ollama) и уведомлениями в Telegram.

**Ветка:** `claude/dating-copilot-assistant-aPYMx`

---

## CRITICAL — Безопасность

### 1. Полное отсутствие аутентификации/авторизации
**Файлы:** `backend/app/api/routes_*.py` (все роуты)

Ни один API-эндпоинт не требует аутентификации. Любой может:
- Читать все чаты и профили (`GET /api/chats/{id}`)
- Генерировать черновики (`POST /api/chats/{id}/generate-drafts`)
- Управлять настройками (`POST /api/settings/style-profiles`)
- Запускать сканирование (`POST /api/platforms/{platform}/rescan`)

**Рекомендация:** Добавить middleware аутентификации (JWT/API key), даже для single-user сценария.

### 2. Захардкоженные credentials в docker-compose.yml и config.py
**Файлы:** `docker-compose.yml`, `backend/app/config.py:8`

```
POSTGRES_USER: app / POSTGRES_PASSWORD: app
DATABASE_URL default: "postgresql+psycopg://app:app@db:5432/dating_copilot"
```

Credentials в version control. Telegram bot token передаётся как env var без шифрования.

**Рекомендация:** Использовать Docker secrets или .env файл (не коммитить), убрать дефолтные пароли из кода.

### 3. Утечка Telegram-токена в логах
**Файл:** `backend/app/services/notification_service.py:20`

URL с токеном `https://api.telegram.org/bot{token}/sendMessage` может попасть в логи при ошибке HTTP-запроса.

### 4. Слишком открытый CORS
**Файл:** `backend/app/main.py:26-32`

`allow_methods=["*"]`, `allow_headers=["*"]` — чрезмерно разрешительная конфигурация. Origin захардкожен на `localhost:3000`.

---

## CRITICAL — Баги и Race Conditions

### 5. Race condition в browser session (параллельные запросы)
**Файл:** `backend/app/browser/session.py`

Глобальные словари `_contexts` и `_pages` без блокировки. Два конкурентных запроса к одной платформе могут создать дублирующие контексты. `close_all_sessions()` модифицирует словарь во время итерации.

**Рекомендация:** Добавить `asyncio.Lock` для доступа к глобальному состоянию.

### 6. Race condition при установке дефолтного стиль-профиля
**Файл:** `backend/app/api/routes_settings.py:48-54`

Два параллельных запроса могут оба считать себя дефолтными. Нет `SELECT ... FOR UPDATE`.

### 7. Race condition в state transitions
**Файл:** `backend/app/services/state_service.py:82-100`

Чтение текущего состояния и обновление не атомарны. Между read и write другой процесс может изменить состояние.

### 8. Job остаётся в статусе "running" навсегда при крэше воркера
**Файл:** `backend/app/worker.py:25-59`

Если воркер падает после claim, но до complete/fail — джоб зависает. Нет timeout/max_attempts проверки.

---

## HIGH — Производительность

### 9. N+1 запрос в списке чатов
**Файл:** `backend/app/api/routes_chats.py:40-65`

Для каждого чата вызывается отдельный `get_current_summary()` — при 50 чатах это 51 SQL-запрос. Нужен `selectinload()` или JOIN.

### 10. Утечка памяти в browser contexts
**Файл:** `backend/app/browser/session.py:13-14`

Глобальные `_contexts` и `_pages` никогда не очищаются. Закрытые страницы остаются в словаре.

### 11. Создание нового HTTP-клиента на каждый LLM-запрос
**Файл:** `backend/app/llm/ollama_provider.py:23, 63`

`httpx.AsyncClient` создаётся заново для каждого запроса вместо переиспользования.

### 12. Отсутствие connection pool конфигурации для БД
**Файл:** `backend/app/db/session.py:7-11`

Async engine создаётся без `pool_size` и `max_overflow`.

### 13. Отсутствие индексов на частые запросы
- `(chat_id, is_current)` на `ChatSummary` — используется при каждом запросе чата
- `sent_at` на `Message` — сортировка без индекса

---

## HIGH — Обработка ошибок

### 14. Тихие провалы в browser-адаптерах
**Файлы:** `backend/app/platform/pure/adapter.py:38-40`, `tinder/adapter.py:38-40`

Оба адаптера ловят все исключения и возвращают пустой список. Вызывающий код не может отличить "0 тредов" от "произошла ошибка".

### 15. LLM generate_json() тихо возвращает пустой dict при ошибке парсинга
**Файл:** `backend/app/llm/ollama_provider.py:39-59`

Хрупкий парсинг JSON из code blocks. Если формат неожиданный — молчаливый возврат `{}`.

### 16. Inconsistent transaction management
**Файлы:** все сервисы vs роуты

Сервисы используют `session.flush()`, роуты — `session.commit()`. Нет чёткого ownership транзакций. `state_service.py` делает flush без commit — вызывающий код должен знать об этом.

---

## MEDIUM — Архитектура и код

### 17. Дублирование кода адаптеров
**Файлы:** `pure/adapter.py` vs `tinder/adapter.py`, `pure/parser.py` vs `tinder/parser.py`

Почти идентичная логика с разными CSS-селекторами. Общая логика должна быть в базовом классе.

### 18. Нет валидации state transitions
**Файл:** `backend/app/domain/states.py`

`ChatState` enum есть, но можно перейти из любого состояния в любое. Нет матрицы допустимых переходов.

### 19. Нет retry логики для упавших джобов
**Файл:** `backend/app/worker.py`

Поле `attempt_count` инкрементируется, но нигде не проверяется. Упавшие джобы не ретраятся.

### 20. Worker loop — thundering herd
**Файл:** `backend/app/worker.py`

Фиксированный `asyncio.sleep(2)` без jitter. Все воркеры просыпаются одновременно.

### 21. Нет валидации платформы при rescan
**Файл:** `backend/app/api/routes_platforms.py`

Произвольная строка `platform` принимается без проверки, что такая платформа существует.

### 22. Нет валидации payload для разных типов джобов
**Файл:** `backend/app/worker.py:28-48`

Разные типы джобов ожидают разные схемы payload, но валидация отсутствует.

---

## MEDIUM — Frontend

### 23. Нет loading/error states на кнопках действий
**Файлы:** `ChatDetailPage.tsx`, `StatusPage.tsx`, `DraftCard.tsx`

Кнопки Ignore, Generate Drafts, Refresh Summary, Rescan, Dismiss — все без loading state. Можно спамить кликами, создавая дублирующие запросы.

### 24. Race condition при быстрой навигации между чатами
**Файл:** `ChatDetailPage.tsx:34-40`

`useEffect` без AbortController. Предыдущий fetch может перезаписать данные нового чата.

### 25. Нет пагинации
**Файлы:** `InboxPage.tsx`, `ChatDetailPage.tsx`

Если чатов > 50 или сообщений много — пользователь не увидит остальные. Нет виртуализации для длинных списков.

### 26. Dockerfile использует dev-сервер для "продакшена"
**Файл:** `frontend/Dockerfile`

`npm run dev` вместо `npm run build` + статический сервер. Проблемы безопасности и производительности.

### 27. Нет обратной связи при успешных действиях
Нет toast/notification при успешном выполнении действий. Пользователь не знает, сработало или нет.

### 28. Accessibility: статусы только цветом
**Файл:** `StateBadge.tsx`, `StatusPage.tsx`

Статусы обозначаются только цветом (зелёный/красный/жёлтый) — не проходит WCAG AA для дальтоников.

---

## LOW

- Нет API versioning
- Нет request correlation ID для трассировки логов
- Magic numbers (таймауты 120s, 10s, лимиты 15, 50)
- Захардкоженные URL платформ (`backend/app/browser/session.py`)
- Захардкоженный путь browser profiles (`backend/app/jobs/handlers/scan_platform.py`)
- `priority_weights` в config не валидируются (могут не суммироваться в 1.0)
- `banned_patterns` в style profile не валидируются как regex (потенциальный ReDoS)

---

## Рекомендуемый приоритет исправлений

1. **Немедленно (до деплоя):** #1 Auth, #2 Credentials, #3 Token leak, #8 Stuck jobs
2. **Высокий:** #5-7 Race conditions, #9 N+1, #14-16 Error handling
3. **Средний:** #17 Дублирование, #18 State validation, #23-24 Frontend UX
4. **Низкий:** Accessibility, API versioning, logging improvements
