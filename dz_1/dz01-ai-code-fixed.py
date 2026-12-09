#dz01-ai-code-fixed.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Исправленная копия ИИ-сгенерированной сортировки (после верификации).

Отличия от оригинала dz01-ai-code.py:
  1) Трёхчастное разбиение: элементы, равные pivot, идут в отдельный список
     `equal` — дубликаты больше не теряются (устранён дефект инварианта 2).
  2) Опорный элемент выбирается как медиана из первого, среднего и последнего
     элементов — защита от уже отсортированных и обратно отсортированных
     входов, где выбор data[0] давал O(n^2) и RecursionError.
Заявленные свойства после исправления: корректность на любых списках int,
среднее время O(n log n); на уже/обратно упорядоченных входах — тоже
O(n log n) благодаря median-of-three.
"""
from __future__ import annotations


def _median_of_three(a: int, b: int, c: int) -> int:
    """Возвращает медиану из трёх значений."""
    if a < b:
        if b < c:
            return b
        return c if a < c else a
    else:
        if a < c:
            return a
        return c if b < c else b


def quicksort(data: list[int]) -> list[int]:
    """Сортирует список целых чисел быстрой сортировкой (3-way, median-of-three).

    Вход не модифицируется; возвращается новый отсортированный список.
    """
    if len(data) <= 1:
        return list(data)

    pivot = _median_of_three(data[0], data[len(data) // 2], data[-1])
    smaller = [x for x in data if x < pivot]
    equal = [x for x in data if x == pivot]
    larger = [x for x in data if x > pivot]
    return quicksort(smaller) + equal + quicksort(larger)


if __name__ == "__main__":
    example = [5, 2, 9, 1, 7, 2, 9]
    print("Input :", example)
    print("Sorted:", quicksort(example))