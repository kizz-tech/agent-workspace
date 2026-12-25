# Agent workspace

[![CI](https://github.com/kizz-tech/agent-workspace/actions/workflows/ci.yml/badge.svg)](https://github.com/kizz-tech/agent-workspace/actions/workflows/ci.yml)

Шаблон единого Git-репозитория, в котором человек ставит задачи, а AI-агенты для программирования
(Claude Code, Codex, Antigravity) выполняют работу. В репозитории лежит код продукта и всё, что агенту нужно,
чтобы хорошо над ним работать: навигация, процессы, стандарты, решения, знания, дела,
заготовки записей и небольшой CLI без внешних зависимостей.

[English version](README.md)

## Для кого

Для разработчиков и небольших команд, которые уже работают с агентами и хотят, чтобы контекст
агента жил в репозитории — с версиями, ревью и общим доступом, — а не в истории чатов,
личной памяти или одном длинном промпте.

## Идея

Агент начинает каждую сессию без памяти. О проекте он знает то, что может прочитать.
Поэтому репозиторий устроен как рабочий контекст агента: `AGENTS.md` — короткая карта,
а у каждого вида материала одно место — текущая цель в `direction.md`, люди и среды
в `project.md`, способы работы в `processes/`, общие договоры в `standards/`, принятые выборы
в `decisions/`, постоянное понимание предмета в `knowledge/`, работа, которая переживает
один разговор, в `cases/`. Агент читает только то, что нужно задаче, и идёт дальше по ссылкам.

Тексты написаны для агента: коротко, повелительно, условия рядом с правилами.
Они отделяют утверждение от доказанного, принятое решение от предложения, порученное действие
от того, на которое ещё нужно разрешение. Знакомая маленькая задача остаётся маленькой;
маршруты — развилки по необходимости, а не обязательные этапы.

Код лежит в `projects/<id>` как части того же репозитория. `workspace.json` регистрирует
каждую часть с её проверкой, а `./tools/workspace` проверяет документы, ссылки и конфиги агентов,
ловит протухшие заметки знаний по истории Git (`drift`), находит затронутые части и следит за границами.

```mermaid
flowchart LR
    A["AGENTS.md<br/>(карта входа)"] --> B["Маршрут и скиллы<br/>(processes/, council)"]
    B --> C["Реализация и проверка<br/>(workspace verify и check)"]
    C --> D["Контроль свежести<br/>(workspace drift)"]
    D --> E["Запись правды<br/>(decisions/, knowledge/, cases/)"]
    E -. следующая сессия .-> A
```

## Карта папок

| Путь | Что внутри |
| --- | --- |
| `AGENTS.md` | Вход агента: карта адресов. `CLAUDE.md` его импортирует |
| `project.md` | Предмет, участники и их области, среды, инструменты и доступы |
| `direction.md` | Текущая цель и ближайший полный шаг |
| `processes/` | Маршруты по результату: инженерная работа, диагностика, оптимизация, исследование, проектирование решений, доставка, операции и другие; в `shared/` — общие методы (контекст, полномочия, консилиум, проверка, завершение, опыт) |
| `standards/` | Договоры: размещение, язык инструкций, основания, принципы, архитектура, коммиты |
| `decisions/` | Принятые выборы с областью, причиной и отвергнутой альтернативой |
| `knowledge/` | Постоянное понимание предмета: одно утверждение на заметку, хабы по областям |
| `cases/` | Работа, которая переживает один разговор: результат, состояние, доказательства, следующий шаг |
| `templates/` | Заготовки дел, знаний, решений, исследований, передач и других записей |
| `tools/` | CLI `workspace` (Python 3.11+, без зависимостей): `check`, `drift`, `verify`, `changed`, `search`, `new`, его тесты и справка |
| `projects/` | Части кода; здесь одна минимальная часть `example` |
| `workspace.json` | Реестр частей, их проверок и продуктов |
| `.agents/skills/` | Skills пространства (`git-commit`, `council`); `.claude/skills` ссылается на ту же папку |
| `.claude/settings.json`, `.codex/config.toml` | Что агенту можно делать и видеть в этом репозитории |
| `work/`, `outputs/`, `.local/` | Временные файлы, выгрузки и личные данные; вне Git |

## Два способа использования

Скиллы описывают, **как** выполнить приём. Воркспейс хранит, **что истинно** в вашем проекте между сессиями (границы, решения, неудачные попытки, проверки). Можно начать с одного скилла в любом существующем репозитории или развернуть полный воркспейс, когда агенты начинают терять контекст между сессиями.

### Вариант 1 — Начать со скилла (для любого существующего репо)

Скиллы в `.agents/skills/` полностью самодостаточны и работают отдельно от воркспейса:

```sh
# Универсально (Claude Code, Codex, Cursor, Antigravity через skills.sh)
npx skills add kizz-tech/agent-workspace --skill council

# Или поставить все скиллы репозитория
npx skills add kizz-tech/agent-workspace
```

В Claude Code можно также поставить через встроенный маркетплейс плагинов одной командой:

```text
/plugin install council --marketplace kizz-tech/agent-workspace
# Или оба скилла сразу:
/plugin install agent-workspace-skills --marketplace kizz-tech/agent-workspace
```

### Вариант 2 — Полный воркспейс

Нужны Git и Python 3.11+ на macOS или Linux.

**Новый репозиторий:**

```sh
gh repo create my-workspace --template kizz-tech/agent-workspace --clone
# или: git clone https://github.com/kizz-tech/agent-workspace.git my-workspace
cd my-workspace
./tools/workspace doctor                  # предпосылки
./tools/workspace check                   # workspace.json, документы, ссылки, конфиги агентов
./tools/workspace drift                   # предупредит, если файлы из заметок knowledge/ менялись в Git
./tools/workspace verify --product example
```

**Существующий репозиторий:** оставьте текущую структуру кода; скопируйте в корень `AGENTS.md`, `CLAUDE.md`, `processes/`, `standards/`, `decisions/`, `knowledge/`, `cases/`, `.agents/skills/`, `tools/` и `workspace.json`, затем пропишите путь к существующему коду в `workspace.json` и `projects/README.md`.

Откройте папку в Claude Code, Codex или Antigravity. Claude Code читает `CLAUDE.md`, который импортирует
`AGENTS.md`; Codex читает `AGENTS.md` и применяет `.codex/config.toml`, когда проект отмечен
доверенным.

Первой задачей может быть само пространство, например:

> Заполни project.md и direction.md для этого проекта: <несколько строк о нём>.

или изменение кода:

> Замени часть example небольшим CLI, который делает <X>. Проверки должны проходить.

## Как это выглядит в работе

Рабочие папки шаблона (`decisions/`, `knowledge/`, `cases/`) остаются чистыми, чтобы в новом клоне ничего не пришлось удалять. Ниже — примеры реальных записей:

<details>
<summary><strong>1. Заметка о неудачной попытке в <code>knowledge/</code> (с полем <code>Recheck:</code> для <code>workspace drift</code>)</strong></summary>

```markdown
# Polling the provider on timeout hides duplicate charges

Conditions: payment webhooks under retry load; applies to checkout worker.

Grounds: 2026-12-10 staging replay — polling on HTTP timeout issued a second capture
before the delayed webhook arrived, leaving two settled charges for one order.
Recheck: at `a4f91c2` compare `projects/billing/webhook.py` and `decisions/2026-12-10-webhook-idempotency.md`, then replay timeout retry test.
Open: whether provider v3 exposes an idempotent status lookup.
```

</details>

<details>
<summary><strong>2. Принятая граница в <code>decisions/</code></strong></summary>

```markdown
# Key payment retries by order attempt ID

Status: accepted · 2026-12-10 · Scope: `projects/billing`

Choice: store a unique attempt key before calling the provider and reject duplicate captures at the database constraint.
Accepted tradeoff: one extra write before every external payment call.
Rejected alternative: in-memory deduplication cache (lost on worker restart).
Review when: throughput exceeds single-writer DB budget or provider guarantees server-side dedup across endpoints.
```

</details>

<details>
<summary><strong>3. Продуктовая Decision Card от <code>council</code></strong></summary>

```markdown
Recommendation: Option B — clean default view with one-click "Advanced" toggle.
Question for owner: is hiding model presets behind one extra click acceptable for power users?

- Option A (All controls visible): fastest for repeat users / clutters first-run screen / conflicts with onboarding empty state.
- Option B (Clean default + sticky toggle): uncluttered first run, remembers power-user preference / one extra click on first switch / matches existing settings pattern.

Rejected loss: splitting into two separate routes (duplicates state and breaks shared links).
```

</details>

<details>
<summary><strong>4. Поиск устаревших заметок через <code>./tools/workspace drift</code></strong></summary>

```json
{
  "available": true,
  "head": "9c4e21b...",
  "checked_notes": 1,
  "stale": [
    {
      "note": "knowledge/payments-retry-window.md",
      "baseline": "a4f91c2",
      "changed": ["projects/billing/webhook.py"],
      "deleted": []
    }
  ],
  "unresolved": [],
  "uncommitted_changes_present": false,
  "meaning": "Changed citations are prompts to review a note. Only committed blobs are compared. Uncommitted edits are outside HEAD drift coverage."
}
```

</details>

## Как адаптировать под свой проект

1. Заполните `project.md` и `direction.md` реальными фактами; неизвестные настройки оставьте пустыми.
2. Замените `projects/example` своим кодом и обновите `.github/workflows/ci.yml` под ваши продукты. У каждой части — `AGENTS.md` с назначением,
   запуском и одной командой проверки, запись в `workspace.json` и в `projects/README.md`.
   Порядок — в `processes/new-project.md`.
3. Удалите `.claude-plugin/`, если не планируете публиковать скиллы как плагины из своего репозитория.
4. Укажите в `prerequisites` файла `workspace.json` программы, нужные вашим проверкам.
5. Просмотрите `processes/delivery.md`: он предполагает GitHub, короткие ветки, PR и squash-слияние.
   Измените, если ваш порядок другой.
6. Подходящие стандарты и процессы оставьте, неподходящие поправьте; это отправная точка.
   Как их менять — в `processes/instruction-design.md`.
7. По ходу работы записывайте решения, знания и дела — `./tools/workspace new decision|knowledge|case`.

## Происхождение

Создан и используется [kizz](https://kizz.me) на рабочих проектах.

## Лицензия

[MIT](LICENSE)
