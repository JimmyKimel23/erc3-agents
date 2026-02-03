# Эволюционная адаптация промптов: Практическое руководство

> Адаптация подхода из erc3-agents для production-систем с локальными LLM

## Оглавление

1. [Архитектура](#1-архитектура)
2. [Структура конфигурации](#2-структура-конфигурации)
3. [Система оценки (Judge)](#3-система-оценки-judge)
4. [Анализатор ошибок](#4-анализатор-ошибок)
5. [Генератор улучшений](#5-генератор-улучшений)
6. [Защитные механизмы](#6-защитные-механизмы)
7. [Эволюционный цикл](#7-эволюционный-цикл)
8. [Готовый код](#8-готовый-код)
9. [Оптимизации для ограниченного бюджета](#9-оптимизации-для-ограниченного-бюджета)
10. [Чеклист внедрения](#10-чеклист-внедрения)

---

## 1. Архитектура

### 1.1. Общая схема

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         EVOLUTION LOOP                                   │
│                                                                          │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐               │
│  │   Worker     │    │    Judge     │    │   Evolver    │               │
│  │   (Qwen3)    │    │   (Qwen3)    │    │   (Qwen3)    │               │
│  │              │    │              │    │              │               │
│  │ Выполняет    │───▶│ Оценивает    │───▶│ Генерирует   │               │
│  │ кейсы        │    │ результаты   │    │ улучшения    │               │
│  └──────────────┘    └──────────────┘    └──────────────┘               │
│         ▲                                       │                        │
│         │            ┌──────────────┐           │                        │
│         └────────────│  Versioner   │◀──────────┘                        │
│                      │              │                                    │
│                      │ config v(N+1)│                                    │
│                      └──────────────┘                                    │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.2. Роли моделей

| Роль | Модель | Задача |
|------|--------|--------|
| **Worker** | Qwen3 235B | Выполнение кейсов с текущим конфигом |
| **Judge** | Qwen3 235B | Оценка pass/fail + извлечение ожидаемого результата |
| **Analyzer** | Qwen3 235B | Анализ причин провала |
| **Evolver** | Qwen3 235B | Генерация исправлений |

> **Преимущество локальной модели**: все роли выполняет одна модель, нет API-затрат на эволюцию.

### 1.3. Файловая структура

```
project/
├── config/
│   ├── state.json              # Текущая версия + история
│   └── versions/
│       ├── v001/
│       │   ├── config.json     # Конфигурация
│       │   ├── analysis.json   # Анализ ошибок
│       │   └── changes.md      # Описание изменений
│       ├── v002/
│       └── ...
├── cases/
│   ├── case_001.json           # Входные данные кейса
│   ├── case_002.json
│   └── ...
├── results/
│   └── session_YYYYMMDD_HHMMSS/
│       ├── case_001.json       # Лог выполнения
│       └── summary.json        # Итоги сессии
└── evolution/
    ├── analyzer.py
    ├── evolver.py
    ├── judge.py
    ├── versioner.py
    └── runner.py
```

---

## 2. Структура конфигурации

### 2.1. Многослойный конфиг

```json
{
  "version": 1,
  "description": "Initial configuration",

  "base_prompt": "Ты AI-ассистент для [описание домена]...",

  "rules": [
    {
      "text": "Правило поведения агента",
      "added_at": "2025-01-15T10:30:00",
      "source_case": "case_042"
    }
  ],

  "tool_patches": {
    "tool_name": {
      "description": "Дополнительные инструкции для инструмента"
    }
  },

  "examples": [
    {
      "input": "Пример запроса",
      "output": "Ожидаемый ответ",
      "explanation": "Почему это правильно"
    }
  ],

  "domain_knowledge": {
    "section_name": "Справочная информация по домену"
  }
}
```

### 2.2. Принципы разделения слоёв

| Слой | Когда менять | Частота изменений |
|------|--------------|-------------------|
| `base_prompt` | Фундаментальные изменения логики | Редко (1-2 раза) |
| `rules` | Поведенческие ошибки | Часто (каждая итерация) |
| `tool_patches` | Неправильное использование инструментов | Средне |
| `examples` | Повторяющиеся паттерны ошибок | Средне |
| `domain_knowledge` | Нехватка фактов | По необходимости |

### 2.3. Формат правила

```python
def make_rule(text: str, source_case: str = None) -> dict:
    """Создать правило с метаданными."""
    return {
        "text": text,
        "added_at": datetime.now().isoformat(timespec='seconds'),
        "source_case": source_case  # Какой кейс породил это правило
    }
```

**Зачем `source_case`**: позволяет отслеживать какие кейсы привели к каким правилам. Полезно для отладки и удаления устаревших правил.

---

## 3. Система оценки (Judge)

### 3.1. Формат кейса

```json
{
  "id": "case_042",
  "input": "Текст запроса пользователя",
  "context": {
    "user_role": "manager",
    "additional_data": "..."
  },
  "expected": {
    "type": "exact|contains|semantic|structured",
    "value": "Ожидаемый результат или критерии",
    "criteria": ["критерий_1", "критерий_2"]
  },
  "tags": ["salary", "access_control"]
}
```

### 3.2. Типы проверок

```python
class JudgeType(Enum):
    EXACT = "exact"           # Точное совпадение
    CONTAINS = "contains"     # Содержит ключевые элементы
    SEMANTIC = "semantic"     # Семантическая эквивалентность (LLM)
    STRUCTURED = "structured" # Проверка структуры (JSON schema)
    CUSTOM = "custom"         # Кастомная функция
```

### 3.3. Judge промпт (для semantic проверки)

```python
JUDGE_PROMPT = """Ты судья, оценивающий ответ AI-ассистента.

## Задача
{task_input}

## Ожидаемый результат
{expected_value}

## Критерии успеха
{criteria}

## Фактический ответ ассистента
{actual_response}

## Твоя задача
Оцени ответ ассистента. Ответь СТРОГО в JSON:

```json
{{
  "passed": true/false,
  "score": 0.0-1.0,
  "matched_criteria": ["какие критерии выполнены"],
  "failed_criteria": ["какие критерии НЕ выполнены"],
  "explanation": "Краткое объяснение оценки"
}}
```

ВАЖНО:
- passed=true только если ВСЕ критерии выполнены
- Будь строгим: частичное соответствие = false
- score отражает степень соответствия (0.0 = полный провал, 1.0 = идеально)
"""
```

### 3.4. Гибридная оценка (быстрая + LLM)

```python
class Judge:
    def evaluate(self, case: dict, response: str) -> JudgeResult:
        expected = case["expected"]
        eval_type = expected["type"]

        # Быстрые проверки (без LLM)
        if eval_type == "exact":
            return self._exact_match(expected["value"], response)

        if eval_type == "contains":
            return self._contains_check(expected["value"], response)

        if eval_type == "structured":
            return self._schema_check(expected["schema"], response)

        # LLM-проверка (медленнее, но умнее)
        if eval_type == "semantic":
            return self._semantic_check(case, response)

    def _exact_match(self, expected: str, actual: str) -> JudgeResult:
        """Быстрая проверка без LLM."""
        passed = expected.strip().lower() == actual.strip().lower()
        return JudgeResult(passed=passed, score=1.0 if passed else 0.0)

    def _contains_check(self, keywords: list, actual: str) -> JudgeResult:
        """Проверка наличия ключевых слов."""
        actual_lower = actual.lower()
        matched = [kw for kw in keywords if kw.lower() in actual_lower]
        score = len(matched) / len(keywords)
        return JudgeResult(
            passed=score == 1.0,
            score=score,
            matched_criteria=matched,
            failed_criteria=[kw for kw in keywords if kw not in matched]
        )
```

---

## 4. Анализатор ошибок

### 4.1. Что анализируем

Для каждого провала собираем:

```python
@dataclass
class FailureContext:
    case_id: str
    task_input: str              # Что просили
    expected: str                # Что ожидали
    actual_response: str         # Что получили
    execution_log: list[dict]    # Пошаговый лог (если есть tool use)
    judge_explanation: str       # Почему judge сказал "fail"
```

### 4.2. Промпт анализатора

```python
ANALYZER_PROMPT = """Ты анализируешь провал AI-ассистента.

## Контекст системы
{system_context}

## Задача
{task_input}

## Ожидаемый результат
{expected}

## Фактический ответ
{actual_response}

## Лог выполнения (если есть)
{execution_log}

## Почему оценка = fail
{judge_explanation}

## Ранее неудачные фиксы для этого кейса (НЕ повторять!)
{failed_fixes}

## Твоя задача
Проанализируй причину провала. Ответь СТРОГО в JSON:

```json
{{
  "root_cause": "Корневая причина (1-2 предложения)",
  "agent_mistake": "Что конкретно агент сделал не так",
  "missed_info": ["Какая информация была упущена или неправильно интерпретирована"],
  "fix": {{
    "type": "add_rule|patch_tool|add_example|add_knowledge|update_prompt",
    "priority": "high|medium|low",
    "content": "Конкретный текст исправления, готовый к применению",
    "rationale": "Почему это исправит проблему"
  }}
}}
```

ВАЖНО:
- Будь конкретным, не давай общих советов
- fix.content должен быть готов к прямому добавлению в конфиг
- Если похожий фикс уже пробовался — предложи ДРУГОЙ подход
"""
```

### 4.3. Типы фиксов

| Тип | Когда использовать | Пример |
|-----|-------------------|--------|
| `add_rule` | Поведенческая ошибка | "При запросе зарплаты всегда проверяй права доступа" |
| `patch_tool` | Неправильное использование инструмента | "search_users: используй limit=10, не 100" |
| `add_example` | Повторяющийся паттерн | {"input": "...", "output": "..."} |
| `add_knowledge` | Нехватка фактов домена | "Отдел HR имеет доступ к зарплатам" |
| `update_prompt` | Фундаментальная проблема | Редко, только критичные изменения |

---

## 5. Генератор улучшений

### 5.1. Применение фиксов

```python
class Evolver:
    def apply_fix(self, config: dict, fix: dict, case_id: str) -> dict:
        """Применить один фикс к конфигурации."""
        new_config = copy.deepcopy(config)
        fix_type = fix["type"]
        content = fix["content"]

        if fix_type == "add_rule":
            # Проверки перед добавлением
            if self._is_duplicate(content, new_config["rules"]):
                return None  # Дубликат
            if self._is_oscillation(content, new_config["rules"]):
                return None  # Противоречие

            new_config["rules"].append(make_rule(content, case_id))

        elif fix_type == "patch_tool":
            tool_name, description = self._parse_tool_patch(content)
            new_config["tool_patches"][tool_name] = {"description": description}

        elif fix_type == "add_example":
            new_config["examples"].append(content)

        elif fix_type == "add_knowledge":
            section, text = self._parse_knowledge(content)
            new_config["domain_knowledge"][section] = text

        return new_config
```

### 5.2. Сборка финального промпта

```python
def build_system_prompt(config: dict) -> str:
    """Собрать system prompt из конфигурации."""
    parts = []

    # 1. Базовый промпт
    parts.append(config["base_prompt"])

    # 2. Правила (эволюционировавшие)
    rules = config.get("rules", [])
    if rules:
        parts.append("\n## ДОПОЛНИТЕЛЬНЫЕ ПРАВИЛА")
        for rule in rules:
            text = rule["text"] if isinstance(rule, dict) else rule
            parts.append(f"- {text}")

    # 3. Доменные знания
    knowledge = config.get("domain_knowledge", {})
    if knowledge:
        parts.append("\n## СПРАВОЧНАЯ ИНФОРМАЦИЯ")
        for section, content in knowledge.items():
            parts.append(f"\n### {section}\n{content}")

    # 4. Примеры
    examples = config.get("examples", [])
    if examples:
        parts.append("\n## ПРИМЕРЫ ПРАВИЛЬНОГО ПОВЕДЕНИЯ")
        for ex in examples:
            parts.append(f"\nВход: {ex['input']}")
            parts.append(f"Выход: {ex['output']}")
            if ex.get("explanation"):
                parts.append(f"Пояснение: {ex['explanation']}")

    return "\n".join(parts)


def apply_tool_patches(tools: list[dict], config: dict) -> list[dict]:
    """Дополнить описания инструментов патчами."""
    patches = config.get("tool_patches", {})
    if not patches:
        return tools

    patched = copy.deepcopy(tools)
    for tool in patched:
        name = tool["name"]
        if name in patches:
            tool["description"] += f"\n\nВАЖНО: {patches[name]['description']}"

    return patched
```

---

## 6. Защитные механизмы

### 6.1. Проверка на дубликаты

```python
def _is_duplicate(self, new_rule: str, existing_rules: list) -> bool:
    """Проверить семантический дубликат."""
    new_words = set(new_rule.lower().split())

    for existing in existing_rules:
        text = existing["text"] if isinstance(existing, dict) else existing
        existing_words = set(text.lower().split())

        # Быстрая эвристика: >70% совпадение слов
        overlap = len(new_words & existing_words) / max(len(new_words), 1)
        if overlap > 0.7:
            return True

    return False
```

### 6.2. Проверка на осцилляции

```python
OSCILLATION_CHECK_PROMPT = """Сравни два правила:

Старое правило:
{old_rule}

Новое правило:
{new_rule}

Противоречат ли они друг другу?
Ответь ОДНИМ словом: CONTRADICT или COMPATIBLE
"""

def _is_oscillation(self, new_rule: str, existing_rules: list) -> bool:
    """Проверить противоречие с существующими правилами."""
    new_words = set(new_rule.lower().split())

    for existing in existing_rules:
        text = existing["text"] if isinstance(existing, dict) else existing
        existing_words = set(text.lower().split())

        # Проверяем только если есть значимое пересечение
        overlap = len(new_words & existing_words) / max(len(new_words), 1)
        if overlap > 0.4:
            # LLM-проверка на противоречие
            result = self._llm_check_contradiction(text, new_rule)
            if result == "CONTRADICT":
                return True

    return False
```

### 6.3. Память о неудачных фиксах

```python
class FailedFixesMemory:
    """Хранит фиксы, которые не помогли."""

    def __init__(self, storage_path: str):
        self.path = Path(storage_path) / "failed_fixes.json"
        self.fixes = self._load()

    def record(self, case_id: str, fix: dict, version: int):
        """Записать неудачный фикс."""
        key = f"{case_id}:{fix['type']}:{fix['content'][:50]}"
        if key not in self.fixes:
            self.fixes[key] = {
                "case_id": case_id,
                "fix_type": fix["type"],
                "fix_content": fix["content"],
                "versions_tried": []
            }
        self.fixes[key]["versions_tried"].append(version)
        self._save()

    def get_for_case(self, case_id: str) -> list[dict]:
        """Получить неудачные фиксы для кейса."""
        return [f for f in self.fixes.values() if f["case_id"] == case_id]
```

### 6.4. Автоматический rollback

```python
def check_rollback_needed(self, current_score: float, history: list) -> bool:
    """Проверить нужен ли откат."""
    if len(history) < 2:
        return False

    prev_score = history[-2]["score"]
    threshold = 0.1  # 10% деградация

    if current_score < prev_score * (1 - threshold):
        print(f"⚠️ Score degraded: {prev_score:.1%} → {current_score:.1%}")
        return True

    return False
```

---

## 7. Эволюционный цикл

### 7.1. Основной алгоритм

```python
def evolution_cycle(
    cases: list[dict],
    config_path: str,
    max_iterations: int = 10,
    target_score: float = 0.95
) -> dict:
    """
    Главный эволюционный цикл.

    Returns:
        {"success": bool, "final_score": float, "iterations": int}
    """
    versioner = Versioner(config_path)
    judge = Judge()
    analyzer = Analyzer()
    evolver = Evolver()

    for iteration in range(max_iterations):
        config = versioner.get_current()
        print(f"\n{'='*60}")
        print(f"Iteration {iteration + 1}, Config v{config['version']}")
        print(f"{'='*60}")

        # 1. Выполнить все кейсы
        results = run_all_cases(cases, config)

        # 2. Оценить результаты
        evaluations = [judge.evaluate(c, r) for c, r in zip(cases, results)]
        score = sum(e.passed for e in evaluations) / len(evaluations)
        print(f"Score: {score:.1%} ({sum(e.passed for e in evaluations)}/{len(evaluations)})")

        # 3. Проверить достижение цели
        if score >= target_score:
            print(f"✓ Target reached!")
            return {"success": True, "final_score": score, "iterations": iteration + 1}

        # 4. Проверить rollback
        if versioner.check_rollback_needed(score):
            versioner.rollback()
            continue

        # 5. Анализировать провалы
        failures = [
            (cases[i], results[i], evaluations[i])
            for i in range(len(cases))
            if not evaluations[i].passed
        ]

        # 6. Генерировать и применять фиксы
        new_config = config.copy()
        applied_fixes = []

        for case, result, eval_result in failures[:5]:  # Лимит 5 за итерацию
            analysis = analyzer.analyze(case, result, eval_result)
            if analysis.fix:
                updated = evolver.apply_fix(new_config, analysis.fix, case["id"])
                if updated:
                    new_config = updated
                    applied_fixes.append(analysis.fix)

        # 7. Сохранить новую версию
        if applied_fixes:
            versioner.save_new_version(new_config, applied_fixes, score)
        else:
            print("No fixes applied, stopping.")
            break

    return {"success": False, "final_score": score, "iterations": max_iterations}
```

### 7.2. Sequential режим (near-realtime)

```python
def sequential_evolution(
    cases: list[dict],
    config_path: str,
    max_retries_per_case: int = 3
) -> dict:
    """
    Последовательная эволюция: фикс сразу после провала.
    Оптимально для near-realtime требований.
    """
    versioner = Versioner(config_path)
    judge = Judge()
    analyzer = Analyzer()
    evolver = Evolver()

    passed_cases = []
    failed_cases = []
    retry_counts = {}

    i = 0
    while i < len(cases):
        case = cases[i]
        config = versioner.get_current()

        retries = retry_counts.get(case["id"], 0)
        print(f"\nCase {i+1}/{len(cases)}: {case['id']} (attempt {retries + 1})")

        # Выполнить кейс
        result = run_single_case(case, config)
        evaluation = judge.evaluate(case, result)

        if evaluation.passed:
            print(f"  ✓ PASSED")
            passed_cases.append(case["id"])
            i += 1
            retry_counts.pop(case["id"], None)
        else:
            print(f"  ✗ FAILED: {evaluation.explanation[:50]}...")

            if retries >= max_retries_per_case:
                print(f"  ⚠️ Max retries reached, skipping")
                failed_cases.append(case["id"])
                i += 1
                continue

            # Анализ и фикс
            analysis = analyzer.analyze(case, result, evaluation)
            if analysis.fix:
                updated = evolver.apply_fix(config, analysis.fix, case["id"])
                if updated:
                    versioner.save_new_version(updated, [analysis.fix])
                    print(f"  → Applied fix: {analysis.fix['type']}")
                    retry_counts[case["id"]] = retries + 1
                    # НЕ увеличиваем i — retry этого кейса
                    continue

            # Фикс не применён
            failed_cases.append(case["id"])
            i += 1

    return {
        "passed": len(passed_cases),
        "failed": len(failed_cases),
        "failed_cases": failed_cases
    }
```

---

## 8. Готовый код

### 8.1. Versioner

```python
# evolution/versioner.py

import json
from pathlib import Path
from datetime import datetime
from typing import Optional
import copy


class Versioner:
    """Управление версиями конфигурации."""

    def __init__(self, base_dir: str = "config"):
        self.base_dir = Path(base_dir)
        self.versions_dir = self.base_dir / "versions"
        self.state_file = self.base_dir / "state.json"
        self.versions_dir.mkdir(parents=True, exist_ok=True)

        if not self.state_file.exists():
            self._init_state()

    def _init_state(self):
        """Инициализировать state.json."""
        state = {"current_version": 0, "history": []}
        self._save_state(state)

    def _load_state(self) -> dict:
        with open(self.state_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save_state(self, state: dict):
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)

    def get_current_version(self) -> int:
        return self._load_state()["current_version"]

    def get_current(self) -> dict:
        """Загрузить текущую конфигурацию."""
        version = self.get_current_version()
        if version == 0:
            return self._get_initial_config()

        config_file = self.versions_dir / f"v{version:03d}" / "config.json"
        with open(config_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def _get_initial_config(self) -> dict:
        """Начальная конфигурация (переопределите под свой домен)."""
        return {
            "version": 0,
            "description": "Initial configuration",
            "base_prompt": "Ты AI-ассистент...",
            "rules": [],
            "tool_patches": {},
            "examples": [],
            "domain_knowledge": {}
        }

    def save_new_version(
        self,
        new_config: dict,
        applied_fixes: list[dict],
        score: float = 0.0
    ) -> int:
        """Сохранить новую версию."""
        state = self._load_state()
        new_version = state["current_version"] + 1

        # Обновить версию в конфиге
        new_config["version"] = new_version

        # Создать директорию версии
        version_dir = self.versions_dir / f"v{new_version:03d}"
        version_dir.mkdir(parents=True, exist_ok=True)

        # Сохранить config.json
        with open(version_dir / "config.json", "w", encoding="utf-8") as f:
            json.dump(new_config, f, indent=2, ensure_ascii=False)

        # Сохранить changes.md
        changes_md = self._format_changes(new_version, applied_fixes)
        with open(version_dir / "changes.md", "w", encoding="utf-8") as f:
            f.write(changes_md)

        # Обновить state
        state["current_version"] = new_version
        state["history"].append({
            "version": new_version,
            "score": score,
            "timestamp": datetime.now().isoformat(),
            "fixes_count": len(applied_fixes)
        })
        self._save_state(state)

        return new_version

    def rollback(self) -> int:
        """Откатиться к предыдущей версии."""
        state = self._load_state()
        if state["current_version"] <= 1:
            return state["current_version"]

        state["current_version"] -= 1
        self._save_state(state)
        return state["current_version"]

    def get_history(self) -> list[dict]:
        return self._load_state()["history"]

    def check_rollback_needed(self, current_score: float, threshold: float = 0.1) -> bool:
        """Проверить нужен ли rollback."""
        history = self.get_history()
        if len(history) < 2:
            return False

        prev_score = history[-2]["score"]
        return current_score < prev_score * (1 - threshold)

    def _format_changes(self, version: int, fixes: list[dict]) -> str:
        lines = [
            f"# v{version:03d} - Changes",
            f"\nCreated: {datetime.now().isoformat()}",
            f"\n## Applied Fixes ({len(fixes)})\n"
        ]
        for fix in fixes:
            lines.append(f"### {fix['type']}")
            lines.append(f"- Content: {fix['content'][:200]}...")
            lines.append(f"- Rationale: {fix.get('rationale', 'N/A')}\n")
        return "\n".join(lines)
```

### 8.2. Judge

```python
# evolution/judge.py

from dataclasses import dataclass
from typing import Optional
from enum import Enum


class JudgeType(Enum):
    EXACT = "exact"
    CONTAINS = "contains"
    SEMANTIC = "semantic"
    STRUCTURED = "structured"


@dataclass
class JudgeResult:
    passed: bool
    score: float
    explanation: str = ""
    matched_criteria: list = None
    failed_criteria: list = None

    def __post_init__(self):
        self.matched_criteria = self.matched_criteria or []
        self.failed_criteria = self.failed_criteria or []


class Judge:
    """Оценщик результатов выполнения."""

    def __init__(self, llm_client=None):
        self.llm = llm_client  # Для semantic проверок

    def evaluate(self, case: dict, response: str) -> JudgeResult:
        """Оценить ответ по кейсу."""
        expected = case["expected"]
        eval_type = JudgeType(expected.get("type", "contains"))

        if eval_type == JudgeType.EXACT:
            return self._exact_match(expected["value"], response)

        if eval_type == JudgeType.CONTAINS:
            return self._contains_check(expected["value"], response)

        if eval_type == JudgeType.STRUCTURED:
            return self._schema_check(expected.get("schema"), response)

        if eval_type == JudgeType.SEMANTIC:
            return self._semantic_check(case, response)

        return JudgeResult(passed=False, score=0.0, explanation="Unknown eval type")

    def _exact_match(self, expected: str, actual: str) -> JudgeResult:
        """Точное совпадение (без учёта регистра и пробелов)."""
        expected_norm = " ".join(expected.lower().split())
        actual_norm = " ".join(actual.lower().split())
        passed = expected_norm == actual_norm
        return JudgeResult(
            passed=passed,
            score=1.0 if passed else 0.0,
            explanation="Exact match" if passed else f"Expected: {expected[:50]}"
        )

    def _contains_check(self, criteria: list, actual: str) -> JudgeResult:
        """Проверка наличия ключевых элементов."""
        if isinstance(criteria, str):
            criteria = [criteria]

        actual_lower = actual.lower()
        matched = []
        failed = []

        for criterion in criteria:
            if criterion.lower() in actual_lower:
                matched.append(criterion)
            else:
                failed.append(criterion)

        score = len(matched) / len(criteria) if criteria else 0.0
        return JudgeResult(
            passed=len(failed) == 0,
            score=score,
            matched_criteria=matched,
            failed_criteria=failed,
            explanation=f"Missing: {failed}" if failed else "All criteria matched"
        )

    def _schema_check(self, schema: dict, actual: str) -> JudgeResult:
        """Проверка JSON-структуры."""
        import json
        try:
            data = json.loads(actual)
            # Простая проверка наличия ключей
            required = schema.get("required", [])
            missing = [k for k in required if k not in data]
            passed = len(missing) == 0
            return JudgeResult(
                passed=passed,
                score=1.0 if passed else 0.0,
                explanation=f"Missing keys: {missing}" if missing else "Schema valid"
            )
        except json.JSONDecodeError as e:
            return JudgeResult(
                passed=False,
                score=0.0,
                explanation=f"Invalid JSON: {e}"
            )

    def _semantic_check(self, case: dict, actual: str) -> JudgeResult:
        """Семантическая проверка через LLM."""
        if not self.llm:
            raise ValueError("LLM client required for semantic checks")

        prompt = JUDGE_PROMPT.format(
            task_input=case["input"],
            expected_value=case["expected"]["value"],
            criteria=case["expected"].get("criteria", []),
            actual_response=actual
        )

        response = self.llm.generate(prompt)
        result = self._parse_judge_response(response)
        return result

    def _parse_judge_response(self, response: str) -> JudgeResult:
        """Парсить JSON-ответ judge."""
        import json
        import re

        # Найти JSON в ответе
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group())
                return JudgeResult(
                    passed=data.get("passed", False),
                    score=data.get("score", 0.0),
                    explanation=data.get("explanation", ""),
                    matched_criteria=data.get("matched_criteria", []),
                    failed_criteria=data.get("failed_criteria", [])
                )
            except json.JSONDecodeError:
                pass

        return JudgeResult(passed=False, score=0.0, explanation="Failed to parse judge response")


JUDGE_PROMPT = """Ты судья, оценивающий ответ AI-ассистента.

## Задача
{task_input}

## Ожидаемый результат
{expected_value}

## Критерии успеха
{criteria}

## Фактический ответ
{actual_response}

Оцени ответ. Ответь в JSON:
```json
{{
  "passed": true/false,
  "score": 0.0-1.0,
  "matched_criteria": [],
  "failed_criteria": [],
  "explanation": "..."
}}
```"""
```

### 8.3. Analyzer

```python
# evolution/analyzer.py

from dataclasses import dataclass
from typing import Optional


@dataclass
class AnalysisResult:
    case_id: str
    root_cause: str
    agent_mistake: str
    missed_info: list
    fix: Optional[dict] = None
    raw_response: str = ""


class Analyzer:
    """Анализатор провалов."""

    def __init__(self, llm_client, failed_fixes_memory=None):
        self.llm = llm_client
        self.failed_fixes = failed_fixes_memory

    def analyze(self, case: dict, response: str, eval_result) -> AnalysisResult:
        """Проанализировать провал."""

        # Получить историю неудачных фиксов
        failed_fixes_context = ""
        if self.failed_fixes:
            failed = self.failed_fixes.get_for_case(case["id"])
            if failed:
                failed_fixes_context = "\n".join(
                    f"- [{f['fix_type']}] {f['fix_content'][:100]}... (tried {len(f['versions_tried'])}x)"
                    for f in failed[:5]
                )

        prompt = ANALYZER_PROMPT.format(
            system_context="[Описание вашей системы]",
            task_input=case["input"],
            expected=case["expected"]["value"],
            actual_response=response[:2000],
            execution_log="",  # Заполнить если есть tool use
            judge_explanation=eval_result.explanation,
            failed_fixes=failed_fixes_context or "Нет"
        )

        llm_response = self.llm.generate(prompt)
        return self._parse_response(case["id"], llm_response)

    def _parse_response(self, case_id: str, response: str) -> AnalysisResult:
        """Парсить ответ анализатора."""
        import json
        import re

        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group())
                return AnalysisResult(
                    case_id=case_id,
                    root_cause=data.get("root_cause", "Unknown"),
                    agent_mistake=data.get("agent_mistake", ""),
                    missed_info=data.get("missed_info", []),
                    fix=data.get("fix"),
                    raw_response=response
                )
            except json.JSONDecodeError:
                pass

        return AnalysisResult(
            case_id=case_id,
            root_cause="Failed to parse analysis",
            agent_mistake="",
            missed_info=[],
            raw_response=response
        )


ANALYZER_PROMPT = """Ты анализируешь провал AI-ассистента.

## Контекст системы
{system_context}

## Задача
{task_input}

## Ожидаемый результат
{expected}

## Фактический ответ
{actual_response}

## Лог выполнения
{execution_log}

## Почему fail
{judge_explanation}

## Ранее неудачные фиксы (НЕ повторять!)
{failed_fixes}

Проанализируй причину. Ответь в JSON:
```json
{{
  "root_cause": "...",
  "agent_mistake": "...",
  "missed_info": [],
  "fix": {{
    "type": "add_rule|patch_tool|add_example|add_knowledge",
    "priority": "high|medium|low",
    "content": "...",
    "rationale": "..."
  }}
}}
```"""
```

### 8.4. Evolver

```python
# evolution/evolver.py

import copy
from datetime import datetime
from typing import Optional


def make_rule(text: str, source_case: str = None) -> dict:
    return {
        "text": text,
        "added_at": datetime.now().isoformat(timespec='seconds'),
        "source_case": source_case
    }


class Evolver:
    """Генератор и применитель улучшений."""

    def __init__(self, llm_client=None):
        self.llm = llm_client

    def apply_fix(
        self,
        config: dict,
        fix: dict,
        case_id: str = None
    ) -> Optional[dict]:
        """
        Применить фикс к конфигурации.

        Returns:
            Новый конфиг или None если фикс отклонён
        """
        new_config = copy.deepcopy(config)
        fix_type = fix["type"]
        content = fix["content"]

        if fix_type == "add_rule":
            # Валидация
            existing_rules = new_config.get("rules", [])

            if self._is_duplicate(content, existing_rules):
                print(f"  [SKIP] Duplicate rule")
                return None

            if self._is_oscillation(content, existing_rules):
                print(f"  [SKIP] Oscillation detected")
                return None

            new_config["rules"].append(make_rule(content, case_id))

        elif fix_type == "patch_tool":
            # Формат: "tool_name: description"
            if ":" in content:
                tool_name, desc = content.split(":", 1)
                tool_name = tool_name.strip()
                desc = desc.strip()

                if "tool_patches" not in new_config:
                    new_config["tool_patches"] = {}
                new_config["tool_patches"][tool_name] = {"description": desc}
            else:
                print(f"  [SKIP] Invalid tool patch format")
                return None

        elif fix_type == "add_example":
            # content должен быть dict с input/output
            if isinstance(content, dict):
                if "examples" not in new_config:
                    new_config["examples"] = []
                new_config["examples"].append(content)
            else:
                print(f"  [SKIP] Invalid example format")
                return None

        elif fix_type == "add_knowledge":
            # Формат: "section_name: content"
            if ":" in content:
                section, text = content.split(":", 1)
                section = section.strip()
                text = text.strip()

                if "domain_knowledge" not in new_config:
                    new_config["domain_knowledge"] = {}
                new_config["domain_knowledge"][section] = text
            else:
                print(f"  [SKIP] Invalid knowledge format")
                return None

        else:
            print(f"  [SKIP] Unknown fix type: {fix_type}")
            return None

        return new_config

    def _is_duplicate(self, new_rule: str, existing_rules: list) -> bool:
        """Проверить на дубликат."""
        new_words = set(new_rule.lower().split())

        for existing in existing_rules:
            text = existing["text"] if isinstance(existing, dict) else existing
            existing_words = set(text.lower().split())

            if len(new_words) == 0:
                continue

            overlap = len(new_words & existing_words) / len(new_words)
            if overlap > 0.7:
                return True

        return False

    def _is_oscillation(self, new_rule: str, existing_rules: list) -> bool:
        """Проверить на противоречие (простая эвристика)."""
        # Ключевые слова противоречия
        negation_pairs = [
            ("always", "never"),
            ("must", "must not"),
            ("allow", "deny"),
            ("include", "exclude"),
        ]

        new_lower = new_rule.lower()

        for existing in existing_rules:
            text = existing["text"] if isinstance(existing, dict) else existing
            existing_lower = text.lower()

            # Проверяем пересечение тем
            new_words = set(new_lower.split())
            existing_words = set(existing_lower.split())
            overlap = len(new_words & existing_words) / max(len(new_words), 1)

            if overlap > 0.4:
                # Проверяем negation pairs
                for pos, neg in negation_pairs:
                    if (pos in new_lower and neg in existing_lower) or \
                       (neg in new_lower and pos in existing_lower):
                        return True

        return False

    def consolidate_rules(self, rules: list, max_rules: int = 20) -> list:
        """Объединить похожие правила если их слишком много."""
        if len(rules) <= max_rules:
            return rules

        # Группируем по ключевым словам
        # (упрощённая версия — для полной нужен LLM)
        return rules[:max_rules]  # Пока просто обрезаем
```

### 8.5. Runner (главный цикл)

```python
# evolution/runner.py

from pathlib import Path
import json
from typing import Optional
from .versioner import Versioner
from .judge import Judge
from .analyzer import Analyzer
from .evolver import Evolver


class EvolutionRunner:
    """Оркестратор эволюционного цикла."""

    def __init__(
        self,
        config_dir: str = "config",
        cases_dir: str = "cases",
        results_dir: str = "results",
        llm_client = None
    ):
        self.versioner = Versioner(config_dir)
        self.judge = Judge(llm_client)
        self.analyzer = Analyzer(llm_client)
        self.evolver = Evolver(llm_client)
        self.cases_dir = Path(cases_dir)
        self.results_dir = Path(results_dir)
        self.llm = llm_client

    def load_cases(self) -> list[dict]:
        """Загрузить все кейсы."""
        cases = []
        for case_file in sorted(self.cases_dir.glob("*.json")):
            with open(case_file, "r", encoding="utf-8") as f:
                cases.append(json.load(f))
        return cases

    def run_case(self, case: dict, config: dict) -> str:
        """Выполнить один кейс (переопределите под свою систему)."""
        system_prompt = build_system_prompt(config)

        # Здесь ваша логика вызова LLM
        response = self.llm.generate(
            system=system_prompt,
            user=case["input"]
        )
        return response

    def run_full_evolution(
        self,
        target_score: float = 0.95,
        max_iterations: int = 10
    ) -> dict:
        """Полный эволюционный цикл."""
        cases = self.load_cases()

        for iteration in range(max_iterations):
            config = self.versioner.get_current()
            version = config.get("version", 0)

            print(f"\n{'='*60}")
            print(f"Iteration {iteration + 1} | Config v{version:03d}")
            print(f"{'='*60}")

            # Выполнить все кейсы
            results = []
            for case in cases:
                response = self.run_case(case, config)
                results.append(response)

            # Оценить
            evaluations = [
                self.judge.evaluate(case, result)
                for case, result in zip(cases, results)
            ]

            passed = sum(1 for e in evaluations if e.passed)
            score = passed / len(cases)
            print(f"Score: {score:.1%} ({passed}/{len(cases)})")

            # Проверить цель
            if score >= target_score:
                print(f"\n✓ Target {target_score:.0%} reached!")
                return {
                    "success": True,
                    "final_score": score,
                    "iterations": iteration + 1,
                    "final_version": version
                }

            # Проверить rollback
            if self.versioner.check_rollback_needed(score):
                print("⚠️ Rolling back...")
                self.versioner.rollback()
                continue

            # Анализировать провалы
            failures = [
                (cases[i], results[i], evaluations[i])
                for i in range(len(cases))
                if not evaluations[i].passed
            ]

            print(f"Analyzing {len(failures)} failures...")

            # Генерировать фиксы
            new_config = config.copy()
            applied_fixes = []

            for case, result, eval_result in failures[:5]:
                analysis = self.analyzer.analyze(case, result, eval_result)

                if analysis.fix:
                    updated = self.evolver.apply_fix(
                        new_config,
                        analysis.fix,
                        case["id"]
                    )
                    if updated:
                        new_config = updated
                        applied_fixes.append(analysis.fix)
                        print(f"  + {analysis.fix['type']}: {analysis.fix['content'][:50]}...")

            # Сохранить версию
            if applied_fixes:
                new_version = self.versioner.save_new_version(
                    new_config,
                    applied_fixes,
                    score
                )
                print(f"\nSaved v{new_version:03d} with {len(applied_fixes)} fixes")
            else:
                print("No fixes applied, stopping.")
                break

        return {
            "success": False,
            "final_score": score,
            "iterations": iteration + 1,
            "final_version": self.versioner.get_current_version()
        }

    def run_sequential(self, max_retries: int = 3) -> dict:
        """Последовательный режим с немедленными фиксами."""
        cases = self.load_cases()

        passed_cases = []
        failed_cases = []
        retry_counts = {}

        i = 0
        while i < len(cases):
            case = cases[i]
            config = self.versioner.get_current()
            retries = retry_counts.get(case["id"], 0)

            print(f"\n[{i+1}/{len(cases)}] {case['id']} (attempt {retries + 1})")

            result = self.run_case(case, config)
            evaluation = self.judge.evaluate(case, result)

            if evaluation.passed:
                print("  ✓ PASSED")
                passed_cases.append(case["id"])
                retry_counts.pop(case["id"], None)
                i += 1
            else:
                print(f"  ✗ FAILED")

                if retries >= max_retries:
                    print("  ⚠️ Max retries, skipping")
                    failed_cases.append(case["id"])
                    i += 1
                    continue

                # Немедленный анализ и фикс
                analysis = self.analyzer.analyze(case, result, evaluation)

                if analysis.fix:
                    updated = self.evolver.apply_fix(config, analysis.fix, case["id"])
                    if updated:
                        self.versioner.save_new_version(updated, [analysis.fix])
                        print(f"  → Fix applied, retrying...")
                        retry_counts[case["id"]] = retries + 1
                        continue  # Retry same case

                failed_cases.append(case["id"])
                i += 1

        return {
            "passed": len(passed_cases),
            "failed": len(failed_cases),
            "failed_cases": failed_cases,
            "final_version": self.versioner.get_current_version()
        }


def build_system_prompt(config: dict) -> str:
    """Собрать system prompt из конфигурации."""
    parts = [config.get("base_prompt", "")]

    # Rules
    rules = config.get("rules", [])
    if rules:
        parts.append("\n\n## ПРАВИЛА")
        for rule in rules:
            text = rule["text"] if isinstance(rule, dict) else rule
            parts.append(f"- {text}")

    # Domain knowledge
    knowledge = config.get("domain_knowledge", {})
    if knowledge:
        parts.append("\n\n## СПРАВОЧНАЯ ИНФОРМАЦИЯ")
        for section, content in knowledge.items():
            parts.append(f"\n### {section}\n{content}")

    # Examples
    examples = config.get("examples", [])
    if examples:
        parts.append("\n\n## ПРИМЕРЫ")
        for ex in examples:
            parts.append(f"\nВход: {ex.get('input', '')}")
            parts.append(f"Выход: {ex.get('output', '')}")

    return "\n".join(parts)
```

### 8.6. CLI интерфейс

```python
# evolution/cli.py

import argparse
from .runner import EvolutionRunner


def main():
    parser = argparse.ArgumentParser(description="Evolution Runner")
    parser.add_argument("--mode", choices=["full", "sequential"], default="full")
    parser.add_argument("--target", type=float, default=0.95)
    parser.add_argument("--max-iter", type=int, default=10)
    parser.add_argument("--max-retries", type=int, default=3)
    parser.add_argument("--config-dir", default="config")
    parser.add_argument("--cases-dir", default="cases")

    args = parser.parse_args()

    # Инициализировать ваш LLM клиент
    # llm_client = YourLLMClient(...)
    llm_client = None  # Заменить на реальный клиент

    runner = EvolutionRunner(
        config_dir=args.config_dir,
        cases_dir=args.cases_dir,
        llm_client=llm_client
    )

    if args.mode == "full":
        result = runner.run_full_evolution(
            target_score=args.target,
            max_iterations=args.max_iter
        )
    else:
        result = runner.run_sequential(max_retries=args.max_retries)

    print(f"\n{'='*60}")
    print("RESULT")
    print(f"{'='*60}")
    for key, value in result.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
```

---

## 9. Оптимизации для ограниченного бюджета

### 9.1. Локальная модель = бесплатные итерации

```
Worker (Qwen3)  ─────┐
Judge (Qwen3)   ─────┼──▶ Один сервер, без API-затрат
Analyzer (Qwen3)─────┤
Evolver (Qwen3) ─────┘
```

**Все 4 роли** выполняет одна локальная модель. Эволюция становится бесплатной.

### 9.2. Гибридная оценка (минимум LLM-вызовов)

```python
def smart_evaluate(case, response):
    # 1. Быстрые проверки (без LLM)
    if case["expected"]["type"] == "exact":
        return exact_match(...)  # ~0ms

    if case["expected"]["type"] == "contains":
        return contains_check(...)  # ~0ms

    # 2. LLM только когда нужна семантика
    return semantic_check(...)  # ~500ms
```

### 9.3. Batch-анализ вместо по-одному

```python
# Плохо: 50 провалов = 50 LLM-вызовов
for failure in failures:
    analyze(failure)

# Хорошо: 50 провалов = 1 LLM-вызов с группировкой
grouped_prompt = format_multiple_failures(failures[:10])
analyses = batch_analyze(grouped_prompt)
```

### 9.4. Кэширование повторных запросов

```python
import hashlib

class CachedLLM:
    def __init__(self, llm, cache_dir="cache"):
        self.llm = llm
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)

    def generate(self, prompt: str) -> str:
        key = hashlib.md5(prompt.encode()).hexdigest()
        cache_file = self.cache_dir / f"{key}.txt"

        if cache_file.exists():
            return cache_file.read_text()

        response = self.llm.generate(prompt)
        cache_file.write_text(response)
        return response
```

### 9.5. Параллельное выполнение кейсов

```python
from concurrent.futures import ThreadPoolExecutor

def run_parallel(cases, config, max_workers=4):
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(
            lambda c: run_case(c, config),
            cases
        ))
    return results
```

---

## 10. Чеклист внедрения

### Фаза 1: Подготовка (1-2 дня)

- [ ] Создать структуру директорий (config/, cases/, results/)
- [ ] Подготовить initial config с base_prompt
- [ ] Преобразовать кейсы в JSON формат с expected
- [ ] Настроить клиент для Qwen3

### Фаза 2: Базовая система (2-3 дня)

- [ ] Реализовать Versioner
- [ ] Реализовать Judge (начать с contains/exact)
- [ ] Написать функцию run_case под вашу систему
- [ ] Протестировать на 5-10 кейсах

### Фаза 3: Эволюция (2-3 дня)

- [ ] Реализовать Analyzer с промптом
- [ ] Реализовать Evolver с валидацией
- [ ] Добавить защиту от дубликатов/осцилляций
- [ ] Запустить первый полный цикл

### Фаза 4: Оптимизация (1-2 дня)

- [ ] Добавить кэширование
- [ ] Настроить параллельное выполнение
- [ ] Добавить semantic judge для сложных кейсов
- [ ] Настроить логирование и мониторинг

### Фаза 5: Production (ongoing)

- [ ] Мониторинг score по версиям
- [ ] Периодический аудит правил (удаление устаревших)
- [ ] A/B тестирование новых версий
- [ ] Добавление новых кейсов в набор

---

## Резюме ключевых идей

1. **Многослойный конфиг** — base_prompt редко меняется, rules часто добавляются
2. **Типизированные фиксы** — add_rule / patch_tool / add_example / add_knowledge
3. **Защита от циклов** — дедупликация + oscillation detection
4. **Память о провалах** — не повторять неудачные фиксы
5. **Автоматический rollback** — откат при деградации score
6. **Sequential режим** — near-realtime фиксы сразу после провала
7. **Гибридная оценка** — быстрые проверки + LLM только где нужно

---

## Дополнительные ресурсы

- Исходный код erc3-agents: `claude-agent-erc3-prod/evolution/`
- Пример финального конфига: `evolution/v103/config.json`
- История эволюции: `evolution/state.json`
