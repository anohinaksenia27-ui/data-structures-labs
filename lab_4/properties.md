| Сортировка | Лучший | Средний | Худший | Память | Стабильна | Ограничения |
|---|---|---|---|---|---|---|
| MergeSort | O(n log n) | O(n log n) | O(n log n) | O(n) | да | нужна O(n) доп. память |
| CountingSort | O(n + k) | O(n + k) | O(n + k) | O(n + k) | да | целые ключи, k ~ n |
| RadixSort LSD | O(d·(n + 10)) | O(d·(n + 10)) | O(d·(n + 10)) | O(n) | да | целые >= 0, d = число разрядов |
| HeapSort | O(n log n) | O(n log n) | O(n log n) | O(1) | нет | плохая локальность |
| QuickSort (ЛР 3) | O(n log n) | O(n log n) | O(n^2) (маловероятно) | O(n) копия + O(log n) стек | нет | нужен случайный пивот |
| sorted() (Timsort) | O(n) | O(n log n) | O(n log n) | O(n) | да | — |
