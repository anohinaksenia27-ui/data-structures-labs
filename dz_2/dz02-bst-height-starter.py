#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ДЗ 2. Эксперимент: высота BST и деградация операций — стартовая заготовка.

Заготовка — это каркас, а не решение: заполните все TODO самостоятельно
в соответствии с КИМ-02 (Cases) и правилами использования генеративного ИИ
(docs/ai-verification.md). Класс BST из ЛР 5 рекомендуется подключить как
модуль; ниже дан минимальный узел и сигнатуры на случай автономного запуска.

Запуск:  cd Cases\attachments

"""
from __future__ import annotations

import argparse
import random
import statistics
import time
import math

# ---------------------------------------------------------------------------
# 1. Узел и итеративная вставка
#    Внимание: на упорядоченном потоке дерево вырождается в список глубиной
#    до 10^4, поэтому вставка и обходы должны быть итеративными —
#    рекурсивные варианты вызовут RecursionError.
# ---------------------------------------------------------------------------


class Node:
    """Узел BST: ключ и ссылки на левое и правое поддеревья."""

    __slots__ = ("key", "left", "right")

    def __init__(self, key: int) -> None:
        self.key = key
        self.left: Node | None = None
        self.right: Node | None = None


def insert_iter(root: Node | None, key: int) -> Node:
    """Итеративная вставка ключа в BST; возвращает корень дерева.
    Дубликаты игнорируются (ключи в эксперименте уникальны).
    """
    new = Node(key)
    if root is None:
        return new
    node = root
    while True:
        if key < node.key:
            if node.left is None:
                node.left = new
                break
            node = node.left
        elif key > node.key:
            if node.right is None:
                node.right = new
                break
            node = node.right
        else:
            break  # такой ключ уже есть
    return root


def build_bst(keys: list[int]) -> Node | None:
    """Строит BST последовательной итеративной вставкой ключей."""
    root: Node | None = None
    for key in keys:
        root = insert_iter(root, key)
    return root


# ---------------------------------------------------------------------------
# 2. Измеряемые величины: высота и средняя глубина узла
# ---------------------------------------------------------------------------


def tree_height(root: Node | None) -> int:
    """Высота дерева: число рёбер на самом длинном пути от корня до листа.

    Пустое дерево: -1; один узел: 0. Реализовать итеративно
    (обход в ширину или в глубину с явным стеком/очередью).
    """
    if root is None:
        return -1 # обход в ширину ручную
    best = 0
    stack = [(root, 0)]  # пары (узел, глубина)
    while stack:
        node, d = stack.pop()
        if d > best:
            best = d
        if node.left is not None:
            stack.append((node.left, d + 1))
        if node.right is not None:
            stack.append((node.right, d + 1))
    return best


def sum_depths(root: Node | None) -> int:
    """Сумма глубин всех узлов (глубина корня — 0). Итеративно."""
    if root is None:
        return 0
    total = 0
    stack = [(root, 0)]
    while stack:
        node, d = stack.pop()
        total += d
        if node.left is not None:
            stack.append((node.left, d + 1))
        if node.right is not None:
            stack.append((node.right, d + 1))
    return total


def count_nodes(root: Node | None) -> int:
    """Число узлов дерева. Итеративно."""
    if root is None:
        return 0
    count = 0
    stack = [root]
    while stack:
        node = stack.pop()
        count += 1
        if node.left is not None:
            stack.append(node.left)
        if node.right is not None:
            stack.append(node.right)
    return count


def avg_depth(root: Node | None) -> float:
    """Средняя глубина узла: sum_depths / count_nodes (0.0 для пустого)."""
    if root is None:
        return 0.0
    return sum_depths(root) / count_nodes(root)


def inorder_keys(root: Node | None) -> list[int]:
    """Ключи in-order-обхода (итеративно, с явным стеком) — для верификации."""
    result = []
    stack = []
    node = root
    while node is not None or stack:
        while node is not None:   # идём влево до конца
            stack.append(node)
            node = node.left
        node = stack.pop()
        result.append(node.key)   # посещаем узел
        node = node.right         # затем идём вправо
    return result


# ---------------------------------------------------------------------------
# 3. Верификация (шаги 1–3 методики docs/ai-verification.md)
# ---------------------------------------------------------------------------


def self_check() -> None:
    """Граничные деревья, аналитические значения, сверка с эталоном sorted()."""
    # Граничные случаи: пустое дерево и один узел
    assert tree_height(None) == -1
    assert avg_depth(None) == 0.0
    single = build_bst([42])
    assert tree_height(single) == 0
    assert count_nodes(single) == 1

    # Типовой случай: [2, 1, 3] — идеально сбалансированное дерево из 3 узлов
    small = build_bst([2, 1, 3])
    assert tree_height(small) == 1
    assert sum_depths(small) == 2  # 0 (корень) + 1 + 1

    # Вырожденный случай: упорядоченные ключи 1..n дают "список"
    n = 100
    degenerate = build_bst(list(range(1, n + 1)))
    assert tree_height(degenerate) == n - 1
    assert avg_depth(degenerate) == (n - 1) / 2  # (0+1+...+(n-1)) / n

    # Сверка с эталоном стандартной библиотеки: инвариант BST —
    # in-order-обход совпадает с sorted() на случайных наборах ключей
    rng = random.Random(0)
    for _ in range(200):
        keys = rng.sample(range(-1000, 1000), rng.randint(1, 60))
        root = build_bst(keys)
        assert inorder_keys(root) == sorted(keys)
        assert count_nodes(root) == len(keys)
    print("self_check: OK")


# ---------------------------------------------------------------------------
# 4. Эксперимент и каркас замеров (методика — docs/reproducibility.md)
# ---------------------------------------------------------------------------

SIZES = [100, 300, 1_000, 3_000, 10_000]  # геометрический шаг, n до 10^4
REPEATS = 5


def random_keys(n: int, rng: random.Random) -> list[int]:
    """n уникальных случайных ключей (детерминированно по seed варианта)."""
    return rng.sample(range(10 * n), n)


def ordered_keys(n: int) -> list[int]:
    """n упорядоченных ключей 1..n — худший поток вставок для BST."""
    return list(range(1, n + 1))


def bench_search(root: Node | None, queries: list[int]) -> float:
    """Медиана времени поиска всех ключей queries по REPEATS запускам."""

    def run() -> None:
        for q in queries:
            node = root
            while node is not None and node.key != q:
                node = node.left if q < node.key else node.right

    run()  # прогрев — не учитывается
    times = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        run()
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def run_experiment(seed: int) -> None:
    """Таблица: n, высота и средняя глубина для двух потоков, опорные величины."""
    rng = random.Random(seed)
    print(f"{'n':>7} {'h_случ':>8} {'d_случ':>8} "
          f"{'h_упор':>8} {'d_упор':>8} {'log2(n)':>8}")
    for n in SIZES:
        root_rand = build_bst(random_keys(n, rng))
        root_ord = build_bst(ordered_keys(n))
        print(f"{n:>7} {tree_height(root_rand):>8} "
              f"{avg_depth(root_rand):>8.1f} {tree_height(root_ord):>8} "
              f"{avg_depth(root_ord):>8.1f} {math.log2(n):>8.1f}")
        # время поиска одних и тех же ключей в обоих деревьях
        queries = [rng.randint(1, n) for _ in range(200)]
        t_rand = bench_search(root_rand, queries)
        t_ord = bench_search(root_ord, queries)
        print(f"        время поиска 200 ключей: случ={t_rand:.6f} c, упор={t_ord:.6f} c")
    # TODO (ваша часть): графики h(n) на фоне log2(n) и n (matplotlib);
    # TODO: объяснение деградации до O(n), справка про AVL, вывод-рекомендация.
    # графики
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rng2 = random.Random(seed)
    h_rand, h_ord, d_rand, d_ord = [], [], [], []
    for n in SIZES:
        root_rand = build_bst(random_keys(n, rng2))
        root_ord = build_bst(ordered_keys(n))
        h_rand.append(tree_height(root_rand))
        h_ord.append(tree_height(root_ord))
        d_rand.append(avg_depth(root_rand))
        d_ord.append(avg_depth(root_ord))

    log_n = [math.log2(n) for n in SIZES]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))

    # Высота
    ax1.plot(SIZES, h_rand, "o-", label="случайный поток")
    ax1.plot(SIZES, h_ord, "s-", label="упорядоченный поток")
    ax1.plot(SIZES, log_n, "--", color="gray", label="log2(n)")
    ax1.plot(SIZES, SIZES, ":", color="black", label="n")
    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.set_title("Высота h(n)")
    ax1.set_xlabel("n")
    ax1.grid(True, which="both", alpha=0.3)
    ax1.legend()

    # Глубина
    ax2.plot(SIZES, d_rand, "o-", label="случайный поток")
    ax2.plot(SIZES, d_ord, "s-", label="упорядоченный поток")
    ax2.plot(SIZES, log_n, "--", color="gray", label="log2(n)")
    ax2.plot(SIZES, [n / 2 for n in SIZES], ":", color="black", label="n/2")
    ax2.set_xscale("log")
    ax2.set_yscale("log")
    ax2.set_title("Средняя глубина узла")
    ax2.set_xlabel("n")
    ax2.grid(True, which="both", alpha=0.3)
    ax2.legend()

    fig.tight_layout()
    fig.savefig("dz02-plots.png", dpi=150)
    print("графики сохранены: dz02-plots.png")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", type=int, required=True, help="номер варианта")
    args = ap.parse_args()
    seed = 30 + args.variant
    random.seed(seed)
    self_check()
    run_experiment(seed)


if __name__ == "__main__":
    main()
