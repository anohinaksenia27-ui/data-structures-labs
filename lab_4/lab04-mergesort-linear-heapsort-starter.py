#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ЛР 4. MergeSort, Counting, Radix и HeapSort: оценка производительности — стартовая заготовка.

Заготовка — это каркас, а не решение: заполните все TODO самостоятельно
в соответствии с КИМ-04 и правилами использования генеративного ИИ
(docs/ai-verification.md). QuickSort перенесите из собственной ЛР 3.

Запуск: cd M2-sorting/attachments
python lab04-mergesort-linear-heapsort-starter.py --variant 1
"""
from __future__ import annotations

import argparse
import random
import statistics
import sys
import time
import traceback

# ---------------------------------------------------------------------------
# 1. Сортировки (реализуются вручную; sorted() используется только как эталон)
# ---------------------------------------------------------------------------


def merge(left: list, right: list, key) -> list:
    """Стабильное слияние двух отсортированных списков в новый список.

    Стабильность: при равенстве ключей элемент из left идёт раньше.
    Сложность: O(n), где n = len(left) + len(right). Память: O(n).
    """
    result = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):   # <= чтобы левый шёл раньше (стабильность)
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    # один из списков закончился, добавляем остаток другого
    while i < len(left):
        result.append(left[i])
        i += 1
    while j < len(right):
        result.append(right[j])
        j += 1
    return result


def merge_sort(a: list, key=lambda x: x) -> list:
    """MergeSort: возвращает новый отсортированный список.

    Сложность: O(n log n) в любом случае. Память: O(n). Стабилен.
    """
    if len(a) <= 1:
        return list(a)
    mid = len(a) // 2
    left = merge_sort(a[:mid], key)
    right = merge_sort(a[mid:], key)
    return merge(left, right, key)


def counting_sort(a: list[int], key_max: int) -> list[int]:
    """Устойчивая сортировка подсчётом, ключи в [0, key_max].

    Время и память: O(n + k), k = key_max + 1.
    Ограничение: k должно быть ~ n; при k >> n алгоритм теряет смысл.
    """
    count = [0] * (key_max + 1)
    for x in a:
        count[x] += 1
    # префиксные суммы: count[v] = сколько элементов <= v
    for v in range(1, key_max + 1):
        count[v] += count[v - 1]
    result = [0] * len(a)
    # идём с конца, чтобы сортировка была устойчивой
    for i in range(len(a) - 1, -1, -1):
        x = a[i]
        count[x] -= 1
        result[count[x]] = x
    return result

def _counting_by_digit(a: list[int], exp: int) -> list[int]:
    """Устойчивая counting-сортировка по цифре (a[i] // exp) % 10.

    Время и память: O(n + 10). Устойчивость обеспечивается проходом с конца.
    """
    # та же идея, что в counting_sort, но ключ — цифра разряда exp (0..9)
    n = len(a)
    counts = [0] * 10
    for x in a:
        d = (x // exp) % 10
        counts[d] += 1

    for d in range(1, 10):
        counts[d] = counts[d] + counts[d - 1]

    out = [0] * n
    i = n - 1
    while i >= 0:
        d = (a[i] // exp) % 10
        counts[d] = counts[d] - 1
        out[counts[d]] = a[i]
        i = i - 1
    return out

def radix_sort_lsd(a: list[int]) -> list[int]:
    """RadixSort LSD по десятичным разрядам, неотрицательные целые.

    Время: O(d * (n + 10)), d = число разрядов максимума. Память: O(n).
    Устойчивый проход по цифре обязателен: иначе порядок, полученный
    по младшим разрядам, ломается при сортировке по старшим.
    """
    if len(a) == 0:
        return []
    if min(a) < 0:
        raise ValueError("radix_sort_lsd: только неотрицательные целые")
    arr = list(a)
    m = max(arr)

    exp = 1
    while m // exp > 0:
        arr = _counting_by_digit(arr, exp)
        exp = exp * 10
    return arr

def sift_down(a: list[int], i: int, n: int) -> None:
    """Просейка вниз элемента i в куче a[0:n] (max-heap), на месте.

    Спускаемся, меняясь с большим из потомков, пока свойство кучи
    (родитель >= детей) не восстановится. Сложность: O(log n).
    """
    # max-heap: родитель должен быть >= детей
    while True:
        left = 2 * i + 1
        right = 2 * i + 2
        largest = i

        if left < n and a[left] > a[largest]:
            largest = left
        if right < n and a[right] > a[largest]:
            largest = right

        if largest == i:
            return  # свойство кучи восстановлено

        a[i], a[largest] = a[largest], a[i]
        i = largest


def heap_sort(a: list[int]) -> None:
    """HeapSort in-place. Время: O(n log n) всегда. Память: O(1). НЕ стабилен."""
    n = len(a)
            # 1) строим кучу: просеиваем снизу вверх
    i = n // 2 - 1
    while i >= 0:
        sift_down(a, i, n)
        i = i - 1
            # 2) вытаскиваем максимум в конец и уменьшаем кучу
    end = n - 1
    while end > 0:
        a[0], a[end] = a[end], a[0]
        sift_down(a, 0, end)
        end = end - 1


# ---- QuickSort: перенесён из моей ЛР 3 (КИМ-03) без изменений ----
def quick_sort(a: list, rng: random.Random | None = None) -> list:
    """QuickSort с рандомизированным опорным (разбиение Ломуто).

    Адаптировано из ЛР 3: возвращает новый список (копия входа),
    опорный выбирается случайно. Сложность: O(n log n) в среднем,
    O(n^2) в худшем. Память: O(n) копия + O(log n) стек в среднем.
    Не стабильная.
    """
    if rng is None:
        rng = random.Random(0)  # фиксированный seed → воспроизводимо
    arr = list(a)

    def qs(lo: int, hi: int) -> None:
        if lo >= hi:  # 0 или 1 элемент — сортировать нечего
            return
        p = rng.randrange(lo, hi + 1)  # случайный опорный в [lo, hi]
        arr[p], arr[hi] = arr[hi], arr[p]  # ставим его в конец
        pivot = arr[hi]
        i = lo
        for j in range(lo, hi):  # разбиение Ломуто
            if arr[j] < pivot:
                arr[i], arr[j] = arr[j], arr[i]
                i += 1
        arr[i], arr[hi] = arr[hi], arr[i]  # ставим pivot на место
        qs(lo, i - 1)
        qs(i + 1, hi)

    qs(0, len(arr) - 1)
    return arr


# ---------------------------------------------------------------------------
# 2. Верификация: инварианты + сверка с эталоном sorted()
#    (шаги 1–3 методики docs/ai-verification.md)
# ---------------------------------------------------------------------------


class SelfCheckError(Exception):
    """Нарушен контракт или инвариант реализации."""


def expect(condition: bool, message: str) -> None:
    """Явная проверка вместо assert: assert-ы исчезают при запуске python -O."""
    if not condition:
        raise SelfCheckError(message)


def heap_sorted(a: list[int]) -> list[int]:
    """heap_sort сортирует на месте: проверяется тот список, который ему передали."""
    buf = list(a)
    heap_sort(buf)
    return buf


# Каждая функция возвращает отсортированный список; ключи — целые из [0, 999].
SORTS = {
    "merge_sort": lambda a: merge_sort(a),
    "counting_sort": lambda a: counting_sort(a, key_max=999),
    "radix_sort_lsd": lambda a: radix_sort_lsd(a),
    "heap_sort": lambda a: heap_sorted(a),
    "quick_sort": lambda a: quick_sort(a),
}


def check_sort(fn) -> None:
    """Граничные случаи, инварианты сортировки и сверка с эталоном sorted()."""
    boundary = [
        [],                    # пустой массив
        [7],                   # один элемент
        [0],                   # нулевой ключ
        [5, 5, 5],             # все элементы равны
        [1, 2, 3, 4, 5],       # уже отсортирован
        [5, 4, 3, 2, 1],       # обратный порядок
    ]
    for a in boundary:
        res = fn(list(a))
        expect(isinstance(res, list), f"на {a} возвращён {type(res).__name__}, а не список")
        expect(res == sorted(a), f"на {a} получено {res}, ожидалось {sorted(a)}")

    # Случайные тесты: инвариант перестановки + сверка с эталоном
    rng = random.Random(0)
    for _ in range(200):
        a = [rng.randint(0, 999) for _ in range(rng.randint(0, 60))]
        res = fn(list(a))
        expect(sorted(res) == sorted(a), f"не перестановка входа {a}: получено {res}")
        expect(res == sorted(a), f"расходится с sorted() на {a}: получено {res}")


def check_merge_stability() -> None:
    """Стабильность merge_sort на парах (ключ, номер): при равных ключах
    порядок номеров должен совпасть с исходным (эталон sorted() стабилен)."""
    rng = random.Random(0)
    pairs = [(rng.randint(0, 5), i) for i in range(100)]
    got = merge_sort(pairs, key=lambda p: p[0])
    expect(got == sorted(pairs, key=lambda p: p[0]),
           "merge_sort нестабилен: при равных ключах нарушен исходный порядок номеров")


def check_heap_property() -> None:
    """После построения кучи a[0:n]: (1) массив — перестановка исходного,
    (2) у каждого элемента родитель не меньше него (свойство max-кучи)."""
    rng = random.Random(1)
    for _ in range(20):
        n = rng.randint(0, 100)
        a = [rng.randint(0, 999) for _ in range(n)]
        original = list(a)
        for i in range(n // 2 - 1, -1, -1):
            sift_down(a, i, n)
        # 1) перестановка
        expect(sorted(a) == sorted(original), "построение кучи не перестановка")
        # 2) свойство кучи
        for i in range(1, n):
            parent = (i - 1) // 2
            expect(a[parent] >= a[i], f"нарушено свойство max-кучи: {a}")


def check_radix_stability() -> None:
    """Устойчивость поразрядного прохода по единицам и десяткам +
    корректность полного radix_sort_lsd на граничных случаях."""
    # шаг по цифре единиц (устойчивость)
    a = [21, 11, 31, 12, 22, 1]
    expect(_counting_by_digit(a, 1) == [21, 11, 31, 1, 12, 22],
           "проход по разряду нестабилен")
    # шаг по цифре десятков на том же массиве
    expect(_counting_by_digit(a, 10) == [1, 11, 12, 21, 22, 31],
           "проход по разряду десятков нестабилен")
    # полная сортировка — сверка с эталоном
    expect(radix_sort_lsd(a) == sorted(a), "radix_sort_lsd расходится с sorted()")
    expect(radix_sort_lsd([]) == [], "radix пустой")
    expect(radix_sort_lsd([5, 5, 5]) == [5, 5, 5], "radix все равны")


def self_check() -> None:
    """Все проверки по разделам; при любой ошибке замеры не выполняются."""
    # fn=fn фиксирует функцию текущего шага цикла (иначе все лямбды увидят последнюю)
    checks = [(name, lambda fn=fn: check_sort(fn)) for name, fn in SORTS.items()]
    checks.append(("стабильность merge_sort", check_merge_stability))
    checks.append(("свойство кучи", check_heap_property))
    checks.append(("устойчивость radix", check_radix_stability))
    failed = 0
    print("self_check:")
    for name, check in checks:
        try:
            check()
        except NotImplementedError as err:
            where = traceback.extract_tb(err.__traceback__)[-1].name
            print(f"  {name}: не реализовано — {where} (TODO)")
            failed += 1
        except SelfCheckError as err:
            print(f"  {name}: ОШИБКА — {err}")
            failed += 1
        except Exception:  # noqa: BLE001 — падение реализации тоже результат проверки
            print(f"  {name}: ИСКЛЮЧЕНИЕ")
            traceback.print_exc(file=sys.stdout)
            failed += 1
        else:
            print(f"  {name}: OK")
    if failed:
        raise SystemExit(f"self_check: не пройдено разделов — {failed}; "
                         f"замеры выполняются только после всех проверок.")
    print("self_check: OK")


# ---------------------------------------------------------------------------
# 3. Бенчмарк (методика — docs/reproducibility.md)
# ---------------------------------------------------------------------------

SIZES = [1_000, 3_000, 10_000, 30_000, 100_000]
REPEATS = 5
SMALL_KEY_MAX = 100        # узкий диапазон: counting уместен
WIDE_KEY_MAX = 10**9       # широкий диапазон: counting теряет смысл (обсудить в отчёте)


def make_datasets(rng: random.Random, n: int) -> dict[str, list[int]]:
    """Массивы разных распределений и диапазонов ключей для размера n."""
    almost = list(range(n))
    for _ in range(max(1, n // 100)):  # ~1 % случайных обменов
        i, j = rng.randrange(n), rng.randrange(n)
        almost[i], almost[j] = almost[j], almost[i]
    return {
        "random_wide": [rng.randint(0, WIDE_KEY_MAX) for _ in range(n)],
        "random_small": [rng.randint(0, SMALL_KEY_MAX) for _ in range(n)],
        "sorted": list(range(n)),
        "reversed": list(range(n, 0, -1)),
        "almost_sorted": almost,
    }


def plot_results(results: dict) -> None:
    """Log-log график на каждое распределение, сохраняется в bench_<имя>.png.

    Точки с nan (пропущенные замеры, например counting_sort на random_wide)
    отбрасываются, чтобы линия не рвалась и масштаб оси не сбивался.
    """
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib не установлен — графики пропущены")
        return

    for dist_name, algos in results.items():
        plt.figure(figsize=(8, 5))
        for algo_name, times in algos.items():
            # отбрасываем nan-точки (t != t — проверка на nan без import math)
            xs = [n for n, t in zip(SIZES, times) if t == t]
            ys = [t for t in times if t == t]
            if xs:
                plt.loglog(xs, ys, marker="o", label=algo_name)
        plt.xlabel("n (размер массива)")
        plt.ylabel("время, с (медиана)")
        plt.title(f"Распределение: {dist_name}")
        plt.grid(True, which="both", alpha=0.3)
        plt.legend()
        plt.savefig(f"bench_{dist_name}.png", dpi=150, bbox_inches="tight")
        plt.close()
    print("\nГрафики сохранены: bench_<распределение>.png")


def print_properties_table() -> None:
    """Сводная таблица свойств; печатается и сохраняется в properties.md."""
    rows = [
        ("Сортировка", "Лучший", "Средний", "Худший", "Память", "Стабильна", "Ограничения"),
        ("MergeSort", "O(n log n)", "O(n log n)", "O(n log n)", "O(n)",
         "да", "нужна O(n) доп. память"),
        ("CountingSort", "O(n + k)", "O(n + k)", "O(n + k)", "O(n + k)",
         "да", "целые ключи, k ~ n"),
        ("RadixSort LSD", "O(d·(n + 10))", "O(d·(n + 10))", "O(d·(n + 10))", "O(n)",
         "да", "целые >= 0, d = число разрядов"),
        ("HeapSort", "O(n log n)", "O(n log n)", "O(n log n)", "O(1)",
         "нет", "плохая локальность"),
        ("QuickSort (ЛР 3)", "O(n log n)", "O(n log n)", "O(n^2) (маловероятно)",
         "O(n) копия + O(log n) стек", "нет", "нужен случайный пивот"),
        ("sorted() (Timsort)", "O(n)", "O(n log n)", "O(n log n)", "O(n)",
         "да", "—"),
    ]
    lines = []
    for idx, row in enumerate(rows):
        lines.append("| " + " | ".join(row) + " |")
        if idx == 0:
            lines.append("|" + "---|" * len(row))
    text = "\n".join(lines)
    print("\nТаблица свойств:")
    print(text)
    with open("properties.md", "w", encoding="utf-8") as f:
        f.write(text + "\n")

def bench(fn, data: list[int]) -> float:
    """Медиана времени fn на копии data по REPEATS запускам, с прогревом.

    Каждый запуск получает свежую копию: сортировка на месте не должна
    превращать последующие запуски в сортировку уже отсортированного массива.
    """
    fn(list(data))  # прогрев — не учитывается
    times = []
    for _ in range(REPEATS):
        buf = list(data)
        t0 = time.perf_counter()
        fn(buf)
        times.append(time.perf_counter() - t0)
    return statistics.median(times)

def run_benchmarks(seed: int) -> None:
    rng = random.Random(seed)
    algorithms = [
        ("merge_sort", merge_sort),
        ("counting_sort", lambda a: counting_sort(a, key_max=max(a, default=0))),
        ("radix_sort_lsd", radix_sort_lsd),
        ("heap_sort", heap_sort),
        ("quick_sort (ЛР 3)", quick_sort),
        ("sorted() (эталон)", sorted),
    ]
    results = {}
    for n in SIZES:
        datasets = make_datasets(rng, n)
        print(f"\nn = {n}:")
        for dist_name, data in datasets.items():
            print(f"  распределение {dist_name}:")
            for algo_name, fn in algorithms:
                t = float("nan")
                if algo_name == "counting_sort" and dist_name == "random_wide":
                    print(f"    {algo_name:>18}: пропуск (диапазон ключей)")
                else:
                    try:
                        t = bench(fn, data)
                        print(f"    {algo_name:>18}: t = {t:.6f} c")
                    except RecursionError:
                        print(f"    {algo_name:>18}: RecursionError (Ломуто, много равных ключей)")
                results.setdefault(dist_name, {}).setdefault(algo_name, []).append(t)

    plot_results(results)
    print_properties_table()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", type=int, required=True, help="номер варианта")
    args = ap.parse_args()
    seed = 30 + args.variant
    random.seed(seed)
    self_check()
    run_benchmarks(seed)


if __name__ == "__main__":
    main()