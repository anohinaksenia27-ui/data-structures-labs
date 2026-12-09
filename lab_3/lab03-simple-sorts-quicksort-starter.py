#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ЛР 3. Простые сортировки и QuickSort с рандомизацией — стартовая заготовка.

Запуск: python ".\M2-sorting\attachments\lab03-simple-sorts-quicksort-starter.py" --variant 1
"""
from __future__ import annotations

import argparse
import random
import statistics
import time
import math

import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# 1. Простые сортировки со счётчиками (сортируют КОПИЮ входа, вход не меняют)
#    Каждая функция возвращает кортеж: (отсортированный список,
#    число сравнений ключей, число обменов/перемещений элементов).
# ---------------------------------------------------------------------------

def bubble_sort(a: list) -> tuple[list, int, int]:
    """Сортировка пузырьком.

    Ожидаемая сложность: O(n^2) в среднем и худшем случаях,
    O(n) в лучшем (упорядоченный вход) за счёт досрочного выхода,
    если за проход не было ни одного обмена. Стабильная.
    """
    arr = list(a)
    n = len(arr)
    comps = 0
    swaps = 0
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            comps += 1
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swaps += 1
                swapped = True
        if not swapped:
            break
    return arr, comps, swaps


def insertion_sort(a: list) -> tuple[list, int, int]:
    """Сортировка вставками.

    Ожидаемая сложность: O(n^2) в среднем и худшем случаях (обратный
    порядок), O(n) в лучшем (упорядоченный вход). Стабильная.
    """
    arr = list(a)
    comps = 0
    moves = 0
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0:
            comps += 1
            if arr[j] > key:
                arr[j + 1] = arr[j]
                moves += 1
                j -= 1
            else:
                break
        arr[j + 1] = key
    return arr, comps, moves


def selection_sort(a: list) -> tuple[list, int, int]:
    """Сортировка выбором.

    Ожидаемая сложность: Θ(n^2) сравнений на любом входе — не зависит
    от порядка элементов, ровно n*(n-1)/2 сравнений. Обменов O(n).
    Не стабильная.
    """
    arr = list(a)
    n = len(arr)
    comps = 0
    swaps = 0
    for i in range(n - 1):
        m = i
        for j in range(i + 1, n):
            comps += 1
            if arr[j] < arr[m]:
                m = j
        if m != i:
            arr[i], arr[m] = arr[m], arr[i]
            swaps += 1
    return arr, comps, swaps

# ---------------------------------------------------------------------------
# 2. QuickSort с рандомизированным опорным элементом
# ---------------------------------------------------------------------------


def quick_sort(a: list, rng: random.Random | None = None) -> list:
    """QuickSort с выбором опорного через rng.randrange. Возвращает новый список.

    Ожидаемая сложность: в среднем O(n log n), в худшем O(n^2).
    Рандомизация опорного делает худший случай маловероятным на любом
    фиксированном входе. rng передаётся снаружи для воспроизводимости.
    Не стабильная.
    """
    if rng is None:
        rng = random.Random()
    arr = list(a)

    def qs(lo: int, hi: int) -> None:
        if lo >= hi: # 0 или 1 элемент — сортировать нечего
            return
        p = rng.randrange(lo, hi + 1) # случайный опорный в [lo, hi]
        arr[p], arr[hi] = arr[hi], arr[p] # ставим его в конец
        pivot = arr[hi]
        i = lo
        for j in range(lo, hi): # разбиение Ломуто
            if arr[j] < pivot:
                arr[i], arr[j] = arr[j], arr[i]
                i += 1
        arr[i], arr[hi] = arr[hi], arr[i] # ставим pivot на место
        qs(lo, i - 1)
        qs(i + 1, hi)

    qs(0, len(arr) - 1)
    return arr

# ---------------------------------------------------------------------------
# 3. Демонстрация стабильности на парах (ключ, метка)
# ---------------------------------------------------------------------------

def stability_demo() -> None:
    """Показать, какие из четырёх сортировок стабильны.

    Сравнение выполняется только по ключу p[0]. Для каждого ключа
    проверяется, что относительный порядок меток совпадает с входным.
    """
    data = [(2, "a"), (1, "b"), (2, "c"), (1, "d"), (2, "e"), (1, "f")]
    print("\n=== демонстрация стабильности ===")
    print("вход:", data)

    def bub(d):
        arr = list(d)
        for i in range(len(arr) - 1):
            for j in range(len(arr) - 1 - i):
                if arr[j][0] > arr[j + 1][0]:
                    arr[j], arr[j + 1] = arr[j + 1], arr[j]
        return arr

    def ins(d):
        arr = list(d)
        for i in range(1, len(arr)):
            cur = arr[i]
            j = i - 1
            while j >= 0 and arr[j][0] > cur[0]:
                arr[j + 1] = arr[j]
                j -= 1
            arr[j + 1] = cur
        return arr

    def sel(d):
        arr = list(d)
        for i in range(len(arr) - 1):
            m = i
            for j in range(i + 1, len(arr)):
                if arr[j][0] < arr[m][0]:
                    m = j
            if m != i:
                arr[i], arr[m] = arr[m], arr[i]
        return arr

    def qkp(d):
        arr = list(d)
        rng = random.Random(0)

        def qs(lo, hi):
            if lo >= hi:
                return
            p = rng.randrange(lo, hi + 1)
            arr[p], arr[hi] = arr[hi], arr[p]
            piv = arr[hi][0]
            i = lo
            for j in range(lo, hi):
                if arr[j][0] < piv:
                    arr[i], arr[j] = arr[j], arr[i]
                    i += 1
            arr[i], arr[hi] = arr[hi], arr[i]
            qs(lo, i - 1)
            qs(i + 1, hi)

        qs(0, len(arr) - 1)
        return arr

    for name, fn in (("bubble", bub), ("insertion", ins),
                     ("selection", sel), ("quick", qkp)):
        res = fn(data)
        stable = True
        for k in (1, 2):
            inp = [x[1] for x in data if x[0] == k]
            out = [x[1] for x in res if x[0] == k]
            if inp != out:
                stable = False
        print("  %-10s %s" % (name, "стабильна" if stable else "НЕ стабильна"))


# ---------------------------------------------------------------------------
# 4. Классы входов (данные по варианту, детерминированно по seed)
# ---------------------------------------------------------------------------


def make_inputs(n: int, seed: int) -> dict[str, list[int]]:
    """Три класса входов размера n: упорядоченный, случайный, обратный."""
    rng = random.Random(seed + n)  # свой поток для каждого размера
    data = [rng.randint(-1_000_000, 1_000_000) for _ in range(n)]
    return {
        "упорядоченный": sorted(data),
        "случайный": data,
        "обратный": sorted(data, reverse=True),
    }


# ---------------------------------------------------------------------------
# 5. Верификация (шаги 1–3 методики docs/ai-verification.md)
# ---------------------------------------------------------------------------

ALGORITHMS = {
    "bubble_sort": lambda a: bubble_sort(a)[0],
    "insertion_sort": lambda a: insertion_sort(a)[0],
    "selection_sort": lambda a: selection_sort(a)[0],
    "quick_sort": lambda a: quick_sort(a, random.Random(0)),
}


def is_sorted(a: list) -> bool:
    """Инвариант 1: неубывающий порядок элементов."""
    return all(a[i] <= a[i + 1] for i in range(len(a) - 1))


def self_check() -> None:
    """Граничные случаи, инварианты сортировки и сверка с эталоном sorted()."""
    boundary = [
        [],                    # пустой массив
        [7],                   # один элемент
        [5, 5, 5, 5],          # все элементы равны
        [1, 2, 3, 4, 5],       # уже отсортирован
        [5, 4, 3, 2, 1],       # обратный порядок
    ]
    for name, fn in ALGORITHMS.items():
        for a in boundary:
            res = fn(list(a))
            assert is_sorted(res), f"{name}: нарушен порядок на {a}"
            assert sorted(res) == sorted(a), f"{name}: не перестановка входа {a}"

    # Сверка с эталоном из стандартной библиотеки на сотнях случайных входов.
    rng = random.Random(0)
    for _ in range(300):
        a = [rng.randint(-100, 100) for _ in range(rng.randint(0, 80))]
        expected = sorted(a)
        for name, fn in ALGORITHMS.items():
            assert fn(list(a)) == expected, f"{name}: расходится с sorted() на {a}"

    # Счётчики: у сортировки выбором ровно n*(n-1)/2 сравнений на любом входе.
    _, comparisons, _ = selection_sort([3, 1, 2, 5, 4])
    assert comparisons == 10, "selection_sort: неверный счётчик сравнений"
    print("self_check: OK")


# ---------------------------------------------------------------------------
# 6. Бенчмарк (методика — docs/reproducibility.md)
# ---------------------------------------------------------------------------

SIZES_QUADRATIC = [500, 1_000, 2_000, 4_000, 8_000]
SIZES_QUICK = [1_000, 3_000, 10_000, 30_000, 100_000]
REPEATS = 5


def bench(fn, data: list) -> float:
    """Медиана времени выполнения fn(копия data) по REPEATS запускам, с прогревом."""
    fn(list(data)) # прогрев
    times = []
    for _ in range(REPEATS):
        arg = list(data)
        t0 = time.perf_counter()
        fn(arg)
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def counter_table(seed: int) -> None:
    """Таблица счётчиков сравнений и обменов для простых сортировок."""
    print("\n=== счётчики сравнений и обменов/перемещений ===")
    for n in (100, 500, 1000):
        print("--- n = %d ---" % n)
        for cls, data in make_inputs(n, seed).items():
            for name, s in (("bubble", bubble_sort),
                            ("insertion", insertion_sort),
                            ("selection", selection_sort)):
                _, c, m = s(data)
                print("  %-10s %-13s сравнений=%-8d обменов=%d"
                      % (name, cls, c, m))


def run_benchmarks(seed: int) -> None:
    """Замеры всех алгоритмов на трёх классах входов + log-log график."""
    plans = [
        ("bubble_sort", ALGORITHMS["bubble_sort"], SIZES_QUADRATIC),
        ("insertion_sort", ALGORITHMS["insertion_sort"], SIZES_QUADRATIC),
        ("selection_sort", ALGORITHMS["selection_sort"], SIZES_QUADRATIC),
        ("quick_sort", lambda a: quick_sort(a, random.Random(seed)), SIZES_QUICK),
    ]

    results = {}  # (алгоритм, класс входа) -> (список n, список t)

    for name, fn, sizes in plans:
        print(f"\n{name}:")
        for n in sizes:
            for cls, data in make_inputs(n, seed).items():
                t = bench(fn, data)
                print(f"  n={n:>7}  вход={cls:<13} t={t:.6f} c")
                key = (name, cls)
                results.setdefault(key, ([], []))
                results[key][0].append(n)
                results[key][1].append(max(t, 1e-9))

    # --- оценка наклона log-log по случайному входу (t ~ n^k) ---
    print("\n=== наклоны log-log (случайный вход) ===")
    for name, _, _ in plans:
        xs, ys = results[(name, "случайный")]
        lx = [math.log(x) for x in xs]
        ly = [math.log(y) for y in ys]
        mx = sum(lx) / len(lx)
        my = sum(ly) / len(ly)
        num = sum((x - mx) * (y - my) for x, y in zip(lx, ly))
        den = sum((x - mx) ** 2 for x in lx)
        k = num / den
        print(f"  {name:<16} наклон ≈ {k:.2f}")

    # --- график log-log ---
    fig, axes = plt.subplots(2, 2, figsize=(13, 10))
    axes = axes.ravel()

    for ax, (name, _, _) in zip(axes, plans):
        for cls in ("упорядоченный", "случайный", "обратный"):
            xs, ys = results[(name, cls)]
            ax.loglog(xs, ys, "o-", label=cls)
        ax.set_title(name)
        ax.set_xlabel("n (log)")
        ax.set_ylabel("t, с (log)")
        ax.grid(True, which="both", ls="--", alpha=0.5)
        ax.legend()

    plt.tight_layout()
    plt.savefig("lab03_loglog.png", dpi=150)
    print("\nграфик сохранён: lab03_loglog.png")
    plt.show()

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", type=int, required=True, help="номер варианта")
    args = ap.parse_args()
    seed = 30 + args.variant
    random.seed(seed)
    self_check()
    stability_demo()
    counter_table(seed)
    run_benchmarks(seed)


if __name__ == "__main__":
    main()