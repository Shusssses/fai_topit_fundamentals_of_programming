from collections import deque
import tracemalloc

def read_measurements(lines):
    # Преобразует непустые строки в вещественные числа
    for line in lines:
        if line.strip():  # пропускаем пустые строки
            yield float(line)


def filter_range(values, minimum: float, maximum: float):
    # Пропускает только значения из закрытого диапазона [minimum, maximum]
    for v in values:
        if minimum <= v <= maximum:
            yield v


def moving_average(values, window_size: int):
    """Выдает скользящее среднее для заданного размера окна.

    Хранит только последние window_size элементов через deque.
    """
    if window_size <= 0:
        raise ValueError("window_size must be positive")

    window = deque(maxlen=window_size)
    for v in values:
        window.append(v)
        if len(window) == window_size:
            yield sum(window) / window_size


# Практическое расширение
def take(n, iterable):
    # Возвращает первые n элементов итератора
    if n < 0:
        raise ValueError("n must be non-negative")
    it = iter(iterable)
    for _ in range(n):
        try:
            yield next(it)
        except StopIteration:
            break


def drop(n, iterable):
    # Пропускает первые n элементов, возвращает остальные
    if n < 0:
        raise ValueError("n must be non-negative")
    it = iter(iterable)
    for _ in range(n):
        try:
            next(it)
        except StopIteration:
            return
    yield from it


def batch(iterable, size):
    # Группирует элементы в кортежи по size. Последний пакет может быть меньше
    if size <= 0:
        raise ValueError("size must be positive")
    it = iter(iterable)
    while True:
        chunk = tuple(take(size, it))
        if not chunk:
            break
        yield chunk


# Демонстрационный сценарий
if __name__ == "__main__":
    raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]

    print("--- Построение конвейера ---")
    # строки → числа → фильтрация [10, 15] → скользящее среднее (окно 2)
    numbers = read_measurements(raw_lines)
    filtered = filter_range(numbers, 10.0, 15.0)
    averaged = moving_average(filtered, window_size=2)

    # Получаем первые два значения через next()
    print(f"Первое: {next(averaged)}")   # (10.0 + 12.5) / 2 = 11.25
    print(f"Второе: {next(averaged)}")   # (12.5 + 11.5) / 2 = 12.0

    # Собираем оставшиеся в список
    rest = list(averaged)
    print(f"Оставшиеся: {rest}")         # [(11.5+13.0)/2, (13.0+9.5)/2] = [12.25, 11.25]

    print("\n--- Повторный обход исчерпанного генератора ---")
    print(f"Повторный list(averaged): {list(averaged)}")  # [] — генератор мёртв

    print("\n--- Новый конвейер ---")
    pipeline = moving_average(
        filter_range(read_measurements(raw_lines), 10.0, 15.0),
        window_size=2
    )
    print(f"Полный результат: {list(pipeline)}")

    print("\n--- Некорректный размер окна ---")
    try:
        list(moving_average([1, 2, 3], window_size=0))
    except ValueError as e:
        print(f"Поймано: {e}")

    print("\n" + "=" * 50)
    print("--- Включения и генераторные выражения ---")

    # Список квадратов четных чисел от 1 до 20
    squares_list = [x ** 2 for x in range(1, 21) if x % 2 == 0]
    print(f"List comp: {squares_list}")

    # Множество длин непустых строк
    lengths_set = {len(s) for s in raw_lines if s.strip()}
    print(f"Set comp:  {lengths_set}")

    # Словарь число: квадрат для чисел от 1 до 10
    squares_dict = {x: x ** 2 for x in range(1, 11)}
    print(f"Dict comp: {squares_dict}")

    # Генераторное выражение для суммы квадратов большого диапазона
    big_sum = sum(x ** 2 for x in range(1, 1_000_001))
    print(f"Sum of squares: {big_sum}")

    print("\n" + "=" * 50)
    print("--- Практическое расширение: take, drop, batch ---")

    # Объединяем с конвейером измерений
    pipeline2 = moving_average(
        filter_range(read_measurements(raw_lines), 10.0, 15.0),
        window_size=2
    )

    print(f"take(2): {list(take(2, pipeline2))}")

    # Создаём новый конвейер, т.к. предыдущий исчерпан
    pipeline3 = moving_average(
        filter_range(read_measurements(raw_lines), 10.0, 15.0),
        window_size=2
    )
    print(f"drop(1): {list(drop(1, pipeline3))}")

    pipeline4 = moving_average(
        filter_range(read_measurements(raw_lines), 10.0, 15.0),
        window_size=2
    )
    print(f"batch(2): {list(batch(pipeline4, 2))}")

    print("\n" + "=" * 50)
    print("--- Замер памяти через tracemalloc ---")

    N = 100_000

    # Вариант 1: ленивый конвейер
    tracemalloc.start()
    lazy_pipeline = moving_average(
        filter_range((float(x) for x in range(N)), 0, N),
        window_size=3
    )
    # Берём только 10 элементов — остальное не вычисляется!
    result_lazy = list(take(10, lazy_pipeline))
    current1, peak1 = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"Ленивый:  peak = {peak1 / 1024:.2f} KB, результат = {result_lazy}")

    # Вариант 2: на каждом этапе создаём список
    tracemalloc.start()
    nums_list = [float(x) for x in range(N)]
    filtered_list = [v for v in nums_list if 0 <= v <= N]
    averaged_list = []
    w = deque(maxlen=3)
    for v in filtered_list:
        w.append(v)
        if len(w) == 3:
            averaged_list.append(sum(w) / 3)
    result_eager = averaged_list[:10]
    current2, peak2 = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"Жадный:   peak = {peak2 / 1024:.2f} KB, результат = {result_eager}")

    print(f"\nРазница в пиковой памяти: {peak2 / peak1:.1f}x")