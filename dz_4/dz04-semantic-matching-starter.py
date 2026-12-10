#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ДЗ 4. Кейс hh.ru «Семантический подбор резюме и вакансий» — стартовая заготовка.

Заготовка — это каркас, а не решение: заполните все TODO самостоятельно
в соответствии с КИМ-04 и правилами использования генеративного ИИ
(docs/ai-verification.md).

Запуск:  python dz04-semantic-matching-starter.py --variant N
Данные:  python scripts/generate_data.py --variant N --only embeddings
         (из корня репозитория). Для отладки заготовка использует встроенный
         генератор кластерных псевдо-эмбеддингов с тем же seed; итоговые
         замеры и recall@k в отчёте — на данных своего варианта.
"""
from __future__ import annotations

import argparse
import math
import random
import statistics
import time

Vector = list[float]

# ---------------------------------------------------------------------------
# 0. Параметры и отладочные данные: кластерные псевдо-эмбеддинги «профессий»
# ---------------------------------------------------------------------------

DIM = 24                 # размерность векторов (в данных варианта: 16–32)
N_CLUSTERS = 8           # число кластеров-«профессий»
K = 10                   # k ближайших вакансий для каждого резюме
M_BITS = [4, 8, 12, 16]  # число гиперплоскостей (бит подписи) для сравнения
REPEATS = 5              # повторов на замер (методика — docs/reproducibility.md)


def make_clustered_vectors(rng: random.Random, count: int, dim: int = DIM,
                           n_clusters: int = N_CLUSTERS) -> list[Vector]:
    """Отладочные псевдо-эмбеддинги: центр случайной «профессии» + гауссов шум."""
    centers = [[rng.gauss(0.0, 1.0) for _ in range(dim)] for _ in range(n_clusters)]
    vectors: list[Vector] = []
    for _ in range(count):
        center = centers[rng.randrange(n_clusters)]
        vectors.append([x + rng.gauss(0.0, 0.35) for x in center])
    return vectors


# ---------------------------------------------------------------------------
# 1. Точный поиск: косинусная близость и линейный скан
#    (векторные операции можно ускорить numpy, логика поиска — собственная)
# ---------------------------------------------------------------------------


def cosine_similarity(u: Vector, v: Vector) -> float:
    """Косинусная близость ненулевых векторов u и v. Сложность: O(d)."""
    # TODO: скалярное произведение / произведение норм
    dot = math.fsum(x * y for x, y in zip(u, v))
    norm_u = math.sqrt(math.fsum(x * x for x in u))
    norm_v = math.sqrt(math.fsum(y * y for y in v))
    return dot / (norm_u * norm_v)


def exact_top_k(query: Vector, base: list[Vector], k: int) -> list[int]:
    """Линейный скан: индексы k ближайших к query векторов base.

    Порядок — по убыванию косинусной близости; при равенстве — меньший индекс.
    Если k больше размера базы — вернуть все индексы. Сложность: O(Nd + N log N).
    """
    # TODO: один проход по базе + отбор k лучших
    scores = [(cosine_similarity(query, v), i) for i, v in enumerate(base)]
    scores.sort(key=lambda pair: (-pair[0], pair[1]))
    return [i for _, i in scores[:max(0, k)]]


# ---------------------------------------------------------------------------
# 2. Ускорение: LSH-подпись случайными гиперплоскостями
#    + собственная хеш-таблица бакетов (по образцу ЛР 8)
# ---------------------------------------------------------------------------


def random_hyperplanes(m: int, dim: int, rng: random.Random) -> list[Vector]:
    """m случайных гиперплоскостей: нормали размерности dim (гауссовы координаты)."""
    # TODO: сгенерировать m векторов-нормалей через rng.gauss
    return [[rng.gauss(0.0, 1.0) for _ in range(dim)] for _ in range(m)]


def lsh_signature(v: Vector, planes: list[Vector]) -> int:
    """LSH-подпись вектора: целое из m бит.

    Бит i равен 1, если скалярное произведение v с i-й гиперплоскостью
    неотрицательно, иначе 0. Подпись не зависит от масштаба вектора.
    """
    # TODO: собрать биты знаков скалярных произведений в одно целое
    signature = 0
    for i, plane in enumerate(planes):
        if sum(x * y for x, y in zip(v, plane)) >= 0:
            signature |= 1 << i
    return signature


class BucketHashTable:
    """Хеш-таблица «подпись -> список индексов векторов», метод цепочек.

    Собственная реализация по образцу ЛР 8. Использовать готовые
    ассоциативные контейнеры (dict и т. п.) для хранения бакетов запрещено —
    dict допустим только как эталон в self_check().
    """

    def __init__(self, n_slots: int = 1024) -> None:
        # Каждый слот — цепочка пар (подпись, список индексов).
        self._slots: list[list[tuple[int, list[int]]]] = [[] for _ in range(n_slots)]

    def _slot_index(self, signature: int) -> int:
        """Номер слота для подписи (хеш-функция). Сложность: TODO."""
        # TODO: например, остаток от деления на число слотов
        return signature % len(self._slots)

    def add(self, signature: int, index: int) -> None:
        """Добавить индекс вектора в бакет его подписи. Сложность: TODO."""
        # TODO: найти в цепочке слота пару с этой подписью или создать новую
        chain = self._slots[self._slot_index(signature)]
        for key, indices in chain:
            if key == signature:
                indices.append(index)
                return
        chain.append((signature, [index]))

    def get(self, signature: int) -> list[int]:
        """Список индексов бакета подписи; пустой список, если бакета нет."""
        # TODO: пройти по цепочке слота
        for key, indices in self._slots[self._slot_index(signature)]:
            if key == signature:
                return indices
        return []


def lsh_top_k(query: Vector, base: list[Vector], k: int,
              planes: list[Vector], table: BucketHashTable) -> list[int]:
    """Приближённый поиск: кандидаты — бакет подписи запроса, далее точный отбор.

    Если кандидатов меньше k — вернуть всех найденных (recall@k это учтёт).
    Сложность запроса: O(md + alpha + Bd + B log B).
    """
    # TODO: подпись запроса -> кандидаты из table -> exact_top_k по кандидатам
    candidates = sorted(table.get(lsh_signature(query, planes)))
    local_ids = exact_top_k(query, [base[i] for i in candidates], k)
    return [candidates[i] for i in local_ids]


def recall_at_k(exact_ids: list[int], approx_ids: list[int]) -> float:
    """Доля точных top-k ответов, найденных приближённым поиском (0.0–1.0)."""
    # TODO: |пересечение| / |точный ответ|
    return len(set(exact_ids) & set(approx_ids)) / len(exact_ids) if exact_ids else 0.0


# ---------------------------------------------------------------------------
# 3. Репрезентативные тесты и сверка с эталоном (шаги 1–3 методики верификации)
# ---------------------------------------------------------------------------


def _reference_cosine(u: Vector, v: Vector) -> float:
    """Эталон из стандартной библиотеки: косинус через math.fsum и math.sqrt."""
    dot = math.fsum(x * y for x, y in zip(u, v))
    norm_u = math.sqrt(math.fsum(x * x for x in u))
    norm_v = math.sqrt(math.fsum(y * y for y in v))
    return dot / (norm_u * norm_v)


def _reference_top_k(query: Vector, base: list[Vector], k: int) -> list[int]:
    """Эталон точного поиска: sorted() по убыванию косинуса, при равенстве — индекс."""
    order = sorted(range(len(base)),
                   key=lambda i: (-_reference_cosine(query, base[i]), i))
    return order[:k]


def self_check() -> None:
    """Граничные и типовые случаи + сверка с эталонами из стандартной библиотеки."""
    # --- косинусная близость: сонаправленные, ортогональные, противоположные ---
    assert math.isclose(cosine_similarity([1.0, 0.0], [2.0, 0.0]), 1.0)
    assert math.isclose(cosine_similarity([1.0, 0.0], [0.0, 3.0]), 0.0,
                        abs_tol=1e-12)
    assert math.isclose(cosine_similarity([1.0, 2.0], [-1.0, -2.0]), -1.0)

    # --- точный поиск: граничные случаи ---
    assert exact_top_k([1.0, 0.0], [[5.0, 0.0]], 1) == [0]          # база из одного
    assert exact_top_k([1.0, 0.0], [[1.0, 1.0], [1.0, 0.1]], 5) == [1, 0]  # k > базы

    # --- точный поиск: сверка с эталоном sorted()+math на случайных входах ---
    rng = random.Random(0)
    for _ in range(200):
        base = [[rng.gauss(0.0, 1.0) for _ in range(5)]
                for _ in range(rng.randint(1, 40))]
        query = [rng.gauss(0.0, 1.0) for _ in range(5)]
        k = rng.randint(1, len(base) + 2)
        assert exact_top_k(query, base, k) == _reference_top_k(query, base, k)

    # --- LSH-подпись: диапазон и инвариантность к масштабу ---
    planes = random_hyperplanes(6, 5, random.Random(2))
    assert len(planes) == 6 and all(len(p) == 5 for p in planes)
    vec = [0.5, -1.0, 2.0, 0.1, -0.3]
    sig = lsh_signature(vec, planes)
    assert 0 <= sig < 2 ** 6
    assert lsh_signature([2.0 * x for x in vec], planes) == sig

    # --- собственная хеш-таблица против эталона dict (мало слотов => коллизии) ---
    table = BucketHashTable(n_slots=8)
    reference: dict[int, list[int]] = {}
    rng = random.Random(1)
    for idx in range(300):
        signature = rng.randrange(64)
        table.add(signature, idx)
        reference.setdefault(signature, []).append(idx)
    for signature in range(64):
        assert table.get(signature) == reference.get(signature, [])

    # --- recall@k: полное совпадение, пустое пересечение, половина ---
    assert recall_at_k([1, 2, 3, 4], [1, 2, 3, 4]) == 1.0
    assert recall_at_k([1, 2, 3, 4], [5, 6, 7, 8]) == 0.0
    assert recall_at_k([1, 2, 3, 4], [1, 2, 9, 9]) == 0.5
    print("self_check: OK")


# ---------------------------------------------------------------------------
# 4. Эксперимент: время запроса и recall@k при разных m
#    (методика бенчмаркинга — docs/reproducibility.md)
# ---------------------------------------------------------------------------


def bench_per_query(fn, queries: list[Vector]) -> float:
    """Медиана времени одного запроса по REPEATS прогонам серии, с прогревом."""
    fn(queries[0])  # прогрев — не учитывается
    times = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        for q in queries:
            fn(q)
        times.append((time.perf_counter() - t0) / len(queries))
    return statistics.median(times)


def run_experiment(seed: int) -> None:
    rng = random.Random(seed)
    vacancies = make_clustered_vectors(rng, 5_000)   # база поиска
    resumes = make_clustered_vectors(rng, 100)       # запросы

    # Точный поиск — эталон полноты (recall@K = 1.0 по определению).
    exact_answers = [exact_top_k(q, vacancies, K) for q in resumes]
    t_exact = bench_per_query(lambda q: exact_top_k(q, vacancies, K), resumes)
    print(f"линейный скан:  t = {t_exact * 1e3:8.3f} мс/запрос   recall@{K} = 1.000")

    for m in M_BITS:
        planes = random_hyperplanes(m, DIM, rng)
        table = BucketHashTable()
        for j, v in enumerate(vacancies):  # построение индекса
            table.add(lsh_signature(v, planes), j)
        t_lsh = bench_per_query(
            lambda q: lsh_top_k(q, vacancies, K, planes, table), resumes)
        recall = statistics.fmean(
            recall_at_k(exact_answers[i],
                        lsh_top_k(q, vacancies, K, planes, table))
            for i, q in enumerate(resumes))
        print(f"LSH  m = {m:>2}:    t = {t_lsh * 1e3:8.3f} мс/запрос   "
              f"recall@{K} = {recall:.3f}")

    # TODO: повторить эксперимент на данных своего варианта
    #       (python scripts/generate_data.py --variant N --only embeddings)
    #       и подтвердить корректность точного поиска на файле эталонных соответствий;
    import csv
    import json
    from pathlib import Path

    data_dir = Path(__file__).resolve().parents[2] / "data" / "generated"
    if not data_dir.exists():
        data_dir = Path("data/generated")
    paths = [data_dir / name for name in (
        "embeddings_vacancies.csv", "embeddings_resumes.csv",
        "embeddings_ground_truth.json")]
    if not all(path.exists() for path in paths):
        print("Нет данных варианта. Выполните generate_data.py --only embeddings.")
        return

    def read_vectors(path):
        with path.open(encoding="utf-8-sig", newline="") as f:
            dialect = csv.Sniffer().sniff(f.read(4096), delimiters=";,\t")
            f.seek(0)
            rows = csv.DictReader(f, dialect=dialect)
            ids, vectors = [], []
            for row in rows:
                fields = list(row)
                id_field = next((name for name in fields if name.lower() in
                                 ("id", "resume_id", "vacancy_id")), fields[0])
                ids.append(str(row[id_field]))
                vector_field = next((name for name in fields if name.lower() in
                                     ("vector", "embedding", "embeddings")), None)
                if vector_field:
                    raw = row[vector_field].strip()
                    try:
                        vector = [float(x) for x in json.loads(raw)]
                    except (ValueError, TypeError):
                        vector = [float(x) for x in raw.strip("[]").replace(",", " ").split()]
                else:
                    coordinates = [name for name in fields if name != id_field and
                                   re_coordinate(name)]
                    if not coordinates:
                        raise ValueError(f"Неизвестный формат координат: {fields}")
                    vector = [float(row[name]) for name in coordinates]
                vectors.append(vector)
        return ids, vectors

    def re_coordinate(name):
        import re
        return re.fullmatch(r"(?:x|v|d|e|dim|emb|f|coord)?_?\d+", name.lower()) is not None

    vacancy_ids, vacancies = read_vectors(paths[0])
    resume_ids, resumes = read_vectors(paths[1])
    if not vacancies or not resumes:
        raise ValueError("Пустые данные варианта")
    dim = len(vacancies[0])
    assert all(len(v) == dim for v in vacancies + resumes)
    print(f"\nДанные варианта: N={len(vacancies)}, запросов={len(resumes)}, d={dim}")
    exact_answers = [exact_top_k(q, vacancies, K) for q in resumes]
    for i in range(min(10, len(resumes))):
        assert exact_answers[i] == _reference_top_k(resumes[i], vacancies, K)
    print("Сверка точного поиска с эталонным алгоритмом: OK")
    with paths[2].open(encoding="utf-8") as f:
        truth = json.load(f)
    if isinstance(truth, dict):
        for name in ("matches", "ground_truth", "relevant", "relevance", "answers", "relevant_vacancies",
                     "resume_to_vacancies"):
            if name in truth:
                truth = truth[name]
                break
    if isinstance(truth, list):
        truth = {str(row["resume_id"]): next(row[name] for name in
                                             ("vacancy_ids", "relevant_vacancies", "relevant_vacancy_ids", "matches",
                                              "relevant") if name in row)
                 for row in truth}
    relevance = []
    for rid, answer in zip(resume_ids, exact_answers):
        if isinstance(truth, dict) and rid in truth:
            expected = truth[rid]
            if isinstance(expected, dict):
                expected = next((expected[name] for name in
                                 ("vacancy_ids", "relevant_vacancies", "relevant_vacancy_ids", "matches", "relevant") if
                                 name in expected), [])
            if isinstance(expected, list) and expected:
                found = {vacancy_ids[i] for i in answer}
                relevance.append(len(found & {str(x) for x in expected}) / len(expected))
    if relevance:
        print(f"Recall@{K} относительно разметки: {statistics.fmean(relevance):.3f}; запросов: {len(relevance)}")
    else:
        print("Формат эталонных соответствий не распознан: проверьте JSON.")
    t_exact = bench_per_query(lambda q: exact_top_k(q, vacancies, K), resumes)
    results = [("Точный", t_exact * 1000, 1.0)]
    rng = random.Random(seed)
    for m in M_BITS:
        planes = random_hyperplanes(m, dim, rng)
        table = BucketHashTable()
        for j, v in enumerate(vacancies):
            table.add(lsh_signature(v, planes), j)
        t_lsh = bench_per_query(lambda q: lsh_top_k(q, vacancies, K, planes, table), resumes)
        recall = statistics.fmean(recall_at_k(a, lsh_top_k(q, vacancies, K, planes, table))
                                  for q, a in zip(resumes, exact_answers))
        results.append((f"m={m}", t_lsh * 1000, recall))
    # TODO: построить таблицу/график «время — recall@K» и включить в отчёт;
    import matplotlib.pyplot as plt
    print(f"{'Метод':>12} {'мс/запрос':>12} {'recall@K':>10}")
    for label, elapsed, recall in results:
        print(f"{label:>12} {elapsed:12.3f} {recall:10.3f}")
    plt.figure()
    for label, elapsed, recall in results:
        plt.scatter(elapsed, recall, label=label)
    plt.xlabel("Время запроса, мс")
    plt.ylabel(f"recall@{K}")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("dz04_time_recall.png")
    plt.close()
    # TODO: вывести асимптотику обоих подходов (индекс и запрос), сопоставить
    #       с замерами и сформулировать вывод о применимости;
    print("Точный поиск: O(Nd + N log N), отдельный индекс не строится.")
    print("LSH: построение O(Nmd + N(1 + alpha)) в среднем;")
    print("запрос O(md + alpha + Bd + B log B), B — размер бакета.")
    print("При равномерных подписях ожидается B = N / 2**m; кластеры нарушают равномерность.")
    print("Точный поиск обеспечивает полноту; LSH подходит, если потеря полноты допустима.")
    # TODO: добавить обзорный абзац о промышленных объёмах (инвертированные
    #       индексы, HNSW) — без реализации.
    print("На больших объёмах инвертированные индексы сужают множество кандидатов,")
    print("а HNSW использует многоуровневый граф для приближённого поиска соседей.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", type=int, required=True, help="номер варианта")
    args = ap.parse_args()
    seed = 30 + args.variant  # см. docs/reproducibility.md
    random.seed(seed)
    self_check()
    run_experiment(seed)


if __name__ == "__main__":
    main()