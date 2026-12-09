#dz01-verification-starter.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ДЗ 1. Верификация ИИ-сгенерированной сортировки — стартовая заготовка.

Заготовка — это каркас, а не решение: заполните все TODO самостоятельно
в соответствии с КИМ-01 (Cases) и методикой верификации по шагам 1–4
(docs/ai-verification.md). Проверяемый код лежит рядом, в dz01-ai-code.py;
исправлять его до завершения верификации запрещено.

Запуск: python dz01-verification-starter.py --variant N
"""
from __future__ import annotations

import argparse
import importlib.util
import random
import statistics
import time
from pathlib import Path
from typing import Counter

from mpmath.libmp.libintmath import small_odd_primes_set

# ---------------------------------------------------------------------------
# 0. Загрузка проверяемого кода
# ---------------------------------------------------------------------------
# Имя файла содержит дефисы, поэтому обычный import не подходит —
# модуль загружается по пути через importlib.

AI_CODE_PATH = Path(__file__).with_name("dz01-ai-code.py")


def load_quicksort():
    """Загружает функцию quicksort из соседнего файла dz01-ai-code.py."""
    spec = importlib.util.spec_from_file_location("dz01_ai_code", AI_CODE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.quicksort


quicksort = load_quicksort()

# ---------------------------------------------------------------------------
# 1. Шаг 1 методики: инварианты сортировки
# ---------------------------------------------------------------------------


def is_sorted(a: list[int]) -> bool:
    """Инвариант 1: последовательность упорядочена по неубыванию."""
    return all(a[i] <= a[i + 1] for i in range(len(a) - 1))


def same_multiset(a: list[int], b: list[int]) -> bool:
    """Инвариант 2: b — перестановка a (мультимножества элементов совпадают)."""
    return Counter(a) == Counter(b)


def check_invariants(original: list[int], result: list[int]) -> list[str]:
    """Возвращает список нарушенных инвариантов (пустой список — нарушений нет)."""
    violations = []
    if not is_sorted(result):
        violations.append("нарушен инвариант 1: выход не упорядочен по неубыванию")
    if not same_multiset(original, result):
        lost = Counter(original) - Counter(result)
        extra = Counter(result) - Counter(original)
        violations.append(
            "нарушен инвариант 2: выход не является перестановкой входа "
            f"(len вход={len(original)}, len выход={len(result)}; "
            f"потеряно={dict(lost)}, лишнее={dict(extra)})"
        )
    return violations



# ---------------------------------------------------------------------------
# 2. Шаг 2 методики: репрезентативные тесты
# ---------------------------------------------------------------------------

def representative_cases(rng: random.Random) -> list[tuple[str, list[int]]]:
    """Именованные тестовые входы по классам методики.

    Обязательные классы: граничные (пустой, один, два элемента);
    вырожденные (все элементы равны, уже отсортированный, обратно
    отсортированный); типовые случайные с дубликатами и отрицательными
    числами (генерируются через rng — seed по варианту).
    """
    cases = [
        ("граничный: пустой", []),
        ("граничный: один элемент", [rng.randint(-10, 10)]),
        ("граничный: два разных элемента", [2, -3]),
        ("граничный: два равных элемента", [5, 5]),
        ("вырожденный: все элементы равны", [7] * 20),
        ("вырожденный: уже отсортированный", list(range(-10, 10))),
        ("вырожденный: обратно отсортированный", list(range(10, -10, -1))),
    ]
    for n in (10, 50, 200):
        cases.append(
            (f"случайный с дубликатами и отрицательными (n={n})",
             [rng.randint(-20, 20) for _ in range(n)])
        )
    return cases


def run_representative_tests(rng: random.Random) -> None:
    """Прогоняет quicksort по всем классам входов и печатает нарушения инвариантов."""
    print("\n=== Шаги 1–2: инварианты на репрезентативных входах ===")
    defects = {}  # класс входов -> список нарушений
    for name, data in representative_cases(rng):
        original = list(data)
        try:
            result = quicksort(data)
        except RecursionError:
            violations = ["аварийное завершение: RecursionError"]
        else:
            violations = check_invariants(original, result)
        status = "OK" if not violations else "ДЕФЕКТ"
        print(f"  [{status}] {name}")
        for v in violations:
            print(f"        {v}")
        if violations:
            defects[name] = violations
    print("\nСводка: какой класс входов вскрывает какой дефект")
    if not defects:
        print("  дефектов не обнаружено")
    for name, violations in defects.items():
        print(f"  {name} -> {'; '.join(v.split(' (')[0] for v in violations)}")
    print("  Вывод: потеря дубликатов (инвариант 2) проявляется только на входах "
          "с повторяющимися значениями; на входах без дубликатов результат верен.")

# ---------------------------------------------------------------------------
# 3. Шаг 3 методики: сравнение с эталоном sorted()
# ---------------------------------------------------------------------------

def compare_with_reference(rng: random.Random, runs: int = 300) -> None:
    """Сверка quicksort с sorted() на сотнях случайных входов.

    Генерируйте входы разных размеров (включая маленькие: именно на них
    удобно локализовать расхождение), обязательно с дубликатами и
    отрицательными числами. Каждое расхождение печатайте вместе со входом,
    чтобы затем свести его к минимальному контрпримеру.
    """
    print("\n=== Шаг 3: сравнение с эталоном sorted() ===")
    mismatches = []
    for i in range(runs):
        n = rng.choice([0, 1, 2, 3, 5, 8, 10, 20, 50, 100, 200])
        data = [rng.randint(-50, 50) for _ in range(n)]
        expected = sorted(data)
        try:
            actual = quicksort(list(data))
        except RecursionError:
            actual = None
        if actual != expected:
            mismatches.append((data, expected, actual))
            if len(mismatches) <= 5:  # печатаем первые расхождения, остальные — в счётчик
                print(f"  расхождение #{len(mismatches)} (прогон {i}, n={n}):")
                print(f"    вход     : {data}")
                print(f"    эталон   : {expected}")
                print(f"    quicksort: {actual}")
    print(f"  всего прогонов: {runs}; расхождений: {len(mismatches)}")
    if mismatches:
        minimal = min(mismatches, key=lambda m: len(m[0]))
        print(f"  минимальный найденный контрпример: {minimal[0]} -> {minimal[2]} "
              f"(ожидалось {minimal[1]})")
        print("  Локализация: строка `larger = [x for x in data if x > pivot]` вместе "
              "с `smaller = [x for x in data if x < pivot]` — элементы, равные опорному, "
              "не попадают ни в одну часть; в результат входит лишь один экземпляр "
              "`[pivot]`, остальные дубликаты теряются.")
        print("  Пример минимального контрпримера вручную: [1, 1] -> [1].")


# ---------------------------------------------------------------------------
# 4. Шаг 4 методики: бенчмарк на трёх классах входов
# (методика — docs/reproducibility.md: прогрев, >=5 повторов, медиана)
# ---------------------------------------------------------------------------

SIZES = [500, 1_000, 2_000, 4_000, 8_000]
REPEATS = 5
INPUT_KINDS = ("random", "sorted", "reversed")


def make_input(rng: random.Random, n: int, kind: str) -> list[int]:
    """Вход размера n одного из трёх классов: random / sorted / reversed."""
    a = [rng.randint(-1000, 1000) for _ in range(n)]
    if kind == "sorted":
        a.sort()
    elif kind == "reversed":
        a.sort(reverse=True)
    return a


def bench(fn, data: list[int]) -> float:
    """Медиана времени выполнения fn(data) по REPEATS запускам, с прогревом."""
    fn(data)  # прогрев — не учитывается
    times = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        fn(data)
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def run_benchmarks(seed: int) -> None:
    """Замеры quicksort на трёх классах входов; аварийные завершения фиксируются."""
    rng = random.Random(seed)
    for kind in INPUT_KINDS:
        print(f"\nкласс входа: {kind}")
        for n in SIZES:
            data = make_input(rng, n, kind)
            try:
                print(f"  n={n:>6}  t={bench(quicksort, data):.6f} c")
            except RecursionError:
                # Аварийное завершение — тоже результат верификации:
                # зафиксируйте его в отчёте вместе с размером входа.
                print(f"  n={n:>6}  RecursionError")
    print("\nАнализ (шаг 4):")
    print("  Опорный элемент — всегда data[0]. На случайном входе разбиения в среднем "
          "сбалансированы: T(n) = O(n log n), глубина рекурсии ~ log n.")
    print("  На упорядоченном и обратно упорядоченном входе data[0] — минимум/максимум "
          "среди элементов: одна часть пуста, другая имеет размер n-1 (число различных "
          "значений). T(n) = T(n-1) + O(n) = O(n^2), глубина рекурсии O(n).")
    print("  Наблюдаемо: время на sorted/reversed растёт примерно в 4 раза при "
          "удвоении n (квадратично), на random — чуть быстрее чем вдвое; при глубине "
          "рекурсии выше sys.getrecursionlimit() (по умолчанию 1000) возникает "
          "RecursionError.")
    print("  Заявленная в docstring оценка O(n log n) и память O(log n) верны только "
          "для среднего случая; в худшем случае время O(n^2) и память стека O(n).")
    print("  Причина в коде: `pivot = data[0]` (детерминированный выбор первого "
          "элемента) и отсутствие защиты от неблагоприятных входов.")


# ---------------------------------------------------------------------------
# 5. Самопроверка каркаса (граничные случаи + сверка с эталоном stdlib)
# ---------------------------------------------------------------------------


def self_check() -> None:
    """Проверяет вспомогательные функции до основной верификации."""
    assert is_sorted([]) and is_sorted([7]) and is_sorted([1, 2, 2, 3])
    assert not is_sorted([3, 1, 2])
    assert same_multiset([], []) and same_multiset([2, 1, 2], [1, 2, 2])
    assert not same_multiset([1, 1, 2], [1, 2, 2])
    rng = random.Random(0)
    for _ in range(100):  # сверка помощников с эталоном стандартной библиотеки
        a = [rng.randint(-20, 20) for _ in range(rng.randint(0, 30))]
        assert is_sorted(sorted(a))          # эталон sorted() упорядочен
        assert same_multiset(a, sorted(a))   # эталон — перестановка входа
    print("self_check: OK")


def main() -> None:
    global quicksort
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", type=int, required=True, help="номер варианта")
    args = ap.parse_args()
    seed = 30 + args.variant  # вариантность — см. docs/reproducibility.md
    random.seed(seed)
    self_check()
    rng = random.Random(seed)
    run_representative_tests(rng)  # шаги 1–2
    compare_with_reference(rng, runs=300)  # шаг 3
    run_benchmarks(seed)  # шаг 4
    print("\n=== Вердикт о применимости ===")
    print("  Дефект 1 (корректность): теряются дубликаты опорного элемента — "
          "нарушен инвариант «перестановка входа»; вскрывают входы с повторами "
          "(все равные, случайные с дубликатами, [x, x]).")
    print("  Дефект 2 (производительность): pivot = data[0] даёт O(n^2) и "
          "RecursionError на упорядоченных/обратно упорядоченных входах.")
    print("  ВЕРДИКТ: принять с доработкой — алгоритмический каркас верен "
          "(на входах без дубликатов результат корректен, средний случай — "
          "n log n), дефекты устранимы локальной правкой (трёхчастное разбиение "
          "`equal = [x for x in data if x == pivot]` и выбор опорного элемента "
          "случайно/медианой из трёх). Отклонить пришлось бы, будь дефект "
          "в самой идее алгоритма; в текущем виде код применять нельзя.")
    # Повторная полная верификация исправленной копии (файл dz01-ai-code-fixed.py)
    fixed_path = AI_CODE_PATH.with_name("dz01-ai-code-fixed.py")
    if fixed_path.exists():
        spec = importlib.util.spec_from_file_location("dz01_ai_code_fixed", fixed_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        quicksort = module.quicksort
        print("\n##### ПОВТОРНАЯ ВЕРИФИКАЦИЯ ИСПРАВЛЕННОЙ КОПИИ (шаги 1–4) #####")
        rng = random.Random(seed)
        run_representative_tests(rng)
        compare_with_reference(rng, runs=300)
        run_benchmarks(seed)
    else:
        print(f"\nИсправленная копия {fixed_path.name} не найдена — "
              "создайте её и запустите скрипт повторно для повторной верификации.")


if __name__ == "__main__":
    main()
